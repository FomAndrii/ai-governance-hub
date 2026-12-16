import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models.core import AISystem, Organization, Vendor
from app.schemas.ai_system import AISystemCreate, AISystemRead, AISystemUpdate

router = APIRouter(prefix="/ai-systems", tags=["AI inventory"])

@router.post("", response_model=AISystemRead, status_code=201)
def create_ai_system(payload: AISystemCreate, db: Session = Depends(get_db)):
    if not db.get(Organization, payload.organization_id):
        raise HTTPException(status_code=404, detail="Organization not found")
    data = payload.model_dump(exclude={"metadata", "vendor_name"})

    # For this first UI, users can enter a provider name instead of looking up a vendor ID.
    # Reuse an existing vendor record when the name already exists (case-insensitive).
    if payload.vendor_name and payload.vendor_name.strip():
        vendor_name = payload.vendor_name.strip()
        vendor = db.query(Vendor).filter(func.lower(Vendor.name) == vendor_name.lower()).first()
        if vendor is None:
            vendor = Vendor(name=vendor_name)
            db.add(vendor)
            db.flush()
        data["vendor_id"] = vendor.id

    system = AISystem(**data, metadata_json=payload.metadata)
    db.add(system)
    db.commit()
    db.refresh(system)
    return system

@router.get("", response_model=list[AISystemRead])
def list_ai_systems(organization_id: uuid.UUID | None = Query(default=None), db: Session = Depends(get_db)):
    query = db.query(AISystem)
    if organization_id:
        query = query.filter(AISystem.organization_id == organization_id)
    return query.order_by(AISystem.created_at.desc()).all()

@router.get("/{system_id}", response_model=AISystemRead)
def get_ai_system(system_id: uuid.UUID, db: Session = Depends(get_db)):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found")
    return system

@router.patch("/{system_id}", response_model=AISystemRead)
def update_ai_system(
    system_id: uuid.UUID,
    payload: AISystemUpdate,
    db: Session = Depends(get_db),
):
    system = db.get(AISystem, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="AI system not found")

    # Only extract fields that the client actually sent in the request
    update_data = payload.model_dump(exclude_unset=True)

    # Handle vendor_name the same way as create_ai_system
    if "vendor_name" in update_data:
        raw_vendor = update_data.pop("vendor_name")
        if raw_vendor and raw_vendor.strip():
            vendor_name = raw_vendor.strip()
            vendor = (
                db.query(Vendor)
                .filter(func.lower(Vendor.name) == vendor_name.lower())
                .first()
            )
            if vendor is None:
                vendor = Vendor(name=vendor_name)
                db.add(vendor)
                db.flush()
            system.vendor_id = vendor.id
        else:
            system.vendor_id = None

    if "metadata" in update_data:
        system.metadata_json = update_data.pop("metadata")

    for field, value in update_data.items():
        setattr(system, field, value)

    db.commit()
    db.refresh(system)
    return system