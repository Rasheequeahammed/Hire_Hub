import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='root',
    database='hirehub_db'
)

cursor = conn.cursor()
cursor.execute('DESCRIBE users')
print('Users table columns:')
for col in cursor.fetchall():
    print(f'  {col[0]} - {col[1]}')

# Check if is_approved column exists
cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = 'hirehub_db' AND TABLE_NAME = 'users' AND COLUMN_NAME = 'is_approved'")
result = cursor.fetchone()
if result:
    print('\nis_approved column exists!')
else:
    print('\nis_approved column DOES NOT exist - need to add it!')

cursor.close()
conn.close()
