"""
Check sanika user details
"""

import psycopg2
from config import Config

conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = cursor()

cursor.execute("SELECT user_id, email, password_hash, role, is_active, is_approved FROM users WHERE email LIKE '%sanika%'")
users = cursor.fetchall()

print(f"\nFound {len(users)} user(s) with 'sanika' in email:\n")

for user in users:
    user_id, email, password_hash, role, is_active, is_approved = user
    print(f"User ID: {user_id}")
    print(f"Email: {email}")
    print(f"Role: {role}")
    print(f"Active: {is_active}")
    print(f"Approved: {is_approved}")
    print(f"Password hash: {password_hash[:50]}...")
    print(f"Hash length: {len(password_hash)}")
    print()

cursor.close()
conn.close()
