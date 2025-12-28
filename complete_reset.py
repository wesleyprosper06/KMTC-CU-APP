# complete_reset.py
import sqlite3
import os
import hashlib

print("🔄 COMPLETE DATABASE RESET")
print("="*50)

# Delete old database
if os.path.exists('kmtc_cu.db'):
    os.remove('kmtc_cu.db')
    print("✅ Old database deleted")

# Create new database
conn = sqlite3.connect('kmtc_cu.db')
cursor = conn.cursor()

print("\n📦 Creating tables...")

# Users table
cursor.execute('''
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        registration_number TEXT UNIQUE NOT NULL,
        course TEXT,
        year_of_study INTEGER,
        phone TEXT,
        role TEXT DEFAULT 'member',
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Members table
cursor.execute('''
    CREATE TABLE members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        date_joined DATE DEFAULT CURRENT_DATE,
        status TEXT DEFAULT 'active',
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
''')

# Events table
cursor.execute('''
    CREATE TABLE events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        event_type TEXT NOT NULL,
        event_date DATE NOT NULL,
        start_time TIME NOT NULL,
        end_time TIME,
        venue TEXT NOT NULL,
        description TEXT,
        speaker TEXT,
        created_by INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (created_by) REFERENCES users(id)
    )
''')

# Attendance table
cursor.execute('''
    CREATE TABLE attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id INTEGER NOT NULL,
        event_id INTEGER,
        event_title TEXT,
        attendance_date DATE NOT NULL,
        status TEXT DEFAULT 'present',
        recorded_by INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (member_id) REFERENCES users(id),
        FOREIGN KEY (event_id) REFERENCES events(id)
    )
''')

# Prayer requests table
cursor.execute('''
    CREATE TABLE prayer_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        request_text TEXT NOT NULL,
        category TEXT DEFAULT 'personal',
        urgency TEXT DEFAULT 'normal',
        anonymous BOOLEAN DEFAULT 0,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
''')

# Resources table
cursor.execute('''
    CREATE TABLE resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        resource_type TEXT NOT NULL,
        description TEXT,
        file_path TEXT NOT NULL,
        file_name TEXT NOT NULL,
        uploaded_by INTEGER NOT NULL,
        downloads INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (uploaded_by) REFERENCES users(id)
    )
''')

print("✅ Tables created")

# Create admin user - CHOOSE ONE PASSWORD:
admin_password = "admin123"  # Change to "admin" if you prefer
admin_hash = hashlib.sha256(admin_password.encode()).hexdigest()

cursor.execute('''
    INSERT INTO users (username, email, password_hash, full_name, registration_number, role)
    VALUES (?, ?, ?, ?, ?, ?)
''', ('admin', 'admin@kmtccu.org', admin_hash, 'System Administrator', 'ADMIN001', 'admin'))

admin_id = cursor.lastrowid

# Create member record for admin
cursor.execute('INSERT INTO members (user_id) VALUES (?)', (admin_id,))

# Create a test member user
test_password = "test123"
test_hash = hashlib.sha256(test_password.encode()).hexdigest()

cursor.execute('''
    INSERT INTO users (username, email, password_hash, full_name, registration_number, course, year_of_study)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', ('testuser', 'test@kmtccu.org', test_hash, 'Test User', 'STU001', 'Medicine', 2))

test_id = cursor.lastrowid
cursor.execute('INSERT INTO members (user_id) VALUES (?)', (test_id,))

# Add sample events
sample_events = [
    ('Sunday Fellowship', 'worship', '2024-03-31', '09:00', '12:00', 'Main Hall', 'Weekly Sunday Service', 'Pastor John', admin_id),
    ('Bible Study', 'bible_study', '2024-04-02', '17:00', '18:30', 'Room 101', 'Study of John Chapter 1', 'Bro. David', admin_id),
]

for event in sample_events:
    cursor.execute('''
        INSERT INTO events (title, event_type, event_date, start_time, end_time, venue, description, speaker, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', event)

conn.commit()
conn.close()

print(f"\n✅ Database created successfully!")
print(f"\n👑 ADMIN LOGIN:")
print(f"   Username: admin")
print(f"   Password: {admin_password}")
print(f"\n👤 TEST USER LOGIN:")
print(f"   Username: testuser")
print(f"   Password: test123")
print(f"\n🚀 Run the app: python app.py")
print(f"🌐 Then visit: http://localhost:5000")
print("\n" + "="*50)