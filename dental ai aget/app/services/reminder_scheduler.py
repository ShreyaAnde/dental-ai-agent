"""
Appointment Reminder Scheduler
Runs automatically to send reminders for appointments scheduled one day before
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.services.reminder import send_all_reminders
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = None


def start_reminder_scheduler():
    """Start the background scheduler for sending reminders"""
    global scheduler
    
    try:
        if scheduler is not None:
            logger.warning("Scheduler is already running")
            return scheduler
        
        scheduler = BackgroundScheduler()
        
        # Schedule reminder job to run every day at 4 PM (16:00)
        # You can adjust the time based on your preference
        scheduler.add_job(
            func=send_all_reminders,
            trigger=CronTrigger(hour=16, minute=0),  # 4 PM daily
            id='send_appointment_reminders',
            name='Send appointment reminders for tomorrow',
            replace_existing=True
        )
        
        scheduler.start()
        logger.info("Appointment reminder scheduler started successfully")
        logger.info("Reminders will be sent daily at 4:00 PM for appointments scheduled for the next day")
        
        return scheduler
    except Exception as e:
        logger.error(f"Error starting scheduler: {str(e)}")
        return None


def stop_reminder_scheduler():
    """Stop the background scheduler"""
    global scheduler
    
    try:
        if scheduler is not None:
            scheduler.shutdown()
            scheduler = None
            logger.info("Appointment reminder scheduler stopped")
    except Exception as e:
        logger.error(f"Error stopping scheduler: {str(e)}")


def get_scheduler():
    """Get the scheduler instance"""
    global scheduler
    return scheduler


def reschedule_reminder_job(hour: int, minute: int):
    """
    Reschedule the reminder job to run at a different time
    
    Args:
        hour: Hour (0-23) when reminders should be sent
        minute: Minute (0-59) when reminders should be sent
    """
    global scheduler
    
    try:
        if scheduler is None:
            logger.error("Scheduler not initialized")
            return False
        
        scheduler.reschedule_job(
            'send_appointment_reminders',
            trigger=CronTrigger(hour=hour, minute=minute)
        )
        
        logger.info(f"Reminder job rescheduled to run at {hour:02d}:{minute:02d}")
        return True
    except Exception as e:
        logger.error(f"Error rescheduling job: {str(e)}")
        return False


def send_reminder_now():
    """Manually trigger reminder sending immediately (useful for testing)"""
    logger.info("Manually triggering reminder sending...")
    return send_all_reminders()


# Initialize logging
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
