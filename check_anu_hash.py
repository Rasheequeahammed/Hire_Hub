"""
Check anu123 user password hash details
"""

import psycopg2
from config import Config

conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

cursor.execute("SELECT user_id, email, password_hash, LENGTH(password_hash), role, is_active, is_approved FROM users WHERE email = 'anu123@gmail.com'")
user = cursor.fetchone()

if user:
    user_id, email, password_hash, hash_len, role, is_active, is_approved = user
    
    print(f"\n📋 User: {email}")
    print(f"   ID: {user_id}")
    print(f"   Role: {role}")
    print(f"   Active: {is_active}")
    print(f"   Approved: {is_approved}")
    print(f"\n🔐 Password Hash:")
    print(f"   Length: {hash_len} characters")
    print(f"   First 20 chars: {password_hash[:20]}")
    print(f"   Last 20 chars: {password_hash[-20:]}")
    print(f"   Full hash: {password_hash}")
    print(f"   Hash type: {type(password_hash)}")
    
    # Check if it looks like a valid bcrypt hash
    if password_hash.startswith('$2b$') or password_hash.startswith('$2a$') or password_hash.startswith('$2y$'):
        print(f"\n✅ Hash format looks valid (bcrypt)")
    else:
        print(f"\n❌ Hash format looks INVALID - doesn't start with $2b$ or $2a$")
        print(f"   Starts with: {password_hash[:10]}")
else:
    print("User not found!")

cursor.close()
conn.close()
