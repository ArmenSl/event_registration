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


@router.get("/organisation/", response_model=None, tags=["Organisation"])
def get_all_organisation(detailed: bool = False, database: Session = Depends(get_db)) -> list:
    # Use detailed=true to get entities with eagerly loaded relationships (for tables with lookup columns)
    if detailed:
        # Eagerly load all relationships to avoid N+1 queries
        query = database.query(Organisation)
        organisation_list = query.all()

        # Serialize with relationships included
        result = []
        for db_organisation in organisation_list:
            item_dict = db_organisation.__dict__.copy()
            item_dict.pop('_sa_instance_state', None)

            # Add many-to-one relationships (foreign keys for lookup columns)

            result.append(item_dict)
        return result
    else:
        # Default: return flat entities (faster for charts/widgets without lookup columns)
        return database.query(Organisation).all()


@router.get("/organisation/count/", response_model=None, tags=["Organisation"])
def get_count_organisation(database: Session = Depends(get_db)) -> dict:
    """Get the total count of Organisation entities"""
    count = database.query(Organisation).count()
    return {"count": count}


@router.get("/organisation/paginated/", response_model=None, tags=["Organisation"])
def get_paginated_organisation(skip: int = 0, limit: int = 100, detailed: bool = False, database: Session = Depends(get_db)) -> dict:
    """Get paginated list of Organisation entities"""
    total = database.query(Organisation).count()
    organisation_list = database.query(Organisation).offset(skip).limit(limit).all()
    # By default, return flat entities (for charts/widgets)
    # Use detailed=true to get entities with relationships
    if not detailed:
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "data": organisation_list
        }

    result = []
    for db_organisation in organisation_list:
        item_data = {
            "organisation": db_organisation,
            "attendees_ids": []        }
        result.append(item_data)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": result
    }
@router.get("/organisation/search/", response_model=None, tags=["Organisation"])
def search_organisation(
    address: str = None,
    contactEmail: str = None,
    name: str = None,
    database: Session = Depends(get_db)
) -> list:
    """Search Organisation entities by attributes"""
    query = database.query(Organisation)

    if address is not None:
        query = query.filter(Organisation.address.ilike(f"%{address}%"))
    if contactEmail is not None:
        query = query.filter(Organisation.contactEmail.ilike(f"%{contactEmail}%"))
    if name is not None:
        query = query.filter(Organisation.name.ilike(f"%{name}%"))

    results = query.all()
    return results


@router.get("/organisation/{organisation_id}/", response_model=None, tags=["Organisation"])
async def get_organisation(organisation_id: int, database: Session = Depends(get_db)) -> Organisation:
    db_organisation = database.query(Organisation).filter(Organisation.id == organisation_id).first()
    if db_organisation is None:
        raise HTTPException(status_code=404, detail="Organisation not found")

    response_data = {
        "organisation": db_organisation,
        "attendees_ids": []}
    return response_data



@router.post("/organisation/", response_model=None, tags=["Organisation"])
async def create_organisation(organisation_data: OrganisationCreate, database: Session = Depends(get_db)) -> Organisation:


    db_organisation = Organisation(
        address=organisation_data.address,        contactEmail=organisation_data.contactEmail,        name=organisation_data.name        )

    database.add(db_organisation)
    database.flush()
    database.refresh(db_organisation)

    # Attendees carry their organisation as plain text (specification); there
    # is no Organisation->Participant foreign key to attach any more.
    response_data = {
        "organisation": db_organisation,
        "attendees_ids": []    }
    database.commit()
    database.refresh(db_organisation)
    return response_data


@router.post("/organisation/bulk/", response_model=None, tags=["Organisation"])
async def bulk_create_organisation(items: list[OrganisationCreate], database: Session = Depends(get_db)) -> dict:
    """Create multiple Organisation entities at once"""
    if any(getattr(item, field, None) for item in items for field in ['attendees']):
        raise HTTPException(status_code=422, detail="Bulk creation of Organisation with relationships is not supported; use POST /organisation/ to validate and persist its relationships")
    created_items = []
    errors = []

    for idx, item_data in enumerate(items):
        try:
            # Basic validation for each item

            db_organisation = Organisation(
                address=item_data.address,                contactEmail=item_data.contactEmail,                name=item_data.name            )
            database.add(db_organisation)
            database.flush()  # Get ID without committing
            created_items.append(db_organisation.id)
        except ValueError as e:
            errors.append({"index": idx, "error": str(e)})
        except IntegrityError as e:
            # The driver's text goes to the log; a failed flush ends the session's work.
            logger.error("Bulk creation of Organisation failed at item %s: %s", idx, e)
            errors.append({"index": idx, "error": integrity_error_detail(e)})
            break

    if errors:
        database.rollback()
        raise HTTPException(status_code=400, detail={"message": "Bulk creation failed", "errors": errors})

    database.commit()
    return {
        "created_count": len(created_items),
        "created_ids": created_items,
        "message": f"Successfully created {len(created_items)} Organisation entities"
    }


@router.delete("/organisation/bulk/", response_model=None, tags=["Organisation"])
async def bulk_delete_organisation(ids: list[int], database: Session = Depends(get_db)) -> dict:
    """Delete multiple Organisation entities at once"""
    deleted_count = 0
    not_found = []

    for item_id in ids:
        db_organisation = database.query(Organisation).filter(Organisation.id == item_id).first()
        if db_organisation:
            conflict = organisation_delete_conflict(db_organisation)
            if conflict:
                raise HTTPException(status_code=409, detail="Cannot delete Organisation " + str(item_id) + ": " + conflict)
            database.delete(db_organisation)
            deleted_count += 1
        else:
            not_found.append(item_id)

    database.commit()

    return {
        "deleted_count": deleted_count,
        "not_found": not_found,
        "message": f"Successfully deleted {deleted_count} Organisation entities"
    }

@router.put("/organisation/{organisation_id}/", response_model=None, tags=["Organisation"])
async def update_organisation(organisation_id: int, organisation_data: OrganisationCreate, database: Session = Depends(get_db)) -> Organisation:
    db_organisation = database.query(Organisation).filter(Organisation.id == organisation_id).first()
    if db_organisation is None:
        raise HTTPException(status_code=404, detail="Organisation not found")

    setattr(db_organisation, 'address', organisation_data.address)
    setattr(db_organisation, 'contactEmail', organisation_data.contactEmail)
    setattr(db_organisation, 'name', organisation_data.name)
    database.commit()
    database.refresh(db_organisation)

    response_data = {
        "organisation": db_organisation,
        "attendees_ids": []    }
    return response_data


def organisation_delete_conflict(db_organisation, deleting=None, wholes=()):
    """Why this Organisation cannot be deleted (None when it can): a related record
    would be left without a link it requires. Covers the parts deleted with it;
    ``deleting`` holds every record of the delete, since none of them can block it,
    and ``wholes`` the records on the way down to this part."""
    if deleting is None:
        state = sa_inspect(db_organisation)
        deleting = [db_organisation] + [item[0] for item in state.mapper.cascade_iterator("delete", state)]
    return None


@router.delete("/organisation/{organisation_id}/", response_model=None, tags=["Organisation"])
async def delete_organisation(organisation_id: int, database: Session = Depends(get_db)):
    db_organisation = database.query(Organisation).filter(Organisation.id == organisation_id).first()
    if db_organisation is None:
        raise HTTPException(status_code=404, detail="Organisation not found")
    conflict = organisation_delete_conflict(db_organisation)
    if conflict:
        raise HTTPException(status_code=409, detail="Cannot delete Organisation " + str(organisation_id) + ": " + conflict)
    # Snapshot the columns before deleting: cascading the association-class
    # links loads relationship collections whose back-references would make
    # the JSON encoder recurse endlessly on the live object.
    deleted_organisation = {
        attr.key: getattr(db_organisation, attr.key)
        for attr in db_organisation.__mapper__.column_attrs
    }
    database.delete(db_organisation)
    database.commit()
    return deleted_organisation


@router.get("/organisation/{organisation_id}/attendees/", response_model=None, tags=["Organisation Relationships"])
async def get_attendees_of_organisation(organisation_id: int, database: Session = Depends(get_db)):
    """Get all Participant entities related to this Organisation through attendees"""
    db_organisation = database.query(Organisation).filter(Organisation.id == organisation_id).first()
    if db_organisation is None:
        raise HTTPException(status_code=404, detail="Organisation not found")

    # Attendees store their organisation as plain text; match by name.
    attendees_list = database.query(Participant).filter(Participant.organisation == db_organisation.name).all()

    return {
        "organisation_id": organisation_id,
        "attendees_count": len(attendees_list),
        "attendees": attendees_list
    }


