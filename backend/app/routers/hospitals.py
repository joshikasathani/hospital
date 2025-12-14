from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..models.hospital import Hospital
from ..models.user import User
from ..schemas.hospital import HospitalCreate, HospitalUpdate, HospitalResponse, HospitalListResponse
from ..routers.auth import get_current_active_user, get_admin_user

router = APIRouter()

@router.get("/", response_model=List[HospitalListResponse])
async def get_hospitals(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Hospital).filter(Hospital.is_active == True)
    
    if search:
        query = query.filter(Hospital.name.contains(search))
    
    if category:
        query = query.filter(Hospital.category == category)
    
    if city:
        query = query.filter(Hospital.city.ilike(f"%{city}%"))
    
    hospitals = query.offset(skip).limit(limit).all()
    return hospitals

@router.get("/featured", response_model=List[HospitalListResponse])
async def get_featured_hospitals(db: Session = Depends(get_db)):
    hospitals = db.query(Hospital).filter(
        Hospital.is_active == True,
        Hospital.rating >= 4.0
    ).order_by(Hospital.rating.desc()).limit(6).all()
    
    return hospitals

@router.get("/categories", response_model=List[str])
async def get_hospital_categories(db: Session = Depends(get_db)):
    categories = db.query(Hospital.category).filter(Hospital.is_active == True).distinct().all()
    return [cat[0] for cat in categories]

@router.get("/{hospital_id}", response_model=HospitalResponse)
async def get_hospital(hospital_id: int, db: Session = Depends(get_db)):
    hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")
    return hospital

@router.post("/", response_model=HospitalResponse)
async def create_hospital(
    hospital: HospitalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    db_hospital = Hospital(**hospital.dict())
    db.add(db_hospital)
    db.commit()
    db.refresh(db_hospital)
    return db_hospital

@router.put("/{hospital_id}", response_model=HospitalResponse)
async def update_hospital(
    hospital_id: int,
    hospital_update: HospitalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")
    
    update_data = hospital_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(hospital, field, value)
    
    db.commit()
    db.refresh(hospital)
    return hospital

@router.delete("/{hospital_id}")
async def delete_hospital(
    hospital_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")
    
    # Soft delete
    hospital.is_active = False
    db.commit()
    
    return {"message": "Hospital deleted successfully"}
