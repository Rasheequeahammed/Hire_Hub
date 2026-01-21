"""
Script to fix admin password (PostgreSQL)
"""

import psycopg2
import bcrypt
from config import Config

# Create new password hash
new_password = "admin123"
password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# Connect and update
conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

cursor.execute("UPDATE users SET password_hash = %s WHERE email = %s", 
               (password_hash, 'admin@hirehub.com'))
conn.commit()

print(f"✓ Admin password updated successfully!")
print(f"Email: admin@hirehub.com")
print(f"Password: {new_password}")

cursor.close()
conn.close()
