import sqlite3
import os

# Check if database exists
if os.path.exists('kmtc_cu.db'):
    print("✅ Database exists")
    
    conn = sqlite3.connect('kmtc_cu.db')
    cursor = conn.cursor()
    
    # Check tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"📊 Found {len(tables)} tables:")
    for table in tables:
        print(f"   - {table[0]}")
    
    # Check members table structure
    cursor.execute("PRAGMA table_info(members)")
    columns = cursor.fetchall()
    print("\n📋 Members table columns:")
    for col in columns:
        print(f"   - {col[1]} ({col[2]})")
    
    # Check current members
    cursor.execute("SELECT COUNT(*) FROM members")
    count = cursor.fetchone()[0]
    print(f"\n👥 Current members in database: {count}")
    
    conn.close()
else:
    print("❌ Database does not exist!")