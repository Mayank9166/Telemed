"""Notification schemas."""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from app.models import NotificationChannel, NotificationStatus


class NotificationBase(BaseModel):
    """Base notification schema."""
    channel: NotificationChannel
    message_template: str
    message_data: Dict[str, Any] = Field(default_factory=dict)


class NotificationCreate(NotificationBase):
    """Notification creation schema."""
    user_id: int
    appointment_id: Optional[int] = None


class NotificationResponse(NotificationBase):
    """Notification response schema."""
    id: int
    user_id: int
    appointment_id: Optional[int] = None
    status: NotificationStatus
    error_message: Optional[str] = None
    sent_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class NotificationQuery(BaseModel):
    """Notification query parameters."""
    appointment_id: Optional[int] = None
    status: Optional[NotificationStatus] = None
    channel: Optional[NotificationChannel] = None
    limit: int = Field(default=50, le=100)
    offset: int = Field(default=0, ge=0)


class ReminderRequest(BaseModel):
    """Manual reminder request."""
    appointment_id: int
    channel: NotificationChannel = NotificationChannel.EMAIL
