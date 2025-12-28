from models import db, User, Member, Event, Attendance, PrayerRequest, Resource, Contribution
from datetime import datetime, timedelta

class SampleQueries:
    """Sample database queries for the CU system"""
    
    @staticmethod
    def get_active_members():
        """Get all active members"""
        return Member.query.filter_by(status='active').order_by(Member.full_name).all()
    
    @staticmethod
    def get_members_by_course(course):
        """Get members by course"""
        return Member.query.filter_by(course=course, status='active').all()
    
    @staticmethod
    def get_upcoming_events():
        """Get upcoming events"""
        today = datetime.now().date()
        return Event.query.filter(
            Event.start_date >= today,
            Event.event_status == 'upcoming'
        ).order_by(Event.start_date).all()
    
    @staticmethod
    def get_member_attendance(member_id, start_date=None, end_date=None):
        """Get attendance records for a member"""
        query = Attendance.query.filter_by(member_id=member_id, status='present')
        
        if start_date:
            query = query.filter(Attendance.attendance_date >= start_date)
        if end_date:
            query = query.filter(Attendance.attendance_date <= end_date)
        
        return query.order_by(Attendance.attendance_date.desc()).all()
    
    @staticmethod
    def get_event_attendance(event_id):
        """Get attendance for a specific event"""
        return Attendance.query.filter_by(event_id=event_id).all()
    
    @staticmethod
    def get_active_prayer_requests():
        """Get active prayer requests"""
        return PrayerRequest.query.filter_by(status='active').order_by(
            PrayerRequest.created_at.desc()
        ).all()
    
    @staticmethod
    def get_urgent_prayer_requests():
        """Get urgent prayer requests"""
        return PrayerRequest.query.filter_by(
            status='active',
            urgency_level='urgent'
        ).order_by(PrayerRequest.created_at.desc()).all()
    
    @staticmethod
    def get_member_contributions(member_id, year=None, month=None):
        """Get contributions for a member"""
        query = Contribution.query.filter_by(member_id=member_id, status='confirmed')
        
        if year:
            query = query.filter_by(year=year)
        if month:
            query = query.filter_by(month=month)
        
        return query.order_by(Contribution.created_at.desc()).all()
    
    @staticmethod
    def get_monthly_contributions(year, month):
        """Get all contributions for a specific month"""
        return Contribution.query.filter_by(
            year=year,
            month=month,
            status='confirmed'
        ).order_by(Contribution.created_at).all()
    
    @staticmethod
    def get_attendance_summary(start_date, end_date):
        """Get attendance summary for a period"""
        from sqlalchemy import func
        
        result = db.session.query(
            Attendance.attendance_date,
            func.count(Attendance.id).label('total'),
            func.sum(func.case((Attendance.status == 'present', 1), else_=0)).label('present'),
            func.sum(func.case((Attendance.status == 'absent', 1), else_=0)).label('absent')
        ).filter(
            Attendance.attendance_date.between(start_date, end_date)
        ).group_by(Attendance.attendance_date).order_by(Attendance.attendance_date).all()
        
        return result
    
    @staticmethod
    def search_members(search_term):
        """Search members by name, registration number, or course"""
        return Member.query.filter(
            (Member.full_name.contains(search_term)) |
            (Member.registration_number.contains(search_term)) |
            (Member.course.contains(search_term))
        ).filter_by(status='active').all()
    
    @staticmethod
    def get_member_statistics():
        """Get member statistics"""
        from sqlalchemy import func
        
        stats = {}
        
        # Total members
        stats['total_members'] = Member.query.filter_by(status='active').count()
        
        # By course
        stats['by_course'] = db.session.query(
            Member.course,
            func.count(Member.id).label('count')
        ).filter_by(status='active').group_by(Member.course).all()
        
        # By year of study
        stats['by_year'] = db.session.query(
            Member.year_of_study,
            func.count(Member.id).label('count')
        ).filter_by(status='active').group_by(Member.year_of_study).all()
        
        # By gender
        stats['by_gender'] = db.session.query(
            Member.gender,
            func.count(Member.id).label('count')
        ).filter_by(status='active').group_by(Member.gender).all()
        
        return stats