#!/usr/bin/env python
"""Insert test patient and appointment data"""

import sys
sys.path.append('.')

from app.db.connection import get_db
from datetime import datetime, timedelta

try:
    db = get_db()
    cursor = db.cursor()
    
    print("🔍 Checking tables...")
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    print(f"Tables found: {[t[0] for t in tables]}")
    
    # Check if patients table exists
    cursor.execute("SHOW TABLES LIKE 'patients'")
    if not cursor.fetchone():
        print("\n❌ patients table doesn't exist. Creating it...")
        cursor.execute("""
            CREATE TABLE patients (
                patient_id INT AUTO_INCREMENT PRIMARY KEY,
                patient_name VARCHAR(255),
                phone_number VARCHAR(20),
                email VARCHAR(255),
                date_of_birth DATE
            )
        """)
        db.commit()
        print("✅ patients table created")
    
    # Insert patient
    print("\n📝 Inserting patient 'Shreya'...")
    cursor.execute(
        'INSERT INTO patients (patient_name, phone_number, email, date_of_birth) VALUES (%s, %s, %s, %s)',
        ('Shreya', '+18317282403', 'shreya@example.com', '1990-01-01')
    )
    db.commit()
    patient_id = cursor.lastrowid
    print(f"✅ Patient inserted with ID: {patient_id}")
    
    # Insert appointment for tomorrow
    print("\n📅 Inserting appointment for tomorrow...")
    tomorrow = (datetime.now() + timedelta(days=1)).date()
    cursor.execute(
        'INSERT INTO appointments (patient_id, appointment_date, appointment_time, service_type, status) VALUES (%s, %s, %s, %s, %s)',
        (patient_id, tomorrow, '10:00:00', 'Dental Cleaning', 'scheduled')
    )
    db.commit()
    print(f"✅ Appointment inserted for {tomorrow}")
    
    # Verify
    print("\n✔️ Verifying data...")
    cursor.execute('SELECT * FROM appointments WHERE patient_id = %s', (patient_id,))
    result = cursor.fetchone()
    if result:
        print(f"✅ Success! Appointment created:")
        print(f"   ID: {result[0]}")
        print(f"   Patient ID: {result[1]}")
        print(f"   Date: {result[3]}")
        print(f"   Time: {result[4]}")
        print(f"   Service: {result[5]}")
        print(f"   Status: {result[6]}")
    
    cursor.close()
    db.close()
    print("\n🎉 Test data ready! You can now run the reminder system.")
    
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
