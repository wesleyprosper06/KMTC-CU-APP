import sqlite3
import csv
import json
from datetime import datetime
from models import db

class DatabaseUtils:
    @staticmethod
    def backup_database():
        """Create a backup of the database"""
        conn = sqlite3.connect('kmtc_cu.db')
        backup_conn = sqlite3.connect(f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db')
        conn.backup(backup_conn)
        backup_conn.close()
        conn.close()
    
    @staticmethod
    def export_to_csv(table_name, filename=None):
        """Export table data to CSV"""
        if not filename:
            filename = f"{table_name}_{datetime.now().strftime('%Y%m%d')}.csv"
        
        conn = sqlite3.connect('kmtc_cu.db')
        cursor = conn.cursor()
        
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        # Get column names
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [column[1] for column in cursor.fetchall()]
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows)
        
        conn.close()
        return filename
    
    @staticmethod
    def import_from_csv(table_name, filename):
        """Import data from CSV to table"""
        conn = sqlite3.connect('kmtc_cu.db')
        cursor = conn.cursor()
        
        with open(filename, 'r') as f:
            reader = csv.reader(f)
            columns = next(reader)
            
            # Create placeholders for SQL
            placeholders = ', '.join(['?' for _ in columns])
            column_names = ', '.join(columns)
            
            for row in reader:
                cursor.execute(f"INSERT INTO {table_name} ({column_names}) VALUES ({placeholders})", row)
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def run_query(query, params=None):
        """Run a custom SQL query"""
        conn = sqlite3.connect('kmtc_cu.db')
        cursor = conn.cursor()
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        # If it's a SELECT query
        if query.strip().upper().startswith('SELECT'):
            columns = [description[0] for description in cursor.description]
            results = cursor.fetchall()
            conn.close()
            return [dict(zip(columns, row)) for row in results]
        else:
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            return affected
    
    @staticmethod
    def get_database_stats():
        """Get database statistics"""
        conn = sqlite3.connect('kmtc_cu.db')
        cursor = conn.cursor()
        
        stats = {}
        
        # Get table counts
        tables = ['users', 'members', 'events', 'attendance', 'prayer_requests', 
                  'resources', 'contributions', 'ministries']
        
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            stats[table] = cursor.fetchone()[0]
        
        # Get database size
        import os
        stats['database_size_mb'] = os.path.getsize('kmtc_cu.db') / (1024 * 1024)
        
        conn.close()
        return stats
    
    @staticmethod
    def generate_membership_id():
        """Generate a new membership ID"""
        from models import Member
        from datetime import datetime
        
        year = datetime.now().year
        prefix = f"KMTC-CU-{year}"
        
        # Get the last membership ID for this year
        last_member = Member.query.filter(
            Member.membership_id.like(f"{prefix}-%")
        ).order_by(Member.id.desc()).first()
        
        if last_member:
            last_number = int(last_member.membership_id.split('-')[-1])
            new_number = last_number + 1
        else:
            new_number = 1
        
        return f"{prefix}-{str(new_number).zfill(3)}"
    
    @staticmethod
    def generate_event_code():
        """Generate a new event code"""
        from models import Event
        from datetime import datetime
        
        year = datetime.now().year
        prefix = f"EV-{year}"
        
        # Get the last event code for this year
        last_event = Event.query.filter(
            Event.event_code.like(f"{prefix}-%")
        ).order_by(Event.id.desc()).first()
        
        if last_event:
            last_number = int(last_event.event_code.split('-')[-1])
            new_number = last_number + 1
        else:
            new_number = 1
        
        return f"{prefix}-{str(new_number).zfill(3)}"