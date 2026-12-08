import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from pydantic_classes import *
from sql_alchemy import *
from database import get_db, integrity_error_detail
from routers.registration import enforce_event_capacity
from bal_stdlib import *


def _clean_organisation_text(value):
    """Trim an organisation text field to None when empty."""
    if value is None:
        return None
    cleaned = str(value).strip()
    return cleaned or None


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/participant/", response_model=None, tags=["Participant"])
def get_all_participant(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Participant)
        participant_list = query.all()

        # Serialize with relationships included
        result = []
        for db_participant in participant_list:
            item_dict = db_participant.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # The Participant's organisation is a plain optional text field
            # (specification: "attendees (name, email, organisation)"), not a link.
            item_dict['organisation'] = db_participant.organisation

            # Add association class links (target entities and the link rows themselves)
            attendeeEvent_link_rows = database.query(Registration).filter(Registration.attendees_id == db_participant.id).all()
            item_dict['attendeeEvent_links'] = []
            for link_row in attendeeEvent_link_rows:
                link_dict = link_row.__dict__.copy()
                link_dict.pop('_sa_instance_state', None)
                item_dict['attendeeEvent_links'].append(link_dict)
            item_dict['attendeeEvent'] = []
            for related_event_obj in database.query(Event).filter(Event.id.in_([getattr(link_row, 'attendeeEvent_id') for link_row in attendeeEvent_link_rows])).all():
                related_event_dict = related_event_obj.__dict__.copy()
                related_event_dict.pop('_sa_instance_state', None)
                item_dict['attendeeEvent'].append(related_event_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Participant).all()


@router.get("/participant/count/", response_model=None, tags=["Participant"])
def get_count_participant(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Participant entities"""
    count = database.query(Participant).count()
    return {"count": count}

@router.get("/participant/paginated/", response_model=None, tags=["Participant"])
def get_paginated_participant(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Participant entities"""
    total = database.query(Participant).count()
    participant_list = database.query(Participant).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": participant_list
        }

    result = []
    for db_participant in participant_list:
        attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_participant.id).all()
        item_data = {
            "participant": db_participant,
            "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/participant/search/", response_model=None, tags=["Participant"])
def search_participant(
    email: str = None,
    name: str = None,
    organisation: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Participant entities by attributes"""
    query = database.query(Participant)

    if email is not None:
        query = query.filter(Participant.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Participant.name.ilike(f"%{name}%"))
    if organisation is not None:
        query = query.filter(Participant.organisation.ilike(f"%{organisation}%"))

    results = query.all()
    return results


@router.get("/participant/{participant_id}/", response_model=None, tags=["Participant"])
async def get_participant(participant_id: int, database: Session = Depends(get_db)):
    db_participant = database.query(Participant).filter(Participant.id == participant_id).first()
    if db_participant is None:
        raise HTTPException(status_code=404, detail="Participant not found")

    attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_participant.id).all()
    response_data = {
        "participant": db_participant,
        "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
}
    return response_data



@router.post("/participant/", response_model=None, tags=["Participant"])
async def create_participant(participant_data: ParticipantCreate, database: Session = Depends(get_db)):

    # The Participant's organisation is a plain optional text field per the
    # specification, stored as given (not resolved to an Organisation record).
    attendeeEvent_payload = getattr(participant_data, 'attendeeEvent', None)
    if attendeeEvent_payload:
        for link in attendeeEvent_payload:
            attendeeEvent_target = link_target(link)
            related_event = database.query(Event).filter(Event.id == attendeeEvent_target).first()
            if not related_event:
                raise HTTPException(status_code=404, detail=f"Event with ID {attendeeEvent_target} not found")
            missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
            if missing:
                raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))

    if attendeeEvent_payload:
        # Refuse when the inline registrations would exceed any target event's
        # capacity (R18): one new Registration row per payload link.
        links_per_event = {}
        for link in attendeeEvent_payload:
            target_id = link_target(link)
            links_per_event[target_id] = links_per_event.get(target_id, 0) + 1
        for target_id, extra in links_per_event.items():
            enforce_event_capacity(database, target_id, extra_registrations=extra)

    # The Participant's organisation is a plain optional text field per the
    # specification, stored as given (not resolved to an Organisation record).
    organisation_text = _clean_organisation_text(participant_data.organisation)

    db_participant = Participant(
        email=participant_data.email,        name=participant_data.name,        organisation=organisation_text        )

    database.add(db_participant)
    database.flush()
    database.refresh(db_participant)



    if attendeeEvent_payload:
        for link in attendeeEvent_payload:
            database.add(Registration(
                attendees_id=db_participant.id,
                attendeeEvent_id=link_target(link),
                **link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', ))
            ))
        database.flush()


    attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_participant.id).all()
    response_data = {
        "participant": db_participant,
        "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
    }
    database.commit()
    database.refresh(db_participant)
    return response_data


@router.post("/participant/bulk/", response_model=None, tags=["Participant"])
async def bulk_create_participant(items: list[ParticipantCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Participant entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['attendeeEvent']):
        raise HTTPException(status_code=422, detail="Bulk creation of Participant with relationships is not supported; use POST /participant/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_participant = Participant(
                email=item_data.email,                name=item_data.name,                organisation=item_data.organisation            )
            database.add(db_participant)
            database.flush()  # Get ID without committing
            created_items.append(db_participant.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Participant failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Participant entities"
    }


@router.delete("/participant/bulk/", response_model=None, tags=["Participant"])
async def bulk_delete_participant(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Participant entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_participant = database.query(Participant).filter(Participant.id == item_id).first()
        if db_participant:
            conflict = participant_delete_conflict(db_participant)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Participant " + str(item_id) + ": " + conflict)
            database.delete(db_participant)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Participant entities"
    }

@router.put("/participant/{participant_id}/", response_model=None, tags=["Participant"])
async def update_participant(participant_id: int, participant_data: ParticipantCreate, database: Session = Depends(get_db)):
    db_participant = database.query(Participant).filter(Participant.id == participant_id).first()
    if db_participant is None:
        raise HTTPException(status_code=404, detail="Participant not found")

    setattr(db_participant, 'email', participant_data.email)
    setattr(db_participant, 'name', participant_data.name)
    # The organisation stays a plain optional text field per the specification.
    setattr(db_participant, 'organisation', _clean_organisation_text(participant_data.organisation))
    attendeeEvent_payload = getattr(participant_data, 'attendeeEvent', None)
    if attendeeEvent_payload is not None:
        existing_attendeeEvent_links = {getattr(link_row, 'attendeeEvent_id'): link_row for link_row in database.query(Registration).filter(
            Registration.attendees_id == db_participant.id).all()}
        incoming_attendeeEvent_links = {}
        for link in attendeeEvent_payload:
            attendeeEvent_target = link_target(link)
            related_event = database.query(Event).filter(Event.id == attendeeEvent_target).first()
            if related_event is None:
                raise HTTPException(status_code=404, detail=f"Event with ID {attendeeEvent_target} not found")
            incoming_attendeeEvent_links[attendeeEvent_target] = link

        # Refuse when the payload would push any target event over its capacity
        # (R18): only links this payload adds NEW count as extra registrations.
        new_links_per_event = {}
        for attendeeEvent_target in incoming_attendeeEvent_links:
            if attendeeEvent_target not in existing_attendeeEvent_links:
                new_links_per_event[attendeeEvent_target] = new_links_per_event.get(attendeeEvent_target, 0) + 1
        for target_id, extra in new_links_per_event.items():
            enforce_event_capacity(database, target_id, extra_registrations=extra)

        for attendeeEvent_target, link_row in existing_attendeeEvent_links.items():
            if attendeeEvent_target not in incoming_attendeeEvent_links:
                database.delete(link_row)

        for attendeeEvent_target, link in incoming_attendeeEvent_links.items():
            link_row = existing_attendeeEvent_links.get(attendeeEvent_target)
            if link_row is None:
                missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
                if missing:
                    raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))
                database.add(Registration(
                    attendees_id=db_participant.id,
                    attendeeEvent_id=attendeeEvent_target,
                    **link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', ))
                ))
            else:
                for link_attr_name, link_attr_value in link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', )).items():
                    setattr(link_row, link_attr_name, link_attr_value)
    database.commit()
    database.refresh(db_participant)

    attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_participant.id).all()
    response_data = {
        "participant": db_participant,
        "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
    }
    return response_data


def participant_delete_conflict(db_participant, deleting=None, wholes=()):
    """Why this Participant cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_participant)
        deleting = [db_participant] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/participant/{participant_id}/", response_model=None, tags=["Participant"])
async def delete_participant(participant_id: int, database: Session = Depends(get_db)):
    db_participant = database.query(Participant).filter(Participant.id == participant_id).first()
    if db_participant is None:
        raise HTTPException(status_code=404, detail="Participant not found")
    conflict = participant_delete_conflict(db_participant)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Participant " + str(participant_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_participant = {
        attr.key: getattr(db_participant, attr.key)
        for attr in db_participant.__mapper__.column_attrs
    }
    database.delete(db_participant)
    database.commit()
    return deleted_participant

@router.post("/participant/{participant_id}/attendeeEvent/{event_id}/", response_model=None, tags=["Participant Relationships"])
async def add_attendeeEvent_to_participant(participant_id: int, event_id: int, link: dict = Body(default=None), database: Session = Depends(get_db)):
    """Add a Event to this Participant's attendeeEvent relationship.

    The request body carries the Registration attributes (checkedIn, notes, registrationDate, ticketType).
    A `target` field in the body is ignored: the target is taken from the path.
    """
    db_participant = database.query(Participant).filter(Participant.id == participant_id).first()
    if db_participant is None:
        raise HTTPException(status_code=404, detail="Participant not found")

    related_event = database.query(Event).filter(Event.id == event_id).first()
    if related_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    # Check if relationship already exists
    existing = database.query(Registration).filter(
        (Registration.attendees_id == participant_id) &
        (Registration.attendeeEvent_id == event_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Refuse when the event already reached capacity (R18)
    capacity = related_event.capacity
    if capacity is not None:
        current = database.query(Registration).filter(Registration.attendeeEvent_id == event_id).count()
        if current >= capacity:
            raise HTTPException(status_code=409, detail="Event is full: capacity reached")
    missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
    if missing:
        raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))

    # Create the association class row
    database.add(Registration(
        attendees_id=participant_id,
        attendeeEvent_id=event_id,
        **link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', ))
    ))
    database.commit()

    return {"message": "Event added to attendeeEvent successfully"}


@router.delete("/participant/{participant_id}/attendeeEvent/{event_id}/", response_model=None, tags=["Participant Relationships"])
async def remove_attendeeEvent_from_participant(participant_id: int, event_id: int, database: Session = Depends(get_db)):
    """Remove a Event from this Participant's attendeeEvent relationship"""
    db_participant = database.query(Participant).filter(Participant.id == participant_id).first()
    if db_participant is None:
        raise HTTPException(status_code=404, detail="Participant not found")

    # Check if relationship exists
    existing = database.query(Registration).filter(
        (Registration.attendees_id == participant_id) &
        (Registration.attendeeEvent_id == event_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association class row
    database.delete(existing)
    database.commit()

    return {"message": "Event removed from attendeeEvent successfully"}


@router.get("/participant/{participant_id}/attendeeEvent/", response_model=None, tags=["Participant Relationships"])
async def get_attendeeEvent_of_participant(participant_id: int, database: Session = Depends(get_db)):
    """Get all Event entities related to this Participant through attendeeEvent, with their Registration links"""
    db_participant = database.query(Participant).filter(Participant.id == participant_id).first()
    if db_participant is None:
        raise HTTPException(status_code=404, detail="Participant not found")

    attendeeEvent_link_rows = database.query(Registration).filter(Registration.attendees_id == participant_id).all()
    event_list = database.query(Event).filter(Event.id.in_(
        [getattr(link_row, 'attendeeEvent_id') for link_row in attendeeEvent_link_rows])).all()

    return {
        "participant_id": participant_id,
        "attendeeEvent_count": len(event_list),
        "attendeeEvent": event_list,
        "attendeeEvent_links": attendeeEvent_link_rows
    }