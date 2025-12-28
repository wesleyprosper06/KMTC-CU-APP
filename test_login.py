# test_login.py
import sqlite3
import hashlib

def test_login():
    conn = sqlite3.connect('kmtc_cu.db')
    cursor = conn.cursor()
    
    # Check admin user
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    admin = cursor.fetchone()
    
    if admin:
        print(f"Admin user found:")
        print(f"ID: {admin[0]}")
        print(f"Username: {admin[1]}")
        print(f"Email: {admin[2]}")
        print(f"Password hash: {admin[3][:50]}...")
        print(f"Full name: {admin[4]}")
        print(f"Registration number: {admin[5]}")
        print(f"Role: {admin[9]}")
        
        # Test password
        test_password = "admin123"
        hashed_test = hashlib.sha256(test_password.encode()).hexdigest()
        print(f"\nTest password hash: {hashed_test}")
        print(f"Match: {admin[3] == hashed_test}")
    else:
        print("Admin user not found!")
    
    conn.close()

if __name__ == '__main__':
    test_login()