from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from ..models.enquiry import EnquiryStatus

class EnquiryBase(BaseModel):
    name: str
    email: EmailStr
    phone: str
    subject: str
    message: str

class EnquiryCreate(EnquiryBase):
    pass

class EnquiryUpdate(BaseModel):
    status: Optional[EnquiryStatus] = None
    response: Optional[str] = None

class EnquiryResponse(EnquiryBase):
    id: int
    status: EnquiryStatus
    response: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
