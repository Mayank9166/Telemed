"""Scheduler service for automated reminders."""
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

scheduler = None


async def send_24h_reminders():
    """Send 24-hour reminders for upcoming appointments."""
    logger.info("Checking for 24-hour reminders...")
    # Implementation would query appointments starting in 24 hours
    # and send notifications via email/SMS
    pass


async def send_2h_reminders():
    """Send 2-hour reminders for upcoming appointments."""
    logger.info("Checking for 2-hour reminders...")
    # Implementation would query appointments starting in 2 hours
    # and send notifications
    pass


def start_scheduler():
    """Start the background scheduler."""
    global scheduler
    
    if not settings.ENABLE_SCHEDULER:
        logger.info("Scheduler is disabled")
        return
    
    scheduler = BackgroundScheduler(timezone=settings.TZ)
    
    # Check for 24-hour reminders every hour
    if settings.REMINDER_24H_ENABLED:
        scheduler.add_job(
            send_24h_reminders,
            trigger=IntervalTrigger(hours=1),
            id="reminder_24h",
            name="Send 24-hour appointment reminders",
            replace_existing=True
        )
    
    # Check for 2-hour reminders every 30 minutes
    if settings.REMINDER_2H_ENABLED:
        scheduler.add_job(
            send_2h_reminders,
            trigger=IntervalTrigger(minutes=30),
            id="reminder_2h",
            name="Send 2-hour appointment reminders",
            replace_existing=True
        )
    
    scheduler.start()
    logger.info("Scheduler started successfully")


def stop_scheduler():
    """Stop the background scheduler."""
    global scheduler
    if scheduler:
        scheduler.shutdown()
        logger.info("Scheduler stopped")
