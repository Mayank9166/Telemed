"""Video conferencing router."""
import time
import hmac
import hashlib
import base64
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from app.deps import get_db, get_current_user
from app.models import User, Appointment, Patient, Doctor
from app.schemas.video import VideoTokenRequest, VideoTokenResponse
from app.core.config import settings

router = APIRouter()


def generate_twilio_token(room_name: str, identity: str) -> str:
    """Generate Twilio video token."""
    # Check if credentials are configured
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_API_KEY or not settings.TWILIO_API_SECRET:
        raise ValueError("Twilio credentials not configured. Please set TWILIO_ACCOUNT_SID, TWILIO_API_KEY, and TWILIO_API_SECRET in .env")
    
    try:
        from twilio.jwt.access_token import AccessToken
        from twilio.jwt.access_token.grants import VideoGrant
        
        print(f"Generating token with Account SID: {settings.TWILIO_ACCOUNT_SID[:10]}...")
        print(f"API Key: {settings.TWILIO_API_KEY[:10]}...")
        print(f"Room: {room_name}, Identity: {identity}")
        
        token = AccessToken(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_API_KEY,
            settings.TWILIO_API_SECRET,
            identity=identity
        )
        
        grant = VideoGrant(room=room_name)
        token.add_grant(grant)
        
        return token.to_jwt()
    except ImportError:
        # Return a mock token for development
        return f"mock_twilio_token_{room_name}_{identity}"


def generate_agora_token(channel_name: str, uid: int = 0) -> str:
    """Generate Agora RTC token."""
    try:
        from agora_token import RtcTokenBuilder, Role_Publisher
        
        app_id = settings.AGORA_APP_ID
        app_certificate = settings.AGORA_APP_CERTIFICATE
        expiration_time_in_seconds = 3600
        current_timestamp = int(time.time())
        privilege_expired_ts = current_timestamp + expiration_time_in_seconds
        
        token = RtcTokenBuilder.buildTokenWithUid(
            app_id,
            app_certificate,
            channel_name,
            uid,
            Role_Publisher,
            privilege_expired_ts
        )
        
        return token
    except ImportError:
        # Return a mock token for development
        return f"mock_agora_token_{channel_name}_{uid}"


@router.post("/token", response_model=VideoTokenResponse)
async def get_video_token(
    request: VideoTokenRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get video conference token for an appointment."""
    # Get appointment
    result = await db.execute(
        select(Appointment).where(Appointment.id == request.appointment_id)
    )
    appointment = result.scalar_one_or_none()
    
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Verify user is part of the appointment
    patient_result = await db.execute(
        select(Patient).where(Patient.id == appointment.patient_id)
    )
    patient = patient_result.scalar_one_or_none()
    
    doctor_result = await db.execute(
        select(Doctor).where(Doctor.id == appointment.doctor_id)
    )
    doctor = doctor_result.scalar_one_or_none()
    
    if current_user.id not in [patient.user_id if patient else None, 
                                doctor.user_id if doctor else None]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this appointment"
        )
    
    # Generate identity with timestamp to prevent duplicates
    import random
    timestamp = int(time.time())
    random_suffix = random.randint(1000, 9999)
    identity = request.identity or f"user_{current_user.id}_{timestamp}_{random_suffix}"
    room_name = appointment.video_room_id or f"room_{appointment.id}"
    
    # Generate token based on provider
    if settings.VIDEO_PROVIDER == "twilio":
        token = generate_twilio_token(room_name, identity)
        return VideoTokenResponse(
            token=token,
            room_name=room_name,
            provider="twilio",
            identity=identity
        )
    elif settings.VIDEO_PROVIDER == "agora":
        token = generate_agora_token(room_name, current_user.id)
        return VideoTokenResponse(
            token=token,
            room_name=room_name,
            provider="agora",
            identity=identity,
            app_id=settings.AGORA_APP_ID,
            channel=room_name
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invalid video provider configuration"
        )
