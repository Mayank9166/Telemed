"""Availability router."""
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.deps import get_db, get_current_user, require_doctor
from app.models import User, Doctor, DoctorAvailability
from app.schemas.availability import AvailabilityCreate, AvailabilityUpdate, AvailabilityResponse
from app.ws import manager

router = APIRouter()


@router.post("/doctors/{doctor_id}/availability", response_model=AvailabilityResponse)
async def create_availability(
    doctor_id: int,
    availability_data: AvailabilityCreate,
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db)
):
    """Create availability slot for doctor."""
    # Verify doctor exists and belongs to current user
    result = await db.execute(
        select(Doctor).where(and_(Doctor.id == doctor_id, Doctor.user_id == current_user.id))
    )
    doctor = result.scalar_one_or_none()
    
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create availability for this doctor"
        )
    
    availability = DoctorAvailability(
        doctor_id=doctor_id,
        **availability_data.model_dump(exclude={"doctor_id"})
    )
    db.add(availability)
    await db.commit()
    await db.refresh(availability)
    
    # Broadcast update via WebSocket
    await manager.broadcast_slot_updated(
        doctor_id,
        AvailabilityResponse.model_validate(availability).model_dump()
    )
    
    return availability


@router.get("/doctors/{doctor_id}/availability", response_model=List[AvailabilityResponse])
async def get_doctor_availability(
    doctor_id: int,
    start_time: datetime = Query(None),
    end_time: datetime = Query(None),
    include_blocked: bool = Query(False),
    db: AsyncSession = Depends(get_db)
):
    """Get doctor's availability slots."""
    query = select(DoctorAvailability).where(DoctorAvailability.doctor_id == doctor_id)
    
    # Filter for slots that overlap with the requested time range
    if start_time:
        # Get slots that end after the start_time (not already finished)
        query = query.where(DoctorAvailability.end_time > start_time)
    if end_time:
        # Get slots that start before the end_time (not starting after range)
        query = query.where(DoctorAvailability.start_time < end_time)
    if not include_blocked:
        query = query.where(DoctorAvailability.is_blocked == False)
    
    query = query.order_by(DoctorAvailability.start_time)
    result = await db.execute(query)
    slots = result.scalars().all()
    
    return slots


@router.patch("/{availability_id}", response_model=AvailabilityResponse)
async def update_availability(
    availability_id: int,
    availability_update: AvailabilityUpdate,
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db)
):
    """Update availability slot."""
    result = await db.execute(
        select(DoctorAvailability, Doctor)
        .join(Doctor)
        .where(and_(
            DoctorAvailability.id == availability_id,
            Doctor.user_id == current_user.id
        ))
    )
    row = result.one_or_none()
    
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Availability slot not found or not authorized"
        )
    
    availability, doctor = row
    
    for key, value in availability_update.model_dump(exclude_unset=True).items():
        setattr(availability, key, value)
    
    await db.commit()
    await db.refresh(availability)
    
    # Broadcast update
    await manager.broadcast_slot_updated(
        doctor.id,
        AvailabilityResponse.model_validate(availability).model_dump()
    )
    
    return availability
