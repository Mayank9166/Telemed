"""Patient schemas."""
from typing import Optional
from datetime import datetime, date
from pydantic import BaseModel


class PatientBase(BaseModel):
    """Base patient schema."""
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    insurance_provider: Optional[str] = None
    medical_notes: Optional[str] = None
    emergency_contact: Optional[str] = None


class PatientCreate(PatientBase):
    """Patient creation schema."""
    pass


class PatientUpdate(PatientBase):
    """Patient update schema."""
    pass


class PatientResponse(PatientBase):
    """Patient response schema."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PatientWithUser(PatientResponse):
    """Patient response with user information."""
    email: str
    phone: Optional[str] = None
    
    class Config:
        from_attributes = True
