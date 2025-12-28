#!/usr/bin/env python3
"""
KMTC CU Database Reset Script
This will completely rebuild your database using your schema.
"""

import os
import sqlite3
from werkzeug.security import generate_password_hash

# Paths
PROJECT_DIR = '/home/wespro/kmtc-cu'
DB_PATH = os.path.join(PROJECT_DIR, 'instance', 'site.db')

def reset_database():
    print("🔧 Starting database reset...")
    
    # 1. Backup existing database (if it exists)
    if os.path.exists(DB_PATH):
        backup_path = DB_PATH + '.backup'
        import shutil
        shutil.copy2(DB_PATH, backup_path)
        print(f"📦 Backup created: {backup_path}")
    
    # 2. Remove old database
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("🗑️ Old database removed")
    
    # 3. Ensure instance directory exists
    instance_dir = os.path.dirname(DB_PATH)
    os.makedirs(instance_dir, exist_ok=True)
    
    # 4. Create new database connection
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 5. Execute your schema SQL
    # First, let's create a minimal version without INSERT statements
    print("📋 Creating database schema...")
    
    # Basic tables without the INSERT statements that might fail
    schema_sql = """
    PRAGMA foreign_keys = ON;

    -- USERS TABLE
    CREATE TABLE users (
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
    );

    -- MEMBERS TABLE
    CREATE TABLE members (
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
    );

    -- EVENTS TABLE
    CREATE TABLE events (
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
    );
    """
    
    # Execute the schema
    cursor.executescript(schema_sql)
    
    # 6. Create a default admin user
    print("👤 Creating default admin user...")
    admin_password = generate_password_hash('admin123')  # Change this password!
    cursor.execute('''
        INSERT INTO users 
        (username, password_hash, full_name, email, role, is_active)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', ('admin', admin_password, 'System Administrator', 'admin@kmtc-cu.com', 'admin', 1))
    
    # 7. Commit and close
    conn.commit()
    conn.close()
    
    print("✅ Database reset complete!")
    print("📊 Default admin user: admin / admin123 (CHANGE THIS PASSWORD!)")
    print(f"🗃️ Database location: {DB_PATH}")

if __name__ == '__main__':
    reset_database()