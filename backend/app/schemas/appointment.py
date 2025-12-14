from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from ..models.appointment import AppointmentStatus, PaymentStatus

class AppointmentBase(BaseModel):
    hospital_id: int
    service_id: int
    appointment_date: datetime
    patient_name: str
    patient_phone: str
    patient_email: Optional[EmailStr] = None
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    symptoms: Optional[str] = None
    notes: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    appointment_date: Optional[datetime] = None
    patient_name: Optional[str] = None
    patient_phone: Optional[str] = None
    patient_email: Optional[EmailStr] = None
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    symptoms: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[AppointmentStatus] = None
    payment_status: Optional[PaymentStatus] = None

class AppointmentResponse(AppointmentBase):
    id: int
    user_id: int
    status: AppointmentStatus
    payment_status: PaymentStatus
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class AppointmentWithDetails(AppointmentResponse):
    hospital_name: str
    hospital_address: str
    service_name: str
    service_price: float
    user_email: str

    class Config:
        from_attributes = True

class BookingRequest(BaseModel):
    hospital_id: int
    service_id: int
    appointment_date: datetime
    patient_name: str
    patient_phone: str
    patient_email: Optional[EmailStr] = None
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    symptoms: Optional[str] = None
