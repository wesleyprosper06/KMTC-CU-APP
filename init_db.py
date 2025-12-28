#!/usr/bin/env python3
"""
Database Initialization Script for KMTC Meru CU System
Run this script to initialize the database with sample data
"""

import sqlite3
import sys
import os
from datetime import datetime, timedelta
import hashlib
import json

def create_database(db_path='kmtc_cu.db'):
    """Create database with all tables and sample data"""
    
    try:
        # Connect to SQLite database (creates file if doesn't exist)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Enable foreign keys
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        print("Creating database schema...")
        
        # Read and execute schema from file
        if os.path.exists('database_schema.sql'):
            with open('database_schema.sql', 'r') as f:
                schema = f.read()
            cursor.executescript(schema)
        else:
            # Create tables directly
            create_tables(cursor)
        
        # Insert sample data
        print("Inserting sample data...")
        insert_sample_data(cursor)
        
        # Commit changes
        conn.commit()
        
        # Verify creation
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print("\n✅ Database created successfully!")
        print(f"📊 Created {len(tables)} tables:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # Show sample counts
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM members")
        member_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM events")
        event_count = cursor.fetchone()[0]
        
        print(f"\n📈 Sample Data Counts:")
        print(f"  👥 Users: {user_count}")
        print(f"  👥 Members: {member_count}")
        print(f"  📅 Events: {event_count}")
        
        conn.close()
        
        print(f"\n✅ Database file created: {os.path.abspath(db_path)}")
        print("\n🔑 Default Login Credentials:")
        print("   Admin: username='admin' / password='admin123'")
        print("   Member: username='john' / password='member123'")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_tables(cursor):
    """Create all database tables"""
    
    # USERS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        full_name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE,
        phone VARCHAR(20),
        registration_number VARCHAR(50) UNIQUE,
        course VARCHAR(100),
        year_of_study INTEGER,
        role VARCHAR(20) DEFAULT 'member',
        profile_picture VARCHAR(255),
        date_of_birth DATE,
        gender VARCHAR(10),
        campus_location VARCHAR(100),
        department VARCHAR(100),
        is_active BOOLEAN DEFAULT 1,
        last_login DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # MEMBERS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE,
        membership_id VARCHAR(50) UNIQUE NOT NULL,
        full_name VARCHAR(100) NOT NULL,
        registration_number VARCHAR(50) UNIQUE NOT NULL,
        email VARCHAR(100),
        phone VARCHAR(20),
        alternative_phone VARCHAR(20),
        course VARCHAR(100) NOT NULL,
        year_of_study INTEGER NOT NULL,
        semester VARCHAR(20),
        campus_location VARCHAR(100) DEFAULT 'Meru Campus',
        department VARCHAR(100),
        date_of_birth DATE,
        gender VARCHAR(10),
        home_county VARCHAR(100),
        home_town VARCHAR(100),
        guardian_name VARCHAR(100),
        guardian_phone VARCHAR(20),
        salvation_date DATE,
        baptism_date DATE,
        spiritual_gifts TEXT,
        ministries_involved TEXT,
        talents TEXT,
        status VARCHAR(20) DEFAULT 'active',
        membership_level VARCHAR(20) DEFAULT 'regular',
        last_attendance_date DATE,
        total_attendance INTEGER DEFAULT 0,
        notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    ''')
    
    # EVENTS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_code VARCHAR(50) UNIQUE NOT NULL,
        title VARCHAR(200) NOT NULL,
        description TEXT,
        event_type VARCHAR(50) NOT NULL,
        category VARCHAR(50),
        start_date DATE NOT NULL,
        end_date DATE,
        start_time TIME,
        end_time TIME,
        venue VARCHAR(200) NOT NULL,
        organizer VARCHAR(100),
        speaker VARCHAR(100),
        target_audience VARCHAR(100),
        max_participants INTEGER,
        current_participants INTEGER DEFAULT 0,
        event_status VARCHAR(20) DEFAULT 'upcoming',
        registration_required BOOLEAN DEFAULT 0,
        registration_deadline DATE,
        budget DECIMAL(10,2),
        expenses DECIMAL(10,2) DEFAULT 0,
        resources_needed TEXT,
        special_notes TEXT,
        created_by INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (created_by) REFERENCES users(id)
    )
    ''')
    
    # ATTENDANCE TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        attendance_code VARCHAR(50) UNIQUE NOT NULL,
        event_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        attendance_date DATE NOT NULL,
        check_in_time DATETIME,
        check_out_time DATETIME,
        status VARCHAR(20) DEFAULT 'present',
        service_type VARCHAR(50),
        service_topic VARCHAR(200),
        notes TEXT,
        recorded_by INTEGER,
        device_id VARCHAR(100),
        location VARCHAR(200),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(event_id, member_id, attendance_date),
        FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
        FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
        FOREIGN KEY (recorded_by) REFERENCES users(id)
    )
    ''')
    
    # PRAYER REQUESTS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS prayer_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        request_code VARCHAR(50) UNIQUE NOT NULL,
        member_id INTEGER NOT NULL,
        title VARCHAR(200) NOT NULL,
        description TEXT NOT NULL,
        category VARCHAR(50) DEFAULT 'general',
        urgency_level VARCHAR(20) DEFAULT 'normal',
        privacy_level VARCHAR(20) DEFAULT 'public',
        prayer_points TEXT,
        answered BOOLEAN DEFAULT 0,
        answer_description TEXT,
        answer_date DATE,
        prayer_count INTEGER DEFAULT 0,
        intercessors TEXT,
        status VARCHAR(20) DEFAULT 'active',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE
    )
    ''')
    
    # RESOURCES TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resource_code VARCHAR(50) UNIQUE NOT NULL,
        title VARCHAR(200) NOT NULL,
        description TEXT,
        resource_type VARCHAR(50) NOT NULL,
        category VARCHAR(50),
        file_name VARCHAR(255),
        file_path VARCHAR(500),
        file_size INTEGER,
        file_format VARCHAR(20),
        author VARCHAR(100),
        speaker VARCHAR(100),
        event_id INTEGER,
        language VARCHAR(50) DEFAULT 'English',
        tags TEXT,
        download_count INTEGER DEFAULT 0,
        view_count INTEGER DEFAULT 0,
        is_featured BOOLEAN DEFAULT 0,
        is_approved BOOLEAN DEFAULT 1,
        uploaded_by INTEGER,
        approved_by INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (event_id) REFERENCES events(id),
        FOREIGN KEY (uploaded_by) REFERENCES users(id),
        FOREIGN KEY (approved_by) REFERENCES users(id)
    )
    ''')
    
    # CONTRIBUTIONS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS contributions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contribution_code VARCHAR(50) UNIQUE NOT NULL,
        member_id INTEGER NOT NULL,
        contribution_type VARCHAR(50) NOT NULL,
        amount DECIMAL(10,2) NOT NULL,
        currency VARCHAR(10) DEFAULT 'KES',
        payment_method VARCHAR(50),
        transaction_id VARCHAR(100),
        receipt_number VARCHAR(50),
        purpose VARCHAR(200),
        project_id INTEGER,
        month INTEGER,
        year INTEGER,
        status VARCHAR(20) DEFAULT 'confirmed',
        notes TEXT,
        recorded_by INTEGER,
        confirmed_by INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
        FOREIGN KEY (recorded_by) REFERENCES users(id),
        FOREIGN KEY (confirmed_by) REFERENCES users(id)
    )
    ''')
    
    # MINISTRIES TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ministries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ministry_code VARCHAR(50) UNIQUE NOT NULL,
        name VARCHAR(100) NOT NULL,
        description TEXT,
        vision TEXT,
        mission TEXT,
        objectives TEXT,
        leader_id INTEGER,
        assistant_leader_id INTEGER,
        meeting_schedule TEXT,
        meeting_venue VARCHAR(200),
        ministry_type VARCHAR(50),
        status VARCHAR(20) DEFAULT 'active',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (leader_id) REFERENCES members(id),
        FOREIGN KEY (assistant_leader_id) REFERENCES members(id)
    )
    ''')
    
    # BIBLE STUDY GROUPS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bible_study_groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        group_code VARCHAR(50) UNIQUE NOT NULL,
        name VARCHAR(100) NOT NULL,
        description TEXT,
        leader_id INTEGER,
        assistant_leader_id INTEGER,
        meeting_day VARCHAR(20),
        meeting_time TIME,
        meeting_venue VARCHAR(200),
        study_topic VARCHAR(200),
        current_book VARCHAR(100),
        target_members INTEGER DEFAULT 15,
        current_members INTEGER DEFAULT 0,
        status VARCHAR(20) DEFAULT 'active',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (leader_id) REFERENCES members(id),
        FOREIGN KEY (assistant_leader_id) REFERENCES members(id)
    )
    ''')
    
    # ANNOUNCEMENTS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title VARCHAR(200) NOT NULL,
        message TEXT NOT NULL,
        announcement_type VARCHAR(50),
        target_audience VARCHAR(50),
        target_group_id INTEGER,
        priority VARCHAR(20) DEFAULT 'normal',
        start_date DATE,
        end_date DATE,
        is_published BOOLEAN DEFAULT 1,
        published_by INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (target_group_id) REFERENCES bible_study_groups(id),
        FOREIGN KEY (published_by) REFERENCES users(id)
    )
    ''')
    
    # NOTIFICATIONS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title VARCHAR(200) NOT NULL,
        message TEXT NOT NULL,
        notification_type VARCHAR(50),
        related_id INTEGER,
        is_read BOOLEAN DEFAULT 0,
        is_important BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        read_at DATETIME,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    ''')
    
    # SYSTEM SETTINGS TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS system_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        setting_key VARCHAR(100) UNIQUE NOT NULL,
        setting_value TEXT,
        setting_type VARCHAR(50),
        category VARCHAR(50),
        description TEXT,
        is_public BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # AUDIT LOG TABLE
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action VARCHAR(100) NOT NULL,
        table_name VARCHAR(50),
        record_id INTEGER,
        old_values TEXT,
        new_values TEXT,
        ip_address VARCHAR(45),
        user_agent TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    ''')
    
    print("✅ Created all tables successfully!")

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def insert_sample_data(cursor):
    """Insert sample data into database"""
    
    # Insert system settings
    settings = [
        ('system_name', 'KMTC Meru Christian Union Management System', 'string', 'general'),
        ('system_version', '1.0.0', 'string', 'general'),
        ('campus_name', 'KMTC Meru Campus', 'string', 'general'),
        ('cu_theme_verse', '1 Timothy 4:12', 'string', 'general'),
        ('cu_theme', 'Setting an Example in Speech, Conduct, Love, Faith and Purity', 'string', 'general'),
        ('attendance_threshold', '75', 'integer', 'attendance'),
        ('contribution_month', datetime.now().month, 'integer', 'finance'),
        ('contribution_year', datetime.now().year, 'integer', 'finance'),
        ('currency', 'KES', 'string', 'finance'),
        ('min_contribution', '100', 'integer', 'finance'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO system_settings (setting_key, setting_value, setting_type, category)
    VALUES (?, ?, ?, ?)
    ''', settings)
    
    # Insert admin user
    cursor.execute('''
    INSERT OR IGNORE INTO users (username, password_hash, full_name, email, role, is_active)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', ('admin', hash_password('admin123'), 'System Administrator', 'admin@kmtc-cu.com', 'admin', 1))
    
    # Insert member user
    cursor.execute('''
    INSERT OR IGNORE INTO users (username, password_hash, full_name, email, role, is_active)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', ('john', hash_password('member123'), 'John Mwangi', 'john@example.com', 'member', 1))
    
    # Get user IDs
    cursor.execute("SELECT id FROM users WHERE username = 'admin'")
    admin_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT id FROM users WHERE username = 'john'")
    john_id = cursor.fetchone()[0]
    
    # Insert sample members
    members = [
        ('KMTC-CU-2024-001', 'John Mwangi', 'KMTC/MRU/2024/001', 'john@example.com', '0712345678',
         'Nursing', 2, 'Meru Campus', 'Male', 'Active', 'regular'),
        ('KMTC-CU-2024-002', 'Sarah Wambui', 'KMTC/MRU/2024/002', 'sarah@example.com', '0723456789',
         'Clinical Medicine', 3, 'Meru Campus', 'Female', 'Active', 'regular'),
        ('KMTC-CU-2024-003', 'David Kiprotich', 'KMTC/MRU/2024/003', 'david@example.com', '0734567890',
         'Pharmacy', 1, 'Meru Campus', 'Male', 'Active', 'leader'),
        ('KMTC-CU-2024-004', 'Grace Akinyi', 'KMTC/MRU/2024/004', 'grace@example.com', '0745678901',
         'Medical Laboratory', 4, 'Meru Campus', 'Female', 'Active', 'regular'),
        ('KMTC-CU-2024-005', 'Peter Kamau', 'KMTC/MRU/2024/005', 'peter@example.com', '0756789012',
         'Public Health', 2, 'Meru Campus', 'Male', 'Active', 'regular'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO members (membership_id, full_name, registration_number, email, phone,
                                   course, year_of_study, campus_location, gender, status, membership_level)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', members)
    
    # Get member IDs
    cursor.execute("SELECT id, full_name FROM members")
    members_data = cursor.fetchall()
    member_ids = {name: id for id, name in members_data}
    
    # Insert sample events
    today = datetime.now()
    events = [
        ('EV-2024-001', 'Sunday Morning Service', 'Weekly Sunday worship service', 'worship',
         (today + timedelta(days=(6 - today.weekday()) % 7)).strftime('%Y-%m-%d'), '09:00:00', '12:00:00',
         'Main Chapel', 'Praise and Worship Team', 'Pastor James', 'All students', 200, 'upcoming'),
        
        ('EV-2024-002', 'Wednesday Bible Study', 'Mid-week Bible study on Book of Romans', 'bible_study',
         (today + timedelta(days=(2 - today.weekday()) % 7)).strftime('%Y-%m-%d'), '18:00:00', '19:30:00',
         'Room 101', 'Discipleship Team', 'Bro. John', 'All members', 50, 'upcoming'),
        
        ('EV-2024-003', 'Friday Prayer Meeting', 'Early morning prayer and intercession', 'prayer',
         (today + timedelta(days=(4 - today.weekday()) % 7)).strftime('%Y-%m-%d'), '06:00:00', '07:00:00',
         'Prayer Room', 'Prayer Ministry', None, 'All members', 30, 'upcoming'),
        
        ('EV-2024-004', 'CU Leadership Meeting', 'Monthly leadership planning meeting', 'meeting',
         (today + timedelta(days=7)).strftime('%Y-%m-%d'), '14:00:00', '16:00:00',
         'Library Conference Room', 'CU Executive', None, 'Leaders only', 20, 'upcoming'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO events (event_code, title, description, event_type, start_date, start_time, end_time,
                                  venue, organizer, speaker, target_audience, max_participants, event_status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', events)
    
    # Get event IDs
    cursor.execute("SELECT id, title FROM events")
    events_data = cursor.fetchall()
    event_ids = {title: id for id, title in events_data}
    
    # Insert sample attendance records (last 30 days)
    for i in range(30):
        date = (today - timedelta(days=i)).strftime('%Y-%m-%d')
        
        # Sunday service attendance
        if (today - timedelta(days=i)).weekday() == 6:  # Sunday
            event_id = event_ids.get('Sunday Morning Service')
            if event_id:
                for member_id in list(member_ids.values())[:3]:  # First 3 members
                    cursor.execute('''
                    INSERT OR IGNORE INTO attendance (attendance_code, event_id, member_id, attendance_date, status, recorded_by)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ''', (f'ATT-2024-{str(i+1).zfill(3)}', event_id, member_id, date, 'present', admin_id))
    
    # Insert sample prayer requests
    prayer_requests = [
        ('PRAY-2024-001', member_ids['John Mwangi'], 'Family in Crisis',
         'My family is going through a difficult time. Please pray for God\'s intervention and peace.',
         'family', 'urgent', 'public', 'active'),
        
        ('PRAY-2024-002', member_ids['Sarah Wambui'], 'Upcoming Exams',
         'Pray for wisdom and understanding as we prepare for end-of-semester exams next week.',
         'studies', 'normal', 'public', 'active'),
        
        ('PRAY-2024-003', member_ids['David Kiprotich'], 'Healing',
         'My mother has been diagnosed with an illness. Please pray for complete healing.',
         'healing', 'critical', 'public', 'answered'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO prayer_requests (request_code, member_id, title, description, category,
                                           urgency_level, privacy_level, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', prayer_requests)
    
    # Insert sample contributions
    contributions = [
        ('CONT-2024-001', member_ids['John Mwangi'], 'tithe', 1000.00, 'cash', 'March Tithe', 3, 2024),
        ('CONT-2024-002', member_ids['Sarah Wambui'], 'offering', 500.00, 'mpesa', 'Sunday Offering', 3, 2024),
        ('CONT-2024-003', member_ids['David Kiprotich'], 'pledge', 2000.00, 'cash', 'Building Fund Pledge', 3, 2024),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO contributions (contribution_code, member_id, contribution_type, amount,
                                         payment_method, purpose, month, year)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', contributions)
    
    # Insert sample ministries
    ministries = [
        ('MIN-2024-001', 'Praise and Worship', 'Leads congregation in worship through music and song', 'worship'),
        ('MIN-2024-002', 'Prayer and Intercession', 'Coordinates prayer meetings and intercession sessions', 'prayer'),
        ('MIN-2024-003', 'Ushering and Protocol', 'Manages church entry, seating, and protocol during services', 'ushering'),
        ('MIN-2024-004', 'Media and Technology', 'Handles audio, visual, and technology aspects of services', 'media'),
        ('MIN-2024-005', 'Evangelism and Outreach', 'Coordinates evangelism activities and community outreach', 'evangelism'),
        ('MIN-2024-006', 'Welfare and Hospitality', 'Takes care of member welfare and hospitality needs', 'welfare'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO ministries (ministry_code, name, description, ministry_type)
    VALUES (?, ?, ?, ?)
    ''', ministries)
    
    # Insert sample announcements
    announcements = [
        ('Sunday Service Announcement', 'This Sunday we will have a special guest speaker from Nairobi. Come prepared to receive a blessing!', 'event', 'all', 'high'),
        ('Prayer Request', 'Please remember to pray for our brother John whose family is going through challenges.', 'prayer', 'all', 'normal'),
        ('Meeting Reminder', 'All CU leaders meeting this Friday at 2 PM in the library conference room.', 'meeting', 'leaders', 'normal'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO announcements (title, message, announcement_type, target_audience, priority, published_by)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', [(a[0], a[1], a[2], a[3], a[4], admin_id) for a in announcements])
    
    print("✅ Inserted sample data successfully!")

def backup_database(db_path='kmtc_cu.db', backup_dir='backups'):
    """Create a backup of the database"""
    try:
        import shutil
        import time
        
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
        
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        backup_path = os.path.join(backup_dir, f'kmtc_cu_backup_{timestamp}.db')
        
        shutil.copy2(db_path, backup_path)
        print(f"✅ Database backed up to: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return None

def main():
    """Main function"""
    print("=" * 60)
    print("KMTC MERU CHRISTIAN UNION DATABASE INITIALIZATION")
    print("=" * 60)
    
    db_path = 'kmtc_cu.db'
    
    # Check if database exists
    if os.path.exists(db_path):
        print(f"\n⚠️  Database '{db_path}' already exists!")
        choice = input("Do you want to (1) Recreate, (2) Backup and Recreate, or (3) Exit? [1/2/3]: ")
        
        if choice == '3':
            print("Exiting...")
            return
        
        if choice == '2':
            backup_database(db_path)
        
        # Remove existing database
        try:
            os.remove(db_path)
            print(f"✅ Removed existing database: {db_path}")
        except Exception as e:
            print(f"❌ Error removing database: {e}")
            return
    
    # Create new database
    success = create_database(db_path)
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 DATABASE SETUP COMPLETE!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run the Flask application: python app.py")
        print("2. Access the system at: http://localhost:5000")
        print("3. Use the credentials above to login")
        print("\nFor security:")
        print("• Change default passwords immediately")
        print("• Configure database backup schedule")
        print("• Set up proper user permissions")
    else:
        print("\n❌ Database setup failed!")

if __name__ == "__main__":
    main()