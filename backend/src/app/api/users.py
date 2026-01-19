"""User router."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from app.deps import get_db, get_current_user
from app.models import User
from app.schemas.user import UserProfile, UserUpdate, UserResponse

router = APIRouter()


@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user profile with related data."""
    result = await db.execute(
        select(User)
        .where(User.id == current_user.id)
        .options(
            selectinload(User.doctor_profile),
            selectinload(User.patient_profile)
        )
    )
    user = result.scalar_one()
    
    response = UserProfile.model_validate(user)
    return response


@router.patch("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current user profile."""
    if user_update.phone is not None:
        current_user.phone = user_update.phone
    if user_update.timezone is not None:
        current_user.timezone = user_update.timezone
    if user_update.preferences is not None:
        current_user.preferences = user_update.preferences
    
    await db.commit()
    await db.refresh(current_user)
    
    return current_user
