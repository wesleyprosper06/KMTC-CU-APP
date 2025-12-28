import sqlite3
import bcrypt
from datetime import datetime

def create_database():
    """Create and initialize the database with all tables"""
    conn = sqlite3.connect('kmtc_cu.db')
    cursor = conn.cursor()
    
    # ========== USERS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'member',
        full_name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        registration_number TEXT UNIQUE,
        course TEXT,
        year_of_study INTEGER,
        join_date DATE DEFAULT CURRENT_DATE,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP
    )
    ''')
    
    # ========== MEMBERS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        full_name TEXT NOT NULL,
        registration_number TEXT UNIQUE NOT NULL,
        gender TEXT,
        date_of_birth DATE,
        course TEXT NOT NULL,
        year_of_study INTEGER,
        phone TEXT,
        email TEXT,
        address TEXT,
        hometown TEXT,
        home_church TEXT,
        baptism_status TEXT,
        spiritual_gifts TEXT,
        ministry_interests TEXT,
        emergency_contact_name TEXT,
        emergency_contact_phone TEXT,
        medical_conditions TEXT,
        skills TEXT,
        status TEXT DEFAULT 'active',
        membership_date DATE DEFAULT CURRENT_DATE,
        is_baptised BOOLEAN DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # ========== EVENTS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        event_type TEXT NOT NULL,
        venue TEXT NOT NULL,
        event_date DATE NOT NULL,
        start_time TIME NOT NULL,
        end_time TIME,
        organizer TEXT,
        speaker TEXT,
        topic TEXT,
        target_audience TEXT,
        required_attire TEXT,
        budget DECIMAL(10,2),
        status TEXT DEFAULT 'upcoming',
        max_participants INTEGER,
        current_participants INTEGER DEFAULT 0,
        created_by INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (created_by) REFERENCES users (id)
    )
    ''')
    
    # ========== ATTENDANCE TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        check_in_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        check_out_time TIMESTAMP,
        status TEXT DEFAULT 'present',
        notes TEXT,
        recorded_by INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (event_id) REFERENCES events (id),
        FOREIGN KEY (member_id) REFERENCES members (id),
        FOREIGN KEY (recorded_by) REFERENCES users (id),
        UNIQUE(event_id, member_id, DATE(check_in_time))
    )
    ''')
    
    # ========== PRAYER_REQUESTS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS prayer_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id INTEGER NOT NULL,
        category TEXT NOT NULL DEFAULT 'general',
        title TEXT NOT NULL,
        request TEXT NOT NULL,
        privacy TEXT DEFAULT 'public',
        status TEXT DEFAULT 'pending',
        answered BOOLEAN DEFAULT 0,
        answered_date DATE,
        testimony TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (member_id) REFERENCES members (id)
    )
    ''')
    
    # ========== RESOURCES TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        resource_type TEXT NOT NULL,
        category TEXT,
        file_path TEXT,
        file_size INTEGER,
        file_type TEXT,
        uploader_id INTEGER,
        download_count INTEGER DEFAULT 0,
        view_count INTEGER DEFAULT 0,
        tags TEXT,
        is_public BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (uploader_id) REFERENCES users (id)
    )
    ''')
    
    # ========== CONTRIBUTIONS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS contributions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id INTEGER NOT NULL,
        contribution_type TEXT NOT NULL,
        amount DECIMAL(10,2) NOT NULL,
        currency TEXT DEFAULT 'KES',
        payment_method TEXT,
        receipt_number TEXT UNIQUE,
        transaction_date DATE DEFAULT CURRENT_DATE,
        description TEXT,
        status TEXT DEFAULT 'pending',
        verified_by INTEGER,
        verified_at TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (member_id) REFERENCES members (id),
        FOREIGN KEY (verified_by) REFERENCES users (id)
    )
    ''')
    
    # ========== GROUPS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT,
        group_type TEXT NOT NULL,
        leader_id INTEGER,
        meeting_day TEXT,
        meeting_time TIME,
        meeting_venue TEXT,
        status TEXT DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (leader_id) REFERENCES members (id)
    )
    ''')
    
    # ========== GROUP_MEMBERS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS group_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        group_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        role TEXT DEFAULT 'member',
        joined_date DATE DEFAULT CURRENT_DATE,
        status TEXT DEFAULT 'active',
        FOREIGN KEY (group_id) REFERENCES groups (id),
        FOREIGN KEY (member_id) REFERENCES members (id),
        UNIQUE(group_id, member_id)
    )
    ''')
    
    # ========== ACTIVITY_LOG TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS activity_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT NOT NULL,
        table_name TEXT,
        record_id INTEGER,
        details TEXT,
        ip_address TEXT,
        user_agent TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # ========== BIBLE_VERSES TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bible_verses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        verse TEXT NOT NULL,
        reference TEXT NOT NULL,
        translation TEXT DEFAULT 'NIV',
        category TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # ========== NOTIFICATIONS TABLE ==========
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        notification_type TEXT,
        is_read BOOLEAN DEFAULT 0,
        action_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create indexes for better performance
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_members_reg_no ON members(registration_number)",
        "CREATE INDEX IF NOT EXISTS idx_members_status ON members(status)",
        "CREATE INDEX IF NOT EXISTS idx_events_date ON events(event_date)",
        "CREATE INDEX IF NOT EXISTS idx_events_status ON events(status)",
        "CREATE INDEX IF NOT EXISTS idx_attendance_event ON attendance(event_id)",
        "CREATE INDEX IF NOT EXISTS idx_attendance_member ON attendance(member_id)",
        "CREATE INDEX IF NOT EXISTS idx_prayer_status ON prayer_requests(status)",
        "CREATE INDEX IF NOT EXISTS idx_prayer_member ON prayer_requests(member_id)",
        "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)",
        "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)",
        "CREATE INDEX IF NOT EXISTS idx_activity_user ON activity_log(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_activity_created ON activity_log(created_at)",
        "CREATE INDEX IF NOT EXISTS idx_contributions_member ON contributions(member_id)",
        "CREATE INDEX IF NOT EXISTS idx_contributions_date ON contributions(transaction_date)"
    ]
    
    for index in indexes:
        cursor.execute(index)
    
    # ========== INSERT DEFAULT DATA ==========
    insert_default_data(cursor)
    
    conn.commit()
    conn.close()
    
    print("✅ Database created successfully!")
    print("📊 Tables created: users, members, events, attendance, prayer_requests, resources")
    print("📊 Additional tables: contributions, groups, activity_log, bible_verses, notifications")

def hash_password(password):
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def insert_default_data(cursor):
    """Insert default users and sample data"""
    
    # Default admin user
    admin_password = hash_password('admin123')
    cursor.execute('''
    INSERT OR IGNORE INTO users (username, password, role, full_name, email, phone, registration_number, course)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', ('admin', admin_password, 'admin', 'System Administrator', 'admin@kmtcmerucu.org', '0712345678', 'KMTC/MRU/ADMIN/001', 'Administration'))
    
    # Default member user
    member_password = hash_password('member123')
    cursor.execute('''
    INSERT OR IGNORE INTO users (username, password, role, full_name, email, phone, registration_number, course, year_of_study)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', ('john', member_password, 'member', 'John Mwangi', 'john@kmtcmerucu.org', '0712345679', 'KMTC/MRU/2024/001', 'Nursing', 2))
    
    # Insert sample members
    sample_members = [
        ('Sarah Wambui', 'KMTC/MRU/2024/002', 'F', '2000-05-15', 'Clinical Medicine', 3, '0713456789', 'sarah@kmtcmerucu.org'),
        ('David Kiprotich', 'KMTC/MRU/2024/003', 'M', '2001-08-22', 'Pharmacy', 1, '0724567890', 'david@kmtcmerucu.org'),
        ('Jane Doe', 'KMTC/MRU/2024/004', 'F', '1999-12-10', 'Medical Lab', 2, '0735678901', 'jane@kmtcmerucu.org'),
        ('Peter Kamau', 'KMTC/MRU/2024/005', 'M', '2000-03-30', 'Nursing', 3, '0746789012', 'peter@kmtcmerucu.org')
    ]
    
    for member in sample_members:
        cursor.execute('''
        INSERT OR IGNORE INTO members (full_name, registration_number, gender, date_of_birth, course, year_of_study, phone, email)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', member)
    
    # Insert sample events
    from datetime import date, timedelta
    tomorrow = date.today() + timedelta(days=1)
    next_week = date.today() + timedelta(days=7)
    
    sample_events = [
        ('Sunday Fellowship', 'Weekly Sunday worship and fellowship', 'worship', 'KMTC Main Hall', tomorrow, '10:00', '12:00', 'Praise & Worship Team', 'Pastor James', 'Living by Faith', 'All students', 'Casual'),
        ('Bible Study', 'Wednesday evening Bible study', 'bible_study', 'Room 101', next_week, '18:00', '19:30', 'CU Leadership', 'Bro. John', 'Book of Romans', 'CU Members', 'Casual'),
        ('Prayer Meeting', 'Friday morning prayer', 'prayer', 'Chapel', date.today() + timedelta(days=2), '07:00', '08:00', 'Prayer Team', None, 'Intercession', 'All believers', 'Casual'),
        ('Leadership Training', 'CU leadership training session', 'training', 'Library Conference Room', date.today() + timedelta(days=3), '14:00', '16:00', 'CU Patron', 'Mrs. Wangari', 'Servant Leadership', 'CU Executives', 'Official')
    ]
    
    for event in sample_events:
        cursor.execute('''
        INSERT OR IGNORE INTO events (title, description, event_type, venue, event_date, start_time, end_time, organizer, speaker, topic, target_audience, required_attire)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', event)
    
    # Insert sample prayer requests
    sample_prayers = [
        (1, 'exams', 'Final Exams', 'Pray for wisdom and understanding as I prepare for my final exams next month.', 'public'),
        (2, 'health', 'Family Healing', 'My mother is recovering from surgery. Pray for complete healing and strength.', 'public'),
        (3, 'financial', 'School Fees', 'Need financial provision to complete my school fees this semester.', 'private'),
        (4, 'spiritual', 'Spiritual Growth', 'Pray for deeper spiritual growth and consistency in my devotion time.', 'public')
    ]
    
    for prayer in sample_prayers:
        cursor.execute('''
        INSERT OR IGNORE INTO prayer_requests (member_id, category, title, request, privacy)
        VALUES (?, ?, ?, ?, ?)
        ''', prayer)
    
    # Insert sample resources
    sample_resources = [
        ('Sermon: Living by Faith', 'Audio recording of last Sunday\'s sermon', 'audio', 'sermon', 'sermons/living_by_faith.mp3', '25MB', 'audio/mp3', 1),
        ('Bible Study Guide - Romans', 'Comprehensive study guide for the Book of Romans', 'document', 'study_guide', 'docs/romans_study.pdf', '5MB', 'application/pdf', 1),
        ('Worship Songs Collection', 'Collection of worship songs for fellowship', 'document', 'music', 'docs/worship_songs.pdf', '8MB', 'application/pdf', 1),
        ('CU Constitution', 'Christian Union constitution and bylaws', 'document', 'constitution', 'docs/cu_constitution.pdf', '3MB', 'application/pdf', 1)
    ]
    
    for resource in sample_resources:
        cursor.execute('''
        INSERT OR IGNORE INTO resources (title, description, resource_type, category, file_path, file_size, file_type, uploader_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', resource)
    
    # Insert Bible verses
    sample_verses = [
        ('Don\'t let anyone look down on you because you are young, but set an example for the believers in speech, in conduct, in love, in faith and in purity.', '1 Timothy 4:12', 'NIV', 'youth'),
        ('For I know the plans I have for you, declares the LORD, plans for welfare and not for evil, to give you a future and a hope.', 'Jeremiah 29:11', 'ESV', 'hope'),
        ('I can do all things through Christ who strengthens me.', 'Philippians 4:13', 'NKJV', 'strength'),
        ('Trust in the LORD with all your heart, and do not lean on your own understanding.', 'Proverbs 3:5', 'ESV', 'trust')
    ]
    
    for verse in sample_verses:
        cursor.execute('''
        INSERT OR IGNORE INTO bible_verses (verse, reference, translation, category)
        VALUES (?, ?, ?, ?)
        ''', verse)
    
    # Insert sample groups
    sample_groups = [
        ('Praise & Worship Team', 'Responsible for leading worship during fellowships', 'ministry', 1, 'Sunday', '09:30', 'Main Hall'),
        ('Prayer Warriors', 'Intercessory prayer group', 'ministry', 2, 'Daily', '06:00', 'Chapel'),
        ('Evangelism Team', 'Campus outreach and evangelism', 'ministry', 3, 'Saturday', '10:00', 'Various'),
        ('Hospitality Team', 'Welcoming and ushering ministry', 'ministry', 4, 'Sunday', '09:00', 'Main Hall')
    ]
    
    for group in sample_groups:
        cursor.execute('''
        INSERT OR IGNORE INTO groups (name, description, group_type, leader_id, meeting_day, meeting_time, meeting_venue)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', group)

if __name__ == '__main__':
    create_database()