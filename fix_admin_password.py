"""
Fix Admin Password
Updates the admin password to 'admin123' with proper bcrypt hashing
"""

import mysql.connector
import bcrypt

# Database connection
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='root',
    database='hirehub_db'
)

cursor = conn.cursor()

# Hash the password properly using bcrypt
password = 'admin123'
hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

print(f"Generated password hash: {hashed_password}")

# Update admin password
cursor.execute(
    "UPDATE users SET password_hash = %s WHERE email = 'admin@hirehub.com'",
    (hashed_password,)
)

conn.commit()

# Verify
cursor.execute("SELECT email, role FROM users WHERE email = 'admin@hirehub.com'")
result = cursor.fetchone()

if result:
    print(f"\n✓ Admin password updated successfully!")
    print(f"  Email: {result[0]}")
    print(f"  Role: {result[1]}")
    print(f"\nYou can now login with:")
    print(f"  Email: admin@hirehub.com")
    print(f"  Password: admin123")
else:
    print("✗ Admin user not found!")

cursor.close()
conn.close()
