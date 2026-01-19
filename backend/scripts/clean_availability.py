"""Clean up malformed availability slots."""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app.core.database import engine, Base
from app.models import DoctorAvailability
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession


async def clean_availability():
    """Delete all availability slots."""
    async with AsyncSession(engine) as session:
        # Delete all availability
        await session.execute(delete(DoctorAvailability))
        await session.commit()
        print("✅ All availability slots deleted")


if __name__ == "__main__":
    asyncio.run(clean_availability())
