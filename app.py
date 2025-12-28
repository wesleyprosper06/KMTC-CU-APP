# app.py - COMPLETE WORKING VERSION
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
import sqlite3
import os
import hashlib
import random
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = 'kmtc-cu-secret-key-2024'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Daily Bible verses database
BIBLE_VERSES = [
    {"verse": "John 3:16", "text": "For God so loved the world that he gave his one and only Son, that whoever believes in him shall not perish but have eternal life."},
    {"verse": "Philippians 4:13", "text": "I can do all this through him who gives me strength."},
    {"verse": "Jeremiah 29:11", "text": "For I know the plans I have for you, declares the LORD, plans to prosper you and not to harm you, plans to give you hope and a future."},
    {"verse": "Romans 8:28", "text": "And we know that in all things God works for the good of those who love him, who have been called according to his purpose."},
    {"verse": "Psalm 23:1", "text": "The LORD is my shepherd, I lack nothing."},
    {"verse": "Proverbs 3:5-6", "text": "Trust in the LORD with all your heart and lean not on your own understanding; in all your ways submit to him, and he will make your paths straight."},
]

# ==================== HELPER FUNCTIONS ====================

def get_db():
    """Get database connection"""
    conn = sqlite3.connect('kmtc_cu.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_hash, provided_password):
    """Verify password"""
    if not stored_hash:
        return False
    return stored_hash == hash_password(provided_password)

def get_daily_verse():
    """Get today's Bible verse"""
    today = date.today()
    day_of_year = today.timetuple().tm_yday
    verse_index = day_of_year % len(BIBLE_VERSES)
    return BIBLE_VERSES[verse_index]

def get_random_verse():
    """Get random Bible verse"""
    return random.choice(BIBLE_VERSES)

def init_db():
    """Initialize database with all tables"""
    conn = get_db()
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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Members table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            date_joined DATE DEFAULT CURRENT_DATE,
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
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
    ''')
    
    # Attendance table - FIXED VERSION
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            event_id INTEGER,
            event_title TEXT,
            attendance_date DATE NOT NULL,
            status TEXT DEFAULT 'present',
            check_in_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            marked_by INTEGER DEFAULT NULL,
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES users(id),
            FOREIGN KEY (event_id) REFERENCES events(id),
            FOREIGN KEY (marked_by) REFERENCES users(id)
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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Resources table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resources (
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
    
    # Check if admin exists
    cursor.execute("SELECT id FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        # Create admin with password "admin123"
        admin_hash = hash_password("admin123")
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, registration_number, role)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('admin', 'admin@kmtccu.org', admin_hash, 'System Administrator', 'ADMIN001', 'admin'))
        admin_id = cursor.lastrowid
        cursor.execute('INSERT INTO members (user_id) VALUES (?)', (admin_id,))
        
        # Create test user
        test_hash = hash_password("test123")
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, registration_number, course, year_of_study)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('testuser', 'test@kmtccu.org', test_hash, 'Test User', 'STU001', 'Medicine', 2))
        test_id = cursor.lastrowid
        cursor.execute('INSERT INTO members (user_id) VALUES (?)', (test_id,))
        
        # Add sample events
        cursor.execute('''
            INSERT INTO events (title, event_type, event_date, start_time, venue, description, speaker, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', ('Sunday Fellowship', 'worship', '2024-03-31', '09:00', 'Main Hall', 'Weekly Sunday Service', 'Pastor John', admin_id))
        
        cursor.execute('''
            INSERT INTO events (title, event_type, event_date, start_time, venue, description, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('Bible Study', 'bible_study', '2024-04-02', '17:00', 'Room 101', 'Study of John Chapter 1', admin_id))
    
    conn.commit()
    conn.close()

def check_and_fix_db():
    """Check database schema and fix if needed"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Check if attendance table exists and has marked_by column
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='attendance'")
        if cursor.fetchone():
            # Table exists, check columns
            cursor.execute("PRAGMA table_info(attendance)")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            if 'marked_by' not in column_names:
                print("❌ Attendance table missing 'marked_by' column. Fixing schema...")
                # Drop and recreate table
                cursor.execute("DROP TABLE attendance")
                print("✅ Old attendance table dropped.")
                
                # Recreate with correct schema
                cursor.execute('''
                    CREATE TABLE attendance (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        member_id INTEGER NOT NULL,
                        event_id INTEGER,
                        event_title TEXT,
                        attendance_date DATE NOT NULL,
                        status TEXT DEFAULT 'present',
                        check_in_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        marked_by INTEGER DEFAULT NULL,
                        remarks TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (member_id) REFERENCES users(id),
                        FOREIGN KEY (event_id) REFERENCES events(id),
                        FOREIGN KEY (marked_by) REFERENCES users(id)
                    )
                ''')
                print("✅ Attendance table recreated with correct schema.")
            else:
                print("✅ Database schema is correct.")
        else:
            print("ℹ️ Attendance table doesn't exist yet. It will be created.")
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        conn.close()
        # Force recreation
        import os
        if os.path.exists('kmtc_cu.db'):
            os.remove('kmtc_cu.db')
            print("🗑️ Database deleted due to errors.")

# ==================== DATABASE INITIALIZATION ====================

print("\n" + "="*50)
print("📊 DATABASE INITIALIZATION")
print("="*50)

# Check and fix database schema first
check_and_fix_db()

# Then initialize database (creates missing tables)
init_db()

print("✅ Database initialized successfully!")
print("="*50 + "\n")

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'site.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== ROUTES ====================

@app.route('/')
def home():
    # If user is logged in, go to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    # Otherwise show the public landing page
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Please enter both username and password', 'error')
            return render_template('login.html')
        
        conn = get_db()
        
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM users 
            WHERE username = ? OR email = ?
        ''', (username, username))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            if verify_password(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['full_name'] = user['full_name']
                session['role'] = user['role']
                session['is_admin'] = (user['role'] == 'admin')
                
                # Get random verse for login greeting
                login_verse = get_random_verse()
                session['login_verse'] = login_verse
                
                flash(f'Welcome back, {user["full_name"]}!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid password', 'error')
        else:
            flash('User not found', 'error')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    # Get daily verse
    daily_verse = get_daily_verse()
    
    # Get stats
    stats = {}
    if session.get('is_admin'):
        conn = get_db()
        # Count total members
        total_members = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'member'").fetchone()[0]
        conn.close()
        
        stats['total_members'] = total_members
        stats['upcoming_events'] = 2  # Example
        stats['pending_prayers'] = 1  # Example
        stats['available_resources'] = 0  # Example
    else:
        stats['attendance_rate'] = 85  # Example
        stats['events_attended'] = 12  # Example
        stats['upcoming_events'] = 2  # Example
        stats['available_resources'] = 0  # Example
        stats['marked_today'] = False  # Example
    
    return render_template('dashboard.html',
                        stats=stats,
                        daily_verse=daily_verse,
                        login_verse=session.get('login_verse'))

@app.route('/mark_attendance', methods=['GET', 'POST'])
def mark_attendance():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    if session.get('is_admin'):
        flash('Admins cannot mark their own attendance', 'info')
        return redirect(url_for('attendance'))
    
    today = date.today().strftime('%Y-%m-%d')
    
    if request.method == 'POST':
        event_id = request.form.get('event_id')
        status = request.form.get('status', 'present')
        remarks = request.form.get('remarks', '')
        
        conn = get_db()
        
        # Get event details if event_id provided
        event_title = "Daily Check-in"
        if event_id:
            event = conn.execute('SELECT title FROM events WHERE id = ?', (event_id,)).fetchone()
            if event:
                event_title = event['title']
        
        # Mark attendance
        conn.execute('''
            INSERT INTO attendance (member_id, event_id, event_title, attendance_date, status, 
                                marked_by, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (session['user_id'], event_id, event_title, today, status, 
            session['user_id'], remarks))
        
        conn.commit()
        conn.close()
        
        flash('Attendance marked successfully!', 'success')
        return redirect(url_for('view_attendance'))
    
    # GET request - show form
    conn = get_db()
    today_events = conn.execute('''
        SELECT * FROM events 
        WHERE event_date = ?
        ORDER BY start_time
    ''', (today,)).fetchall()
    conn.close()
    
    return render_template('mark_attendance.html', 
                        today_events=today_events,
                        today=today)

@app.route('/attendance')
def attendance():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    if not session.get('is_admin'):
        return redirect(url_for('view_attendance'))
    
    # Admin attendance view
    today = date.today().strftime('%Y-%m-%d')
    
    conn = get_db()
    
    # Get all members
    members = conn.execute('''
        SELECT u.id, u.full_name, u.registration_number, u.course,
            CASE WHEN a.id IS NOT NULL THEN 1 ELSE 0 END as marked_today
        FROM users u
        LEFT JOIN attendance a ON u.id = a.member_id AND a.attendance_date = ?
        WHERE u.role = 'member' AND u.is_active = 1
        ORDER BY u.full_name
    ''', (today,)).fetchall()
    
    # Get today's attendance summary
    today_summary = conn.execute('''
        SELECT 
            COUNT(*) as total_marked,
            SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) as present,
            SUM(CASE WHEN status = 'absent' THEN 1 ELSE 0 END) as absent,
            SUM(CASE WHEN status = 'late' THEN 1 ELSE 0 END) as late
        FROM attendance 
        WHERE attendance_date = ?
    ''', (today,)).fetchone()
    
    # Get attendance history
    attendance_history = conn.execute('''
        SELECT a.*, u.full_name as member_name
        FROM attendance a
        LEFT JOIN users u ON a.member_id = u.id
        ORDER BY a.attendance_date DESC, a.created_at DESC
        LIMIT 20
    ''').fetchall()
    
    # Count total members
    total_members = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'member'").fetchone()[0]
    
    conn.close()
    
    member_stats = {
        'total_members': total_members,
        'marked_today': today_summary['total_marked'] if today_summary else 0
    }
    
    return render_template('attendance.html',
                        members=members,
                        today_summary=today_summary,
                        attendance_history=attendance_history,
                        member_stats=member_stats,
                        today=today)

@app.route('/view_attendance')
def view_attendance():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    conn = get_db()
    
    if session.get('is_admin'):
        # Admin sees all attendance
        user_attendance = conn.execute('''
            SELECT a.*, u.full_name as member_name
            FROM attendance a
            LEFT JOIN users u ON a.member_id = u.id
            ORDER BY a.attendance_date DESC
            LIMIT 50
        ''').fetchall()
        
        # Get member count
        member_count = conn.execute('''
            SELECT COUNT(*) as count FROM users WHERE role = 'member' AND is_active = 1
        ''').fetchone()['count']
        
        stats = {
            'total_members': member_count,
            'total_records': len(user_attendance)
        }
    else:
        # Member sees their own attendance
        user_attendance = conn.execute('''
            SELECT * FROM attendance 
            WHERE member_id = ? 
            ORDER BY attendance_date DESC
        ''', (session['user_id'],)).fetchall()
        
        # Calculate attendance stats
        total = len(user_attendance)
        present = sum(1 for record in user_attendance if record['status'] == 'present')
        rate = round((present / total * 100) if total > 0 else 0, 1)
        
        # Check if marked today
        today = date.today().strftime('%Y-%m-%d')
        marked_today = conn.execute('''
            SELECT id FROM attendance 
            WHERE member_id = ? AND attendance_date = ?
            LIMIT 1
        ''', (session['user_id'], today)).fetchone() is not None
        
        stats = {
            'total': total,
            'present': present,
            'rate': rate,
            'marked_today': marked_today
        }
    
    conn.close()
    
    return render_template('view_attendance.html',
                        attendance=user_attendance,
                        stats=stats)

@app.route('/events')
def events():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    conn = get_db()
    events_list = conn.execute('''
        SELECT * FROM events 
        WHERE event_date >= DATE('now') 
        ORDER BY event_date, start_time
    ''').fetchall()
    
    conn.close()
    
    return render_template('events.html', events=events_list)

@app.route('/view_events')
def view_events():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    # Redirect to events page (same for now)
    return redirect(url_for('events'))

@app.route('/prayer')
def prayer():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    conn = get_db()
    
    if session.get('is_admin'):
        prayers = conn.execute('''
            SELECT pr.*, u.full_name 
            FROM prayer_requests pr
            LEFT JOIN users u ON pr.user_id = u.id
            ORDER BY pr.created_at DESC
        ''').fetchall()
    else:
        prayers = conn.execute('''
            SELECT pr.*, u.full_name 
            FROM prayer_requests pr
            LEFT JOIN users u ON pr.user_id = u.id
            WHERE pr.anonymous = 0 OR pr.user_id = ?
            ORDER BY pr.created_at DESC
        ''', (session['user_id'],)).fetchall()
    
    conn.close()
    
    return render_template('prayer.html', prayers=prayers)

@app.route('/submit_prayer', methods=['POST'])
def submit_prayer():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    request_text = request.form.get('prayer_request', '').strip()
    category = request.form.get('category', 'personal')
    urgency = request.form.get('urgency', 'normal')
    anonymous = 1 if request.form.get('anonymous') else 0
    
    if not request_text:
        flash('Please enter your prayer request', 'error')
        return redirect(url_for('prayer'))
    
    conn = get_db()
    conn.execute('''
        INSERT INTO prayer_requests (user_id, request_text, category, urgency, anonymous)
        VALUES (?, ?, ?, ?, ?)
    ''', (session['user_id'], request_text, category, urgency, anonymous))
    
    conn.commit()
    conn.close()
    
    flash('Prayer request submitted successfully!', 'success')
    return redirect(url_for('prayer'))

@app.route('/resources')
def resources():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    if not session.get('is_admin'):
        return redirect(url_for('view_resources'))
    
    conn = get_db()
    resources_list = conn.execute('''
        SELECT r.*, u.full_name as uploaded_by_name 
        FROM resources r
        LEFT JOIN users u ON r.uploaded_by = u.id
        ORDER BY r.created_at DESC
    ''').fetchall()
    
    conn.close()
    
    return render_template('resources.html', resources=resources_list)

@app.route('/view_resources')
def view_resources():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    conn = get_db()
    resources_list = conn.execute('''
        SELECT r.*, u.full_name as uploaded_by_name 
        FROM resources r
        LEFT JOIN users u ON r.uploaded_by = u.id
        ORDER BY r.created_at DESC
    ''').fetchall()
    
    conn.close()
    
    return render_template('view_resources.html', resources=resources_list)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        registration_number = request.form.get('registration_number', '').strip().upper()
        course = request.form.get('course', '')
        year_of_study = request.form.get('year_of_study', '')
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        if len(password) < 6:
            errors.append('Password must be at least 6 characters')
        if password != confirm_password:
            errors.append('Passwords do not match')
        if len(registration_number) < 3:
            errors.append('Registration number is required')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('register.html')
        
        conn = get_db()
        
        # Check if user exists
        existing = conn.execute('''
            SELECT id FROM users WHERE username = ? OR email = ? OR registration_number = ?
        ''', (username, email, registration_number)).fetchone()
        
        if existing:
            conn.close()
            flash('Username, email or registration number already exists', 'error')
            return render_template('register.html')
        
        # Create user
        password_hash = hash_password(password)
        try:
            user_id = conn.execute('''
                INSERT INTO users (username, email, password_hash, full_name, registration_number, course, year_of_study, phone)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, email, password_hash, full_name, registration_number, course, year_of_study, phone)).lastrowid
            
            # Create member record
            conn.execute('INSERT INTO members (user_id) VALUES (?)', (user_id,))
            
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'error')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('login'))

# ==================== API ENDPOINTS ====================

@app.route('/api/daily_verse')
def api_daily_verse():
    return jsonify(get_daily_verse())

@app.route('/api/random_verse')
def api_random_verse():
    return jsonify(get_random_verse())

@app.route('/api/public_stats')
def api_public_stats():
    conn = get_db()
    members = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'member' AND is_active = 1").fetchone()[0]
    events = conn.execute("SELECT COUNT(*) FROM events WHERE event_date >= DATE('now')").fetchone()[0]
    conn.close()
    return jsonify({'members': members, 'events': events})

if __name__ == '__main__':
    # Get port from environment or use 5000
    port = int(os.environ.get("PORT", 5000))
    
    # PythonAnywhere needs 0.0.0.0
    app.run(host='0.0.0.0', port=port)
    
    print("\n" + "="*50)
    print("🚀 KMTC CU SYSTEM")
    print("="*50)
    print("✨ Features:")
    print("   1. Members mark their own attendance")
    print("   2. Daily Bible verse on dashboard")
    print("   3. Random scripture on login")
    print("   4. Admin can see member counts")
    print("\n🌐 Open: http://localhost:5000")
    print("👑 Admin: admin / admin123")
    print("👤 Test: testuser / test123")
    print("="*50)
    app.run(debug=True, port=5000)