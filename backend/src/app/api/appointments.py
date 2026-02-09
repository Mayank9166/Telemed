"""Appointment router."""
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from app.deps import get_db, get_current_user
from app.models import User, Appointment, Patient, Doctor, AppointmentStatus
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentResponse,
    AppointmentStatusUpdate,
    AppointmentConfirm
)
from app.ws import manager
from app.utils.datetime_utils import to_naive_utc

router = APIRouter()
doctor_router = APIRouter()  # For /doctors/{doctor_id}/appointments
patient_router = APIRouter()  # For /patients/{patient_id}/appointments


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
async def create_appointment(
    appointment_data: AppointmentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Book an appointment."""
    # Get or create patient profile
    result = await db.execute(
        select(Patient).where(Patient.user_id == current_user.id)
    )
    patient = result.scalar_one_or_none()
    
    if not patient:
        # Auto-create patient profile
        patient = Patient(user_id=current_user.id)
        db.add(patient)
        await db.flush()  # Get the ID without committing
    
    # Convert timezone-aware datetimes to naive UTC
    start_time = to_naive_utc(appointment_data.start_time)
    end_time = to_naive_utc(appointment_data.end_time)
    
    # Check for double booking
    existing = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.doctor_id == appointment_data.doctor_id,
                Appointment.start_time == start_time,
                Appointment.status.in_([
                    AppointmentStatus.BOOKED,
                    AppointmentStatus.CONFIRMED
                ])
            )
        )
    )
    
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This time slot is already booked"
        )
    
    # Create appointment with naive UTC datetimes
    appointment = Appointment(
        patient_id=patient.id,
        doctor_id=appointment_data.doctor_id,
        start_time=start_time,
        end_time=end_time,
        notes=appointment_data.notes,
        video_room_id=f"room_{appointment_data.doctor_id}_{int(datetime.utcnow().timestamp())}"
    )
    db.add(appointment)
    await db.commit()
    await db.refresh(appointment)
    
    # Broadcast to doctor
    await manager.broadcast_slot_taken(
        appointment_data.doctor_id,
        AppointmentResponse.model_validate(appointment).model_dump()
    )
    
    return appointment


# IMPORTANT: /my must come BEFORE /{appointment_id} to avoid routing conflict
@router.get("/my", response_model=List[AppointmentResponse])
async def get_my_appointments(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's appointments (patient or doctor)."""
    # Check if user is a doctor
    doctor_result = await db.execute(
        select(Doctor).where(Doctor.user_id == current_user.id)
    )
    doctor = doctor_result.scalar_one_or_none()
    
    if doctor:
        # Get doctor's appointments
        query = select(Appointment).where(Appointment.doctor_id == doctor.id).order_by(Appointment.start_time.desc())
        result = await db.execute(query)
        return result.scalars().all()
    
    # Otherwise, get patient's appointments
    patient_result = await db.execute(
        select(Patient).where(Patient.user_id == current_user.id)
    )
    patient = patient_result.scalar_one_or_none()
    
    if patient:
        query = select(Appointment).where(Appointment.patient_id == patient.id).order_by(Appointment.start_time.desc())
        result = await db.execute(query)
        return result.scalars().all()
    
    # No profile yet, return empty list
    return []


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get appointment details."""
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()
    
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    return appointment


@doctor_router.get("/{doctor_id}/appointments", response_model=List[AppointmentResponse])
async def get_doctor_appointments(
    doctor_id: int,
    start_time: datetime = Query(None),
    end_time: datetime = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get doctor's appointments."""
    # Convert timezone-aware datetimes to naive UTC for database queries
    start_time = to_naive_utc(start_time)
    end_time = to_naive_utc(end_time)
    
    query = select(Appointment).where(Appointment.doctor_id == doctor_id)
    
    if start_time:
        query = query.where(Appointment.start_time >= start_time)
    if end_time:
        query = query.where(Appointment.end_time <= end_time)
    
    query = query.order_by(Appointment.start_time)
    result = await db.execute(query)
    
    return result.scalars().all()


@patient_router.get("/{patient_id}/appointments", response_model=List[AppointmentResponse])
async def get_patient_appointments(
    patient_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get patient's appointments."""
    query = select(Appointment).where(Appointment.patient_id == patient_id).order_by(Appointment.start_time.desc())
    result = await db.execute(query)
    
    return result.scalars().all()


@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
async def update_appointment_status(
    appointment_id: int,
    status_update: AppointmentStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update appointment status."""
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()
    
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    appointment.status = status_update.status
    if status_update.cancellation_reason:
        appointment.cancellation_reason = status_update.cancellation_reason
    
    await db.commit()
    await db.refresh(appointment)
    
    # Broadcast status change to patient
    await manager.broadcast_appointment_status(
        appointment.patient_id,
        AppointmentResponse.model_validate(appointment).model_dump()
    )
    
    return appointment


@router.patch("/{appointment_id}/confirm", response_model=AppointmentResponse)
async def confirm_appointment(
    appointment_id: int,
    confirm_data: AppointmentConfirm,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Confirm appointment attendance."""
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()
    
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    appointment.confirmed_by_patient = confirm_data.confirmed
    if confirm_data.confirmed:
        appointment.status = AppointmentStatus.CONFIRMED
    
    await db.commit()
    await db.refresh(appointment)
    
    return appointment
