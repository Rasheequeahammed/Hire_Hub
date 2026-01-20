"""Test employer approval"""
import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='root',
    database='hirehub_db'
)

cursor = conn.cursor()

# Check before
cursor.execute("SELECT user_id, email, is_approved FROM users WHERE user_id=3")
before = cursor.fetchone()
print(f'BEFORE: ID:{before[0]} - {before[1]} - Approved:{before[2]}')

# Approve
query = "UPDATE users SET is_approved = TRUE WHERE user_id = %s AND role = 'employer'"
cursor.execute(query, (3,))
rows_affected = cursor.rowcount
conn.commit()

print(f'Rows affected: {rows_affected}')

# Check after
cursor.execute("SELECT user_id, email, is_approved FROM users WHERE user_id=3")
after = cursor.fetchone()
print(f'AFTER: ID:{after[0]} - {after[1]} - Approved:{after[2]}')

if after[2] == 1:
    print('\nSUCCESS! Employer has been approved!')
else:
    print('\nFAILED! Employer still not approved')

cursor.close()
conn.close()
