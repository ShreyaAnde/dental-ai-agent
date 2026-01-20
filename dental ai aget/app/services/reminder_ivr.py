"""
IVR Handler for Appointment Reminders
Handles voice response system for confirming, rescheduling, or cancelling appointments
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from fastapi import APIRouter, Request, Form
from fastapi.responses import PlainTextResponse
from app.services.reminder import process_reminder_response
from app.db.connection import get_db
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


def get_appointment_details(appointment_id: int):
    """Get appointment details from database"""
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        query = """
            SELECT 
                a.appointment_id,
                p.patient_name,
                p.phone_number,
                a.appointment_date,
                a.appointment_time,
                a.service_type,
                a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            WHERE a.appointment_id = %s
        """
        
        cursor.execute(query, (appointment_id,))
        appointment = cursor.fetchone()
        cursor.close()
        db.close()
        
        return appointment
    except Exception as e:
        logger.error(f"Error fetching appointment details: {str(e)}")
        return None


@router.post("/reminder/ivr", response_class=PlainTextResponse)
async def reminder_ivr(
    request: Request,
    appointment_id: int = Form(...),
    digit: str = Form(None),
    user_speech: str = Form(None)
):
    """
    IVR endpoint for reminder call handling
    Processes DTMF digits (1, 2, 3) or speech input from patient
    
    Args:
        appointment_id: The appointment ID being reminded about
        digit: DTMF digit pressed (1, 2, or 3)
        user_speech: Speech transcription (alternative to DTMF)
    """
    try:
        from twilio.twiml.voice_response import VoiceResponse
    except ImportError:
        logger.error("Twilio dependency not installed")
        return PlainTextResponse("Twilio dependency not installed", status_code=501)
    
    response = VoiceResponse()
    
    # Get appointment details
    appointment = get_appointment_details(appointment_id)
    if not appointment:
        response.say("Sorry, we could not find your appointment. Please call us later.")
        return str(response)
    
    patient_name = appointment['patient_name']
    appointment_time = appointment['appointment_time']
    service_type = appointment['service_type']
    
    # Format time
    time_str = appointment_time.strftime("%I:%M %p") if hasattr(appointment_time, 'strftime') else str(appointment_time)
    
    # First call - no input yet
    if not digit and not user_speech:
        gather = response.gather(
            input="dtmf",
            numDigits=1,
            timeout=10,
            method="POST",
            action=f"/reminder/ivr?appointment_id={appointment_id}"
        )
        gather.say(
            f"Hello {patient_name}, you have an appointment tomorrow at {time_str} for {service_type}. "
            "Press 1 to confirm your appointment, "
            "Press 2 to reschedule, "
            "or Press 3 to cancel."
        )
        return str(response)
    
    # Process digit input
    if digit:
        digit_int = int(digit)
        
        if digit_int == 1:
            # Confirm appointment
            process_reminder_response(appointment_id, 1)
            response.say(
                f"Thank you {patient_name}. Your appointment for tomorrow at {time_str} is confirmed. "
                "See you then!"
            )
            logger.info(f"Patient {patient_name} confirmed appointment {appointment_id}")
            
        elif digit_int == 2:
            # Reschedule
            process_reminder_response(appointment_id, 2)
            response.say(
                f"We understand you need to reschedule. "
                "Please call us at your earliest convenience to book a new time. "
                "Thank you!"
            )
            logger.info(f"Patient {patient_name} requested reschedule for appointment {appointment_id}")
            
        elif digit_int == 3:
            # Cancel appointment
            process_reminder_response(appointment_id, 3)
            response.say(
                f"Your appointment for tomorrow at {time_str} has been cancelled. "
                "Please call us if you have any questions. "
                "Thank you!"
            )
            logger.info(f"Patient {patient_name} cancelled appointment {appointment_id}")
            
        else:
            # Invalid input
            gather = response.gather(
                input="dtmf",
                numDigits=1,
                timeout=10,
                method="POST",
                action=f"/reminder/ivr?appointment_id={appointment_id}"
            )
            gather.say(
                "I didn't understand that input. "
                "Press 1 to confirm your appointment, "
                "Press 2 to reschedule, "
                "or Press 3 to cancel."
            )
            return str(response)
    
    # Process speech input
    elif user_speech:
        user_input = user_speech.lower()
        
        if "confirm" in user_input or "yes" in user_input or "1" in user_input:
            process_reminder_response(appointment_id, 1)
            response.say(
                f"Thank you {patient_name}. Your appointment for tomorrow at {time_str} is confirmed. "
                "See you then!"
            )
            
        elif "reschedule" in user_input or "change" in user_input or "2" in user_input:
            process_reminder_response(appointment_id, 2)
            response.say(
                f"We understand you need to reschedule. "
                "Please call us at your earliest convenience to book a new time. "
                "Thank you!"
            )
            
        elif "cancel" in user_input or "no" in user_input or "3" in user_input:
            process_reminder_response(appointment_id, 3)
            response.say(
                f"Your appointment for tomorrow at {time_str} has been cancelled. "
                "Please call us if you have any questions. "
                "Thank you!"
            )
            
        else:
            gather = response.gather(
                input="dtmf",
                numDigits=1,
                timeout=10,
                method="POST",
                action=f"/reminder/ivr?appointment_id={appointment_id}"
            )
            gather.say(
                "I didn't quite understand. "
                "Press 1 to confirm, "
                "Press 2 to reschedule, "
                "or Press 3 to cancel."
            )
            return str(response)
    
    return str(response)


@router.post("/reminder/status/{appointment_id}")
async def get_reminder_status(appointment_id: int):
    """Get the status of a reminder for a specific appointment"""
    try:
        db = get_db()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT * FROM reminder_logs
            WHERE appointment_id = %s
            ORDER BY sent_at DESC
            LIMIT 1
        """, (appointment_id,))
        
        reminder_log = cursor.fetchone()
        cursor.close()
        db.close()
        
        if reminder_log:
            return {
                "appointment_id": appointment_id,
                "status": reminder_log['status'],
                "sent_at": str(reminder_log['sent_at']),
                "phone_number": reminder_log['phone_number']
            }
        else:
            return {"appointment_id": appointment_id, "status": "not_sent"}
            
    except Exception as e:
        logger.error(f"Error getting reminder status: {str(e)}")
        return {"error": str(e)}
