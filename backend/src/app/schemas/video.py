"""Video schemas."""
from typing import Optional
from pydantic import BaseModel


class VideoTokenRequest(BaseModel):
    """Video token request schema."""
    appointment_id: int
    identity: Optional[str] = None


class VideoTokenResponse(BaseModel):
    """Video token response schema."""
    token: str
    room_name: str
    provider: str
    identity: str
    app_id: Optional[str] = None  # For Agora
    channel: Optional[str] = None  # For Agora
