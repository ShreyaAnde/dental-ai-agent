"""
Example: Integrating Reminder System with Existing Agent
Shows how to add reminder functionality to your existing dental agent
"""

# ============================================================================
# OPTION 1: Add a tool to your agent for manual reminder triggering
# ============================================================================

from langchain.tools import tool

@tool
def trigger_appointment_reminders():
    """
    Manually trigger appointment reminders for all tomorrow's appointments.
    Patients can request this via voice interaction.
    """
    from app.services.reminder import send_all_reminders
    
    result = send_all_reminders()
    
    if result['reminders_sent'] > 0:
        return f"Successfully sent {result['reminders_sent']} appointment reminders to patients with appointments tomorrow."
    elif result['total_appointments'] > 0:
        return f"Found {result['total_appointments']} appointments for tomorrow, but {result['reminders_failed']} reminders failed to send."
    else:
        return "No appointments found for tomorrow."


@tool
def get_tomorrow_appointments():
    """
    Get a list of all appointments scheduled for tomorrow.
    Use this to inform staff about upcoming appointments.
    """
    from app.services.reminder import get_appointments_for_tomorrow
    
    appointments = get_appointments_for_tomorrow()
    
    if not appointments:
        return "No appointments scheduled for tomorrow."
    
    appointment_list = []
    for appt in appointments:
        time = appt['appointment_time']
        time_str = time.strftime("%I:%M %p") if hasattr(time, 'strftime') else str(time)
        appointment_list.append(
            f"{appt['patient_name']} at {time_str} for {appt['service_type']}"
        )
    
    result = "Appointments for tomorrow:\n" + "\n".join(appointment_list)
    return result


# ============================================================================
# OPTION 2: Add these tools to your agent executor
# ============================================================================

# In your app/agents/agent.py, add these tools to your toolkit:

"""
from langchain.agents import AgentType, initialize_agent
from langchain.tools import Tool

# Your existing tools...
tools = [
    # ... existing tools ...
    
    # Add reminder tools
    Tool(
        name="trigger_appointment_reminders",
        func=trigger_appointment_reminders.run,
        description="Trigger appointment reminders for patients with appointments tomorrow"
    ),
    Tool(
        name="get_tomorrow_appointments",
        func=get_tomorrow_appointments.run,
        description="Get list of appointments scheduled for tomorrow"
    ),
]

# Create agent with these tools
agent_executor = initialize_agent(
    tools,
    llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True
)
"""


# ============================================================================
# OPTION 3: Add endpoint to FastAPI app for manual reminder triggering
# ============================================================================

from fastapi import APIRouter
from app.services.reminder import send_all_reminders, get_appointments_for_tomorrow

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/send-reminders-now")
async def admin_send_reminders_now():
    """
    Admin endpoint to manually send all reminders immediately.
    Should be protected with authentication in production.
    """
    result = send_all_reminders()
    return {
        "status": "success",
        "message": f"Sent {result['reminders_sent']} reminders, {result['reminders_failed']} failed",
        "details": result
    }

@router.get("/tomorrow-appointments")
async def admin_view_tomorrow_appointments():
    """
    Admin endpoint to view all appointments for tomorrow.
    Should be protected with authentication in production.
    """
    appointments = get_appointments_for_tomorrow()
    
    formatted_appointments = []
    for appt in appointments:
        time = appt['appointment_time']
        time_str = time.strftime("%I:%M %p") if hasattr(time, 'strftime') else str(time)
        formatted_appointments.append({
            "appointment_id": appt['appointment_id'],
            "patient_name": appt['patient_name'],
            "phone": appt['phone_number'],
            "time": time_str,
            "service": appt['service_type'],
            "status": appt['status']
        })
    
    return {
        "total": len(formatted_appointments),
        "appointments": formatted_appointments
    }

# Add to main.py:
# app.include_router(router)


# ============================================================================
# OPTION 4: Voice Integration - Let patients request reminders via voice
# ============================================================================

@tool
def send_reminder_for_appointment(appointment_id: int):
    """
    Send a reminder call for a specific appointment.
    Patient can request reminder for a specific appointment.
    """
    from app.services.reminder import send_reminder_call, get_appointment_details
    from app.db.connection import get_db
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT 
            a.appointment_id, p.phone_number, p.patient_name,
            a.appointment_date, a.appointment_time, a.service_type
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        WHERE a.appointment_id = %s
    """, (appointment_id,))
    
    appointment = cursor.fetchone()
    cursor.close()
    db.close()
    
    if not appointment:
        return f"Appointment {appointment_id} not found."
    
    if send_reminder_call(appointment):
        return f"Reminder sent to {appointment['patient_name']} at {appointment['phone_number']}"
    else:
        return f"Failed to send reminder for appointment {appointment_id}"


# ============================================================================
# EXAMPLE: Complete Agent Integration
# ============================================================================

"""
Here's how the conversation might flow:

Patient: "I need to reschedule my appointment tomorrow"
Agent: "I'll help you reschedule. First, let me send you a confirmation reminder call."
System: Calls patient with options to confirm/reschedule/cancel
Patient: Presses 2 to reschedule
Agent: "Great! Let me check available time slots for you..."

Or:

Staff Member: "Send appointment reminders"
Agent: "Sending reminders to all patients with appointments tomorrow..."
System: Sends calls to all tomorrow's appointments
Agent: "Reminders sent to 5 patients. 4 confirmed, 1 requested reschedule."
"""


# ============================================================================
# EXAMPLE: Dashboard Query to See Reminder Status
# ============================================================================

def get_reminder_dashboard_data():
    """
    Get summary data for admin dashboard showing reminder status
    """
    from app.db.connection import get_db
    from datetime import datetime, timedelta
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)
    
    # Get appointment stats for tomorrow
    cursor.execute("""
        SELECT 
            COUNT(*) as total_appointments,
            SUM(CASE WHEN status = 'confirmed' THEN 1 ELSE 0 END) as confirmed,
            SUM(CASE WHEN status = 'scheduled' THEN 1 ELSE 0 END) as pending,
            SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) as cancelled,
            SUM(CASE WHEN status = 'reschedule_requested' THEN 1 ELSE 0 END) as reschedule_requests
        FROM appointments
        WHERE DATE(appointment_date) = %s
    """, (tomorrow,))
    
    stats = cursor.fetchone()
    
    # Get recent reminders
    cursor.execute("""
        SELECT 
            COUNT(*) as reminders_sent,
            SUM(CASE WHEN status = 'sent' THEN 1 ELSE 0 END) as successful,
            SUM(CASE WHEN status IN ('failed', 'no_answer') THEN 1 ELSE 0 END) as unsuccessful
        FROM reminder_logs
        WHERE DATE(sent_at) = %s
    """, (today,))
    
    reminders = cursor.fetchone()
    
    cursor.close()
    db.close()
    
    return {
        "appointment_stats": stats,
        "reminder_stats": reminders,
        "dashboard_date": tomorrow.isoformat()
    }


# ============================================================================
# DATABASE QUERIES FOR MONITORING
# ============================================================================

"""
Useful SQL queries for monitoring the reminder system:

-- See all reminders sent today
SELECT * FROM reminder_logs WHERE DATE(sent_at) = CURDATE();

-- See patient responses
SELECT 
    r.appointment_id,
    p.patient_name,
    r.status,
    r.patient_response,
    r.response_received_at
FROM reminder_logs r
JOIN appointments a ON r.appointment_id = a.appointment_id
JOIN patients p ON a.patient_id = p.patient_id
WHERE r.patient_response IS NOT NULL
ORDER BY r.response_received_at DESC;

-- See failed reminders
SELECT 
    r.appointment_id,
    p.patient_name,
    p.phone_number,
    r.status,
    r.notes
FROM reminder_logs r
JOIN appointments a ON r.appointment_id = a.appointment_id
JOIN patients p ON a.patient_id = p.patient_id
WHERE r.status = 'failed'
ORDER BY r.sent_at DESC;

-- Appointment confirmation rate
SELECT 
    ROUND(
        SUM(CASE WHEN status = 'confirmed' THEN 1 ELSE 0 END) * 100.0 
        / COUNT(*), 
        2
    ) as confirmation_rate_percent
FROM appointments
WHERE DATE(appointment_date) = CURDATE() + INTERVAL 1 DAY;
"""
