"""Clear all data from database tables."""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app.core.database import engine
from app.models import (
    Notification,
    Appointment,
    DoctorAvailability,
    Doctor,
    Patient,
    User
)
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession


async def clear_all_tables():
    """Delete all data from all tables in correct order."""
    async with AsyncSession(engine) as session:
        # Delete in order respecting foreign key constraints
        print("🗑️  Deleting Notifications...")
        await session.execute(delete(Notification))
        
        print("🗑️  Deleting Appointments...")
        await session.execute(delete(Appointment))
        
        print("🗑️  Deleting Doctor Availability...")
        await session.execute(delete(DoctorAvailability))
        
        print("🗑️  Deleting Doctors...")
        await session.execute(delete(Doctor))
        
        print("🗑️  Deleting Patients...")
        await session.execute(delete(Patient))
        
        print("🗑️  Deleting Users...")
        await session.execute(delete(User))
        
        await session.commit()
        print("✅ All tables cleared successfully!")


if __name__ == "__main__":
    asyncio.run(clear_all_tables())
