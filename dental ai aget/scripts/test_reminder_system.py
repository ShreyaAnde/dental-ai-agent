"""
Testing Script for Appointment Reminder System
Tests all major functionality of the reminder system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime, timedelta
from app.db.connection import get_db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_database_connection():
    """Test database connection"""
    print("\n" + "="*50)
    print("TEST 1: Database Connection")
    print("="*50)
    
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✅ Database Connection Successful")
        print(f"   MySQL Version: {version[0]}")
        cursor.close()
        db.close()
        return True
    except Exception as e:
        print(f"❌ Database Connection Failed: {str(e)}")
        return False


def test_tables_exist():
    """Test if required tables exist"""
    print("\n" + "="*50)
    print("TEST 2: Required Tables")
    print("="*50)
    
    try:
        db = get_db()
        cursor = db.cursor()
        
        tables_to_check = ['appointments', 'patients', 'reminder_logs']
        
        for table_name in tables_to_check:
            cursor.execute(f"""
                SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = '{table_name}'
            """)
            exists = cursor.fetchone()[0]
            
            if exists:
                # Get row count
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"✅ Table '{table_name}' exists ({count} rows)")
            else:
                print(f"❌ Table '{table_name}' NOT found")
        
        cursor.close()
        db.close()
        return True
    except Exception as e:
        print(f"❌ Error checking tables: {str(e)}")
        return False


def test_appointments_for_tomorrow():
    """Test fetching appointments for tomorrow"""
    print("\n" + "="*50)
    print("TEST 3: Fetch Tomorrow's Appointments")
    print("="*50)
    
    try:
        from app.services.reminder import get_appointments_for_tomorrow
        
        appointments = get_appointments_for_tomorrow()
        
        if appointments:
            print(f"✅ Found {len(appointments)} appointment(s) for tomorrow:")
            for appt in appointments:
                print(f"   - {appt['patient_name']} at {appt['appointment_time']}")
        else:
            print("ℹ️  No appointments found for tomorrow")
        
        return True
    except Exception as e:
        print(f"❌ Error fetching appointments: {str(e)}")
        return False


def test_api_keys():
    """Test if API keys are configured"""
    print("\n" + "="*50)
    print("TEST 4: API Configuration")
    print("="*50)
    
    try:
        from app.config import settings
        
        # Check for critical environment variables
        env_vars = {
            'RETELL_API_KEY': getattr(settings, 'RETELL_API_KEY', None),
            'TWILIO_ACCOUNT_SID': getattr(settings, 'TWILIO_ACCOUNT_SID', None),
            'TWILIO_AUTH_TOKEN': getattr(settings, 'TWILIO_AUTH_TOKEN', None),
            'TWILIO_PHONE_NUMBER': getattr(settings, 'TWILIO_PHONE_NUMBER', None),
        }
        
        all_configured = True
        for key, value in env_vars.items():
            if value:
                masked = value[:5] + '*' * (len(value) - 10) + value[-5:] if len(value) > 10 else '***'
                print(f"✅ {key}: {masked}")
            else:
                print(f"⚠️  {key}: NOT configured")
                all_configured = False
        
        if all_configured:
            print("\n✅ All API keys configured")
            return True
        else:
            print("\n⚠️  Some API keys missing (may not need all for testing)")
            return False
    except Exception as e:
        print(f"⚠️  Error checking API config: {str(e)}")
        return False


def test_scheduler_creation():
    """Test if scheduler can be created"""
    print("\n" + "="*50)
    print("TEST 5: Scheduler Creation")
    print("="*50)
    
    try:
        from app.services.reminder_scheduler import start_reminder_scheduler, stop_reminder_scheduler
        
        scheduler = start_reminder_scheduler()
        
        if scheduler:
            print("✅ Scheduler created successfully")
            print("   Jobs scheduled:")
            for job in scheduler.get_jobs():
                print(f"   - {job.name} (ID: {job.id})")
            
            # Stop the scheduler after testing
            stop_reminder_scheduler()
            print("✅ Scheduler stopped")
            return True
        else:
            print("❌ Failed to create scheduler")
            return False
    except Exception as e:
        print(f"❌ Error with scheduler: {str(e)}")
        return False


def test_reminder_functions():
    """Test reminder function imports"""
    print("\n" + "="*50)
    print("TEST 6: Reminder Functions")
    print("="*50)
    
    try:
        from app.services.reminder import (
            get_appointments_for_tomorrow,
            send_reminder_call,
            process_reminder_response,
            log_reminder_attempt
        )
        
        print("✅ get_appointments_for_tomorrow - OK")
        print("✅ send_reminder_call - OK")
        print("✅ process_reminder_response - OK")
        print("✅ log_reminder_attempt - OK")
        print("\n✅ All reminder functions imported successfully")
        return True
    except Exception as e:
        print(f"❌ Error importing reminder functions: {str(e)}")
        return False


def test_ivr_endpoints():
    """Test IVR endpoint imports"""
    print("\n" + "="*50)
    print("TEST 7: IVR Endpoints")
    print("="*50)
    
    try:
        from app.services.reminder_ivr import (
            router,
            get_appointment_details,
            reminder_ivr,
            get_reminder_status
        )
        
        print("✅ router - OK")
        print("✅ get_appointment_details - OK")
        print("✅ reminder_ivr - OK")
        print("✅ get_reminder_status - OK")
        print("\n✅ All IVR endpoints imported successfully")
        return True
    except Exception as e:
        print(f"❌ Error importing IVR endpoints: {str(e)}")
        return False


def test_fastapi_integration():
    """Test FastAPI integration"""
    print("\n" + "="*50)
    print("TEST 8: FastAPI Integration")
    print("="*50)
    
    try:
        from app.main import app
        
        # Check if reminder routes are registered
        routes = [route.path for route in app.routes]
        
        reminder_routes = [r for r in routes if 'reminder' in r]
        
        if reminder_routes:
            print(f"✅ Found {len(reminder_routes)} reminder route(s):")
            for route in reminder_routes:
                print(f"   - {route}")
            return True
        else:
            print("⚠️  No reminder routes found in FastAPI app")
            return False
    except Exception as e:
        print(f"❌ Error checking FastAPI integration: {str(e)}")
        return False


def run_all_tests():
    """Run all tests and summarize results"""
    print("\n" + "="*60)
    print("APPOINTMENT REMINDER SYSTEM - TEST SUITE")
    print("="*60)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Required Tables", test_tables_exist),
        ("Tomorrow's Appointments", test_appointments_for_tomorrow),
        ("API Configuration", test_api_keys),
        ("Scheduler Creation", test_scheduler_creation),
        ("Reminder Functions", test_reminder_functions),
        ("IVR Endpoints", test_ivr_endpoints),
        ("FastAPI Integration", test_fastapi_integration),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ EXCEPTION in {test_name}: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    failed = len(results) - passed
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "="*60)
    print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    print("="*60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Test suite failed: {str(e)}")
        sys.exit(1)
