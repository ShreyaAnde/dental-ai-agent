"""
Patient Reminder Service
Handles automated reminders for appointments scheduled one day before
Uses Twilio for outbound calls and IVR
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime, timedelta
from app.db.connection import get_db
from app.config import settings
from twilio.rest import Client
import logging

logger = logging.getLogger(__name__)

def get_appointments_for_tomorrow():
    """Get all appointments scheduled for tomorrow"""
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        # Get tomorrow's date
        tomorrow = (datetime.now() + timedelta(days=1)).date()
        
        query = """
            SELECT 
                a.appointment_id,
                a.patient_id,
                p.phone_number,
                p.patient_name,
                a.appointment_date,
                a.appointment_time,
                a.service_type,
                a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            WHERE DATE(a.appointment_date) = %s
            AND a.status = 'scheduled'
            ORDER BY a.appointment_time
        """
        
        cursor.execute(query, (tomorrow,))
        appointments = cursor.fetchall()
        cursor.close()
        db.close()
        
        return appointments
    except Exception as e:
        logger.error(f"Error fetching appointments: {str(e)}")
        return []


def send_reminder_call(appointment: dict):
    """Send a reminder call to patient via Twilio"""
    try:
        phone = appointment['phone_number']
        patient_name = appointment['patient_name']
        appointment_time = appointment['appointment_time']
        service_type = appointment['service_type']
        appointment_id = appointment['appointment_id']
        
        # Format appointment time
        time_str = appointment_time.strftime("%I:%M %p") if hasattr(appointment_time, 'strftime') else str(appointment_time)
        
        # Create reminder message
        reminder_message = f"""
        Hello {patient_name}, this is a reminder from Smile Care Dental Clinic.
        You have an appointment scheduled for tomorrow at {time_str} for {service_type}.
        
        Press 1 to confirm your appointment.
        Press 2 if you need to reschedule.
        Press 3 to cancel the appointment.
        """
        
        # Initialize Twilio client
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        # Make outbound call using Twilio
        call = client.calls.create(
            to=phone,
            from_=settings.TWILIO_PHONE_NUMBER,
            url=f"{settings.BASE_URL}/reminder/ivr?appointment_id={appointment_id}",
            method="POST"
        )
        
        # Log the reminder
        log_reminder_attempt(appointment_id, phone, reminder_message, call.sid)
        logger.info(f"Reminder call sent to {patient_name} ({phone}) for appointment {appointment_id}. Call SID: {call.sid}")
        
        return True
    except Exception as e:
        logger.error(f"Error sending reminder call: {str(e)}")
        return False


def log_reminder_attempt(appointment_id: int, phone_number: str, message: str, call_sid: str = None):
    """Log reminder attempt in database"""
    try:
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute("""
            INSERT INTO reminder_logs (appointment_id, phone_number, message_sent, sent_at, status, call_sid)
            VALUES (%s, %s, %s, NOW(), 'sent', %s)
        """, (appointment_id, phone_number, message, call_sid))
        
        db.commit()
        cursor.close()
        db.close()
    except Exception as e:
        logger.error(f"Error logging reminder: {str(e)}")


def process_reminder_response(appointment_id: int, response_code: int):
    """Process patient's response to reminder"""
    try:
        db = get_db()
        cursor = db.cursor()
        
        if response_code == 1:
            # Confirm appointment
            cursor.execute("""
                UPDATE appointments 
                SET status = 'confirmed', confirmed_at = NOW()
                WHERE appointment_id = %s
            """, (appointment_id,))
            logger.info(f"Appointment {appointment_id} confirmed by patient")
            
        elif response_code == 2:
            # Reschedule needed
            cursor.execute("""
                UPDATE appointments 
                SET status = 'reschedule_requested'
                WHERE appointment_id = %s
            """, (appointment_id,))
            logger.info(f"Appointment {appointment_id} marked for rescheduling")
            
        elif response_code == 3:
            # Cancel appointment
            cursor.execute("""
                UPDATE appointments 
                SET status = 'cancelled', cancelled_at = NOW()
                WHERE appointment_id = %s
            """, (appointment_id,))
            logger.info(f"Appointment {appointment_id} cancelled by patient")
        
        db.commit()
        cursor.close()
        db.close()
        return True
    except Exception as e:
        logger.error(f"Error processing reminder response: {str(e)}")
        return False


def send_all_reminders():
    """Send reminders for all appointments scheduled for tomorrow"""
    logger.info("Starting reminder process...")
    
    appointments = get_appointments_for_tomorrow()
    
    if not appointments:
        logger.info("No appointments found for tomorrow")
        return {"status": "success", "reminders_sent": 0}
    
    sent_count = 0
    failed_count = 0
    
    for appointment in appointments:
        if send_reminder_call(appointment):
            sent_count += 1
        else:
            failed_count += 1
    
    logger.info(f"Reminder process completed. Sent: {sent_count}, Failed: {failed_count}")
    return {
        "status": "success",
        "reminders_sent": sent_count,
        "reminders_failed": failed_count,
        "total_appointments": len(appointments)
    }
