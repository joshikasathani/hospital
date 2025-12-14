from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models.appointment import Appointment, AppointmentStatus
from ..models.user import User
from ..schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentResponse, AppointmentWithDetails, BookingRequest
from ..routers.auth import get_current_active_user, get_admin_user

router = APIRouter()

@router.get("/", response_model=List[AppointmentWithDetails])
async def get_appointments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[AppointmentStatus] = Query(None),
    user_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(Appointment)
    
    # Patients can only see their own appointments
    if current_user.role.value == "patient":
        query = query.filter(Appointment.user_id == current_user.id)
    elif user_id:
        query = query.filter(Appointment.user_id == user_id)
    
    if status:
        query = query.filter(Appointment.status == status)
    
    appointments = query.offset(skip).limit(limit).all()
    return appointments

@router.get("/{appointment_id}", response_model=AppointmentWithDetails)
async def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Patients can only see their own appointments
    if current_user.role.value == "patient" and appointment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this appointment")
    
    return appointment

@router.post("/book", response_model=AppointmentResponse)
async def book_appointment(
    booking: BookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Create appointment
    appointment = Appointment(
        user_id=current_user.id,
        hospital_id=booking.hospital_id,
        service_id=booking.service_id,
        appointment_date=booking.appointment_date,
        patient_name=booking.patient_name,
        patient_phone=booking.patient_phone,
        patient_email=booking.patient_email,
        patient_age=booking.patient_age,
        patient_gender=booking.patient_gender,
        symptoms=booking.symptoms,
        status=AppointmentStatus.PENDING
    )
    
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    
    return appointment

@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: int,
    appointment_update: AppointmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Patients can only update their own appointments
    if current_user.role.value == "patient" and appointment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this appointment")
    
    update_data = appointment_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(appointment, field, value)
    
    db.commit()
    db.refresh(appointment)
    return appointment

@router.delete("/{appointment_id}")
async def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Patients can only cancel their own appointments
    if current_user.role.value == "patient" and appointment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to cancel this appointment")
    
    # Soft cancel
    appointment.status = AppointmentStatus.CANCELLED
    db.commit()
    
    return {"message": "Appointment cancelled successfully"}

@router.get("/user/{user_id}", response_model=List[AppointmentWithDetails])
async def get_user_appointments(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Patients can only see their own appointments
    if current_user.role.value == "patient" and user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access these appointments")
    
    appointments = db.query(Appointment).filter(Appointment.user_id == user_id).offset(skip).limit(limit).all()
    return appointments
