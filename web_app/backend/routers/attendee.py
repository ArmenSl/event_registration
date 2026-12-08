import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from pydantic_classes import *
from sql_alchemy import *
from database import get_db, integrity_error_detail
from bal_stdlib import *

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/attendee/", response_model=None, tags=["Attendee"])
def get_all_attendee(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Attendee)
        attendee_list = query.all()

        # Serialize with relationships included
        result = []
        for db_attendee in attendee_list:
            item_dict = db_attendee.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add association class links (target entities and the link rows themselves)
            attendeeEvent_link_rows = database.query(Registration).filter(Registration.attendees_id == db_attendee.id).all()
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
        return database.query(Attendee).all()


@router.get("/attendee/count/", response_model=None, tags=["Attendee"])
def get_count_attendee(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Attendee entities"""
    count = database.query(Attendee).count()
    return {"count": count}


@router.get("/attendee/paginated/", response_model=None, tags=["Attendee"])
def get_paginated_attendee(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Attendee entities"""
    total = database.query(Attendee).count()
    attendee_list = database.query(Attendee).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": attendee_list
        }

    result = []
    for db_attendee in attendee_list:
        attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_attendee.id).all()
        item_data = {
            "attendee": db_attendee,
            "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/attendee/search/", response_model=None, tags=["Attendee"])
def search_attendee(
    email: str = None,
    name: str = None,
    organisation: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Attendee entities by attributes"""
    query = database.query(Attendee)

    if email is not None:
        query = query.filter(Attendee.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Attendee.name.ilike(f"%{name}%"))
    if organisation is not None:
        query = query.filter(Attendee.organisation.ilike(f"%{organisation}%"))

    results = query.all()
    return results


@router.get("/attendee/{attendee_id}/", response_model=None, tags=["Attendee"])
async def get_attendee(attendee_id: int, database: Session = Depends(get_db)) -> Attendee:
    db_attendee = database.query(Attendee).filter(Attendee.id == attendee_id).first()
    if db_attendee is None:
        raise HTTPException(status_code=404, detail="Attendee not found")

    attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_attendee.id).all()
    response_data = {
        "attendee": db_attendee,
        "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
}
    return response_data



@router.post("/attendee/", response_model=None, tags=["Attendee"])
async def create_attendee(attendee_data: AttendeeCreate, database: Session = Depends(get_db)) -> Attendee:

    attendeeEvent_payload = getattr(attendee_data, 'attendeeEvent', None)
    if attendeeEvent_payload:
        for link in attendeeEvent_payload:
            attendeeEvent_target = link_target(link)
            related_event = database.query(Event).filter(Event.id == attendeeEvent_target).first()
            if not related_event:
                raise HTTPException(status_code=404, detail=f"Event with ID {attendeeEvent_target} not found")
            missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
            if missing:
                raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))

    db_attendee = Attendee(
        email=attendee_data.email,        name=attendee_data.name,        organisation=attendee_data.organisation        )

    database.add(db_attendee)
    database.flush()
    database.refresh(db_attendee)



    if attendeeEvent_payload:
        for link in attendeeEvent_payload:
            if isinstance(link_attrs(link, ('ticketType',)).get('ticketType'), str):
                ticket_type_value = TicketType.__members__.get(str(link_attrs(link, ('ticketType',)).get('ticketType')).upper())
                if ticket_type_value is None:
                    raise HTTPException(status_code=422, detail="ticketType must be STANDARD, STUDENT, SPEAKER or VIP")
                link_attrs(link, ('ticketType',))['ticketType'] = ticket_type_value
            database.add(Registration(
                attendees_id=db_attendee.id,
                attendeeEvent_id=link_target(link),
                **link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', ))
            ))
        database.flush()


    attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_attendee.id).all()
    response_data = {
        "attendee": db_attendee,
        "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
    }
    database.commit()
    database.refresh(db_attendee)
    return response_data


@router.post("/attendee/bulk/", response_model=None, tags=["Attendee"])
async def bulk_create_attendee(items: list[AttendeeCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Attendee entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['attendeeEvent']):
        raise HTTPException(status_code=422, detail="Bulk creation of Attendee with relationships is not supported; use POST /attendee/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_attendee = Attendee(
                email=item_data.email,                name=item_data.name,                organisation=item_data.organisation            )
            database.add(db_attendee)
            database.flush()  # Get ID without committing
            created_items.append(db_attendee.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Attendee failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Attendee entities"
    }


@router.delete("/attendee/bulk/", response_model=None, tags=["Attendee"])
async def bulk_delete_attendee(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Attendee entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_attendee = database.query(Attendee).filter(Attendee.id == item_id).first()
        if db_attendee:
            conflict = attendee_delete_conflict(db_attendee)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Attendee " + str(item_id) + ": " + conflict)
            database.delete(db_attendee)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Attendee entities"
    }

@router.put("/attendee/{attendee_id}/", response_model=None, tags=["Attendee"])
async def update_attendee(attendee_id: int, attendee_data: AttendeeCreate, database: Session = Depends(get_db)) -> Attendee:
    db_attendee = database.query(Attendee).filter(Attendee.id == attendee_id).first()
    if db_attendee is None:
        raise HTTPException(status_code=404, detail="Attendee not found")

    setattr(db_attendee, 'email', attendee_data.email)
    setattr(db_attendee, 'name', attendee_data.name)
    setattr(db_attendee, 'organisation', attendee_data.organisation)
    attendeeEvent_payload = getattr(attendee_data, 'attendeeEvent', None)
    if attendeeEvent_payload is not None:
        existing_attendeeEvent_links = {getattr(link_row, 'attendeeEvent_id'): link_row for link_row in database.query(Registration).filter(
            Registration.attendees_id == db_attendee.id).all()}
        incoming_attendeeEvent_links = {}
        for link in attendeeEvent_payload:
            attendeeEvent_target = link_target(link)
            related_event = database.query(Event).filter(Event.id == attendeeEvent_target).first()
            if related_event is None:
                raise HTTPException(status_code=404, detail=f"Event with ID {attendeeEvent_target} not found")
            incoming_attendeeEvent_links[attendeeEvent_target] = link

        for attendeeEvent_target, link_row in existing_attendeeEvent_links.items():
            if attendeeEvent_target not in incoming_attendeeEvent_links:
                database.delete(link_row)

        for attendeeEvent_target, link in incoming_attendeeEvent_links.items():
            link_row = existing_attendeeEvent_links.get(attendeeEvent_target)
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
                    attendees_id=db_attendee.id,
                    attendeeEvent_id=attendeeEvent_target,
                    **link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', ))
                ))
            else:
                for link_attr_name, link_attr_value in link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', )).items():
                    if link_attr_name == 'ticketType' and isinstance(link_attr_value, str):
                        try:
                            link_attr_value = TicketType[link_attr_value.upper()]
                        except KeyError:
                            raise HTTPException(status_code=422, detail="ticketType must be STANDARD, STUDENT, SPEAKER or VIP")
                    setattr(link_row, link_attr_name, link_attr_value)
    database.commit()
    database.refresh(db_attendee)

    attendeeEvent_ids = database.query(Registration.attendeeEvent_id).filter(Registration.attendees_id == db_attendee.id).all()
    response_data = {
        "attendee": db_attendee,
        "attendeeEvent_ids": [x[0] for x in attendeeEvent_ids],
    }
    return response_data


def attendee_delete_conflict(db_attendee, deleting=None, wholes=()):
    """Why this Attendee cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_attendee)
        deleting = [db_attendee] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/attendee/{attendee_id}/", response_model=None, tags=["Attendee"])
async def delete_attendee(attendee_id: int, database: Session = Depends(get_db)):
    db_attendee = database.query(Attendee).filter(Attendee.id == attendee_id).first()
    if db_attendee is None:
        raise HTTPException(status_code=404, detail="Attendee not found")
    conflict = attendee_delete_conflict(db_attendee)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Attendee " + str(attendee_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_attendee = {
        attr.key: getattr(db_attendee, attr.key)
        for attr in db_attendee.__mapper__.column_attrs
    }
    database.delete(db_attendee)
    database.commit()
    return deleted_attendee

@router.post("/attendee/{attendee_id}/attendeeEvent/{event_id}/", response_model=None, tags=["Attendee Relationships"])
async def add_attendeeEvent_to_attendee(attendee_id: int, event_id: int, link: dict = Body(default=None), database: Session = Depends(get_db)):
    """Add a Event to this Attendee's attendeeEvent relationship.

    The request body carries the Registration attributes (checkedIn, notes, registrationDate, ticketType).
    A `target` field in the body is ignored: the target is taken from the path.
    """
    db_attendee = database.query(Attendee).filter(Attendee.id == attendee_id).first()
    if db_attendee is None:
        raise HTTPException(status_code=404, detail="Attendee not found")

    related_event = database.query(Event).filter(Event.id == event_id).first()
    if related_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    # Check if relationship already exists
    existing = database.query(Registration).filter(
        (Registration.attendees_id == attendee_id) &
        (Registration.attendeeEvent_id == event_id)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Relationship already exists")
    missing = [name for name in ['registrationDate', 'checkedIn', 'ticketType'] if link_attrs(link, ['registrationDate', 'checkedIn', 'ticketType']).get(name) is None]
    if missing:
        raise HTTPException(status_code=422, detail="Registration requires " + ", ".join(missing))

    # Create the association class row. checkedIn arrives as a YES/NO string;
    # coerce it to the enum like the Registration create endpoint does.
    attrs = link_attrs(link, ('checkedIn', 'notes', 'registrationDate', 'ticketType', ))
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
        attendees_id=attendee_id,
        attendeeEvent_id=event_id,
        **attrs
    ))
    database.commit()

    return {"message": "Event added to attendeeEvent successfully"}


@router.delete("/attendee/{attendee_id}/attendeeEvent/{event_id}/", response_model=None, tags=["Attendee Relationships"])
async def remove_attendeeEvent_from_attendee(attendee_id: int, event_id: int, database: Session = Depends(get_db)):
    """Remove a Event from this Attendee's attendeeEvent relationship"""
    db_attendee = database.query(Attendee).filter(Attendee.id == attendee_id).first()
    if db_attendee is None:
        raise HTTPException(status_code=404, detail="Attendee not found")

    # Check if relationship exists
    existing = database.query(Registration).filter(
        (Registration.attendees_id == attendee_id) &
        (Registration.attendeeEvent_id == event_id)
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Relationship not found")


    # Delete the association class row
    database.delete(existing)
    database.commit()

    return {"message": "Event removed from attendeeEvent successfully"}


@router.get("/attendee/{attendee_id}/attendeeEvent/", response_model=None, tags=["Attendee Relationships"])
async def get_attendeeEvent_of_attendee(attendee_id: int, database: Session = Depends(get_db)):
    """Get all Event entities related to this Attendee through attendeeEvent, with their Registration links"""
    db_attendee = database.query(Attendee).filter(Attendee.id == attendee_id).first()
    if db_attendee is None:
        raise HTTPException(status_code=404, detail="Attendee not found")

    attendeeEvent_link_rows = database.query(Registration).filter(Registration.attendees_id == attendee_id).all()
    event_list = database.query(Event).filter(Event.id.in_(
        [getattr(link_row, 'attendeeEvent_id') for link_row in attendeeEvent_link_rows])).all()

    return {
        "attendee_id": attendee_id,
        "attendeeEvent_count": len(event_list),
        "attendeeEvent": event_list,
        "attendeeEvent_links": attendeeEvent_link_rows
    }



