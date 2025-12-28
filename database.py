import sqlite3
import os
from datetime import datetime

def init_db():
    """Initialize the database with tables"""
    conn = sqlite3.connect('kmtc_cu.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    
    # Members table (extends users for CU-specific info)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            department TEXT,
            spiritual_gifts TEXT,
            areas_of_service TEXT,
            date_joined DATE,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Events table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            event_type TEXT NOT NULL,
            event_date DATE NOT NULL,
            start_time TIME NOT NULL,
            end_time TIME,
            venue TEXT NOT NULL,
            description TEXT,
            speaker TEXT,
            organizer TEXT,
            max_participants INTEGER,
            target_audience TEXT,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
    ''')
    
    # Attendance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            event_id INTEGER,
            event_title TEXT,
            attendance_date DATE NOT NULL,
            status TEXT DEFAULT 'present',
            check_in_time TIME,
            check_out_time TIME,
            recorded_by INTEGER,
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES users(id),
            FOREIGN KEY (event_id) REFERENCES events(id),
            FOREIGN KEY (recorded_by) REFERENCES users(id)
        )
    ''')
    
    # Prayer requests table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prayer_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            request_text TEXT NOT NULL,
            category TEXT DEFAULT 'personal',
            urgency TEXT DEFAULT 'normal',
            anonymous BOOLEAN DEFAULT 0,
            status TEXT DEFAULT 'pending',
            is_answered BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Prayer responses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prayer_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prayer_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            response_type TEXT DEFAULT 'praying',
            response_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (prayer_id) REFERENCES prayer_requests(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Resources table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            resource_type TEXT NOT NULL,
            category TEXT,
            description TEXT,
            file_path TEXT NOT NULL,
            file_name TEXT NOT NULL,
            file_size INTEGER,
            file_type TEXT,
            author TEXT,
            uploaded_by INTEGER NOT NULL,
            downloads INTEGER DEFAULT 0,
            tags TEXT,
            is_public BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (uploaded_by) REFERENCES users(id)
        )
    ''')
    
    # Downloads log
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS downloads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_id INTEGER NOT NULL,
            user_id INTEGER,
            downloaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            FOREIGN KEY (resource_id) REFERENCES resources(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Event registrations
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS event_registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            status TEXT DEFAULT 'registered',
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            attended BOOLEAN DEFAULT 0,
            UNIQUE(event_id, user_id),
            FOREIGN KEY (event_id) REFERENCES events(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Create indexes for performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_reg_num ON users(registration_number)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(attendance_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_attendance_member ON attendance(member_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_date ON events(event_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prayer_user ON prayer_requests(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_resources_type ON resources(resource_type)')
    
    # Insert default admin user if not exists
    cursor.execute("SELECT id FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, registration_number, role)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('admin', 'admin@kmtccu.org', 
              'pbkdf2:sha256:260000$...',  # You'll need to hash this properly
              'System Administrator', 'KMTC-ADMIN-001', 'admin'))
    
    conn.commit()
    conn.close()

def get_db():
    """Get database connection"""
    conn = sqlite3.connect('kmtc_cu.db')
    conn.row_factory = sqlite3.Row
    return conn

def query_db(query, args=(), one=False):
    """Execute a database query"""
    conn = get_db()
    cur = conn.execute(query, args)
    rv = cur.fetchall()
    cur.close()
    conn.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(query, args=()):
    """Execute a database command (insert/update/delete)"""
    conn = get_db()
    cur = conn.execute(query, args)
    conn.commit()
    last_id = cur.lastrowid
    cur.close()
    conn.close()
    return last_id

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully!")