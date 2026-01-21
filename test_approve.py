"""
Test employer approval script (PostgreSQL)
"""

import psycopg2
from config import Config

conn = psycopg2.connect(**Config.DB_CONFIG)
cursor = conn.cursor()

# Get unapproved employers
cursor.execute("""
    SELECT u.user_id, u.email, e.company_name 
    FROM users u 
    LEFT JOIN employers e ON u.user_id = e.user_id 
    WHERE u.role = 'employer' AND u.is_approved = FALSE
""")

unapproved = cursor.fetchall()

if unapproved:
    print(f"\nFound {len(unapproved)} unapproved employer(s):")
    for user_id, email, company in unapproved:
        print(f"  - ID: {user_id}, Email: {email}, Company: {company or 'Not set'}")
        
        # Approve them
        cursor.execute("UPDATE users SET is_approved = TRUE WHERE user_id = %s", (user_id,))
        conn.commit()
        print(f"    ✓ Approved!")
else:
    print("\n✓ No unapproved employers found.")

cursor.close()
conn.close()
