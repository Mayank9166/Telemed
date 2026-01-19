"""API module initialization."""
from app.api import (
    auth,
    users,
    doctors,
    availability,
    appointments,
    notifications,
    video,
    websocket,
)

__all__ = [
    "auth",
    "users",
    "doctors",
    "availability",
    "appointments",
    "notifications",
    "video",
    "websocket",
]
