"""Script to delete all users and related data from the database."""
import asyncio
from app.core.database import AsyncSessionLocal, engine
from app.models import User, Doctor, Patient, Appointment, DoctorAvailability, Notification
from sqlalchemy import delete


async def delete_all_users():
    """Delete all users and related data."""
    async with AsyncSessionLocal() as db:
        try:
            # Delete in order to respect foreign key constraints
            print("Deleting notifications...")
            await db.execute(delete(Notification))
            
            print("Deleting appointments...")
            await db.execute(delete(Appointment))
            
            print("Deleting doctor availability...")
            await db.execute(delete(DoctorAvailability))
            
            print("Deleting doctors...")
            await db.execute(delete(Doctor))
            
            print("Deleting patients...")
            await db.execute(delete(Patient))
            
            print("Deleting users...")
            await db.execute(delete(User))
            
            await db.commit()
            print("\n✅ All users and related data deleted successfully!")
            
        except Exception as e:
            await db.rollback()
            print(f"\n❌ Error: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(delete_all_users())
