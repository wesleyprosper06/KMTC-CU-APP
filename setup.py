# setup.py - Run this FIRST
import sqlite3
import os

def create_database():
    print("🚀 Creating KMTC CU Database...")
    
    # Connect to database
    conn = sqlite3.connect('kmtc_cu.db')
    cursor = conn.cursor()
    
    print("📦 Creating tables...")
    
    # Drop existing tables to start fresh
    tables = ['users', 'members', 'events', 'attendance', 'prayer_requests', 'resources', 'downloads']
    for table in tables:
        try:
            cursor.execute(f'DROP TABLE IF EXISTS {table}')
        except:
            pass
    
    # Create users table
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
    
    # Create members table
    cursor.execute('''
        CREATE TABLE members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            date_joined DATE DEFAULT CURRENT_DATE,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Create events table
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
    
    # Create attendance table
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
    
    # Create prayer_requests table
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
    
    # Create resources table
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
    
    # Create downloads table
    cursor.execute('''
        CREATE TABLE downloads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_id INTEGER NOT NULL,
            user_id INTEGER,
            downloaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (resource_id) REFERENCES resources(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Insert default admin user (password: admin123)
    print("👑 Creating admin user...")
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, registration_number, role)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', ('admin', 'admin@kmtccu.org', 
          '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918',  # sha256 of 'admin123'
          'System Administrator', 'KMTC-ADMIN-001', 'admin'))
    
    admin_id = cursor.lastrowid
    cursor.execute('INSERT INTO members (user_id) VALUES (?)', (admin_id,))
    
    # Insert sample data
    print("📅 Adding sample events...")
    sample_events = [
        ('Sunday Fellowship Service', 'worship', '2024-03-31', '09:00', '12:00', 'Main Hall', 'Weekly Sunday worship service with praise and worship', 'Pastor John', admin_id),
        ('Bible Study - Gospel of John', 'bible_study', '2024-04-03', '17:00', '18:30', 'Room 101', 'Chapter by chapter study of the Gospel of John', 'Bro. David', admin_id),
        ('Prayer and Fasting', 'prayer', '2024-04-05', '18:00', '19:00', 'Prayer Room', 'Corporate prayer meeting', None, admin_id),
        ('Leadership Training', 'training', '2024-04-07', '14:00', '16:00', 'Conference Room', 'Leadership skills development workshop', 'Dr. Sarah', admin_id),
    ]
    
    for event in sample_events:
        cursor.execute('''
            INSERT INTO events (title, event_type, event_date, start_time, end_time, venue, description, speaker, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', event)
    
    # Insert sample prayer requests
    print("🙏 Adding sample prayer requests...")
    sample_prayers = [
        (admin_id, 'Pray for my upcoming exams that God grants me wisdom and understanding', 'academic', 'high', 0),
        (admin_id, 'Pray for my family during this difficult time', 'family', 'critical', 1),
        (admin_id, 'Pray for spiritual growth in our Christian Union', 'spiritual', 'normal', 0),
    ]
    
    for prayer in sample_prayers:
        cursor.execute('''
            INSERT INTO prayer_requests (user_id, request_text, category, urgency, anonymous)
            VALUES (?, ?, ?, ?, ?)
        ''', prayer)
    
    # Create uploads directory
    print("📁 Creating uploads directory...")
    os.makedirs('static/uploads', exist_ok=True)
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print("\n" + "="*50)
    print("✅ SETUP COMPLETED SUCCESSFULLY!")
    print("="*50)
    print("\n📋 LOGIN CREDENTIALS:")
    print("   Username: admin")
    print("   Password: admin123")
    print("\n🚀 START THE APPLICATION:")
    print("   python app.py")
    print("\n🌐 OPEN IN BROWSER:")
    print("   http://localhost:5000")
    print("\n" + "="*50)

if __name__ == '__main__':
    create_database()