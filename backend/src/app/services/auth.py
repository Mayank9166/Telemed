"""Authentication service."""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models import User, UserRole, Doctor, Patient
from app.schemas.auth import UserRegister, UserLogin, Token
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
)


class AuthService:
    """Authentication service."""
    
    @staticmethod
    async def register_user(
        db: AsyncSession,
        user_data: UserRegister
    ) -> User:
        """Register a new user."""
        # Check if user already exists
        result = await db.execute(
            select(User).where(User.email == user_data.email)
        )
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create user
        hashed_password = get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            phone=user_data.phone,
            role=user_data.role,
            password_hash=hashed_password,
            timezone=user_data.timezone,
        )
        
        db.add(user)
        await db.flush()
        
        # Create profile based on role
        if user_data.role == UserRole.DOCTOR:
            doctor_profile = Doctor(user_id=user.id, specialty="General", city="Unknown", license_no=f"LIC{user.id}")
            db.add(doctor_profile)
        elif user_data.role == UserRole.PATIENT:
            patient_profile = Patient(user_id=user.id)
            db.add(patient_profile)
        
        await db.commit()
        await db.refresh(user)
        
        return user
    
    @staticmethod
    async def login_user(
        db: AsyncSession,
        credentials: UserLogin
    ) -> Token:
        """Authenticate user and return tokens."""
        # Get user
        result = await db.execute(
            select(User).where(User.email == credentials.email)
        )
        user = result.scalar_one_or_none()
        
        if not user or not verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive"
            )
        
        # Create tokens
        token_data = {
            "sub": str(user.id),  # JWT spec requires sub to be a string
            "email": user.email,
            "role": user.role.value,
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )
