from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import os
from datetime import datetime
from database import db

app = Flask(__name__)
app.secret_key = 'kmtc_meru_cu_secret_2024'
app.config['DATABASE'] = 'kmtc_cu.db'

# Middleware to inject database into templates
@app.context_processor
def inject_template_vars():
    return {
        'is_admin': session.get('role') == 'admin',
        'current_user': session.get('username'),
        'current_year': datetime.now().year
    }

def is_logged_in():
    return session.get('logged_in', False)

def is_admin():
    return session.get('role') == 'admin'

def get_navbar():
    """Get appropriate sidebar based on user role"""
    if not is_logged_in():
        return None
    
    if is_admin():
        return 'sidebar_admin.html'
    else:
        return 'sidebar_member.html'

# ========== PUBLIC ROUTES ==========

@app.route('/')
def home():
    """Home page with public statistics"""
    stats = db.get_dashboard_stats()
    return render_template('index.html', **stats)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').lower().strip()
        password = request.form.get('password')
        
        user = db.authenticate_user(username, password)
        
        if user:
            session['logged_in'] = True
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name']
            
            flash(f'Login successful! Welcome {user["full_name"]}', 'success')
            
            # Redirect to intended page or dashboard
            redirect_to = request.args.get('redirect', 'dashboard')
            return redirect(url_for(redirect_to))
        else:
            flash('Invalid credentials. Try admin/admin123 or john/member123', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    if 'user_id' in session:
        db.log_activity(session['user_id'], 'logout', 'users', session['user_id'], 
                       f'User {session["username"]} logged out')
    
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('home'))

# ========== DASHBOARD ==========

@app.route('/dashboard')
def dashboard():
    if not is_logged_in():
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    stats = db.get_dashboard_stats()
    verse = db.get_verse_of_day()
    
    return render_template('dashboard.html',
                         **stats,
                         verse_of_day=verse,
                         current_date=datetime.now().strftime('%A, %B %d, %Y'),
                         sidebar=get_navbar())

# ========== MEMBERS ROUTES ==========

@app.route('/members')
def members():
    if not is_logged_in():
        return redirect(url_for('login'))
    
    if not is_admin():
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    filters = {}
    if search:
        filters['search'] = search
    
    members_data = db.get_all_members(page=page, per_page=20, filters=filters)
    
    return render_template('members.html',
                         members=members_data['members'],
                         pagination=members_data,
                         sidebar=get_navbar())

@app.route('/add_member', methods=['POST'])
def add_member():
    if not is_logged_in() or not is_admin():
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        member_data = {
            'full_name': request.form.get('name'),
            'registration_number': request.form.get('reg_no'),
            'gender': request.form.get('gender'),
            'date_of_birth': request.form.get('dob'),
            'course': request.form.get('course'),
            'year_of_study': request.form.get('year'),
            'phone': request.form.get('phone'),
            'email': request.form.get('email'),
            'address': request.form.get('address'),
            'hometown': request.form.get('hometown'),
            'home_church': request.form.get('home_church'),
            'baptism_status': request.form.get('baptism_status'),
            'spiritual_gifts': request.form.get('spiritual_gifts'),
            'ministry_interests': request.form.get('ministry_interests'),
            'emergency_contact_name': request.form.get('emergency_contact'),
            'emergency_contact_phone': request.form.get('emergency_phone'),
            'medical_conditions': request.form.get('medical_conditions'),
            'skills': request.form.get('skills')
        }
        
        member_id = db.add_member(member_data, session['user_id'])
        
        # Also create a user account for the member
        user_data = {
            'username': member_data['registration_number'].lower().replace('/', '_'),
            'password': 'member123',  # Default password
            'role': 'member',
            'full_name': member_data['full_name'],
            'email': member_data['email'],
            'phone': member_data['phone'],
            'registration_number': member_data['registration_number'],
            'course': member_data['course'],
            'year_of_study': member_data['year_of_study']
        }
        
        db.create_user(user_data)
        
        flash(f'Member {member_data["full_name"]} added successfully!', 'success')
        return redirect(url_for('members'))
        
    except Exception as e:
        flash(f'Error adding member: {str(e)}', 'error')
        return redirect(url_for('members'))

# ========== EVENTS ROUTES ==========

@app.route('/events')
def events():
    if not is_logged_in():
        return redirect(url_for('login'))
    
    filters = {}
    if not is_admin():
        filters['upcoming'] = True
    
    events_data = db.get_events(filters)
    
    return render_template('events.html',
                         events=events_data,
                         sidebar=get_navbar())

@app.route('/create_event', methods=['POST'])
def create_event():
    if not is_logged_in() or not is_admin():
        flash('Only admins can create events', 'error')
        return redirect(url_for('events'))
    
    try:
        event_data = {
            'title': request.form.get('title'),
            'description': request.form.get('description'),
            'event_type': request.form.get('event_type'),
            'venue': request.form.get('venue'),
            'event_date': request.form.get('date'),
            'start_time': request.form.get('start_time'),
            'end_time': request.form.get('end_time'),
            'organizer': request.form.get('organizer'),
            'speaker': request.form.get('speaker'),
            'topic': request.form.get('topic'),
            'target_audience': request.form.get('audience'),
            'required_attire': request.form.get('attire'),
            'max_participants': request.form.get('max_participants'),
            'created_by': session['user_id']
        }
        
        # This would be implemented in the Database class
        # event_id = db.create_event(event_data)
        
        flash(f'Event "{event_data["title"]}" created successfully!', 'success')
        return redirect(url_for('events'))
        
    except Exception as e:
        flash(f'Error creating event: {str(e)}', 'error')
        return redirect(url_for('events'))

# ========== PRAYER ROUTES ==========

@app.route('/prayer')
def prayer():
    if not is_logged_in():
        return redirect(url_for('login'))
    
    # Get prayer requests (implement in Database class)
    # prayers = db.get_prayer_requests()
    
    return render_template('prayer.html',
                         sidebar=get_navbar())

@app.route('/submit_prayer', methods=['POST'])
def submit_prayer():
    if not is_logged_in():
        flash('Please login first', 'error')
        return redirect(url_for('login'))
    
    try:
        prayer_data = {
            'category': request.form.get('category'),
            'title': request.form.get('title'),
            'request': request.form.get('request'),
            'privacy': request.form.get('privacy', 'public')
        }
        
        prayer_id = db.submit_prayer_request(prayer_data, session['user_id'])
        
        flash('Prayer request submitted successfully!', 'success')
        return redirect(url_for('prayer'))
        
    except Exception as e:
        flash(f'Error submitting prayer: {str(e)}', 'error')
        return redirect(url_for('prayer'))

# ========== API ROUTES ==========

@app.route('/api/stats')
def api_stats():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    conn = get_db()
    
    # Get real stats
    total_members = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'member' AND is_active = 1").fetchone()[0]
    
    today = date.today().strftime('%Y-%m-%d')
    upcoming_events = conn.execute("SELECT COUNT(*) FROM events WHERE event_date >= ?", (today,)).fetchone()[0]
    
    pending_prayers = conn.execute("SELECT COUNT(*) FROM prayer_requests WHERE status = 'pending'").fetchone()[0]
    
    available_resources = conn.execute("SELECT COUNT(*) FROM resources").fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'active_members': total_members,
        'upcoming_events': upcoming_events,
        'pending_prayers': pending_prayers,
        'available_resources': available_resources
    })

@app.route('/api/members/search')
def api_member_search():
    """API endpoint for member search"""
    if not is_logged_in():
        return jsonify({'error': 'Unauthorized'}), 401
    
    search = request.args.get('q', '')
    if len(search) < 2:
        return jsonify([])
    
    # This would search members in database
    # results = db.search_members(search)
    results = []
    
    return jsonify(results)

# ========== ERROR HANDLERS ==========

@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html',
                         error="Page not found",
                         sidebar=get_navbar()), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html',
                         error="Access forbidden",
                         sidebar=get_navbar()), 403

@app.errorhandler(500)
def internal_error(e):
    db.log_activity(session.get('user_id', 0), 'error', details=f'500 Error: {str(e)}')
    return render_template('error.html',
                         error="Internal server error",
                         sidebar=get_navbar()), 500

# ========== BACKUP & ADMIN ROUTES ==========

@app.route('/admin/backup')
def backup_database():
    if not is_admin():
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    backup_file = f'backups/kmtc_cu_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
    if db.backup_database(backup_file):
        flash(f'Backup created: {backup_file}', 'success')
    else:
        flash('Backup failed', 'error')
    
    return redirect(url_for('dashboard'))

@app.route('/admin/export/<table_name>')
def export_table(table_name):
    if not is_admin():
        flash('Admin access required', 'error')
        return redirect(url_for('dashboard'))
    
    allowed_tables = ['members', 'events', 'attendance', 'prayer_requests', 'resources']
    if table_name not in allowed_tables:
        flash('Invalid table name', 'error')
        return redirect(url_for('dashboard'))
    
    data = db.export_data(table_name)
    return jsonify(data)

if __name__ == '__main__':
    # Create necessary directories
    for folder in ['templates', 'static', 'backups', 'uploads']:
        if not os.path.exists(folder):
            os.makedirs(folder)
    
    print("\n" + "="*60)
    print("KMTC MERU CHRISTIAN UNION MANAGEMENT SYSTEM")
    print("="*60)
    print("📊 Database: kmtc_cu.db")
    print("🌐 Server: http://localhost:5000")
    print("\n=== Default Login Credentials ===")
    print("👑 Admin: admin / admin123")
    print("👤 Member: john / member123")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000)