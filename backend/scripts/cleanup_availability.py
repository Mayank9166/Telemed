"""Cleanup bad availability slots."""
import asyncio
from datetime import datetime
from sqlalchemy import select, delete
from app.core.database import AsyncSessionLocal
from app.models import DoctorAvailability


async def cleanup():
    """Delete availability slots that are too long or in the past."""
    async with AsyncSessionLocal() as db:
        # Get all slots
        result = await db.execute(select(DoctorAvailability))
        slots = result.scalars().all()
        
        bad_ids = []
        now = datetime.utcnow()
        
        for slot in slots:
            duration_hours = (slot.end_time - slot.start_time).total_seconds() / 3600
            
            # Delete if slot is too long (>12 hours) or already ended
            if duration_hours > 12 or slot.end_time < now:
                bad_ids.append(slot.id)
                print(f"Marking for deletion: ID={slot.id}, Duration={duration_hours:.1f}h, "
                      f"Start={slot.start_time}, End={slot.end_time}")
        
        if bad_ids:
            print(f"\nDeleting {len(bad_ids)} bad slots...")
            await db.execute(delete(DoctorAvailability).where(DoctorAvailability.id.in_(bad_ids)))
            await db.commit()
            print("✅ Cleanup complete!")
        else:
            print("No bad slots found.")
        
        # Show remaining slots
        result = await db.execute(select(DoctorAvailability).order_by(DoctorAvailability.start_time))
        remaining = result.scalars().all()
        print(f"\n{len(remaining)} slots remaining:")
        for slot in remaining:
            duration_hours = (slot.end_time - slot.start_time).total_seconds() / 3600
            print(f"  ID={slot.id}, Doctor={slot.doctor_id}, "
                  f"Start={slot.start_time}, End={slot.end_time}, "
                  f"Duration={duration_hours:.1f}h, Recurring={slot.recurrence_rule}")


if __name__ == "__main__":
    asyncio.run(cleanup())
