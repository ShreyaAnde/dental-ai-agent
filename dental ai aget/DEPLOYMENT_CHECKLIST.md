# Implementation Checklist & Deployment Guide

## ✅ Pre-Deployment Checklist

### 1. Environment Setup
- [ ] Python 3.8+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed: `pip install -r REMINDER_REQUIREMENTS.txt`
- [ ] MySQL database running and accessible
- [ ] Database credentials configured

### 2. Configuration
- [ ] `.env` file has RETELL_API_KEY
- [ ] `.env` file has RETELL_AGENT_ID
- [ ] `.env` file has TWILIO credentials (if using)
- [ ] Database host, user, password configured
- [ ] Database name: `dentaldb` (or your configured name)

### 3. Database Setup
- [ ] Run migration: `python scripts/migrate_reminder_db.py`
- [ ] Verify `reminder_logs` table created
- [ ] Verify `appointments` table columns added
- [ ] Check `patients` table has phone_number column
- [ ] Run verification: `python scripts/test_reminder_system.py`

### 4. Code Integration
- [ ] `app/main.py` updated with reminder imports
- [ ] Reminder routes registered in FastAPI
- [ ] Startup/shutdown events added
- [ ] No import errors when running app
- [ ] FastAPI docs show reminder endpoints

### 5. Testing
- [ ] Test database connection: `test_database_connection()`
- [ ] Test tables exist: `test_tables_exist()`
- [ ] Test tomorrow's appointments fetch: `test_appointments_for_tomorrow()`
- [ ] Test scheduler creation: `test_scheduler_creation()`
- [ ] Test IVR endpoints: `test_ivr_endpoints()`
- [ ] All tests pass: `python scripts/test_reminder_system.py`

### 6. Manual Testing
- [ ] Start app: `python -m uvicorn app.main:app --reload`
- [ ] Check logs: "Reminder scheduler started successfully"
- [ ] Manual trigger: `python scripts/appointment_reminder.py` → Option 1
- [ ] View appointments: `python scripts/appointment_reminder.py` → Option 2
- [ ] Check database logs: `SELECT * FROM reminder_logs;`

### 7. API Testing
- [ ] Test IVR endpoint (if using Postman/curl)
- [ ] Test status endpoint: `GET /reminder/status/123`
- [ ] Verify response format
- [ ] Check error handling

### 8. Monitoring Setup
- [ ] Configure logging (console or file)
- [ ] Set up error alerts (optional)
- [ ] Create dashboard queries for admin
- [ ] Document how to check reminder status

### 9. Backup & Recovery
- [ ] Database backed up
- [ ] Recovery procedure documented
- [ ] Rollback plan in place
- [ ] Important credentials backed up securely

### 10. Documentation
- [ ] Team trained on system
- [ ] Documentation shared with staff
- [ ] Troubleshooting guide available
- [ ] Contact info for support

---

## 📋 Deployment Steps

### Step 1: Preparation (15 minutes)
```bash
# Clone/update code
git pull origin main  # or your branch

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r REMINDER_REQUIREMENTS.txt

# Configure environment
cp .env.example .env
# Edit .env with your credentials
```

### Step 2: Database Migration (5 minutes)
```bash
# Run migration
python scripts/migrate_reminder_db.py

# Expected output:
# ✅ reminder_logs table created successfully
# ✅ Appointments table altered successfully
# ✅ MIGRATION COMPLETED SUCCESSFULLY

# Verify in MySQL
mysql -u root -p dentaldb -e "SHOW TABLES;"
# Should show: appointments, patients, reminder_logs
```

### Step 3: Testing (10 minutes)
```bash
# Run comprehensive tests
python scripts/test_reminder_system.py

# Expected: All tests pass ✅

# Check database
python scripts/migrate_reminder_db.py  # Verify output
```

### Step 4: Integration (5 minutes)
```bash
# Verify app.main.py has been updated
# Check for:
# - from app.services.reminder_ivr import router as reminder_router
# - @app.on_event("startup")
# - start_reminder_scheduler()

# Look at the file to confirm
cat app/main.py | grep -i reminder
```

### Step 5: Application Start (2 minutes)
```bash
# Start the FastAPI server
python -m uvicorn app.main:app --reload

# Expected in console:
# INFO: Application startup complete
# Appointment reminder scheduler started successfully
# Reminders will be sent daily at 4:00 PM

# Test endpoints
curl http://localhost:8000/docs  # FastAPI docs
```

### Step 6: Manual Verification (5 minutes)
```bash
# Run CLI tool
python scripts/appointment_reminder.py

# Menu:
# 1. Send reminders now (manual trigger) → Try this
# 2. View appointments scheduled for tomorrow
# 3. Start automatic reminder scheduler
# 4. Stop automatic reminder scheduler
# 5. Exit

# Check database for logs
mysql -u root -p dentaldb -e "SELECT * FROM reminder_logs LIMIT 5;"
```

### Step 7: Production Deployment (varies)
```bash
# Using systemd (Linux):
# Create /etc/systemd/system/dental-reminder.service
# Start: sudo systemctl start dental-reminder

# Using Docker:
# docker build -t dental-reminder .
# docker run -d dental-reminder

# Using supervisor:
# Configure supervisor.conf
# supervisorctl reread && supervisorctl update

# Using PM2 (Node/Python):
# pm2 start "python -m uvicorn app.main:app" --name dental-reminder
# pm2 save
```

---

## 🔧 Configuration Changes

### Change Reminder Time

**File:** `app/services/reminder_scheduler.py`

```python
# Current (4:00 PM)
scheduler.add_job(
    func=send_all_reminders,
    trigger=CronTrigger(hour=16, minute=0),  # ← CHANGE HERE
    id='send_appointment_reminders',
    name='Send appointment reminders for tomorrow',
    replace_existing=True
)
```

**Examples:**
- 9:00 AM: `CronTrigger(hour=9, minute=0)`
- 2:00 PM: `CronTrigger(hour=14, minute=0)`
- 6:00 PM: `CronTrigger(hour=18, minute=0)`
- Weekdays only: `CronTrigger(hour=16, minute=0, day_of_week='mon-fri')`

### Customize Reminder Message

**File:** `app/services/reminder.py`, function `send_reminder_call()`

```python
# Find this section and customize:
reminder_message = f"""
Hello {patient_name}, this is a reminder from Smile Care Dental Clinic.
You have an appointment scheduled for tomorrow at {time_str} for {service_type}.

Please press 1 to confirm your appointment.
Press 2 if you need to reschedule.
Press 3 to cancel the appointment.
"""
```

### Change Maximum Concurrent Calls

**File:** `app/services/reminder.py`, function `send_all_reminders()`

Add throttling:
```python
import time

for appointment in appointments:
    if send_reminder_call(appointment):
        sent_count += 1
    else:
        failed_count += 1
    time.sleep(2)  # Wait 2 seconds between calls to avoid overwhelming API
```

---

## 🐛 Troubleshooting During Deployment

### Issue: Database migration fails
```
❌ Error: "No module named 'app.db'"

Solution:
1. Check you're in the right directory
2. Run from project root: python scripts/migrate_reminder_db.py
3. Check PYTHONPATH includes project root
```

### Issue: Import errors when starting app
```
❌ Error: "ModuleNotFoundError: No module named 'apscheduler'"

Solution:
1. Install all dependencies: pip install -r REMINDER_REQUIREMENTS.txt
2. Verify virtual environment is activated
3. Check: pip list | grep apscheduler
```

### Issue: Scheduler doesn't start
```
❌ App starts but scheduler not running

Solution:
1. Check logs for startup errors
2. Verify reminder_scheduler.py has no syntax errors
3. Check FastAPI startup events are firing
4. Verify scheduler.start() is being called
```

### Issue: No reminders being sent at scheduled time
```
❌ Expected reminders at 4:00 PM but nothing happens

Solution:
1. Check system time is correct
2. Verify appointments exist for tomorrow
3. Verify patients have phone numbers
4. Check Retell API key is valid
5. Manually trigger: python scripts/appointment_reminder.py
6. Check logs: tail -f logs/reminder.log
```

### Issue: IVR endpoints not found
```
❌ 404 Not Found: /reminder/ivr

Solution:
1. Verify app/main.py includes: app.include_router(reminder_router)
2. Check reminder_ivr.py imports correctly
3. Restart FastAPI app
4. Check /docs endpoint for registered routes
```

---

## 📊 Monitoring Commands

### View Recent Reminders
```bash
mysql -u root -p dentaldb -e "
SELECT 
  r.reminder_id,
  r.appointment_id,
  a.patient_id,
  p.patient_name,
  r.sent_at,
  r.status,
  r.patient_response
FROM reminder_logs r
JOIN appointments a ON r.appointment_id = a.appointment_id
JOIN patients p ON a.patient_id = p.patient_id
ORDER BY r.sent_at DESC
LIMIT 20;"
```

### View Confirmation Rate
```bash
mysql -u root -p dentaldb -e "
SELECT 
  COUNT(*) as total_reminders,
  SUM(CASE WHEN patient_response = '1' THEN 1 ELSE 0 END) as confirmed,
  SUM(CASE WHEN patient_response = '2' THEN 1 ELSE 0 END) as reschedule_requests,
  SUM(CASE WHEN patient_response = '3' THEN 1 ELSE 0 END) as cancellations,
  ROUND(SUM(CASE WHEN patient_response = '1' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as confirmation_rate_percent
FROM reminder_logs
WHERE DATE(sent_at) >= DATE_SUB(NOW(), INTERVAL 7 DAY);"
```

### View Failed Reminders
```bash
mysql -u root -p dentaldb -e "
SELECT 
  r.reminder_id,
  a.appointment_id,
  p.patient_name,
  r.phone_number,
  r.status,
  r.sent_at,
  r.notes
FROM reminder_logs r
JOIN appointments a ON r.appointment_id = a.appointment_id
JOIN patients p ON a.patient_id = p.patient_id
WHERE r.status = 'failed'
ORDER BY r.sent_at DESC;"
```

### Check Scheduler Status
```bash
python -c "
from app.services.reminder_scheduler import get_scheduler
scheduler = get_scheduler()
if scheduler:
    for job in scheduler.get_jobs():
        print(f'Job: {job.name} ({job.id})')
        print(f'Next run: {job.next_run_time}')
        print(f'Trigger: {job.trigger}')
else:
    print('Scheduler not running')
"
```

---

## 🚀 Post-Deployment

### First Week Monitoring
- [ ] Day 1: Check logs for any errors
- [ ] Day 2: Verify reminders sent at scheduled time
- [ ] Day 3: Check confirmation rate
- [ ] Day 4: Verify patient responses logged correctly
- [ ] Day 5: Check for any failed reminders
- [ ] Day 6-7: Monitor for issues, gather feedback

### Ongoing Maintenance
- [ ] Weekly: Check failed reminder rate
- [ ] Weekly: Review confirmation/cancellation rates
- [ ] Monthly: Archive old reminder logs (optional)
- [ ] Monthly: Review performance metrics
- [ ] Quarterly: Update contact procedures if needed

### Performance Optimization
- [ ] If slow, add database indexes
- [ ] If too many calls at once, adjust throttling
- [ ] If high failure rate, review API limits
- [ ] Monitor system resources (CPU, memory)

---

## 🎯 Success Criteria

✅ **System is working correctly when:**

1. ✓ Reminders send automatically at configured time
2. ✓ Patients receive calls with correct information
3. ✓ Patient responses (1/2/3) are recorded correctly
4. ✓ Appointment statuses update based on response
5. ✓ All activity is logged in reminder_logs table
6. ✓ No errors in application logs
7. ✓ Confirmation rate is >80% (industry standard)
8. ✓ Failed reminder rate is <5%
9. ✓ IVR responses are clear and helpful
10. ✓ Appointments are never duplicated or lost

---

## 📞 Support & Escalation

### Common Issues Quick Fix

| Issue | Quick Fix |
|-------|-----------|
| No reminders sent | Check appointments exist for tomorrow |
| API errors | Verify API keys in .env |
| Database errors | Run migration script again |
| Scheduler not running | Restart FastAPI app |
| IVR not working | Check Twilio configuration |

### Escalation Path
1. Check logs first
2. Run test suite: `python scripts/test_reminder_system.py`
3. Manual test: `python scripts/appointment_reminder.py`
4. Review REMINDER_SYSTEM_README.md
5. Check database directly
6. Contact Retell.ai support if API issue
7. Contact database admin if SQL issue

---

**Deployment Complete! Your reminder system is now live.** 🎉
