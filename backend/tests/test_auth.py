"""Test authentication endpoints."""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.auth import AuthService
from app.schemas.auth import UserRegister, UserLogin
from app.models import UserRole


@pytest.mark.asyncio
async def test_register_user(db_session: AsyncSession):
    """Test user registration."""
    user_data = UserRegister(
        email="test@example.com",
        password="securepassword123",
        role=UserRole.PATIENT
    )
    
    user = await AuthService.register_user(db_session, user_data)
    
    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.role == UserRole.PATIENT
    assert user.is_active is True


@pytest.mark.asyncio
async def test_login_user(db_session: AsyncSession):
    """Test user login."""
    # Register user first
    user_data = UserRegister(
        email="login@example.com",
        password="password123",
        role=UserRole.PATIENT
    )
    await AuthService.register_user(db_session, user_data)
    
    # Login
    credentials = UserLogin(
        email="login@example.com",
        password="password123"
    )
    
    token = await AuthService.login_user(db_session, credentials)
    
    assert token.access_token is not None
    assert token.refresh_token is not None
    assert token.token_type == "bearer"


@pytest.mark.asyncio
async def test_duplicate_registration(db_session: AsyncSession):
    """Test duplicate user registration fails."""
    user_data = UserRegister(
        email="duplicate@example.com",
        password="password123",
        role=UserRole.PATIENT
    )
    
    await AuthService.register_user(db_session, user_data)
    
    with pytest.raises(Exception):
        await AuthService.register_user(db_session, user_data)
