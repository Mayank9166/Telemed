"""Notification router."""
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.deps import get_db, get_current_user
from app.models import User, Notification, NotificationStatus
from app.schemas.notification import NotificationResponse, ReminderRequest

router = APIRouter()


@router.get("", response_model=List[NotificationResponse])
async def get_notifications(
    appointment_id: int = Query(None),
    status: NotificationStatus = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's notifications."""
    query = select(Notification).where(Notification.user_id == current_user.id)
    
    if appointment_id:
        query = query.where(Notification.appointment_id == appointment_id)
    if status:
        query = query.where(Notification.status == status)
    
    query = query.order_by(Notification.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    
    return result.scalars().all()


@router.post("/appointments/{appointment_id}/remind")
async def send_reminder(
    appointment_id: int,
    reminder_data: ReminderRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Manually send appointment reminder."""
    # This would integrate with notification service
    # For now, return success
    return {"message": "Reminder scheduled", "appointment_id": appointment_id}
