"""
Test script to check and update employer approval status (PostgreSQL)
"""

import psycopg2
from config import Config

# Connect to database
conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

# Check employer approval status
cursor.execute("""
    SELECT u.user_id, u.email, u.is_approved, e.company_name 
    FROM users u 
    LEFT JOIN employers e ON u.user_id = e.user_id 
    WHERE u.role = 'employer'
""")

print("\nEmployer Approval Status:")
print("=" * 80)
for row in cursor.fetchall():
    user_id, email, is_approved, company_name = row
    status = "✓ Approved" if is_approved else "✗ Not Approved"
    print(f"ID: {user_id} | {email:30} | {status:15} | Company: {company_name or 'N/A'}")

cursor.close()
conn.close()
print("=" * 80)
