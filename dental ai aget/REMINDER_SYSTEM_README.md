# Automated Appointment Reminder System

A comprehensive automated reminder system for dental clinic appointments that allows patients to confirm, reschedule, or cancel appointments via IVR (Interactive Voice Response).

## 📋 Features

- ✅ **Automatic Scheduling**: Sends reminders one day before scheduled appointments
- ✅ **Interactive Voice Response (IVR)**: Patients can press keys or speak to confirm/reschedule/cancel
- ✅ **Database Tracking**: Logs all reminder attempts and patient responses
- ✅ **Manual Trigger**: Send reminders immediately for testing
- ✅ **Configurable Schedule**: Adjust reminder time to your preference
- ✅ **Error Handling**: Robust error handling and logging

## 🚀 Quick Start

### 1. Run Database Migration

First, create the necessary database tables:

```bash
python scripts/migrate_reminder_db.py
```

This will create:
- `reminder_logs` table for tracking reminder attempts
- Additional columns in the `appointments` table

### 2. Install Required Dependencies

Make sure you have these packages in your `requirements.txt`:

```
apscheduler>=3.10.0
twilio>=8.0.0
mysql-connector-python>=8.0.0
fastapi>=0.95.0
```

Install them:

```bash
pip install -r requirements.txt
```

### 3. Start the Application

The reminder scheduler starts automatically when your FastAPI app starts:

```bash
python -m uvicorn app.main:app --reload
```

The system will:
- Start automatically at application startup
- Send reminders daily at 4:00 PM for appointments scheduled for the next day
- Stop gracefully when the application shuts down

## 📞 How It Works

### 1. **Automatic Reminder Flow**

```
Daily 4:00 PM
    ↓
Check for appointments tomorrow
    ↓
Fetch patients' phone numbers
    ↓
Send automated call to each patient
    ↓
Patient presses: 1 (Confirm) / 2 (Reschedule) / 3 (Cancel)
    ↓
Update appointment status
    ↓
Log response in database
```

### 2. **IVR Menu**

When a patient receives the call:

```
"Hello [Patient Name], you have an appointment tomorrow at [TIME] 
for [SERVICE TYPE]. 

Press 1 to confirm your appointment.
Press 2 to reschedule.
Press 3 to cancel."
```

### 3. **Appointment Status Updates**

- **Press 1**: Status → "confirmed"
- **Press 2**: Status → "reschedule_requested"
- **Press 3**: Status → "cancelled"

## 📁 File Structure

```
app/
├── services/
│   ├── reminder.py              # Core reminder logic
│   ├── reminder_ivr.py          # IVR request handler
│   └── reminder_scheduler.py    # Background scheduler
├── main.py                      # Updated FastAPI app with reminder integration
│
scripts/
├── appointment_reminder.py      # CLI tool for manual triggering
└── migrate_reminder_db.py       # Database migration script
```

## 🛠️ Usage

### Command Line Interface

Run the interactive reminder management tool:

```bash
python scripts/appointment_reminder.py
```

Menu options:
1. **Send reminders now** - Manually trigger reminders for all tomorrow's appointments
2. **View appointments** - See all appointments scheduled for tomorrow
3. **Start automatic scheduler** - Begin daily automatic reminders at 4:00 PM
4. **Stop automatic scheduler** - Stop the automatic reminder system
5. **Exit** - Exit the application

### Example Output

```
==================================================
APPOINTMENT REMINDER SYSTEM
==================================================

1. Send reminders now (manual trigger)
2. View appointments scheduled for tomorrow
3. Start automatic reminder scheduler
4. Stop automatic reminder scheduler
5. Exit

==================================================
```

## 🔌 API Endpoints

### Send Reminder IVR Response

**POST** `/reminder/ivr`

Handle voice responses to reminder calls:

```
Parameters:
- appointment_id (required): Appointment ID
- digit (optional): DTMF digit pressed (1, 2, or 3)
- user_speech (optional): Speech transcription
```

### Get Reminder Status

**GET** `/reminder/status/{appointment_id}`

Get the status of a specific reminder:

```json
Response:
{
  "appointment_id": 123,
  "status": "sent",
  "sent_at": "2024-01-18 16:00:00",
  "phone_number": "+1234567890"
}
```

## ⚙️ Configuration

### Change Reminder Time

To change the daily reminder time from 4:00 PM to another time, modify `app/services/reminder_scheduler.py`:

```python
# Change this line:
scheduler.add_job(
    func=send_all_reminders,
    trigger=CronTrigger(hour=16, minute=0),  # 16:00 = 4:00 PM
    # ...
)

# To something like:
trigger=CronTrigger(hour=14, minute=30)  # 2:30 PM
trigger=CronTrigger(hour=18, minute=0)   # 6:00 PM
```

### Add Custom Message

Edit the reminder message in `app/services/reminder.py`:

```python
reminder_message = f"""
Hello {patient_name}, this is a reminder from Smile Care Dental Clinic.
You have an appointment scheduled for tomorrow at {time_str} for {service_type}.

Please press 1 to confirm your appointment.
Press 2 if you need to reschedule.
Press 3 to cancel the appointment.
"""
```

## 📊 Database Schema

### reminder_logs table

```sql
CREATE TABLE reminder_logs (
    reminder_id INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    message_sent LONGTEXT,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('sent', 'failed', 'no_answer', 'voicemail'),
    patient_response VARCHAR(50),
    response_received_at TIMESTAMP NULL,
    notes LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id)
);
```

### Updated appointments table

New columns added:
- `reminder_sent_at` - When reminder was sent
- `confirmed_at` - When patient confirmed
- `cancelled_at` - When patient cancelled
- `reminder_status` - Current reminder status

## 🔍 Logging

The system logs all activities to console and file (if configured):

```
2024-01-18 16:00:00 - reminder - INFO - Starting reminder process...
2024-01-18 16:00:05 - reminder - INFO - Reminder call sent to John Doe (+1234567890) for appointment 1
2024-01-18 16:00:10 - reminder - INFO - Appointment 1 confirmed by patient
2024-01-18 16:00:15 - reminder - INFO - Reminder process completed. Sent: 5, Failed: 0
```

## 🐛 Troubleshooting

### Issue: "Scheduler is already running"

**Solution**: Make sure you're not starting multiple scheduler instances. The scheduler is managed by FastAPI startup/shutdown events.

### Issue: Reminders not being sent

**Checklist**:
1. ✅ Database migration ran successfully
2. ✅ Appointments exist for tomorrow with status = 'scheduled'
3. ✅ Patient phone numbers are in the database
4. ✅ Retell API key is configured in environment variables
5. ✅ Network connection is available

### Issue: IVR not recognizing input

**Ensure**:
- DTMF (tone) input is enabled in Twilio configuration
- Speech recognition is properly configured
- Timeout values are adequate for patient response time

## 📝 Example Workflow

### Complete Appointment Reminder Lifecycle

```
1. Day before appointment (Tomorrow)
   └─ 4:00 PM: Scheduler triggers send_all_reminders()

2. Fetch appointments
   └─ Database query finds all 'scheduled' appointments for tomorrow

3. Send calls
   └─ For each patient:
      - Call patient
      - Play reminder message

4. Patient Response
   ├─ Press 1 → Update status to 'confirmed'
   ├─ Press 2 → Update status to 'reschedule_requested'
   └─ Press 3 → Update status to 'cancelled'

5. Logging
   └─ All attempts and responses logged to reminder_logs table

6. Follow-up
   └─ Clinic staff can see results in dashboard
```

## 🔐 Security Considerations

- Patient phone numbers are stored securely in the database
- All reminder logs are created with timestamps for audit trail
- API endpoints should be protected with authentication in production
- Sensitive information (API keys) should be in environment variables

## 🤝 Integration with Existing System

The reminder system integrates seamlessly with your existing components:

- **Retell.ai**: Used for making outbound calls
- **Database**: Reads from `appointments` and `patients` tables
- **FastAPI**: Reminder IVR endpoints are registered as routes
- **Tools**: Can trigger existing reschedule and cancel tools

## 📞 Support

For issues or questions, check:
1. Application logs in console output
2. Database `reminder_logs` table for activity history
3. FastAPI automatic documentation at `/docs`

## 🚀 Production Deployment

Before deploying to production:

1. **Run migrations** on production database
2. **Set environment variables**:
   ```bash
   RETELL_API_KEY=your_key_here
   RETELL_AGENT_ID=your_agent_id_here
   ```
3. **Configure timezone** for scheduler if needed
4. **Test with manual trigger** first
5. **Monitor logs** for first few days
6. **Adjust reminder time** based on staff feedback

---

**Created for Smile Care Dental Clinic AI Agent System**
