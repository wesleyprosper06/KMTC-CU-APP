import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import session, redirect, url_for, flash
import re

def hash_password(password):
    """Hash a password for storing"""
    return generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)

def verify_password(stored_hash, provided_password):
    """Verify a stored password against one provided by user"""
    return check_password_hash(stored_hash, provided_password)

def validate_registration(username, email, registration_number, password):
    """Validate registration data"""
    errors = []
    
    if len(username) < 3:
        errors.append("Username must be at least 3 characters")
    
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        errors.append("Invalid email format")
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters")
    
    if not any(char.isdigit() for char in password):
        errors.append("Password must contain at least one number")
    
    return errors

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page', 'error')
            return redirect(url_for('login'))
        
        if session.get('role') != 'admin':
            flash('Admin access required', 'error')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current user from session"""
    if 'user_id' not in session:
        return None
    
    conn = sqlite3.connect('kmtc_cu.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.*, m.department, m.spiritual_gifts, m.areas_of_service, m.status as member_status
        FROM users u 
        LEFT JOIN members m ON u.id = m.user_id
        WHERE u.id = ?
    ''', (session['user_id'],))
    
    user = cursor.fetchone()
    conn.close()
    
    return user