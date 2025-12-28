from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """User model for authentication and user management"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20))
    registration_number = db.Column(db.String(50), unique=True)
    course = db.Column(db.String(100))
    year_of_study = db.Column(db.Integer)
    role = db.Column(db.String(20), default='member')
    profile_picture = db.Column(db.String(255))
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(10))
    campus_location = db.Column(db.String(100))
    department = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    member = db.relationship('Member', backref='user', uselist=False, cascade='all, delete-orphan')
    created_events = db.relationship('Event', backref='creator', foreign_keys='Event.created_by')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'username': self.username,
            'full_name': self.full_name,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

class Member(db.Model):
    """Member model for Christian Union members"""
    __tablename__ = 'members'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    membership_id = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    registration_number = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    alternative_phone = db.Column(db.String(20))
    course = db.Column(db.String(100), nullable=False)
    year_of_study = db.Column(db.Integer, nullable=False)
    semester = db.Column(db.String(20))
    campus_location = db.Column(db.String(100), default='Meru Campus')
    department = db.Column(db.String(100))
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(10))
    home_county = db.Column(db.String(100))
    home_town = db.Column(db.String(100))
    guardian_name = db.Column(db.String(100))
    guardian_phone = db.Column(db.String(20))
    salvation_date = db.Column(db.Date)
    baptism_date = db.Column(db.Date)
    spiritual_gifts = db.Column(db.Text)
    ministries_involved = db.Column(db.Text)
    talents = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    membership_level = db.Column(db.String(20), default='regular')
    last_attendance_date = db.Column(db.Date)
    total_attendance = db.Column(db.Integer, default=0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    attendance_records = db.relationship('Attendance', backref='member', cascade='all, delete-orphan')
    prayer_requests = db.relationship('PrayerRequest', backref='member', cascade='all, delete-orphan')
    contributions = db.relationship('Contribution', backref='member', cascade='all, delete-orphan')
    ministry_assignments = db.relationship('MinistryAssignment', backref='member', cascade='all, delete-orphan')
    group_memberships = db.relationship('GroupMembership', backref='member', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'membership_id': self.membership_id,
            'full_name': self.full_name,
            'registration_number': self.registration_number,
            'course': self.course,
            'year_of_study': self.year_of_study,
            'email': self.email,
            'phone': self.phone,
            'gender': self.gender,
            'status': self.status,
            'membership_level': self.membership_level,
            'total_attendance': self.total_attendance,
            'last_attendance_date': self.last_attendance_date.isoformat() if self.last_attendance_date else None,
            'created_at': self.created_at.isoformat()
        }
    
    def update_attendance_stats(self):
        """Update attendance statistics"""
        from sqlalchemy import func
        from app import db
        
        # Get latest attendance date
        latest = db.session.query(func.max(Attendance.attendance_date))\
            .filter_by(member_id=self.id, status='present').scalar()
        if latest:
            self.last_attendance_date = latest
        
        # Count total attendance
        total = Attendance.query.filter_by(member_id=self.id, status='present').count()
        self.total_attendance = total
        
        db.session.commit()

class Event(db.Model):
    """Event model for CU activities and meetings"""
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    event_code = db.Column(db.String(50), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    event_type = db.Column(db.String(50), nullable=False)
    category = db.Column(db.String(50))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    venue = db.Column(db.String(200), nullable=False)
    organizer = db.Column(db.String(100))
    speaker = db.Column(db.String(100))
    target_audience = db.Column(db.String(100))
    max_participants = db.Column(db.Integer)
    current_participants = db.Column(db.Integer, default=0)
    event_status = db.Column(db.String(20), default='upcoming')
    registration_required = db.Column(db.Boolean, default=False)
    registration_deadline = db.Column(db.Date)
    budget = db.Column(db.Numeric(10, 2))
    expenses = db.Column(db.Numeric(10, 2), default=0)
    resources_needed = db.Column(db.Text)
    special_notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    attendance_records = db.relationship('Attendance', backref='event', cascade='all, delete-orphan')
    resources = db.relationship('Resource', backref='event', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'event_code': self.event_code,
            'title': self.title,
            'event_type': self.event_type,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'start_time': self.start_time.strftime('%H:%M') if self.start_time else None,
            'end_time': self.end_time.strftime('%H:%M') if self.end_time else None,
            'venue': self.venue,
            'organizer': self.organizer,
            'speaker': self.speaker,
            'event_status': self.event_status,
            'current_participants': self.current_participants,
            'max_participants': self.max_participants,
            'created_at': self.created_at.isoformat()
        }

class Attendance(db.Model):
    """Attendance model for tracking member participation"""
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    attendance_code = db.Column(db.String(50), unique=True, nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    attendance_date = db.Column(db.Date, nullable=False)
    check_in_time = db.Column(db.DateTime)
    check_out_time = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='present')
    service_type = db.Column(db.String(50))
    service_topic = db.Column(db.String(200))
    notes = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    device_id = db.Column(db.String(100))
    location = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint
    __table_args__ = (db.UniqueConstraint('event_id', 'member_id', 'attendance_date', name='unique_attendance'),)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'attendance_code': self.attendance_code,
            'event_id': self.event_id,
            'member_id': self.member_id,
            'attendance_date': self.attendance_date.isoformat(),
            'status': self.status,
            'check_in_time': self.check_in_time.isoformat() if self.check_in_time else None,
            'check_out_time': self.check_out_time.isoformat() if self.check_out_time else None,
            'service_type': self.service_type,
            'service_topic': self.service_topic,
            'created_at': self.created_at.isoformat()
        }

class PrayerRequest(db.Model):
    """Prayer request model for member prayer needs"""
    __tablename__ = 'prayer_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    request_code = db.Column(db.String(50), unique=True, nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='general')
    urgency_level = db.Column(db.String(20), default='normal')
    privacy_level = db.Column(db.String(20), default='public')
    prayer_points = db.Column(db.Text)
    answered = db.Column(db.Boolean, default=False)
    answer_description = db.Column(db.Text)
    answer_date = db.Column(db.Date)
    prayer_count = db.Column(db.Integer, default=0)
    intercessors = db.Column(db.Text)  # JSON array of user IDs
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'request_code': self.request_code,
            'member_id': self.member_id,
            'title': self.title,
            'category': self.category,
            'urgency_level': self.urgency_level,
            'privacy_level': self.privacy_level,
            'answered': self.answered,
            'prayer_count': self.prayer_count,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Resource(db.Model):
    """Resource model for sermons, documents, and study materials"""
    __tablename__ = 'resources'
    
    id = db.Column(db.Integer, primary_key=True)
    resource_code = db.Column(db.String(50), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    resource_type = db.Column(db.String(50), nullable=False)
    category = db.Column(db.String(50))
    file_name = db.Column(db.String(255))
    file_path = db.Column(db.String(500))
    file_size = db.Column(db.Integer)
    file_format = db.Column(db.String(20))
    author = db.Column(db.String(100))
    speaker = db.Column(db.String(100))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))
    language = db.Column(db.String(50), default='English')
    tags = db.Column(db.Text)  # JSON array of tags
    download_count = db.Column(db.Integer, default=0)
    view_count = db.Column(db.Integer, default=0)
    is_featured = db.Column(db.Boolean, default=False)
    is_approved = db.Column(db.Boolean, default=True)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'resource_code': self.resource_code,
            'title': self.title,
            'resource_type': self.resource_type,
            'category': self.category,
            'author': self.author,
            'speaker': self.speaker,
            'file_size': self.file_size,
            'file_format': self.file_format,
            'download_count': self.download_count,
            'view_count': self.view_count,
            'is_featured': self.is_featured,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat()
        }

class Contribution(db.Model):
    """Contribution model for tithes, offerings, and donations"""
    __tablename__ = 'contributions'
    
    id = db.Column(db.Integer, primary_key=True)
    contribution_code = db.Column(db.String(50), unique=True, nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    contribution_type = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(10), default='KES')
    payment_method = db.Column(db.String(50))
    transaction_id = db.Column(db.String(100))
    receipt_number = db.Column(db.String(50))
    purpose = db.Column(db.String(200))
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'))
    month = db.Column(db.Integer)
    year = db.Column(db.Integer)
    status = db.Column(db.String(20), default='confirmed')
    notes = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    confirmed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'contribution_code': self.contribution_code,
            'member_id': self.member_id,
            'contribution_type': self.contribution_type,
            'amount': float(self.amount),
            'currency': self.currency,
            'payment_method': self.payment_method,
            'purpose': self.purpose,
            'month': self.month,
            'year': self.year,
            'status': self.status,
            'receipt_number': self.receipt_number,
            'created_at': self.created_at.isoformat()
        }

class Ministry(db.Model):
    """Ministry model for different CU departments"""
    __tablename__ = 'ministries'
    
    id = db.Column(db.Integer, primary_key=True)
    ministry_code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    vision = db.Column(db.Text)
    mission = db.Column(db.Text)
    objectives = db.Column(db.Text)
    leader_id = db.Column(db.Integer, db.ForeignKey('members.id'))
    assistant_leader_id = db.Column(db.Integer, db.ForeignKey('members.id'))
    meeting_schedule = db.Column(db.Text)
    meeting_venue = db.Column(db.String(200))
    ministry_type = db.Column(db.String(50))
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    leader = db.relationship('Member', foreign_keys=[leader_id])
    assistant_leader = db.relationship('Member', foreign_keys=[assistant_leader_id])
    assignments = db.relationship('MinistryAssignment', backref='ministry', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'ministry_code': self.ministry_code,
            'name': self.name,
            'description': self.description,
            'ministry_type': self.ministry_type,
            'status': self.status,
            'leader_id': self.leader_id,
            'assistant_leader_id': self.assistant_leader_id,
            'meeting_schedule': self.meeting_schedule,
            'meeting_venue': self.meeting_venue,
            'created_at': self.created_at.isoformat()
        }

class MinistryAssignment(db.Model):
    """Ministry assignment model for member ministry roles"""
    __tablename__ = 'ministry_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    ministry_id = db.Column(db.Integer, db.ForeignKey('ministries.id'), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    responsibilities = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint
    __table_args__ = (db.UniqueConstraint('member_id', 'ministry_id', name='unique_ministry_assignment'),)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'member_id': self.member_id,
            'ministry_id': self.ministry_id,
            'role': self.role,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'responsibilities': self.responsibilities,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

class BibleStudyGroup(db.Model):
    """Bible study group model for small groups"""
    __tablename__ = 'bible_study_groups'
    
    id = db.Column(db.Integer, primary_key=True)
    group_code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    leader_id = db.Column(db.Integer, db.ForeignKey('members.id'))
    assistant_leader_id = db.Column(db.Integer, db.ForeignKey('members.id'))
    meeting_day = db.Column(db.String(20))
    meeting_time = db.Column(db.Time)
    meeting_venue = db.Column(db.String(200))
    study_topic = db.Column(db.String(200))
    current_book = db.Column(db.String(100))
    target_members = db.Column(db.Integer, default=15)
    current_members = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    leader = db.relationship('Member', foreign_keys=[leader_id])
    assistant_leader = db.relationship('Member', foreign_keys=[assistant_leader_id])
    members = db.relationship('GroupMembership', backref='group', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'group_code': self.group_code,
            'name': self.name,
            'description': self.description,
            'leader_id': self.leader_id,
            'assistant_leader_id': self.assistant_leader_id,
            'meeting_day': self.meeting_day,
            'meeting_time': self.meeting_time.strftime('%H:%M') if self.meeting_time else None,
            'meeting_venue': self.meeting_venue,
            'study_topic': self.study_topic,
            'current_book': self.current_book,
            'target_members': self.target_members,
            'current_members': self.current_members,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

class GroupMembership(db.Model):
    """Group membership model for bible study groups"""
    __tablename__ = 'group_memberships'
    
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('bible_study_groups.id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False)
    join_date = db.Column(db.Date, default=datetime.utcnow().date)
    role = db.Column(db.String(50), default='member')
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint
    __table_args__ = (db.UniqueConstraint('group_id', 'member_id', name='unique_group_membership'),)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'group_id': self.group_id,
            'member_id': self.member_id,
            'join_date': self.join_date.isoformat(),
            'role': self.role,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

class Announcement(db.Model):
    """Announcement model for system notifications"""
    __tablename__ = 'announcements'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    announcement_type = db.Column(db.String(50))
    target_audience = db.Column(db.String(50))
    target_group_id = db.Column(db.Integer, db.ForeignKey('bible_study_groups.id'))
    priority = db.Column(db.String(20), default='normal')
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    is_published = db.Column(db.Boolean, default=True)
    published_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'announcement_type': self.announcement_type,
            'target_audience': self.target_audience,
            'priority': self.priority,
            'is_published': self.is_published,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'created_at': self.created_at.isoformat()
        }

class Notification(db.Model):
    """Notification model for user notifications"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50))
    related_id = db.Column(db.Integer)
    is_read = db.Column(db.Boolean, default=False)
    is_important = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read_at = db.Column(db.DateTime)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'message': self.message,
            'notification_type': self.notification_type,
            'is_read': self.is_read,
            'is_important': self.is_important,
            'created_at': self.created_at.isoformat(),
            'read_at': self.read_at.isoformat() if self.read_at else None
        }

class SystemSetting(db.Model):
    """System settings model for configuration"""
    __tablename__ = 'system_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), unique=True, nullable=False)
    setting_value = db.Column(db.Text)
    setting_type = db.Column(db.String(50))
    category = db.Column(db.String(50))
    description = db.Column(db.Text)
    is_public = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_value(self):
        """Get setting value with proper type conversion"""
        if self.setting_type == 'integer':
            return int(self.setting_value) if self.setting_value else 0
        elif self.setting_type == 'boolean':
            return self.setting_value.lower() == 'true'
        elif self.setting_type == 'json':
            import json
            return json.loads(self.setting_value) if self.setting_value else {}
        else:
            return self.setting_value
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'setting_key': self.setting_key,
            'setting_value': self.get_value(),
            'setting_type': self.setting_type,
            'category': self.category,
            'description': self.description,
            'is_public': self.is_public,
            'updated_at': self.updated_at.isoformat()
        }

class AuditLog(db.Model):
    """Audit log model for tracking system activities"""
    __tablename__ = 'audit_log'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    table_name = db.Column(db.String(50))
    record_id = db.Column(db.Integer)
    old_values = db.Column(db.Text)
    new_values = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'table_name': self.table_name,
            'record_id': self.record_id,
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat()
        }