#!/usr/bin/env python
"""Fix appointments table schema"""

import sys
sys.path.append('.')

from app.db.connection import get_db

try:
    db = get_db()
    cursor = db.cursor()
    
    print("🔍 Checking appointments table structure...")
    cursor.execute("DESCRIBE appointments")
    columns = cursor.fetchall()
    print("\nCurrent columns:")
    for col in columns:
        print(f"  - {col[0]}: {col[1]}")
    
    # Get existing column names
    existing_cols = [col[0] for col in columns]
    
    # Add missing columns
    if 'patient_id' not in existing_cols:
        print("\n➕ Adding patient_id column...")
        cursor.execute("ALTER TABLE appointments ADD COLUMN patient_id INT")
        db.commit()
        print("✅ patient_id added")
    
    if 'appointment_date' not in existing_cols:
        print("➕ Adding appointment_date column...")
        cursor.execute("ALTER TABLE appointments ADD COLUMN appointment_date DATE")
        db.commit()
        print("✅ appointment_date added")
    
    if 'appointment_time' not in existing_cols:
        print("➕ Adding appointment_time column...")
        cursor.execute("ALTER TABLE appointments ADD COLUMN appointment_time TIME")
        db.commit()
        print("✅ appointment_time added")
    
    if 'service_type' not in existing_cols:
        print("➕ Adding service_type column...")
        cursor.execute("ALTER TABLE appointments ADD COLUMN service_type VARCHAR(255)")
        db.commit()
        print("✅ service_type added")
    
    if 'status' not in existing_cols:
        print("➕ Adding status column...")
        cursor.execute("ALTER TABLE appointments ADD COLUMN status VARCHAR(50) DEFAULT 'scheduled'")
        db.commit()
        print("✅ status added")
    
    print("\n✅ All columns added successfully!")
    
    cursor.close()
    db.close()
    
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
