"""Doctor schemas."""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class DoctorBase(BaseModel):
    """Base doctor schema."""
    specialty: str
    clinic_name: Optional[str] = None
    city: str
    license_no: str
    telemedicine_enabled: bool = True
    video_provider: str = "twilio"
    bio: Optional[str] = None
    consultation_fee: int = 0
    years_of_experience: Optional[int] = 0
    rating: Optional[float] = 0.0
    total_reviews: Optional[int] = 0
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None


class DoctorCreate(DoctorBase):
    """Doctor creation schema."""
    pass


class DoctorUpdate(BaseModel):
    """Doctor update schema."""
    specialty: Optional[str] = None
    clinic_name: Optional[str] = None
    city: Optional[str] = None
    telemedicine_enabled: Optional[bool] = None
    video_provider: Optional[str] = None
    bio: Optional[str] = None
    consultation_fee: Optional[int] = None
    years_of_experience: Optional[int] = None
    rating: Optional[float] = None
    total_reviews: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None


class DoctorResponse(DoctorBase):
    """Doctor response schema."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DoctorWithUser(DoctorResponse):
    """Doctor response with user information."""
    email: str
    phone: Optional[str] = None
    
    class Config:
        from_attributes = True


class DoctorSearch(BaseModel):
    """Doctor search filters."""
    specialty: Optional[str] = None
    city: Optional[str] = None
    telemedicine_enabled: Optional[bool] = True
    limit: int = Field(default=20, le=100)
    offset: int = Field(default=0, ge=0)
