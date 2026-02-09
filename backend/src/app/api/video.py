"""
Video Conferencing API

This module handles video call setup and token generation for real-time
video consultations between doctors and patients.

How it works:
1. When a patient/doctor joins a video call, they request a video token
2. This API validates the appointment and user permissions
3. Generates a unique token from Twilio or Agora
4. Frontend uses this token to join the video room

Supported Video Providers:
- Twilio: Good for free trials, easy setup
- Agora: Alternative option, high quality

Security:
- Only appointment participants (doctor & patient) can get tokens
- Each user gets a unique identity in the video room
- Tokens expire after a set time (default 1 hour)
"""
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
    """
    Generate a Twilio video room token.
    
    This token allows the user to join a video room with their identity.
    Tokens are short-lived (default 1 hour) and can only be used to join
    a specific room.
    
    Args:
        room_name: Unique room identifier (e.g., "appointment_123")
        identity: User identity (e.g., "user_456" or "doctor_789")
        
    Returns:
        str: JWT token for Twilio video room
        
    Raises:
        ValueError: If Twilio credentials are not configured
    """
    # Check if credentials are configured
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_API_KEY or not settings.TWILIO_API_SECRET:
        raise ValueError("Twilio credentials not configured. Please set TWILIO_ACCOUNT_SID, TWILIO_API_KEY, and TWILIO_API_SECRET in .env")
    
    try:
        from twilio.jwt.access_token import AccessToken
        from twilio.jwt.access_token.grants import VideoGrant
        
        print(f"Generating token with Account SID: {settings.TWILIO_ACCOUNT_SID[:10]}...")
        print(f"API Key: {settings.TWILIO_API_KEY[:10]}...")
        print(f"Room: {room_name}, Identity: {identity}")
        
        # Create access token for video
        token = AccessToken(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_API_KEY,
            settings.TWILIO_API_SECRET,
            identity=identity
        )
        
        # Grant access to the video room
        grant = VideoGrant(room=room_name)
        token.add_grant(grant)
        
        return token.to_jwt()
    except ImportError:
        # Return a mock token for development (if twilio SDK not installed)
        return f"mock_twilio_token_{room_name}_{identity}"


def generate_agora_token(channel_name: str, uid: int = 0) -> str:
    """
    Generate an Agora RTC token.
    
    Alternative video provider to Twilio. Agora tokens work differently -
    they authenticate users to join a channel/room.
    
    Args:
        channel_name: Unique channel identifier (e.g., "appointment_123")
        uid: User ID in the channel (e.g., user's database ID)
        
    Returns:
        str: Token for Agora video channel
    """
    try:
        from agora_token import RtcTokenBuilder, Role_Publisher
        
        app_id = settings.AGORA_APP_ID
        app_certificate = settings.AGORA_APP_CERTIFICATE
        expiration_time_in_seconds = 3600  # Token valid for 1 hour
        current_timestamp = int(time.time())
        privilege_expired_ts = current_timestamp + expiration_time_in_seconds
        
        # Build token with publisher role (can send & receive video)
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
    """
    Get a video conference token for an appointment.
    
    This endpoint is called by the frontend when a user wants to join a video call.
    It validates that:
    1. The appointment exists
    2. The user (current_user) is either the doctor or patient for this appointment
    3. Returns a token they can use to join the video room
    
    Args:
        request: VideoTokenRequest with appointment_id and optional identity
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        VideoTokenResponse: Token, room_name, and provider info
        
    Raises:
        404 Not Found: If appointment doesn't exist
        403 Forbidden: If user is not part of this appointment
    """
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
    
    # Verify user is part of the appointment (either doctor or patient)
    patient_result = await db.execute(
        select(Patient).where(Patient.id == appointment.patient_id)
    )
    patient = patient_result.scalar_one_or_none()
    
    doctor_result = await db.execute(
        select(Doctor).where(Doctor.id == appointment.doctor_id)
    )
    doctor = doctor_result.scalar_one_or_none()
    
    # Check if current user is authorized (is the doctor or patient)
    if current_user.id not in [patient.user_id if patient else None, 
                                doctor.user_id if doctor else None]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this appointment"
        )
    
    # Generate unique identity for this user
    # Using timestamp + random suffix to prevent token reuse
    import random
    timestamp = int(time.time())
    random_suffix = random.randint(1000, 9999)
    identity = request.identity or f"user_{current_user.id}_{timestamp}_{random_suffix}"
    
    # Use appointment's video_room_id if already created, else generate new one
    room_name = appointment.video_room_id or f"room_{appointment.id}"
    
    # Generate token based on configured video provider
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
