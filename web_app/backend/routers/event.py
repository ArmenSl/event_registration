import logging
from datetime import datetime as dt_datetime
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

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/event/", response_model=None, tags=["Event"])
def get_all_event(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Event)
        query = query.options(joinedload(Event.organiser))
        event_list = query.all()

        # Serialize with relationships included
        result = []
        for db_event in event_list:
            item_dict = db_event.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)
            if db_event.organiser:
                related_obj = db_event.organiser
                related_dict = related_obj.__dict__.copy()
                related_dict.pop('_sa_instance_state', None)
                item_dict['organiser'] = related_dict
            else:
                item_dict['organiser'] = None

            # Add association class links (target entities and the link rows themselves)
            attendees_link_rows = database.query(Registration).filter(Registration.attendeeEvent_id == db_event.id).all()
            item_dict['attendees_links'] = []
            for link_row in attendees_link_rows:
                link_dict = link_row.__dict__.copy()
                link_dict.pop('_sa_instance_state', None)
                item_dict['attendees_links'].append(link_dict)
            item_dict['attendees'] = []
            for related_attendee_obj in database.query(Participant).filter(Participant.id.in_([getattr(link_row, 'attendees_id') for link_row in attendees_link_rows])).all():
                related_attendee_dict = related_attendee_obj.__dict__.copy()
                related_attendee_dict.pop('_sa_instance_state', None)
                item_dict['attendees'].append(related_attendee_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Event).all()


@router.get("/event/count/", response_model=None, tags=["Event"])
def get_count_event(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Event entities"""
    count = database.query(Event).count()
    return {"count": count}


@router.get("/event/paginated/", response_model=None, tags=["Event"])
def get_paginated_event(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Event entities"""
    total = database.query(Event).count()
    event_list = database.query(Event).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": event_list
        }

    result = []
    for db_event in event_list:
        attendees_ids = database.query(Registration.attendees_id).filter(Registration.attendeeEvent_id == db_event.id).all()
        item_data = {
            "event": db_event,
            "attendees_ids": [x[0] for x in attendees_ids],
        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/event/search/", response_model=None, tags=["Event"])
def search_event(
    capacity: int = None,
    title: str = None,
    venue: str = None,
    venueNote: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Event entities by attributes"""
    query = database.query(Event)

    if capacity is not None:
        query = query.filter(Event.capacity == capacity)
    if title is not None:
        query = query.filter(Event.title.ilike(f"%{title}%"))
    if venue is not None:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))
    if venueNote is not None:
        query = query.filter(Event.venueNote.ilike(f"%{venueNote}%"))

    results = query.all()
    return results


@router.get("/event/{event_id}/", response_model=None, tags=["Event"])
async def get_event(event_id: int, database: Session = Depends(get_db)) -> Event:
    db_event = database.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    attendees_ids = database.query(Registration.attendees_id).filter(Registration.attendeeEvent_id == db_event.id).all()
    response_data = {
        "event": db_event,
        "attendees_ids": [x[0] for x in attendees_ids],
}
    return response_data



@router.post("/event/", response_model=None, tags=["Event"])
async def create_event(event_data: EventCreate, database: Session = Depends(get_db)) -> Event:

    # Organising an event does not require an Organiser record (specification);
    # when one is referenced it must exist.
    if event_data.organiser is not None:
        related_organiser = database.query(Organiser).filter(Organiser.id == event_data.organiser).first()
        if not related_organiser:
            raise HTTPException(status_code=400, detail="Organiser not found")
    attendees_payload = getattr(event_data, 'attendees', None)
    if attendees_payload:
        for link in attendees_payload:
            attendees_target = link_target(link)
            related_attendee = database.query(Participant).filter(Participant.id == attendees_target).first()
            if not related_attendee:
                raise HTTPException(status_code=404, detail=f"Participant with ID {attendees_target} not found")
            missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
            if missing:
                raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))

    db_event = Event(
        capacity=event_data.capacity,        date=event_data.date,        title=event_data.title,        venueNote=event_data.venueNote,        organiser_id=event_data.organiser,        venue=event_data.venue        )

    database.add(db_event)
    database.flush()
    database.refresh(db_event)

    # Refuse when the inline registrations would exceed the event's capacity (R18).
    if attendees_payload:
        enforce_event_capacity(database, db_event.id, extra_registrations=len(attendees_payload))



    if attendees_payload:
        for link in attendees_payload:
            database.add(Registration(
                attendeeEvent_id=db_event.id,
                attendees_id=link_target(link),
                **link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType'))
            ))
        database.flush()


    attendees_ids = database.query(Registration.attendees_id).filter(Registration.attendeeEvent_id == db_event.id).all()
    response_data = {
        "event": db_event,
        "attendees_ids": [x[0] for x in attendees_ids],
    }
    database.commit()
    database.refresh(db_event)
    return response_data


@router.post("/event/bulk/", response_model=None, tags=["Event"])
async def bulk_create_event(items: list[EventCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Event entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['attendees']):
        raise HTTPException(status_code=422, detail="Bulk creation of Event with relationships is not supported; use POST /event/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item
            if item_data.organiser is not None:
                related_organiser = database.query(Organiser).filter(Organiser.id == item_data.organiser).first()
                if not related_organiser:
                    raise ValueError("Organiser not found")

            db_event = Event(
                capacity=item_data.capacity,                date=item_data.date,                title=item_data.title,                venueNote=item_data.venueNote,                organiser_id=item_data.organiser,                venue=item_data.venue            )
            database.add(db_event)
            database.flush()  # Get ID without committing
            created_items.append(db_event.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Event failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Event entities"
    }


@router.delete("/event/bulk/", response_model=None, tags=["Event"])
async def bulk_delete_event(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Event entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_event = database.query(Event).filter(Event.id == item_id).first()
        if db_event:
            conflict = event_delete_conflict(db_event)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Event " + str(item_id) + ": " + conflict)
            database.delete(db_event)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Event entities"
    }

@router.put("/event/{event_id}/", response_model=None, tags=["Event"])
async def update_event(event_id: int, event_data: EventCreate, database: Session = Depends(get_db)) -> Event:
    db_event = database.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    setattr(db_event, 'capacity', event_data.capacity)
    setattr(db_event, 'date', event_data.date)
    setattr(db_event, 'title', event_data.title)
    setattr(db_event, 'venueNote', event_data.venueNote)
    setattr(db_event, 'venue', event_data.venue)
    if event_data.organiser is not None:
        related_organiser = database.query(Organiser).filter(Organiser.id == event_data.organiser).first()
        if not related_organiser:
            raise HTTPException(status_code=400, detail="Organiser not found")
        setattr(db_event, 'organiser_id', event_data.organiser)
    else:
        setattr(db_event, 'organiser_id', None)
    attendees_payload = getattr(event_data, 'attendees', None)
    if attendees_payload is not None:
        existing_attendees_links = {getattr(link_row, 'attendees_id'): link_row for link_row in database.query(Registration).filter(
            Registration.attendeeEvent_id == db_event.id).all()}
        incoming_attendees_links = {}
        for link in attendees_payload:
            attendees_target = link_target(link)
            related_attendee = database.query(Participant).filter(Participant.id == attendees_target).first()
            if related_attendee is None:
                raise HTTPException(status_code=404, detail=f"Participant with ID {attendees_target} not found")
            incoming_attendees_links[attendees_target] = link

        # Refuse when the payload would push the event over its capacity (R18).
        # Compare the count of existing links for this event against the number
        # of NEW attendees the payload adds (re-used links do not add).
        new_links_count = sum(
            1 for attendee_id in incoming_attendees_links
            if attendee_id not in existing_attendees_links
        )
        if new_links_count > 0:
            enforce_event_capacity(
                database,
                db_event.id,
                extra_registrations=new_links_count,
            )

        for attendees_target, link_row in existing_attendees_links.items():
            if attendees_target not in incoming_attendees_links:
                database.delete(link_row)

        for attendees_target, link in incoming_attendees_links.items():
            link_row = existing_attendees_links.get(attendees_target)
            if link_row is None:
                missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
                if missing:
                    raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))
                if isinstance(link_attrs(link, ('ticketType',)).get('ticketType'), str):
                    ticket_type_value = TicketType.__members__.get(str(link_attrs(link, ('ticketType',)).get('ticketType')).upper())
                    if ticket_type_value is None:
                        raise HTTPException(status_code=422, detail="ticketType must be STANDARD, STUDENT, SPEAKER or VIP")
                    link_attrs(link, ('ticketType',))['ticketType'] = ticket_type_value
                database.add(Registration(
                    attendeeEvent_id=db_event.id,
                    attendees_id=attendees_target,
                    **link_attrs(link, ('checkedIn', 'notes', 'registrationDate', ))
                ))
            else:
                for link_attr_name, link_attr_value in link_attrs(link, ('checkedIn', 'notes', 'registrationDate', )).items():
                    setattr(link_row, link_attr_name, link_attr_value)
    database.commit()
    database.refresh(db_event)

    attendees_ids = database.query(Registration.attendees_id).filter(Registration.attendeeEvent_id == db_event.id).all()
    response_data = {
        "event": db_event,
        "attendees_ids": [x[0] for x in attendees_ids],
    }
    return response_data


def event_delete_conflict(db_event, deleting=None, wholes=()):
    """Why this Event cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_event)
        deleting = [db_event] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/event/{event_id}/", response_model=None, tags=["Event"])
async def delete_event(event_id: int, database: Session = Depends(get_db)):
    db_event = database.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    conflict = event_delete_conflict(db_event)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Event " + str(event_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_event = {
        attr.key: getattr(db_event, attr.key)
        for attr in db_event.__mapper__.column_attrs
    }
    database.delete(db_event)
    database.commit()
    return deleted_event

@router.post("/event/{event_id}/attendees/{attendee_id}/", response_model=None, tags=["Event Relationships"])
async def add_attendees_to_event(event_id: int, attendee_id: int, link: dict = Body(default=None), database: Session = Depends(get_db)):
    """Add a Participant to this Event's attendees relationship.

    The request body carries the Registration attributes (checkedIn, notes, registrationDate, ticketType).
    A `target` field in the body is ignored: the target is taken from the path.
    """
    db_event = database.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    related_attendee = database.query(Participant).filter(Participant.id == attendee_id).first()
    if related_attendee is None:
        raise HTTPException(status_code=404, detail="Participant not found")

    # Check if relationship already exists
    existing = database.query(Registration).filter(
        (Registration.attendeeEvent_id == event_id) &
        (Registration.attendees_id == attendee_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")

    # Refuse when the event already reached capacity (R18)
    capacity = db_event.capacity
    if capacity is not None:
        current = database.query(Registration).filter(Registration.attendeeEvent_id == event_id).count()
        if current >= capacity:
            raise HTTPException(status_code=409, detail="Event is full: capacity reached")
    # An empty request body defaults the association-class attributes:
    # checkedIn NO, registrationDate now, ticketType STANDARD (R11-R13).
    if not link:
        missing = []
    else:
        missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
    if missing:
        raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))

    # Create the association class row. checkedIn arrives as a YES/NO string;
    # coerce it to the enum like the Registration create endpoint does.
    attrs = dict(link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', )))
    attrs.setdefault('checkedIn', CheckedInEnum.NO)
    attrs.setdefault('registrationDate', dt_datetime.now())
    attrs.setdefault('ticketType', TicketType.STANDARD)
    if isinstance(attrs.get('checkedIn'), str):
        try:
            attrs['checkedIn'] = CheckedInEnum[attrs['checkedIn'].upper()]
        except KeyError:
            raise HTTPException(status_code=422, detail="checkedIn must be YES or NO")
    if 'registrationDate' in attrs and isinstance(attrs['registrationDate'], str):
        try:
            attrs['registrationDate'] = dt_datetime.fromisoformat(attrs['registrationDate'])
        except ValueError:
            raise HTTPException(status_code=422, detail="registrationDate must be an ISO datetime string")
    if isinstance(attrs.get('ticketType'), str):
        try:
            attrs['ticketType'] = TicketType[attrs['ticketType'].upper()]
        except KeyError:
            raise HTTPException(status_code=422, detail="ticketType must be STANDARD, STUDENT, SPEAKER or VIP")
    database.add(Registration(
        attendeeEvent_id=event_id,
        attendees_id=attendee_id,
        **attrs
    ))
    database.commit()

    return {"message": "Participant added to attendees successfully"}


@router.delete("/event/{event_id}/attendees/{attendee_id}/", response_model=None, tags=["Event Relationships"])
async def remove_attendees_from_event(event_id: int, attendee_id: int, database: Session = Depends(get_db)):
    """Remove a Participant from this Event's attendees relationship"""
    db_event = database.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    # Check if relationship exists
    existing = database.query(Registration).filter(
        (Registration.attendeeEvent_id == event_id) &
        (Registration.attendees_id == attendee_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association class row
    database.delete(existing)
    database.commit()

    return {"message": "Participant removed from attendees successfully"}


@router.get("/event/{event_id}/attendees/", response_model=None, tags=["Event Relationships"])
async def get_attendees_of_event(event_id: int, database: Session = Depends(get_db)):
    """Get all Participant entities related to this Event through attendees, with their Registration links"""
    db_event = database.query(Event).filter(Event.id == event_id).first()
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    attendees_link_rows = database.query(Registration).filter(Registration.attendeeEvent_id == event_id).all()
    attendee_list = database.query(Participant).filter(Participant.id.in_(
        [getattr(link_row, 'attendees_id') for link_row in attendees_link_rows])).all()

    return {
        "event_id": event_id,
        "attendees_count": len(attendee_list),
        "attendees": attendee_list,
        "attendees_links": attendees_link_rows
    }



