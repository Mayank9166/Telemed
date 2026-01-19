"""Dependencies module initialization."""
from app.deps.auth import (
    get_current_user,
    get_current_active_user,
    require_role,
    require_patient,
    require_doctor,
    require_admin,
)
from app.deps.database import get_db

__all__ = [
    "get_current_user",
    "get_current_active_user",
    "require_role",
    "require_patient",
    "require_doctor",
    "require_admin",
    "get_db",
]
