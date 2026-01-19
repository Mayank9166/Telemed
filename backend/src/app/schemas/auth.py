"""Authentication schemas."""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.models import UserRole


class UserRegister(BaseModel):
    """User registration schema."""
    name: Optional[str] = None
    email: EmailStr
    password: str = Field(..., min_length=8)
    phone: Optional[str] = None
    role: UserRole = UserRole.PATIENT
    timezone: str = "UTC"


class UserLogin(BaseModel):
    """User login schema."""
    email: EmailStr
    password: str


class Token(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    """Token refresh request schema."""
    refresh_token: str


class TokenData(BaseModel):
    """Token data schema."""
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: Optional[UserRole] = None
