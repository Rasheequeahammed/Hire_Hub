"""
Check users table script (PostgreSQL)
"""

import psycopg2
from config import Config

conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

cursor.execute("SELECT user_id, email, role, is_active, is_approved FROM users")
print("\nAll Users:")
print("=" * 100)
print(f"{'ID':<5} {'Email':<30} {'Role':<12} {'Active':<8} {'Approved':<10}")
print("=" * 100)

for row in cursor.fetchall():
    user_id, email, role, is_active, is_approved = row
    active = "Yes" if is_active else "No"
    approved = "Yes" if is_approved else "No"
    print(f"{user_id:<5} {email:<30} {role:<12} {active:<8} {approved:<10}")

cursor.close()
conn.close()
print("=" * 100)
