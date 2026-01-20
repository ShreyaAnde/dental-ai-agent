# Appointment Reminder System - Setup Guide

## 🚀 Quick Setup (5 minutes)

### Step 1: Install Dependencies

Add these packages to your project:

```bash
pip install apscheduler twilio retell-sdk mysql-connector-python
```

Or use the provided requirements file:

```bash
pip install -r REMINDER_REQUIREMENTS.txt
```

### Step 2: Run Database Migration

Create necessary database tables:

```bash
python scripts/migrate_reminder_db.py
```

You should see:
```
✅ reminder_logs table created successfully
✅ Appointments table altered successfully
✅ MIGRATION COMPLETED SUCCESSFULLY
```

### Step 3: Verify Installation

Run the test suite to ensure everything is working:

```bash
python scripts/test_reminder_system.py
```

Expected output:
```
✅ PASS: Database Connection
✅ PASS: Required Tables
✅ PASS: Reminder Functions
✅ PASS: IVR Endpoints
✅ PASS: FastAPI Integration
```

### Step 4: Start Your Application

The reminder system starts automatically:

```bash
python -m uvicorn app.main:app --reload
```

Logs will show:
```
Appointment reminder scheduler started successfully
Reminders will be sent daily at 4:00 PM
```

---

## 📝 Key Files Created

| File | Purpose |
|------|---------|
| `app/services/reminder.py` | Core reminder logic and database queries |
| `app/services/reminder_ivr.py` | IVR handler for voice responses |
| `app/services/reminder_scheduler.py` | Background scheduler for automatic reminders |
| `scripts/appointment_reminder.py` | CLI tool for manual testing |
| `scripts/migrate_reminder_db.py` | Database migration script |
| `scripts/test_reminder_system.py` | Test suite for all components |

---

## 🔧 Configuration

### Change Reminder Time

Edit `app/services/reminder_scheduler.py`:

```python
# Current: 4:00 PM daily
CronTrigger(hour=16, minute=0)

# Change to 2:00 PM
CronTrigger(hour=14, minute=0)

# Or 9:00 AM
CronTrigger(hour=9, minute=0)
```

### Customize Reminder Message

Edit the message in `app/services/reminder.py`, function `send_reminder_call()`:

```python
reminder_message = f"""
Hello {patient_name}, custom message here...
Press 1 to confirm...
"""
```

---

## 📱 How Patients Interact

1. **Receives Call** - One day before appointment
2. **Hears Reminder** - "You have an appointment tomorrow at [TIME]"
3. **Chooses Action**:
   - **Press 1** → Confirm appointment
   - **Press 2** → Reschedule appointment
   - **Press 3** → Cancel appointment
4. **Gets Confirmation** - System confirms their choice

---

## 🧪 Testing

### Manual Test - Send Reminders Now

```bash
python scripts/appointment_reminder.py
```

Then select option **1** to send reminders immediately.

### View Tomorrow's Appointments

```bash
python scripts/appointment_reminder.py
```

Select option **2** to see all appointments scheduled for tomorrow.

### Check Database

```bash
# Connect to MySQL
mysql -u root -p dentaldb

# Check reminders sent
SELECT * FROM reminder_logs ORDER BY sent_at DESC;

# Check appointment statuses
SELECT appointment_id, patient_name, status FROM appointments 
WHERE DATE(appointment_date) = CURDATE() + INTERVAL 1 DAY;
```

---

## 🔐 Environment Variables Required

Make sure your `.env` file has:

```
RETELL_API_KEY=your_api_key_here
RETELL_AGENT_ID=your_agent_id_here
TWILIO_ACCOUNT_SID=your_sid_here
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_PHONE_NUMBER=your_phone_number
```

---

## 📊 Monitoring & Logs

### View Reminders Sent

```bash
# In your running FastAPI app logs, you'll see:
2024-01-18 16:00:00 - reminder - INFO - Starting reminder process...
2024-01-18 16:00:05 - reminder - INFO - Reminder call sent to John Doe
2024-01-18 16:00:10 - reminder - INFO - Appointment 1 confirmed by patient
```

### API Endpoint to Check Status

```bash
curl http://localhost:8000/reminder/status/123
```

Response:
```json
{
  "appointment_id": 123,
  "status": "sent",
  "sent_at": "2024-01-18 16:00:00",
  "phone_number": "+1234567890"
}
```

---

## ❓ FAQ

**Q: When are reminders sent?**
A: By default, 4:00 PM daily for appointments scheduled for the next day. Configurable.

**Q: Can I send reminders manually?**
A: Yes! Run `python scripts/appointment_reminder.py` and select option 1.

**Q: What if a patient doesn't answer?**
A: The status is logged as 'no_answer' and appears in reminder_logs table.

**Q: How do I check if reminders were sent?**
A: Query the `reminder_logs` table or use the `/reminder/status/{appointment_id}` API.

**Q: Can I customize the reminder message?**
A: Yes! Edit the message in `app/services/reminder.py`.

**Q: Does this work with my existing code?**
A: Yes! It integrates seamlessly with your FastAPI app and database.

---

## 🐛 Troubleshooting

### Problem: "reminder_logs table not found"
**Solution**: Run `python scripts/migrate_reminder_db.py`

### Problem: "No reminders being sent"
**Solution**: 
1. Check that appointments exist for tomorrow
2. Verify API keys in .env file
3. Check logs for errors

### Problem: "Scheduler already running"
**Solution**: Make sure you're not starting multiple app instances

---

## ✅ Checklist

- [ ] Dependencies installed
- [ ] Database migration completed
- [ ] Test suite passes
- [ ] API keys configured in .env
- [ ] App starts without errors
- [ ] Reminder message customized (optional)
- [ ] Reminder time configured to preference
- [ ] Manual test completed successfully

---

## 📞 Next Steps

1. ✅ Setup complete!
2. Start the app: `python -m uvicorn app.main:app --reload`
3. Reminders will run automatically daily
4. Monitor logs and database for results
5. Adjust timing/message as needed

**That's it! Your automated reminder system is ready to use.** 🎉
