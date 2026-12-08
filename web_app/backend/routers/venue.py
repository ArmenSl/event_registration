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


@router.get("/venue/", response_model=None, tags=["Venue"])
def get_all_venue(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Venue)
        venue_list = query.all()

        # Serialize with relationships included
        result = []
        for db_venue in venue_list:
            item_dict = db_venue.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Venue).all()


@router.get("/venue/count/", response_model=None, tags=["Venue"])
def get_count_venue(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Venue entities"""
    count = database.query(Venue).count()
    return {"count": count}


@router.get("/venue/paginated/", response_model=None, tags=["Venue"])
def get_paginated_venue(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Venue entities"""
    total = database.query(Venue).count()
    venue_list = database.query(Venue).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": venue_list
        }

    result = []
    for db_venue in venue_list:
        item_data = {
            "venue": db_venue,
            "events_ids": []}
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/venue/search/", response_model=None, tags=["Venue"])
def search_venue(
    address: str = None,
    capacity: int = None,
    contactPhone: str = None,
    name: str = None,
    notes: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Venue entities by attributes"""
    query = database.query(Venue)

    if address is not None:
        query = query.filter(Venue.address.ilike(f"%{address}%"))
    if capacity is not None:
        query = query.filter(Venue.capacity == capacity)
    if contactPhone is not None:
        query = query.filter(Venue.contactPhone.ilike(f"%{contactPhone}%"))
    if name is not None:
        query = query.filter(Venue.name.ilike(f"%{name}%"))
    if notes is not None:
        query = query.filter(Venue.notes.ilike(f"%{notes}%"))

    results = query.all()
    return results


@router.get("/venue/{venue_id}/", response_model=None, tags=["Venue"])
async def get_venue(venue_id: int, database: Session = Depends(get_db)) -> Venue:
    db_venue = database.query(Venue).filter(Venue.id == venue_id).first()
    if db_venue is None:
        raise HTTPException(status_code=404, detail="Venue not found")

    response_data = {
        "venue": db_venue,
        "events_ids": []}
    return response_data



@router.post("/venue/", response_model=None, tags=["Venue"])
async def create_venue(venue_data: VenueCreate, database: Session = Depends(get_db)) -> Venue:


    db_venue = Venue(
        address=venue_data.address,        capacity=venue_data.capacity,        contactPhone=venue_data.contactPhone,        name=venue_data.name,        notes=venue_data.notes        )

    database.add(db_venue)
    database.flush()
    database.refresh(db_venue)

    # Events carry their venue as plain text (specification); there is no
    # Venue->Event foreign key to attach any more.
    response_data = {
        "venue": db_venue,
        "events_ids": []    }
    database.commit()
    database.refresh(db_venue)
    return response_data


@router.post("/venue/bulk/", response_model=None, tags=["Venue"])
async def bulk_create_venue(items: list[VenueCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Venue entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['events']):
        raise HTTPException(status_code=422, detail="Bulk creation of Venue with relationships is not supported; use POST /venue/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_venue = Venue(
                address=item_data.address,                capacity=item_data.capacity,                contactPhone=item_data.contactPhone,                name=item_data.name,                notes=item_data.notes            )
            database.add(db_venue)
            database.flush()  # Get ID without committing
            created_items.append(db_venue.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Venue failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Venue entities"
    }


@router.delete("/venue/bulk/", response_model=None, tags=["Venue"])
async def bulk_delete_venue(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Venue entities at once"""
    # Aggregate deletion must account for every related lower bound. Until it
    # shares that validation, use the guarded individual delete endpoint.
    if ids:
        raise HTTPException(status_code=409, detail="Bulk deletion of Venue can violate required relationships and is not supported; use the individual DELETE /venue/ endpoint")
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_venue = database.query(Venue).filter(Venue.id == item_id).first()
        if db_venue:
            conflict = venue_delete_conflict(db_venue)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Venue " + str(item_id) + ": " + conflict)
            database.delete(db_venue)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Venue entities"
    }

@router.put("/venue/{venue_id}/", response_model=None, tags=["Venue"])
async def update_venue(venue_id: int, venue_data: VenueCreate, database: Session = Depends(get_db)) -> Venue:
    db_venue = database.query(Venue).filter(Venue.id == venue_id).first()
    if db_venue is None:
        raise HTTPException(status_code=404, detail="Venue not found")

    setattr(db_venue, 'address', venue_data.address)
    setattr(db_venue, 'capacity', venue_data.capacity)
    setattr(db_venue, 'contactPhone', venue_data.contactPhone)
    setattr(db_venue, 'name', venue_data.name)
    setattr(db_venue, 'notes', venue_data.notes)
    database.commit()
    database.refresh(db_venue)

    response_data = {
        "venue": db_venue,
        "events_ids": []    }
    return response_data


def venue_delete_conflict(db_venue, deleting=None, wholes=()):
    """Why this Venue cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_venue)
        deleting = [db_venue] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/venue/{venue_id}/", response_model=None, tags=["Venue"])
async def delete_venue(venue_id: int, database: Session = Depends(get_db)):
    db_venue = database.query(Venue).filter(Venue.id == venue_id).first()
    if db_venue is None:
        raise HTTPException(status_code=404, detail="Venue not found")
    conflict = venue_delete_conflict(db_venue)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Venue " + str(venue_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_venue = {
        attr.key: getattr(db_venue, attr.key)
        for attr in db_venue.__mapper__.column_attrs
    }
    database.delete(db_venue)
    database.commit()
    return deleted_venue


@router.get("/venue/{venue_id}/events/", response_model=None, tags=["Venue Relationships"])
async def get_events_of_venue(venue_id: int, database: Session = Depends(get_db)):
    """Get all Event entities related to this Venue through events"""
    db_venue = database.query(Venue).filter(Venue.id == venue_id).first()
    if db_venue is None:
        raise HTTPException(status_code=404, detail="Venue not found")

    # Events store their venue as plain text; match by name.
    events_list = database.query(Event).filter(Event.venue == db_venue.name).all()

    return {
        "venue_id": venue_id,
        "events_count": len(events_list),
        "events": events_list
    }


