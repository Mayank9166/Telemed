"""
Doctor Availability Management API

This module handles doctor availability slots - the time periods when doctors
are available for patient appointments.

Features:
- Doctors can create availability slots (e.g., "Monday 10 AM - 12 PM")
- Support for recurring slots (weekly, daily, etc.)
- Slot blocking (doctors can temporarily block certain times)
- Real-time WebSocket broadcasting when slots change
- Filtering by time range and blocked status

This is crucial for the patient appointment booking flow:
1. Doctor creates availability slot
2. WebSocket notifies all connected patients
3. Patients see the slot and can book appointments
4. When a slot is booked, it's no longer available
"""
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.deps import get_db, get_current_user, require_doctor
from app.models import User, Doctor, DoctorAvailability
from app.schemas.availability import AvailabilityCreate, AvailabilityUpdate, AvailabilityResponse
from app.ws import manager
from app.utils.datetime_utils import to_naive_utc

router = APIRouter()


@router.post("/doctors/{doctor_id}/availability", response_model=AvailabilityResponse)
async def create_availability(
    doctor_id: int,
    availability_data: AvailabilityCreate,
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new availability slot for a doctor.
    
    Only doctors can create their own availability. The system prevents
    other users from creating availability for other doctors.
    
    Args:
        doctor_id: ID of the doctor
        availability_data: Start time, end time, recurrence rules
        current_user: Current authenticated user (must be a doctor)
        db: Database session
        
    Returns:
        AvailabilityResponse: Created availability slot with ID
        
    Raises:
        403 Forbidden: If user is not authorized to create for this doctor
    """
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
    
    # Convert timezone-aware datetimes to naive UTC
    data = availability_data.model_dump(exclude={"doctor_id"})
    data['start_time'] = to_naive_utc(data['start_time'])
    data['end_time'] = to_naive_utc(data['end_time'])
    
    # Create the availability slot
    availability = DoctorAvailability(
        doctor_id=doctor_id,
        **data
    )
    db.add(availability)
    await db.commit()
    await db.refresh(availability)
    
    # Broadcast update via WebSocket to all connected patients
    # This notifies patients in real-time when a new slot becomes available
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
    """
    Get all availability slots for a doctor.
    
    Used by patients when searching for doctors and viewing available appointment times.
    
    Args:
        doctor_id: ID of the doctor
        start_time: Optional - Get slots after this time
        end_time: Optional - Get slots before this time
        include_blocked: Whether to include blocked slots (default: False)
        db: Database session
        
    Returns:
        List[AvailabilityResponse]: List of availability slots, sorted by start time
    """
    # Convert timezone-aware datetimes to naive UTC for database queries
    start_time = to_naive_utc(start_time)
    end_time = to_naive_utc(end_time)
    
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
    """
    Update an existing availability slot.
    
    Doctors can update their own slots (e.g., change times or block a slot).
    
    Args:
        availability_id: ID of the availability slot to update
        availability_update: Fields to update (partial update)
        current_user: Current authenticated user (must be the doctor who owns this slot)
        db: Database session
        
    Returns:
        AvailabilityResponse: Updated availability slot
        
    Raises:
        404 Not Found: If availability slot doesn't exist
        403 Forbidden: If user doesn't own this slot
    """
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
    
    # Update only provided fields
    for key, value in availability_update.model_dump(exclude_unset=True).items():
        setattr(availability, key, value)
    
    await db.commit()
    await db.refresh(availability)
    
    # Broadcast update to all patients watching this doctor
    await manager.broadcast_slot_updated(
        doctor.id,
        AvailabilityResponse.model_validate(availability).model_dump()
    )
    
    return availability
