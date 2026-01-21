"""
Reset password for a specific user
"""

import psycopg2
import bcrypt
from config import Config
import sys

if len(sys.argv) < 3:
    print("Usage: python reset_user_password.py <email> <new_password>")
    sys.exit(1)

email = sys.argv[1]
new_password = sys.argv[2]

# Create new password hash
password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# Connect and update
conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

cursor.execute("UPDATE users SET password_hash = %s WHERE email = %s", 
               (password_hash, email))
conn.commit()

if cursor.rowcount > 0:
    print(f"✓ Password updated successfully for {email}!")
    print(f"New password: {new_password}")
else:
    print(f"✗ User not found: {email}")

cursor.close()
conn.close()
