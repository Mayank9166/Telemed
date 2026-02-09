"""Datetime utilities for timezone handling."""
from datetime import datetime
from typing import Optional


def to_naive_utc(dt: Optional[datetime]) -> Optional[datetime]:
    """
    Convert timezone-aware datetime to naive UTC datetime.
    
    The database uses TIMESTAMP WITHOUT TIME ZONE, so we need to convert
    timezone-aware datetimes from the API to naive UTC datetimes.
    
    Args:
        dt: Datetime that may be timezone-aware
        
    Returns:
        Naive UTC datetime, or None if input is None
    """
    if dt is None:
        return None
    
    # If datetime is timezone-aware, convert to UTC and remove timezone info
    if dt.tzinfo is not None:
        return dt.astimezone(None).replace(tzinfo=None)
    
    # Already naive, return as-is
    return dt
