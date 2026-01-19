"""Availability schemas."""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, validator


class AvailabilityBase(BaseModel):
    """Base availability schema."""
    start_time: datetime
    end_time: datetime
    is_blocked: bool = False
    recurrence_rule: Optional[str] = None
    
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


class AvailabilityCreate(AvailabilityBase):
    """Availability creation schema."""
    pass  # doctor_id comes from URL path, not request body


class AvailabilityUpdate(BaseModel):
    """Availability update schema."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    is_blocked: Optional[bool] = None
    
    @validator('end_time')
    def end_after_start(cls, v, values):
        """Validate end time is after start time."""
        if v and 'start_time' in values and values['start_time']:
            if v <= values['start_time']:
                raise ValueError('end_time must be after start_time')
        return v


class AvailabilityResponse(AvailabilityBase):
    """Availability response schema."""
    id: int
    doctor_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AvailabilityQuery(BaseModel):
    """Availability query parameters."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    include_blocked: bool = False
