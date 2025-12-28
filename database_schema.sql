-- KMTC MERU CHRISTIAN UNION DATABASE SCHEMA
-- Created: March 2024
-- Author: System Administrator

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;

-- ==================== USERS & AUTHENTICATION ====================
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
    role VARCHAR(20) DEFAULT 'member', -- 'admin', 'leader', 'member', 'guest'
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

-- ==================== MEMBERS PROFILES ====================
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE,
    membership_id VARCHAR(50) UNIQUE NOT NULL, -- Format: KMTC-CU-2024-001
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
    status VARCHAR(20) DEFAULT 'active', -- 'active', 'inactive', 'alumni', 'suspended'
    membership_level VARCHAR(20) DEFAULT 'regular', -- 'regular', 'leader', 'executive'
    last_attendance_date DATE,
    total_attendance INTEGER DEFAULT 0,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ==================== EVENTS MANAGEMENT ====================
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_code VARCHAR(50) UNIQUE NOT NULL, -- Format: EV-2024-001
    title VARCHAR(200) NOT NULL,
    description TEXT,
    event_type VARCHAR(50) NOT NULL, -- 'worship', 'bible_study', 'prayer', 'fellowship', 'training', 'outreach', 'conference'
    category VARCHAR(50), -- 'weekly', 'monthly', 'special', 'holiday'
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
    event_status VARCHAR(20) DEFAULT 'upcoming', -- 'upcoming', 'ongoing', 'completed', 'cancelled'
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

-- ==================== ATTENDANCE RECORDS ====================
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attendance_code VARCHAR(50) UNIQUE NOT NULL, -- Format: ATT-2024-001
    event_id INTEGER NOT NULL,
    member_id INTEGER NOT NULL,
    attendance_date DATE NOT NULL,
    check_in_time DATETIME,
    check_out_time DATETIME,
    status VARCHAR(20) DEFAULT 'present', -- 'present', 'absent', 'late', 'excused'
    service_type VARCHAR(50), -- 'sunday_service', 'bible_study', 'prayer_meeting', 'fellowship'
    service_topic VARCHAR(200),
    notes TEXT,
    recorded_by INTEGER,
    device_id VARCHAR(100), -- For tracking devices used
    location VARCHAR(200),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(event_id, member_id, attendance_date),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
    FOREIGN KEY (recorded_by) REFERENCES users(id)
);

-- ==================== PRAYER REQUESTS ====================
CREATE TABLE IF NOT EXISTS prayer_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_code VARCHAR(50) UNIQUE NOT NULL, -- Format: PRAY-2024-001
    member_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50) DEFAULT 'general', -- 'healing', 'family', 'finances', 'studies', 'spiritual', 'work', 'other'
    urgency_level VARCHAR(20) DEFAULT 'normal', -- 'normal', 'urgent', 'critical'
    privacy_level VARCHAR(20) DEFAULT 'public', -- 'public', 'private', 'leadership_only', 'anonymous'
    prayer_points TEXT,
    answered BOOLEAN DEFAULT 0,
    answer_description TEXT,
    answer_date DATE,
    prayer_count INTEGER DEFAULT 0,
    intercessors TEXT, -- JSON array of user IDs who prayed
    status VARCHAR(20) DEFAULT 'active', -- 'active', 'answered', 'archived'
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE
);

-- ==================== RESOURCES LIBRARY ====================
CREATE TABLE IF NOT EXISTS resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_code VARCHAR(50) UNIQUE NOT NULL, -- Format: RES-2024-001
    title VARCHAR(200) NOT NULL,
    description TEXT,
    resource_type VARCHAR(50) NOT NULL, -- 'sermon', 'book', 'article', 'video', 'audio', 'document', 'study_guide'
    category VARCHAR(50), -- 'teaching', 'worship', 'prayer', 'leadership', 'discipleship', 'evangelism'
    file_name VARCHAR(255),
    file_path VARCHAR(500),
    file_size INTEGER,
    file_format VARCHAR(20),
    author VARCHAR(100),
    speaker VARCHAR(100),
    event_id INTEGER,
    language VARCHAR(50) DEFAULT 'English',
    tags TEXT, -- JSON array of tags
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
);

-- ==================== CONTRIBUTIONS & FINANCES ====================
CREATE TABLE IF NOT EXISTS contributions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contribution_code VARCHAR(50) UNIQUE NOT NULL, -- Format: CONT-2024-001
    member_id INTEGER NOT NULL,
    contribution_type VARCHAR(50) NOT NULL, -- 'tithe', 'offering', 'pledge', 'donation', 'project'
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'KES',
    payment_method VARCHAR(50), -- 'cash', 'mpesa', 'bank', 'cheque'
    transaction_id VARCHAR(100),
    receipt_number VARCHAR(50),
    purpose VARCHAR(200),
    project_id INTEGER,
    month INTEGER, -- 1-12
    year INTEGER,
    status VARCHAR(20) DEFAULT 'confirmed', -- 'pending', 'confirmed', 'cancelled'
    notes TEXT,
    recorded_by INTEGER,
    confirmed_by INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(id),
    FOREIGN KEY (recorded_by) REFERENCES users(id),
    FOREIGN KEY (confirmed_by) REFERENCES users(id)
);

-- ==================== PROJECTS & MINISTRIES ====================
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_code VARCHAR(50) UNIQUE NOT NULL, -- Format: PROJ-2024-001
    title VARCHAR(200) NOT NULL,
    description TEXT,
    project_type VARCHAR(50), -- 'outreach', 'charity', 'construction', 'training', 'conference'
    ministry VARCHAR(100), -- 'worship', 'prayer', 'evangelism', 'discipleship', 'welfare'
    start_date DATE,
    end_date DATE,
    budget DECIMAL(10,2),
    expenses DECIMAL(10,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'planning', -- 'planning', 'ongoing', 'completed', 'cancelled'
    coordinator_id INTEGER,
    team_members TEXT, -- JSON array of member IDs
    location VARCHAR(200),
    objectives TEXT,
    outcomes TEXT,
    challenges TEXT,
    lessons_learned TEXT,
    created_by INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (coordinator_id) REFERENCES members(id)
);

-- ==================== MINISTRIES & DEPARTMENTS ====================
CREATE TABLE IF NOT EXISTS ministries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ministry_code VARCHAR(50) UNIQUE NOT NULL, -- Format: MIN-2024-001
    name VARCHAR(100) NOT NULL,
    description TEXT,
    vision TEXT,
    mission TEXT,
    objectives TEXT,
    leader_id INTEGER,
    assistant_leader_id INTEGER,
    meeting_schedule TEXT,
    meeting_venue VARCHAR(200),
    ministry_type VARCHAR(50), -- 'worship', 'prayer', 'ushering', 'media', 'welfare', 'evangelism'
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (leader_id) REFERENCES members(id),
    FOREIGN KEY (assistant_leader_id) REFERENCES members(id)
);

-- ==================== MEMBER MINISTRY ASSIGNMENTS ====================
CREATE TABLE IF NOT EXISTS ministry_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id INTEGER NOT NULL,
    ministry_id INTEGER NOT NULL,
    role VARCHAR(50) NOT NULL, -- 'leader', 'assistant', 'member', 'volunteer'
    start_date DATE,
    end_date DATE,
    responsibilities TEXT,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(member_id, ministry_id),
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE,
    FOREIGN KEY (ministry_id) REFERENCES ministries(id) ON DELETE CASCADE
);

-- ==================== BIBLE STUDY GROUPS ====================
CREATE TABLE IF NOT EXISTS bible_study_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_code VARCHAR(50) UNIQUE NOT NULL, -- Format: BSG-2024-001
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
);

-- ==================== GROUP MEMBERSHIPS ====================
CREATE TABLE IF NOT EXISTS group_memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id INTEGER NOT NULL,
    member_id INTEGER NOT NULL,
    join_date DATE DEFAULT CURRENT_DATE,
    role VARCHAR(50) DEFAULT 'member',
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(group_id, member_id),
    FOREIGN KEY (group_id) REFERENCES bible_study_groups(id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE
);

-- ==================== MESSAGES & ANNOUNCEMENTS ====================
CREATE TABLE IF NOT EXISTS announcements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    announcement_type VARCHAR(50), -- 'general', 'urgent', 'event', 'prayer', 'meeting'
    target_audience VARCHAR(50), -- 'all', 'leaders', 'members', 'specific_group'
    target_group_id INTEGER,
    priority VARCHAR(20) DEFAULT 'normal', -- 'low', 'normal', 'high', 'urgent'
    start_date DATE,
    end_date DATE,
    is_published BOOLEAN DEFAULT 1,
    published_by INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (target_group_id) REFERENCES bible_study_groups(id),
    FOREIGN KEY (published_by) REFERENCES users(id)
);

-- ==================== GALLERY & MEDIA ====================
CREATE TABLE IF NOT EXISTS gallery (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_type VARCHAR(50), -- 'image', 'video'
    event_id INTEGER,
    album_name VARCHAR(100),
    tags TEXT,
    uploaded_by INTEGER,
    upload_date DATE DEFAULT CURRENT_DATE,
    view_count INTEGER DEFAULT 0,
    is_featured BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events(id),
    FOREIGN KEY (uploaded_by) REFERENCES users(id)
);

-- ==================== NOTIFICATIONS ====================
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(50), -- 'system', 'event', 'prayer', 'attendance', 'contribution'
    related_id INTEGER,
    is_read BOOLEAN DEFAULT 0,
    is_important BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    read_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ==================== AUDIT LOG ====================
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action VARCHAR(100) NOT NULL, -- 'login', 'logout', 'create', 'update', 'delete'
    table_name VARCHAR(50),
    record_id INTEGER,
    old_values TEXT,
    new_values TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ==================== SETTINGS & CONFIGURATIONS ====================
CREATE TABLE IF NOT EXISTS system_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    setting_key VARCHAR(100) UNIQUE NOT NULL,
    setting_value TEXT,
    setting_type VARCHAR(50), -- 'string', 'integer', 'boolean', 'json'
    category VARCHAR(50), -- 'general', 'email', 'sms', 'finance', 'attendance'
    description TEXT,
    is_public BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ==================== INDEXES FOR PERFORMANCE ====================
CREATE INDEX IF NOT EXISTS idx_members_registration_number ON members(registration_number);
CREATE INDEX IF NOT EXISTS idx_members_status ON members(status);
CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(attendance_date);
CREATE INDEX IF NOT EXISTS idx_attendance_member_date ON attendance(member_id, attendance_date);
CREATE INDEX IF NOT EXISTS idx_events_date ON events(start_date);
CREATE INDEX IF NOT EXISTS idx_events_status ON events(event_status);
CREATE INDEX IF NOT EXISTS idx_prayer_status ON prayer_requests(status);
CREATE INDEX IF NOT EXISTS idx_prayer_member ON prayer_requests(member_id);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, is_read);
CREATE INDEX IF NOT EXISTS idx_contributions_member ON contributions(member_id);
CREATE INDEX IF NOT EXISTS idx_contributions_date ON contributions(created_at);

-- ==================== VIEWS FOR REPORTING ====================
CREATE VIEW IF NOT EXISTS vw_member_attendance_summary AS
SELECT 
    m.id AS member_id,
    m.full_name,
    m.registration_number,
    m.course,
    COUNT(a.id) AS total_attendance,
    SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) AS present_count,
    SUM(CASE WHEN a.status = 'absent' THEN 1 ELSE 0 END) AS absent_count,
    SUM(CASE WHEN a.status = 'late' THEN 1 ELSE 0 END) AS late_count,
    MAX(a.attendance_date) AS last_attendance
FROM members m
LEFT JOIN attendance a ON m.id = a.member_id
GROUP BY m.id, m.full_name, m.registration_number, m.course;

CREATE VIEW IF NOT EXISTS vw_event_participation AS
SELECT 
    e.id AS event_id,
    e.title,
    e.event_type,
    e.start_date,
    COUNT(DISTINCT a.member_id) AS total_participants,
    COUNT(DISTINCT CASE WHEN a.status = 'present' THEN a.member_id END) AS present_count,
    COUNT(DISTINCT CASE WHEN a.status = 'absent' THEN a.member_id END) AS absent_count
FROM events e
LEFT JOIN attendance a ON e.id = a.event_id
GROUP BY e.id, e.title, e.event_type, e.start_date;

CREATE VIEW IF NOT EXISTS vw_financial_summary AS
SELECT 
    strftime('%Y-%m', c.created_at) AS month_year,
    c.contribution_type,
    COUNT(*) AS transaction_count,
    SUM(c.amount) AS total_amount,
    AVG(c.amount) AS average_amount
FROM contributions c
WHERE c.status = 'confirmed'
GROUP BY strftime('%Y-%m', c.created_at), c.contribution_type;

-- ==================== DEFAULT DATA ====================

-- Insert default admin user
INSERT OR IGNORE INTO users (username, password_hash, full_name, email, role, is_active) 
VALUES ('admin', '$2b$12$YOUR_HASHED_PASSWORD_HERE', 'System Administrator', 'admin@kmtc-cu.com', 'admin', 1);

-- Insert default system settings
INSERT OR IGNORE INTO system_settings (setting_key, setting_value, setting_type, category, description) VALUES
('system_name', 'KMTC Meru Christian Union Management System', 'string', 'general', 'Name of the system'),
('system_version', '1.0.0', 'string', 'general', 'System version'),
('campus_name', 'KMTC Meru Campus', 'string', 'general', 'Name of the campus'),
('cu_theme_verse', '1 Timothy 4:12', 'string', 'general', 'Current CU theme verse'),
('cu_theme', 'Setting an Example in Speech, Conduct, Love, Faith and Purity', 'string', 'general', 'Current CU theme'),
('attendance_threshold', '75', 'integer', 'attendance', 'Minimum attendance percentage required'),
('contribution_month', strftime('%m', 'now'), 'integer', 'finance', 'Current contribution month'),
('contribution_year', strftime('%Y', 'now'), 'integer', 'finance', 'Current contribution year');

-- Insert default ministries
INSERT OR IGNORE INTO ministries (ministry_code, name, description, ministry_type, status) VALUES
('MIN-2024-001', 'Praise and Worship', 'Leads congregation in worship through music and song', 'worship', 'active'),
('MIN-2024-002', 'Prayer and Intercession', 'Coordinates prayer meetings and intercession sessions', 'prayer', 'active'),
('MIN-2024-003', 'Ushering and Protocol', 'Manages church entry, seating, and protocol during services', 'ushering', 'active'),
('MIN-2024-004', 'Media and Technology', 'Handles audio, visual, and technology aspects of services', 'media', 'active'),
('MIN-2024-005', 'Evangelism and Outreach', 'Coordinates evangelism activities and community outreach', 'evangelism', 'active'),
('MIN-2024-006', 'Welfare and Hospitality', 'Takes care of member welfare and hospitality needs', 'welfare', 'active');

-- Insert sample events for the current month
INSERT OR IGNORE INTO events (event_code, title, event_type, start_date, venue, event_status) VALUES
('EV-2024-001', 'Sunday Morning Service', 'worship', date('now', 'weekday 0'), 'Main Chapel', 'upcoming'),
('EV-2024-002', 'Wednesday Bible Study', 'bible_study', date('now', 'weekday 3'), 'Room 101', 'upcoming'),
('EV-2024-003', 'Friday Prayer Meeting', 'prayer', date('now', 'weekday 5'), 'Prayer Room', 'upcoming');