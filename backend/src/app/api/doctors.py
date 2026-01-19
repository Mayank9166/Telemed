"""Doctor router."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from app.deps import get_db, get_current_user, require_doctor
from app.models import User, Doctor, UserRole
from app.schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse, DoctorWithUser

router = APIRouter()


@router.post("/profile", response_model=DoctorResponse)
async def create_or_update_doctor_profile(
    doctor_data: DoctorCreate,
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db)
):
    """Create or update doctor profile."""
    result = await db.execute(
        select(Doctor).where(Doctor.user_id == current_user.id)
    )
    doctor = result.scalar_one_or_none()
    
    if doctor:
        # Update existing
        for key, value in doctor_data.model_dump(exclude_unset=True).items():
            setattr(doctor, key, value)
    else:
        # Create new
        doctor = Doctor(user_id=current_user.id, **doctor_data.model_dump())
        db.add(doctor)
    
    await db.commit()
    await db.refresh(doctor)
    return doctor


@router.get("", response_model=List[DoctorWithUser])
async def search_doctors(
    specialty: str = Query(None),
    city: str = Query(None),
    min_rating: float = Query(None, ge=0, le=5),
    max_fee: int = Query(None, ge=0),
    min_experience: int = Query(None, ge=0),
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """Search for doctors."""
    query = select(Doctor, User).join(User).where(Doctor.telemedicine_enabled == True)
    
    if specialty:
        query = query.where(Doctor.specialty.ilike(f"%{specialty}%"))
    if city:
        query = query.where(Doctor.city.ilike(f"%{city}%"))
    if min_rating is not None:
        query = query.where(Doctor.rating >= min_rating)
    if max_fee is not None:
        query = query.where(Doctor.consultation_fee <= max_fee)
    if min_experience is not None:
        query = query.where(Doctor.years_of_experience >= min_experience)
    
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    rows = result.all()
    
    doctors_with_users = []
    for doctor, user in rows:
        doctor_dict = DoctorResponse.model_validate(doctor).model_dump()
        doctor_dict["email"] = user.email
        doctor_dict["phone"] = user.phone
        doctors_with_users.append(DoctorWithUser(**doctor_dict))
    
    return doctors_with_users


@router.get("/{doctor_id}", response_model=DoctorWithUser)
async def get_doctor(
    doctor_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get doctor by ID."""
    result = await db.execute(
        select(Doctor, User)
        .join(User)
        .where(Doctor.id == doctor_id)
    )
    row = result.one_or_none()
    
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    doctor, user = row
    doctor_dict = DoctorResponse.model_validate(doctor).model_dump()
    doctor_dict["email"] = user.email
    doctor_dict["phone"] = user.phone
    
    return DoctorWithUser(**doctor_dict)
