from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base

class Hospital(Base):
    __tablename__ = "hospitals"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    address = Column(Text, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    pincode = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, nullable=True)
    website = Column(String, nullable=True)
    category = Column(String, nullable=False, index=True)  # Multi-specialty, Cardiac, Orthopedic, etc.
    specialties = Column(Text, nullable=True)  # JSON string of specialties
    facilities = Column(Text, nullable=True)  # JSON string of facilities
    image_url = Column(String, nullable=True)
    rating = Column(Float, default=0.0)
    total_reviews = Column(Integer, default=0)
    opening_time = Column(String, nullable=False)
    closing_time = Column(String, nullable=False)
    emergency_services = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    services = relationship("Service", back_populates="hospital")
    appointments = relationship("Appointment", back_populates="hospital")
