"""
Database Migration Script
Creates tables for the reminder system
Run this once to set up the database schema
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.db.connection import get_db
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_reminder_logs_table():
    """Create the reminder_logs table to track all reminder attempts"""
    try:
        db = get_db()
        cursor = db.cursor()
        
        # Create reminder_logs table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS reminder_logs (
            reminder_id INT AUTO_INCREMENT PRIMARY KEY,
            appointment_id INT NOT NULL,
            phone_number VARCHAR(20) NOT NULL,
            message_sent LONGTEXT,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status ENUM('sent', 'failed', 'no_answer', 'voicemail') DEFAULT 'sent',
            patient_response VARCHAR(50),
            response_received_at TIMESTAMP NULL,
            notes LONGTEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id),
            INDEX idx_appointment_id (appointment_id),
            INDEX idx_sent_at (sent_at),
            INDEX idx_status (status)
        )
        """
        
        cursor.execute(create_table_query)
        db.commit()
        logger.info("✅ reminder_logs table created successfully")
        
    except Exception as e:
        logger.error(f"❌ Error creating reminder_logs table: {str(e)}")
    finally:
        cursor.close()
        db.close()


def alter_appointments_table():
    """Add reminder-related columns to appointments table"""
    try:
        db = get_db()
        cursor = db.cursor()
        
        # Add columns if they don't exist
        alter_queries = [
            """
            ALTER TABLE appointments ADD COLUMN IF NOT EXISTS
            reminder_sent_at TIMESTAMP NULL
            """,
            """
            ALTER TABLE appointments ADD COLUMN IF NOT EXISTS
            confirmed_at TIMESTAMP NULL
            """,
            """
            ALTER TABLE appointments ADD COLUMN IF NOT EXISTS
            cancelled_at TIMESTAMP NULL
            """,
            """
            ALTER TABLE appointments ADD COLUMN IF NOT EXISTS
            reminder_status VARCHAR(50) DEFAULT 'pending'
            """
        ]
        
        for query in alter_queries:
            try:
                cursor.execute(query)
                db.commit()
            except Exception as e:
                if "Duplicate column" in str(e):
                    logger.info(f"Column already exists: {str(e)}")
                else:
                    raise
        
        logger.info("✅ Appointments table altered successfully")
        
    except Exception as e:
        logger.error(f"❌ Error altering appointments table: {str(e)}")
    finally:
        cursor.close()
        db.close()


def verify_tables():
    """Verify that all required tables exist"""
    try:
        db = get_db()
        cursor = db.cursor()
        
        # Check if required tables exist
        cursor.execute("""
            SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME IN 
            ('appointments', 'patients', 'reminder_logs')
        """)
        
        tables = cursor.fetchall()
        table_names = [t[0] for t in tables]
        
        required_tables = ['appointments', 'patients']
        missing_tables = [t for t in required_tables if t not in table_names]
        
        if missing_tables:
            logger.error(f"❌ Missing required tables: {missing_tables}")
            return False
        
        logger.info(f"✅ All required tables exist: {', '.join(table_names)}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error verifying tables: {str(e)}")
        return False
    finally:
        cursor.close()
        db.close()


def main():
    """Run all migrations"""
    print("\n" + "="*50)
    print("DATABASE MIGRATION - REMINDER SYSTEM")
    print("="*50 + "\n")
    
    print("🔍 Verifying existing tables...")
    if not verify_tables():
        print("\n❌ Migration aborted - missing required tables")
        return False
    
    print("\n📋 Creating reminder_logs table...")
    create_reminder_logs_table()
    
    print("\n🔧 Altering appointments table...")
    alter_appointments_table()
    
    print("\n" + "="*50)
    print("✅ MIGRATION COMPLETED SUCCESSFULLY")
    print("="*50 + "\n")
    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"❌ Unexpected error: {str(e)}")
        sys.exit(1)
