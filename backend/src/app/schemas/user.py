"""User schemas."""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr
from app.models import UserRole


class UserBase(BaseModel):
    """Base user schema."""
    name: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    timezone: str = "UTC"


class UserCreate(UserBase):
    """User creation schema."""
    password: str
    role: UserRole


class UserUpdate(BaseModel):
    """User update schema."""
    name: Optional[str] = None
    phone: Optional[str] = None
    timezone: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None


class UserResponse(UserBase):
    """User response schema."""
    id: int
    role: UserRole
    is_active: bool
    preferences: Dict[str, Any]
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserProfile(UserResponse):
    """Full user profile with related data."""
    doctor_profile: Optional["DoctorResponse"] = None
    patient_profile: Optional["PatientResponse"] = None
    
    class Config:
        from_attributes = True


# Import to avoid circular dependency
from app.schemas.doctor import DoctorResponse
from app.schemas.patient import PatientResponse

UserProfile.model_rebuild()
