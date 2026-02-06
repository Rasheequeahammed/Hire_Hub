"""
Debug authentication for a user
"""

import psycopg2
import bcrypt
from config import Config
import sys

if len(sys.argv) < 3:
    print("Usage: python debug_auth.py <email> <password>")
    sys.exit(1)

email = sys.argv[1]
password = sys.argv[2]

# Connect to database
conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

# Get user
cursor.execute("SELECT user_id, email, password_hash, role, is_active, is_approved FROM users WHERE email = %s", (email,))
user = cursor.fetchone()

if not user:
    print(f"❌ User not found: {email}")
    cursor.close()
    conn.close()
    sys.exit(1)

user_id, email_db, password_hash, role, is_active, is_approved = user

print(f"\n📋 User Information:")
print(f"  User ID: {user_id}")
print(f"  Email: {email_db}")
print(f"  Role: {role}")
print(f"  Active: {'✅ Yes' if is_active else '❌ No'}")
print(f"  Approved: {'✅ Yes' if is_approved else '❌ No'}")

# Test password
try:
    password_bytes = password.encode('utf-8')
    hash_bytes = password_hash.encode('utf-8')
    
    if bcrypt.checkpw(password_bytes, hash_bytes):
        print(f"\n✅ Password is CORRECT!")
    else:
        print(f"\n❌ Password is INCORRECT!")
        
except Exception as e:
    print(f"\n❌ Error checking password: {e}")

# Check login eligibility
print(f"\n🔐 Login Eligibility:")
if not is_active:
    print(f"  ❌ Account is INACTIVE - cannot login")
elif role == 'employer' and not is_approved:
    print(f"  ⚠️  Employer account NOT APPROVED - limited access")
    print(f"  💡 Solution: Login as admin and approve, or run: python test_approve.py")
else:
    print(f"  ✅ Account is eligible to login")

cursor.close()
conn.close()
