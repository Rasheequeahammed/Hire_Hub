"""
Debug authentication for athul123@gmail.com
"""

import psycopg2
import bcrypt
from config import Config

email = 'athul123@gmail.com'
password = '12345678'

# Connect to database
conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

# Get user
cursor.execute("SELECT user_id, email, password_hash, role, is_active, is_approved FROM users WHERE email = %s", (email,))
user = cursor.fetchone()

if not user:
    print(f"❌ User not found: {email}")
    print("\n💡 The user might not have been created properly.")
    print("Try creating the account again through the website.")
else:
    user_id, email_db, password_hash, role, is_active, is_approved = user
    
    print(f"\n📋 User Information:")
    print(f"  User ID: {user_id}")
    print(f"  Email: {email_db}")
    print(f"  Role: {role}")
    print(f"  Active: {'✅ Yes' if is_active else '❌ No'}")
    print(f"  Approved: {'✅ Yes' if is_approved else '❌ No'}")
    print(f"  Password Hash Length: {len(password_hash)} chars")
    
    # Test password
    try:
        password_bytes = password.encode('utf-8')
        hash_bytes = password_hash.encode('utf-8')
        
        if bcrypt.checkpw(password_bytes, hash_bytes):
            print(f"\n✅ Password is CORRECT!")
        else:
            print(f"\n❌ Password is INCORRECT!")
            print(f"\n💡 Solution: Reset password using:")
            print(f'   python reset_user_password.py "{email}" "12345678"')
            
    except Exception as e:
        print(f"\n❌ Error checking password: {e}")
        print(f"\n💡 Password hash might be corrupted. Reset it with:")
        print(f'   python reset_user_password.py "{email}" "12345678"')
    
    # Check login eligibility
    print(f"\n🔐 Login Eligibility:")
    if not is_active:
        print(f"  ❌ Account is INACTIVE")
    elif role == 'employer' and not is_approved:
        print(f"  ⚠️  Employer NOT APPROVED")
    else:
        print(f"  ✅ Account can login")

cursor.close()
conn.close()
