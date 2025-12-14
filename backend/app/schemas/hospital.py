from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class HospitalBase(BaseModel):
    name: str
    description: Optional[str] = None
    address: str
    city: str
    state: str
    pincode: str
    phone: str
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    category: str
    specialties: Optional[str] = None
    facilities: Optional[str] = None
    image_url: Optional[str] = None
    opening_time: str
    closing_time: str
    emergency_services: bool = False

class HospitalCreate(HospitalBase):
    pass

class HospitalUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    category: Optional[str] = None
    specialties: Optional[str] = None
    facilities: Optional[str] = None
    image_url: Optional[str] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    emergency_services: Optional[bool] = None
    is_active: Optional[bool] = None

class HospitalResponse(HospitalBase):
    id: int
    rating: float
    total_reviews: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class HospitalListResponse(BaseModel):
    id: int
    name: str
    address: str
    city: str
    category: str
    rating: float
    image_url: Optional[str] = None
    emergency_services: bool

    class Config:
        from_attributes = True
