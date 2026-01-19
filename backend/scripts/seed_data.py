"""Seed database with demo data."""
import asyncio
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.core.config import settings
from app.core.security import get_password_hash
from app.models import User, Doctor, Patient, DoctorAvailability, UserRole

async def seed_data():
    """Seed database with demo doctor and patient."""
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Create doctor user
        doctor_user = User(
            email="doctor@telemed.com",
            phone="+1234567890",
            role=UserRole.DOCTOR,
            password_hash=get_password_hash("doctor123"),
            timezone="UTC"
        )
        session.add(doctor_user)
        await session.flush()
        
        # Create doctor profile
        doctor_profile = Doctor(
            user_id=doctor_user.id,
            specialty="General Practice",
            clinic_name="TeleMed Clinic",
            city="New York",
            license_no="DOC001",
            telemedicine_enabled=True,
            video_provider="twilio",
            bio="Experienced general practitioner specializing in telemedicine.",
            consultation_fee=5000  # $50.00
        )
        session.add(doctor_profile)
        await session.flush()
        
        # Create availability slots for next week
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        for day in range(1, 8):
            date = today + timedelta(days=day)
            # Morning slot: 9 AM - 12 PM
            morning_slot = DoctorAvailability(
                doctor_id=doctor_profile.id,
                start_time=date.replace(hour=9),
                end_time=date.replace(hour=12),
                is_blocked=False
            )
            session.add(morning_slot)
            
            # Afternoon slot: 2 PM - 5 PM
            afternoon_slot = DoctorAvailability(
                doctor_id=doctor_profile.id,
                start_time=date.replace(hour=14),
                end_time=date.replace(hour=17),
                is_blocked=False
            )
            session.add(afternoon_slot)
        
        # Create patient user
        patient_user = User(
            email="patient@telemed.com",
            phone="+0987654321",
            role=UserRole.PATIENT,
            password_hash=get_password_hash("patient123"),
            timezone="UTC"
        )
        session.add(patient_user)
        await session.flush()
        
        # Create patient profile
        patient_profile = Patient(
            user_id=patient_user.id,
            gender="Other",
            insurance_provider="Demo Insurance"
        )
        session.add(patient_profile)
        
        await session.commit()
        print("✓ Database seeded successfully!")
        print("\nDemo Accounts:")
        print("  Doctor: doctor@telemed.com / doctor123")
        print("  Patient: patient@telemed.com / patient123")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed_data())
