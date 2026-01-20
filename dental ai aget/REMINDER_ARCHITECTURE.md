# Appointment Reminder System - Architecture & Flow Diagrams

## 1. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    DENTAL CLINIC AI SYSTEM                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              FastAPI Application (main.py)               │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │                                                            │  │
│  │  ┌────────────────┐  ┌────────────────┐  ┌────────────┐  │  │
│  │  │  Reminder IVR  │  │   Scheduler    │  │   Voice    │  │  │
│  │  │                │  │                │  │   Routes   │  │  │
│  │  │ /reminder/ivr  │  │  Background    │  │            │  │  │
│  │  │ /reminder/status  │  Process       │  │  /voice    │  │  │
│  │  └────────┬────────┘  └────────┬───────┘  └────────┬──┘  │  │
│  │           │                    │                   │      │  │
│  └───────────┼────────────────────┼───────────────────┼──────┘  │
│              │                    │                   │         │
│        ┌─────▼──────────┐  ┌──────▼──────────┐ ┌────▼────────┐ │
│        │  reminder.py   │  │reminder_sched.. │ │  LLM Agent  │ │
│        │                │  │                 │ │             │ │
│        │ • Get appts    │  │ • APScheduler   │ │ • Tools     │ │
│        │ • Send calls   │  │ • CronTrigger   │ │ • Responses │ │
│        │ • Log results  │  │ • Run daily     │ │             │ │
│        │ • Process IVR  │  │                 │ │             │ │
│        └─────┬──────────┘  └──────┬──────────┘ └────┬────────┘ │
│              │                    │                 │           │
└──────────────┼────────────────────┼─────────────────┼───────────┘
               │                    │                 │
        ┌──────▼────────────────────▼─────────────────▼──────────┐
        │         External Services & Database                    │
        ├────────────────────────────────────────────────────────┤
        │                                                          │
        │  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐  │
        │  │ Retell.ai    │  │   MySQL DB   │  │  Twilio     │  │
        │  │              │  │              │  │             │  │
        │  │ • Make calls │  │ • Appointments  │ │ • IVR       │  │
        │  │ • Play msgs  │  │ • Patients   │  │ • DTMF      │  │
        │  │              │  │ • Reminder   │  │ • Speech    │  │
        │  │              │  │   logs       │  │             │  │
        │  └──────────────┘  └──────────────┘  └─────────────┘  │
        │                                                          │
        └────────────────────────────────────────────────────────┘
```

---

## 2. Daily Reminder Workflow

```
TIME: 4:00 PM Daily
│
├─ APScheduler triggers send_all_reminders()
│
├─ Query Database:
│  └─ SELECT appointments WHERE DATE(appointment_date) = TOMORROW
│     └─ Get: patient_name, phone_number, appointment_time, service_type
│
├─ For Each Patient:
│  │
│  ├─ Create reminder message:
│  │  "Hello [Name], appointment tomorrow at [TIME] for [SERVICE]
│  │   Press 1 to confirm, Press 2 to reschedule, Press 3 to cancel"
│  │
│  ├─ Call Retell.ai API:
│  │  outbound_call(phone, message)
│  │
│  ├─ Log reminder attempt:
│  │  INSERT reminder_logs (appointment_id, phone, message, status='sent')
│  │
│  └─ Wait for patient response (IVR)
│
├─ Patient Interaction:
│  │
│  ├─ Call received
│  ├─ Message played
│  ├─ Patient presses:
│  │
│  ├─ IF Press 1 (Confirm):
│  │  └─ UPDATE appointments SET status='confirmed', confirmed_at=NOW()
│  │  └─ Say: "Thank you! See you tomorrow!"
│  │
│  ├─ IF Press 2 (Reschedule):
│  │  └─ UPDATE appointments SET status='reschedule_requested'
│  │  └─ Say: "Please call us to reschedule"
│  │
│  └─ IF Press 3 (Cancel):
│     └─ UPDATE appointments SET status='cancelled', cancelled_at=NOW()
│     └─ Say: "Appointment cancelled"
│
└─ Process Complete
   └─ Summary: "Sent 5 reminders, 3 confirmed, 1 reschedule, 1 no answer"
```

---

## 3. Request/Response Flow for IVR

```
INCOMING CALL
│
├─ POST /reminder/ivr
│  └─ Parameters: appointment_id, digit (1/2/3), user_speech
│
├─ First Call (no digit/speech):
│  ├─ Query appointment details
│  ├─ Generate message with patient name, time, service
│  ├─ Create Gather (wait for DTMF or speech)
│  └─ Response: VoiceResponse with gather
│
├─ Patient Input (digit or speech):
│  │
│  ├─ IF digit == 1:
│  │  ├─ Call process_reminder_response(appointment_id, 1)
│  │  ├─ UPDATE appointments SET status='confirmed'
│  │  ├─ INSERT INTO reminder_logs (patient_response='1')
│  │  └─ Say: Confirmation message
│  │
│  ├─ IF digit == 2:
│  │  ├─ Call process_reminder_response(appointment_id, 2)
│  │  ├─ UPDATE appointments SET status='reschedule_requested'
│  │  ├─ INSERT INTO reminder_logs (patient_response='2')
│  │  └─ Say: Reschedule message
│  │
│  ├─ IF digit == 3:
│  │  ├─ Call process_reminder_response(appointment_id, 3)
│  │  ├─ UPDATE appointments SET status='cancelled'
│  │  ├─ INSERT INTO reminder_logs (patient_response='3')
│  │  └─ Say: Cancellation message
│  │
│  └─ ELSE (invalid input):
│     ├─ Re-prompt: "I didn't understand. Press 1, 2, or 3"
│     └─ Create new Gather
│
└─ End call
   └─ Log completed in database
```

---

## 4. Database Schema Relationships

```
┌─────────────────────┐         ┌──────────────────────┐
│   appointments      │         │     patients         │
├─────────────────────┤         ├──────────────────────┤
│ appointment_id (PK) │◄────┐   │ patient_id (PK)      │
│ patient_id (FK)     ├─────┼──►│ patient_name         │
│ appointment_date    │     │   │ phone_number         │
│ appointment_time    │     │   │ email                │
│ service_type        │     │   │ date_of_birth        │
│ status              │     │   │                      │
│ confirmed_at        │     │   │                      │
│ cancelled_at        │     │   │                      │
│ reminder_status     │     │   │                      │
│ reminder_sent_at    │     │   │                      │
└─────────────────────┘     │   └──────────────────────┘
        ▲                   │
        │                   │
        │                   │
        └─ appointment_id ──┘
                    │
        ┌───────────▼──────────────┐
        │   reminder_logs          │
        ├──────────────────────────┤
        │ reminder_id (PK)         │
        │ appointment_id (FK)      │
        │ phone_number             │
        │ message_sent             │
        │ sent_at                  │
        │ status (sent/failed)     │
        │ patient_response (1/2/3) │
        │ response_received_at     │
        │ notes                    │
        │ created_at               │
        └──────────────────────────┘
```

---

## 5. System Startup & Shutdown

```
APPLICATION STARTUP
│
├─ FastAPI app initializes
├─ Startup events triggered:
│  ├─ start_reminder_scheduler()
│  │  ├─ Create BackgroundScheduler instance
│  │  ├─ Add job: send_all_reminders()
│  │  ├─ Set trigger: CronTrigger(hour=16, minute=0) [4:00 PM daily]
│  │  ├─ scheduler.start()
│  │  └─ Logger: "Reminder scheduler started"
│  │
│  └─ Register reminder routes:
│     ├─ POST /reminder/ivr
│     ├─ GET /reminder/status/{appointment_id}
│     └─ And other routes...
│
└─ App running ✓
   └─ Scheduler active in background


APPLICATION SHUTDOWN
│
├─ Shutdown events triggered:
│  └─ stop_reminder_scheduler()
│     ├─ scheduler.shutdown()
│     ├─ Set scheduler = None
│     └─ Logger: "Reminder scheduler stopped"
│
└─ App stopped ✓
```

---

## 6. Error Handling Flow

```
REMINDER SENDING
│
├─ Get appointments for tomorrow
│  ├─ ✓ Success → Continue
│  └─ ✗ Error → Log error, return 0 reminders
│
├─ For each appointment:
│  │
│  ├─ Validate phone number
│  │  ├─ ✓ Valid → Continue
│  │  └─ ✗ Invalid → Log error, skip this patient
│  │
│  ├─ Call Retell API
│  │  ├─ ✓ Call successful → Log as 'sent'
│  │  ├─ ✗ API error → Log error, mark as 'failed'
│  │  ├─ ✗ Network error → Log error, mark as 'failed'
│  │  └─ ✗ Invalid API key → Log error, alert admin
│  │
│  └─ Log reminder attempt
│     ├─ ✓ Logged → reminders_sent += 1
│     └─ ✗ DB error → reminders_failed += 1
│
└─ Return summary:
   {
     "status": "success",
     "reminders_sent": 5,
     "reminders_failed": 0,
     "total_appointments": 5
   }
```

---

## 7. Appointment Status Lifecycle

```
                    Appointment Created
                            │
                            ▼
                    ┌───────────────┐
                    │  'scheduled'  │◄─── Initial status
                    └───────────────┘
                            │
                   Reminder sent 1 day before
                            │
                    ┌───────▼────────┐
                    │  Awaiting IVR   │
                    │   Response      │
                    └───────┬─────────┘
                            │
           ┌────────────────┼────────────────┐
           │                │                │
        Press 1          Press 2          Press 3
           │                │                │
           ▼                ▼                ▼
    ┌────────────┐  ┌──────────────┐  ┌───────────┐
    │'confirmed' │  │'reschedule_  │  │'cancelled'│
    │            │  │ requested'   │  │           │
    │confirmed_at│  │(needs action)│  │cancelled_ │
    │= NOW()     │  │              │  │ at=NOW() │
    └────────────┘  └──────────────┘  └───────────┘
           │                │                │
           ▼                ▼                ▼
       Completed       Manual action     Completed
                       by staff
```

---

## 8. Data Flow - End to End

```
TIMELINE OF A COMPLETE REMINDER

Day 0 (Appointment scheduled)
│
├─ INSERT INTO appointments (patient_id, date, time, service, status='scheduled')
├─ Patient record in database with phone number
└─ System ready to send reminder

Day 1 @ 4:00 PM (Reminder sending time)
│
├─ APScheduler triggers send_all_reminders()
├─ Query: appointments WHERE date = TOMORROW AND status = 'scheduled'
├─ Result: Patient "John Doe" +1234567890, appointment at 10:00 AM
│
├─ Call Retell API:
│  └─ outbound_call("+1234567890", "Hello John...")
│
├─ Log attempt:
│  └─ INSERT reminder_logs (appointment_id=123, status='sent', sent_at=NOW())
│
└─ Waiting for patient response...

Day 1 @ 4:15 PM (Patient receives and responds)
│
├─ Patient receives call
├─ Hears message with options
├─ Presses 1 (Confirm)
│
├─ IVR handler processes:
│  ├─ POST /reminder/ivr (appointment_id=123, digit=1)
│  ├─ UPDATE appointments SET status='confirmed', confirmed_at=NOW()
│  ├─ UPDATE reminder_logs SET patient_response='1', response_received_at=NOW()
│  └─ Say confirmation message
│
└─ Call ends

Day 2 @ 10:00 AM (Appointment time)
│
├─ Patient arrives (or doesn't)
├─ Appointment status still = 'confirmed'
├─ Clinic has reminder history showing:
│  ├─ Reminder sent at: 2024-01-18 16:00
│  ├─ Response received at: 2024-01-18 16:15
│  ├─ Patient confirmed: Yes
│  └─ Phone: +1234567890
│
└─ Complete record in database for follow-up
```

---

## 9. Key Integration Points

```
┌──────────────────────────────────────────────────┐
│        Your Existing System Components           │
├──────────────────────────────────────────────────┤
│                                                   │
│  FastAPI ◄──────────────┐                       │
│    │                    │                        │
│    ├─ Existing routes   │  REMINDER SYSTEM      │
│    │  (agent, voice)    │  (NEW)                │
│    │                    │                        │
│    └─ NEW routes:       │                       │
│       • /reminder/ivr   ├─► reminder.py         │
│       • /reminder/status├─► reminder_ivr.py    │
│                         └─► reminder_sched.py  │
│                                                   │
│  Database (MySQL)                               │
│    │                                             │
│    ├─ Existing tables:                          │
│    │  • patients                                 │
│    │  • appointments                             │
│    │                                             │
│    └─ NEW table:                                │
│       • reminder_logs                           │
│       • NEW columns in appointments             │
│                                                   │
│  Retell.ai API (existing)                       │
│    │                                             │
│    └─ Used by reminder system to:               │
│       • Make outbound calls                      │
│       • Play reminder messages                  │
│                                                   │
│  LLM Agent (existing)                           │
│    │                                             │
│    └─ Can optionally use reminder tools:        │
│       • trigger_appointment_reminders()         │
│       • get_tomorrow_appointments()             │
│                                                   │
└──────────────────────────────────────────────────┘
```

---

## 10. Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│              PRODUCTION DEPLOYMENT                      │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌───────────────────────────────────────────────────┐  │
│  │  FastAPI Application Server (Uvicorn)            │  │
│  │  ├─ Main routes: /voice, /reminder/ivr          │  │
│  │  ├─ Status: /reminder/status/{id}               │  │
│  │  └─ Admin: /admin/send-reminders-now            │  │
│  └───────────────────────────────────────────────────┘  │
│                     │                                    │
│           ┌─────────▼────────────┐                      │
│           │  APScheduler         │                      │
│           │  (Background Thread) │                      │
│           │  ├─ Daily @ 4:00 PM │                      │
│           │  └─ Send reminders  │                      │
│           └─────────────────────┘                      │
│                     │                                    │
│        ┌────────────┼────────────┐                      │
│        │            │            │                      │
│        ▼            ▼            ▼                      │
│    MySQL DB    Retell.ai      Twilio                   │
│    (Internal)  (API)          (IVR)                    │
│                                                          │
│  Monitor: Logs, Metrics, Alerts                        │
│  Backup: Daily DB backups                              │
│  Scale: Can handle multiple concurrent calls           │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

**These diagrams should help visualize how the entire system works together!**
