from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import datetime, timedelta

from ..database import get_db
from ..models.user import User, UserRole
from ..models.hospital import Hospital
from ..models.service import Service
from ..models.appointment import Appointment, AppointmentStatus
from ..models.payment import Payment, PaymentStatus
from ..models.enquiry import Enquiry, EnquiryStatus
from ..schemas.user import UserResponse
from ..schemas.hospital import HospitalResponse
from ..schemas.service import ServiceResponse
from ..schemas.appointment import AppointmentWithDetails
from ..schemas.payment import PaymentResponse
from ..schemas.enquiry import EnquiryResponse
from ..routers.auth import get_admin_user

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    # Basic counts
    total_hospitals = db.query(Hospital).filter(Hospital.is_active == True).count()
    total_services = db.query(Service).filter(Service.is_active == True).count()
    total_users = db.query(User).filter(User.role == UserRole.PATIENT, User.is_active == True).count()
    
    # Appointments stats
    total_appointments = db.query(Appointment).count()
    pending_appointments = db.query(Appointment).filter(Appointment.status == AppointmentStatus.PENDING).count()
    confirmed_appointments = db.query(Appointment).filter(Appointment.status == AppointmentStatus.CONFIRMED).count()
    completed_appointments = db.query(Appointment).filter(Appointment.status == AppointmentStatus.COMPLETED).count()
    
    # Revenue stats
    total_revenue = db.query(Payment).filter(Payment.status == PaymentStatus.SUCCESS).with_entities(
        func.sum(Payment.total_amount)
    ).scalar() or 0
    
    admin_commission = db.query(Payment).filter(Payment.status == PaymentStatus.SUCCESS).with_entities(
        func.sum(Payment.admin_commission_amount)
    ).scalar() or 0
    
    hospital_payout = db.query(Payment).filter(Payment.status == PaymentStatus.SUCCESS).with_entities(
        func.sum(Payment.hospital_payout_amount)
    ).scalar() or 0
    
    # Recent appointments
    recent_appointments = db.query(Appointment).order_by(Appointment.created_at.desc()).limit(5).all()
    
    # Recent enquiries
    pending_enquiries = db.query(Enquiry).filter(Enquiry.status == EnquiryStatus.PENDING).count()
    
    return {
        "counts": {
            "total_hospitals": total_hospitals,
            "total_services": total_services,
            "total_users": total_users,
            "total_appointments": total_appointments,
            "pending_appointments": pending_appointments,
            "confirmed_appointments": confirmed_appointments,
            "completed_appointments": completed_appointments,
            "pending_enquiries": pending_enquiries
        },
        "revenue": {
            "total_revenue": total_revenue,
            "admin_commission": admin_commission,
            "hospital_payout": hospital_payout
        },
        "recent_appointments": [
            {
                "id": apt.id,
                "patient_name": apt.patient_name,
                "hospital_name": apt.hospital.name if apt.hospital else "Unknown",
                "service_name": apt.service.name if apt.service else "Unknown",
                "status": apt.status.value,
                "created_at": apt.created_at
            }
            for apt in recent_appointments
        ]
    }

@router.get("/users", response_model=List[UserResponse])
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    role: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    query = db.query(User)
    
    if role:
        query = query.filter(User.role == role)
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    users = query.offset(skip).limit(limit).all()
    return users

@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_active = is_active
    db.commit()
    
    return {"message": f"User {'activated' if is_active else 'deactivated'} successfully"}

@router.get("/appointments", response_model=List[AppointmentWithDetails])
async def get_all_appointments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[AppointmentStatus] = Query(None),
    hospital_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    query = db.query(Appointment)
    
    if status:
        query = query.filter(Appointment.status == status)
    
    if hospital_id:
        query = query.filter(Appointment.hospital_id == hospital_id)
    
    appointments = query.offset(skip).limit(limit).all()
    return appointments

@router.put("/appointments/{appointment_id}/status")
async def update_appointment_status(
    appointment_id: int,
    status: AppointmentStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    appointment.status = status
    db.commit()
    
    return {"message": "Appointment status updated successfully"}

@router.get("/payments", response_model=List[PaymentResponse])
async def get_all_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[PaymentStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    query = db.query(Payment)
    
    if status:
        query = query.filter(Payment.status == status)
    
    payments = query.offset(skip).limit(limit).all()
    return payments

@router.get("/enquiries", response_model=List[EnquiryResponse])
async def get_enquiries(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[EnquiryStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    query = db.query(Enquiry)
    
    if status:
        query = query.filter(Enquiry.status == status)
    
    enquiries = query.offset(skip).limit(limit).all()
    return enquiries

@router.put("/enquiries/{enquiry_id}")
async def update_enquiry(
    enquiry_id: int,
    status: EnquiryStatus,
    response: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    enquiry = db.query(Enquiry).filter(Enquiry.id == enquiry_id).first()
    if not enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    
    enquiry.status = status
    if response:
        enquiry.response = response
    
    db.commit()
    
    return {"message": "Enquiry updated successfully"}

@router.get("/analytics/revenue")
async def get_revenue_analytics(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Daily revenue
    daily_revenue = db.query(
        func.date(Payment.created_at).label('date'),
        func.sum(Payment.total_amount).label('revenue'),
        func.sum(Payment.admin_commission_amount).label('commission'),
        func.sum(Payment.hospital_payout_amount).label('payout')
    ).filter(
        Payment.status == PaymentStatus.SUCCESS,
        Payment.created_at >= start_date
    ).group_by(func.date(Payment.created_at)).all()
    
    # Hospital-wise revenue
    hospital_revenue = db.query(
        Hospital.name,
        func.sum(Payment.hospital_payout_amount).label('total_payout')
    ).join(Appointment, Hospital.id == Appointment.hospital_id)\
     .join(Payment, Appointment.id == Payment.appointment_id)\
     .filter(Payment.status == PaymentStatus.SUCCESS)\
     .group_by(Hospital.name).all()
    
    return {
        "daily_revenue": [
            {
                "date": str(item.date),
                "revenue": float(item.revenue or 0),
                "commission": float(item.commission or 0),
                "payout": float(item.payout or 0)
            }
            for item in daily_revenue
        ],
        "hospital_revenue": [
            {
                "hospital": item.name,
                "payout": float(item.total_payout or 0)
            }
            for item in hospital_revenue
        ]
    }
