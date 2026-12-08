import logging
from datetime import datetime as _dt_datetime

def _utcnow():
    return _dt_datetime.now()


def _checked_in_value(value):
    """Coerce a checked-in value to a CheckedInEnum member; return None if not YES/NO."""
    if isinstance(value, CheckedInEnum):
        return value
    if isinstance(value, str):
        name = value.upper()
        if name in ("YES", "NO"):
            return CheckedInEnum[name]
    # Any enum-like member named YES/NO is accepted (the pydantic schema's
    # CheckedInEnum and the SQLAlchemy one are distinct classes).
    name = getattr(value, 'name', None)
    if isinstance(name, str) and name.upper() in ("YES", "NO"):
        return CheckedInEnum[name.upper()]
    return None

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


@router.get("/registration/", response_model=None, tags=["Registration"])
def get_all_registration(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    registrations = database.query(Registration).all()
    if not detailed:
        return registrations
    # Nest the linked attendee and event so tables can display them (R13/R17).
    result = []
    for db_registration in registrations:
        item_dict = db_registration.__dict__.copy()
        item_dict.pop('_sa_instance_state', None)
        event_obj = database.query(Event).filter(Event.id == db_registration.attendeeEvent_id).first()
        if event_obj is not None:
            event_dict = event_obj.__dict__.copy()
            event_dict.pop('_sa_instance_state', None)
            item_dict['attendeeEvent'] = event_dict
        else:
            item_dict['attendeeEvent'] = None
        attendee_obj = database.query(Participant).filter(Participant.id == db_registration.attendees_id).first()
        if attendee_obj is not None:
            attendee_dict = attendee_obj.__dict__.copy()
            attendee_dict.pop('_sa_instance_state', None)
            item_dict['attendees'] = attendee_dict
        else:
            item_dict['attendees'] = None
        result.append(item_dict)
    return result


@router.get("/registration/count/", response_model=None, tags=["Registration"])
def get_count_registration(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Registration entities"""
    count = database.query(Registration).count()
    return {"count": count}


@router.get("/registration/paginated/", response_model=None, tags=["Registration"])
def get_paginated_registration(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Registration entities"""
    total = database.query(Registration).count()
    registration_list = database.query(Registration).offset(skip).limit(limit).all()
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": registration_list
    }
@router.get("/registration/search/", response_model=None, tags=["Registration"])
def search_registration(
    notes: str = None,
    ticketType: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Registration entities by attributes"""
    query = database.query(Registration)

    if notes is not None:
        query = query.filter(Registration.notes.ilike(f"%{notes}%"))

    if ticketType is not None:
        query = query.filter(Registration.ticketType == TicketType[ticketType.upper()])

    results = query.all()
    return results


@router.get("/registration/{attendeeEvent_id:int}/{attendees_id:int}/", response_model=None, tags=["Registration"])
async def get_registration(attendeeEvent_id: int, attendees_id: int, database: Session = Depends(get_db)) -> Registration:
    """Get the Registration link between a Event and a Participant"""
    db_registration = database.query(Registration).filter(
        (Registration.attendeeEvent_id == attendeeEvent_id) &
        (Registration.attendees_id == attendees_id)
    ).first()
    if db_registration is None:
        raise HTTPException(status_code=404, detail="Registration not found")
    return db_registration



@router.post("/registration/", response_model=None, tags=["Registration"])
async def create_registration(registration_data: RegistrationCreate, database: Session = Depends(get_db)) -> Registration:
    """Create a Registration link.

    The Create model carries one field per association end (`attendeeEvent`, `attendees`) holding
    the id of the linked entity, plus the attributes of the association class.
    """
    attendeeEvent_target = link_target(getattr(registration_data, 'attendeeEvent', None))
    if attendeeEvent_target is None:
        raise HTTPException(status_code=400, detail="Event ID is required")
    related_attendeeEvent = database.query(Event).filter(Event.id == attendeeEvent_target).first()
    if related_attendeeEvent is None:
        raise HTTPException(status_code=404, detail=f"Event with ID {attendeeEvent_target} not found")
    attendees_target = link_target(getattr(registration_data, 'attendees', None))
    if attendees_target is None:
        raise HTTPException(status_code=400, detail="Participant ID is required")
    related_attendees = database.query(Participant).filter(Participant.id == attendees_target).first()
    if related_attendees is None:
        raise HTTPException(status_code=404, detail=f"Participant with ID {attendees_target} not found")

    # R12: the checked-in value is a yes/no value; require one of the
    # CheckedInEnum literals (YES/NO) on create instead of guessing a default.
    raw_checked_in = _checked_in_value(getattr(registration_data, 'checkedIn', None))
    if raw_checked_in is None:
        raise HTTPException(status_code=422, detail="checkedIn must be YES or NO")

    db_registration = Registration(
        attendeeEvent_id=attendeeEvent_target,
        attendees_id=attendees_target,
        checkedIn=raw_checked_in,
        notes=registration_data.notes,
        registrationDate=registration_data.registrationDate or _utcnow(),
        ticketType=registration_data.ticketType.name if registration_data.ticketType is not None else TicketType.STANDARD,
    )

    existing = database.query(Registration).filter(
        (Registration.attendeeEvent_id == attendeeEvent_target) &
        (Registration.attendees_id == attendees_target)
    ).first()
    if existing is not None:
        raise HTTPException(status_code=400, detail="This attendee is already registered for this event")

    database.add(db_registration)
    database.commit()
    database.refresh(db_registration)
    return db_registration



@router.put("/registration/{attendeeEvent_id:int}/{attendees_id:int}/", response_model=None, tags=["Registration"])
async def update_registration(attendeeEvent_id: int, attendees_id: int, registration_data: RegistrationCreate, database: Session = Depends(get_db)) -> Registration:
    """Update the attributes of the Registration link identified by both foreign keys"""
    db_registration = database.query(Registration).filter(
        (Registration.attendeeEvent_id == attendeeEvent_id) &
        (Registration.attendees_id == attendees_id)
    ).first()
    if db_registration is None:
        raise HTTPException(status_code=404, detail="Registration not found")

    # A registration links exactly one attendee and one event (R13); the body
    # must address the same pair as the path.
    if registration_data.attendeeEvent != attendeeEvent_id or registration_data.attendees != attendees_id:
        raise HTTPException(status_code=400, detail="A registration's attendee and event cannot be changed; delete it and create a new registration")

    # R12: checked-in must be one of the CheckedInEnum literals YES/NO.
    raw_checked_in = _checked_in_value(getattr(registration_data, 'checkedIn', None))
    if raw_checked_in is None:
        raise HTTPException(status_code=422, detail="checkedIn must be YES or NO")

    setattr(db_registration, 'checkedIn', raw_checked_in)
    setattr(db_registration, 'notes', registration_data.notes)
    setattr(db_registration, 'registrationDate', registration_data.registrationDate or _utcnow())
    setattr(db_registration, 'ticketType', registration_data.ticketType.name if registration_data.ticketType is not None else TicketType.STANDARD)
    database.commit()
    database.refresh(db_registration)
    return db_registration




@router.delete("/registration/{attendeeEvent_id:int}/{attendees_id:int}/", response_model=None, tags=["Registration"])
async def delete_registration(attendeeEvent_id: int, attendees_id: int, database: Session = Depends(get_db)):
    """Delete the Registration link identified by both foreign keys"""
    db_registration = database.query(Registration).filter(
        (Registration.attendeeEvent_id == attendeeEvent_id) &
        (Registration.attendees_id == attendees_id)
    ).first()
    if db_registration is None:
        raise HTTPException(status_code=404, detail="Registration not found")
    # Snapshot the columns before deleting: the live object may carry loaded
    # back-references, which would make the JSON encoder recurse endlessly.
    deleted_registration = {
        attr.key: getattr(db_registration, attr.key)
        for attr in db_registration.__mapper__.column_attrs
    }
    database.delete(db_registration)
    database.commit()
    return deleted_registration



