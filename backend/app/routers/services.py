from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..models.service import Service
from ..models.hospital import Hospital
from ..models.user import User
from ..schemas.service import ServiceCreate, ServiceUpdate, ServiceResponse, ServiceWithHospital
from ..routers.auth import get_current_active_user, get_admin_user

router = APIRouter()

@router.get("/", response_model=List[ServiceWithHospital])
async def get_services(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    hospital_id: Optional[int] = Query(None),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Service).join(Hospital).filter(
        Service.is_active == True,
        Hospital.is_active == True
    )
    
    if hospital_id:
        query = query.filter(Service.hospital_id == hospital_id)
    
    if category:
        query = query.filter(Service.category == category)
    
    if search:
        query = query.filter(Service.name.contains(search))
    
    services = query.offset(skip).limit(limit).all()
    return services

@router.get("/categories", response_model=List[str])
async def get_service_categories(db: Session = Depends(get_db)):
    categories = db.query(Service.category).filter(Service.is_active == True).distinct().all()
    return [cat[0] for cat in categories]

@router.get("/{service_id}", response_model=ServiceWithHospital)
async def get_service(service_id: int, db: Session = Depends(get_db)):
    service = db.query(Service).join(Hospital).filter(
        Service.id == service_id,
        Service.is_active == True,
        Hospital.is_active == True
    ).first()
    
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return service

@router.post("/", response_model=ServiceResponse)
async def create_service(
    service: ServiceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    # Check if hospital exists and is active
    hospital = db.query(Hospital).filter(
        Hospital.id == service.hospital_id,
        Hospital.is_active == True
    ).first()
    
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found or inactive")
    
    db_service = Service(**service.dict())
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service

@router.put("/{service_id}", response_model=ServiceResponse)
async def update_service(
    service_id: int,
    service_update: ServiceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    update_data = service_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(service, field, value)
    
    db.commit()
    db.refresh(service)
    return service

@router.delete("/{service_id}")
async def delete_service(
    service_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    # Soft delete
    service.is_active = False
    db.commit()
    
    return {"message": "Service deleted successfully"}
