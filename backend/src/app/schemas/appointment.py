"""Appointment schemas."""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, validator
from app.models import AppointmentStatus


class AppointmentBase(BaseModel):
    """Base appointment schema."""
    start_time: datetime
    end_time: datetime
    notes: Optional[str] = None
    
    @validator('end_time')
    def end_after_start(cls, v, values):
        """Validate end time is after start time."""
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('end_time must be after start_time')
        return v
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.strftime('%Y-%m-%dT%H:%M:%S') if v else None
        }


class AppointmentCreate(AppointmentBase):
    """Appointment creation schema."""
    doctor_id: int
    # patient_id comes from current_user, not from request body


class AppointmentUpdate(BaseModel):
    """Appointment update schema."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    notes: Optional[str] = None


class AppointmentStatusUpdate(BaseModel):
    """Appointment status update schema."""
    status: AppointmentStatus
    cancellation_reason: Optional[str] = None


class AppointmentConfirm(BaseModel):
    """Appointment confirmation schema."""
    confirmed: bool = True


class AppointmentResponse(AppointmentBase):
    """Appointment response schema."""
    id: int
    patient_id: int
    doctor_id: int
    status: AppointmentStatus
    video_room_id: Optional[str] = None
    recording_url: Optional[str] = None
    reminder_sent: bool
    confirmed_by_patient: bool
    cancellation_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AppointmentWithDetails(AppointmentResponse):
    """Appointment with patient and doctor details."""
    patient_email: Optional[str] = None
    patient_phone: Optional[str] = None
    doctor_name: Optional[str] = None
    doctor_specialty: Optional[str] = None
    
    class Config:
        from_attributes = True


class AppointmentQuery(BaseModel):
    """Appointment query parameters."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[AppointmentStatus] = None
    limit: int = Field(default=50, le=100)
    offset: int = Field(default=0, ge=0)
