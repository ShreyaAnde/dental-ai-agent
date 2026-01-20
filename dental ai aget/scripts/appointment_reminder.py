"""
Patient Reminder System - Main Script
Demonstrates automated reminder functionality for dental appointments
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime
from app.services.reminder import send_all_reminders, get_appointments_for_tomorrow
from app.services.reminder_scheduler import start_reminder_scheduler, stop_reminder_scheduler
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def show_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("APPOINTMENT REMINDER SYSTEM")
    print("="*50)
    print("\n1. Send reminders now (manual trigger)")
    print("2. View appointments scheduled for tomorrow")
    print("3. Start automatic reminder scheduler")
    print("4. Stop automatic reminder scheduler")
    print("5. Exit")
    print("\n" + "="*50)


def option_1_send_now():
    """Manually send all reminders"""
    print("\n🔔 Sending reminders to all patients with appointments tomorrow...\n")
    result = send_all_reminders()
    
    print(f"✅ Status: {result['status']}")
    print(f"📱 Reminders Sent: {result['reminders_sent']}")
    print(f"❌ Reminders Failed: {result['reminders_failed']}")
    print(f"📅 Total Appointments: {result['total_appointments']}")


def option_2_view_appointments():
    """View tomorrow's appointments"""
    print("\n📅 Appointments scheduled for tomorrow:\n")
    
    appointments = get_appointments_for_tomorrow()
    
    if not appointments:
        print("No appointments found for tomorrow.")
        return
    
    for i, appt in enumerate(appointments, 1):
        print(f"\n{i}. Patient: {appt['patient_name']}")
        print(f"   Phone: {appt['phone_number']}")
        print(f"   Time: {appt['appointment_time']}")
        print(f"   Service: {appt['service_type']}")
        print(f"   Status: {appt['status']}")
        print("-" * 40)


def option_3_start_scheduler():
    """Start the automatic reminder scheduler"""
    print("\n⏰ Starting automatic reminder scheduler...\n")
    
    scheduler = start_reminder_scheduler()
    
    if scheduler:
        print("✅ Scheduler started successfully!")
        print("📋 Reminders will be sent daily at 4:00 PM")
        print("📍 For appointments scheduled the next day")
    else:
        print("❌ Failed to start scheduler")


def option_4_stop_scheduler():
    """Stop the automatic reminder scheduler"""
    print("\n⏹️  Stopping automatic reminder scheduler...\n")
    
    stop_reminder_scheduler()
    print("✅ Scheduler stopped")


def main():
    """Main function"""
    print("\n" + "="*50)
    print("DENTAL CLINIC - APPOINTMENT REMINDER SYSTEM")
    print("="*50)
    print("\nWelcome! This system sends automated reminders to")
    print("patients one day before their scheduled appointments.")
    print("\nPatients can confirm, reschedule, or cancel via IVR.")
    
    while True:
        show_menu()
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            option_1_send_now()
        elif choice == "2":
            option_2_view_appointments()
        elif choice == "3":
            option_3_start_scheduler()
        elif choice == "4":
            option_4_stop_scheduler()
        elif choice == "5":
            print("\n👋 Exiting... Goodbye!\n")
            break
        else:
            print("\n❌ Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 System interrupted by user. Goodbye!\n")
        stop_reminder_scheduler()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        stop_reminder_scheduler()
        sys.exit(1)
