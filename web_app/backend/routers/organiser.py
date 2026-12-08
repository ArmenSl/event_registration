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


@router.get("/organiser/", response_model=None, tags=["Organiser"])
def get_all_organiser(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Organiser)
        organiser_list = query.all()

        # Serialize with relationships included
        result = []
        for db_organiser in organiser_list:
            item_dict = db_organiser.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            # Add many-to-many and one-to-many relationship objects (full details)
            related_event_list = database.query(Event).filter(Event.organiser_id == db_organiser.id).all()
            item_dict['events'] = []
            for related_event_obj in related_event_list:
                related_event_dict = related_event_obj.__dict__.copy()
                related_event_dict.pop('_sa_instance_state', None)
                item_dict['events'].append(related_event_dict)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Organiser).all()


@router.get("/organiser/count/", response_model=None, tags=["Organiser"])
def get_count_organiser(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Organiser entities"""
    count = database.query(Organiser).count()
    return {"count": count}


@router.get("/organiser/paginated/", response_model=None, tags=["Organiser"])
def get_paginated_organiser(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Organiser entities"""
    total = database.query(Organiser).count()
    organiser_list = database.query(Organiser).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": organiser_list
        }

    result = []
    for db_organiser in organiser_list:
        events_ids = database.query(Event.id).filter(Event.organiser_id == db_organiser.id).all()
        item_data = {
            "organiser": db_organiser,
            "events_ids": [x[0] for x in events_ids]        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/organiser/search/", response_model=None, tags=["Organiser"])
def search_organiser(
    email: str = None,
    name: str = None,
    phone: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Organiser entities by attributes"""
    query = database.query(Organiser)

    if email is not None:
        query = query.filter(Organiser.email.ilike(f"%{email}%"))
    if name is not None:
        query = query.filter(Organiser.name.ilike(f"%{name}%"))
    if phone is not None:
        query = query.filter(Organiser.phone.ilike(f"%{phone}%"))

    results = query.all()
    return results


@router.get("/organiser/{organiser_id}/", response_model=None, tags=["Organiser"])
async def get_organiser(organiser_id: int, database: Session = Depends(get_db)) -> Organiser:
    db_organiser = database.query(Organiser).filter(Organiser.id == organiser_id).first()
    if db_organiser is None:
        raise HTTPException(status_code=404, detail="Organiser not found")

    events_ids = database.query(Event.id).filter(Event.organiser_id == db_organiser.id).all()
    response_data = {
        "organiser": db_organiser,
        "events_ids": [x[0] for x in events_ids]}
    return response_data



@router.post("/organiser/", response_model=None, tags=["Organiser"])
async def create_organiser(organiser_data: OrganiserCreate, database: Session = Depends(get_db)) -> Organiser:


    db_organiser = Organiser(
        email=organiser_data.email,        name=organiser_data.name,        phone=organiser_data.phone        )

    database.add(db_organiser)
    database.flush()
    database.refresh(db_organiser)

    events_ids = database.query(Event.id).filter(Event.organiser_id == db_organiser.id).all()
    response_data = {
        "organiser": db_organiser,
        "events_ids": [x[0] for x in events_ids]    }
    database.commit()
    database.refresh(db_organiser)
    return response_data


@router.post("/organiser/bulk/", response_model=None, tags=["Organiser"])
async def bulk_create_organiser(items: list[OrganiserCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Organiser entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['events']):
        raise HTTPException(status_code=422, detail="Bulk creation of Organiser with relationships is not supported; use POST /organiser/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_organiser = Organiser(
                email=item_data.email,                name=item_data.name,                phone=item_data.phone            )
            database.add(db_organiser)
            database.flush()  # Get ID without committing
            created_items.append(db_organiser.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Organiser failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Organiser entities"
    }


@router.delete("/organiser/bulk/", response_model=None, tags=["Organiser"])
async def bulk_delete_organiser(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Organiser entities at once"""
    # Aggregate deletion must account for every related lower bound. Until it
    # shares that validation, use the guarded individual delete endpoint.
    if ids:
        raise HTTPException(status_code=409, detail="Bulk deletion of Organiser can violate required relationships and is not supported; use the individual DELETE /organiser/ endpoint")
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_organiser = database.query(Organiser).filter(Organiser.id == item_id).first()
        if db_organiser:
            conflict = organiser_delete_conflict(db_organiser)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Organiser " + str(item_id) + ": " + conflict)
            database.delete(db_organiser)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Organiser entities"
    }

@router.put("/organiser/{organiser_id}/", response_model=None, tags=["Organiser"])
async def update_organiser(organiser_id: int, organiser_data: OrganiserCreate, database: Session = Depends(get_db)) -> Organiser:
    db_organiser = database.query(Organiser).filter(Organiser.id == organiser_id).first()
    if db_organiser is None:
        raise HTTPException(status_code=404, detail="Organiser not found")

    setattr(db_organiser, 'email', organiser_data.email)
    setattr(db_organiser, 'name', organiser_data.name)
    setattr(db_organiser, 'phone', organiser_data.phone)
    database.commit()
    database.refresh(db_organiser)

    events_ids = database.query(Event.id).filter(Event.organiser_id == db_organiser.id).all()
    response_data = {
        "organiser": db_organiser,
        "events_ids": [x[0] for x in events_ids]    }
    return response_data


def organiser_delete_conflict(db_organiser, deleting=None, wholes=()):
    """Why this Organiser cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_organiser)
        deleting = [db_organiser] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    # The organiser link on an Event is optional (specification): deleting an
    # organiser leaves its events unassigned rather than orphaned.
    return None


@router.delete("/organiser/{organiser_id}/", response_model=None, tags=["Organiser"])
async def delete_organiser(organiser_id: int, database: Session = Depends(get_db)):
    db_organiser = database.query(Organiser).filter(Organiser.id == organiser_id).first()
    if db_organiser is None:
        raise HTTPException(status_code=404, detail="Organiser not found")
    conflict = organiser_delete_conflict(db_organiser)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Organiser " + str(organiser_id) + ": " + conflict)
    # Detach this organiser's events first (the link is optional).
    database.query(Event).filter(Event.organiser_id == organiser_id).update(
        {Event.organiser_id: None}, synchronize_session=False
    )
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_organiser = {
        attr.key: getattr(db_organiser, attr.key)
        for attr in db_organiser.__mapper__.column_attrs
    }
    database.delete(db_organiser)
    database.commit()
    return deleted_organiser


@router.get("/organiser/{organiser_id}/events/", response_model=None, tags=["Organiser Relationships"])
async def get_events_of_organiser(organiser_id: int, database: Session = Depends(get_db)):
    """Get all Event entities related to this Organiser through events"""
    db_organiser = database.query(Organiser).filter(Organiser.id == organiser_id).first()
    if db_organiser is None:
        raise HTTPException(status_code=404, detail="Organiser not found")

    events_list = database.query(Event).filter(Event.organiser_id == organiser_id).all()

    return {
        "organiser_id": organiser_id,
        "events_count": len(events_list),
        "events": events_list
    }


