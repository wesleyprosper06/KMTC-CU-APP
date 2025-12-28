import sqlite3
import os
from datetime import datetime, timedelta

def run_maintenance():
    """Run database maintenance tasks"""
    conn = sqlite3.connect('kmtc_cu.db')
    cursor = conn.cursor()
    
    print("🔧 Running database maintenance...")
    
    # 1. Clean up old activity logs (older than 90 days)
    cutoff_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
    cursor.execute('DELETE FROM activity_log WHERE DATE(created_at) < ?', (cutoff_date,))
    deleted = cursor.rowcount
    print(f"   📝 Deleted {deleted} old activity logs")
    
    # 2. Update event statuses
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("UPDATE events SET status = 'completed' WHERE event_date < ? AND status = 'upcoming'", (today,))
    updated = cursor.rowcount
    print(f"   📅 Updated {updated} past events to 'completed'")
    
    # 3. Archive answered prayer requests (older than 30 days)
    cutoff_prayer = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    cursor.execute('''
        UPDATE prayer_requests 
        SET status = 'archived' 
        WHERE answered = 1 
        AND DATE(updated_at) < ?
    ''', (cutoff_prayer,))
    archived = cursor.rowcount
    print(f"   🙏 Archived {archived} answered prayer requests")
    
    # 4. Vacuum database to reclaim space
    cursor.execute('VACUUM')
    print("   🧹 Database vacuumed")
    
    # 5. Update statistics
    cursor.execute('''
        INSERT INTO activity_log (user_id, action, details)
        VALUES (0, 'maintenance', 'Database maintenance completed')
    ''')
    
    conn.commit()
    conn.close()
    
    print("✅ Maintenance completed successfully!")

def backup_database():
    """Create a timestamped backup"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f'backups/kmtc_cu_backup_{timestamp}.db'
    
    if not os.path.exists('backups'):
        os.makedirs('backups')
    
    import shutil
    shutil.copy2('kmtc_cu.db', backup_file)
    
    print(f"💾 Backup created: {backup_file}")
    return backup_file

if __name__ == '__main__':
    print("🔄 KMTC CU Database Maintenance")
    print("=" * 40)
    
    # Create backup first
    backup_path = backup_database()
    
    # Run maintenance
    run_maintenance()
    
    print("\n🎉 All maintenance tasks completed!")
    print(f"📁 Backup saved to: {backup_path}")