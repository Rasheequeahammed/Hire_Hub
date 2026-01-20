import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='root',
    database='hirehub_db'
)

cursor = conn.cursor()
cursor.execute("SELECT user_id, email, role, is_approved FROM users WHERE role='employer'")
print('Employers:')
for r in cursor.fetchall():
    print(f'  ID:{r[0]} - {r[1]} - Approved:{r[3]}')

cursor.close()
conn.close()
