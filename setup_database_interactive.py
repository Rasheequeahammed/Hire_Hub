"""
Interactive Database Setup Helper
Guides through PostgreSQL database setup for HireHub
"""

import psycopg2
from psycopg2 import sql
import getpass
import sys

print("=" * 70)
print("HireHub - PostgreSQL Database Setup")
print("=" * 70)

# Step 1: Get PostgreSQL credentials
print("\n📋 Step 1: PostgreSQL Connection")
print("-" * 70)
print("Please enter your PostgreSQL credentials:")
print("(Default postgres user and database will be used)")

postgres_password = getpass.getpass("Enter postgres user password [default: postgres]: ") or "postgres"

# Test connection to PostgreSQL server
print("\n🔍 Testing connection to PostgreSQL server...")
try:
    conn = psycopg2.connect(
        host='localhost',
        user='postgres',
        password=postgres_password,
        database='postgres',
        port=5432
    )
    conn.autocommit = True
    print("✅ Connected to PostgreSQL successfully!")
    
    # Step 2: Create database
    print("\n📋 Step 2: Create Database")
    print("-" * 70)
    
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'hirehub_db'")
    exists = cursor.fetchone()
    
    if exists:
        print("⚠️  Database 'hirehub_db' already exists!")
        response = input("Do you want to DROP and recreate it? (yes/no): ")
        
        if response.lower() in ['yes', 'y']:
            print("\n🗑️  Dropping existing database...")
            # Terminate connections
            cursor.execute("""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = 'hirehub_db' AND pid <> pg_backend_pid()
            """)
            cursor.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier('hirehub_db')))
            print("✅ Database dropped!")
            
            print("\n🔨 Creating new database...")
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier('hirehub_db')))
            print("✅ Database 'hirehub_db' created!")
        else:
            print("✅ Keeping existing database 'hirehub_db'")
    else:
        print("🔨 Creating database 'hirehub_db'...")
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier('hirehub_db')))
        print("✅ Database 'hirehub_db' created!")
    
    cursor.close()
    conn.close()
    
    # Step 3: Run schema
    print("\n📋 Step 3: Create Tables and Seed Data")
    print("-" * 70)
    
    # Connect to hirehub_db
    conn = psycopg2.connect(
        host='localhost',
        user='postgres',
        password=postgres_password,
        database='hirehub_db',
        port=5432
    )
    conn.autocommit = True
    cursor = conn.cursor()
    
    print("📄 Reading schema.sql...")
    with open('database/schema.sql', 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    
    print("⚙️  Executing SQL statements...")
    
    # Split and execute (basic approach)
    statements = []
    current = []
    in_function = False
    
    for line in schema_sql.split('\n'):
        line_strip = line.strip()
        
        # Skip psql-specific commands
        if line_strip.startswith('\\'):
            continue
        
        # Skip comments and empty lines
        if not line_strip or line_strip.startswith('--'):
            continue
        
        current.append(line)
        
        # Detect function boundaries
        if 'CREATE OR REPLACE FUNCTION' in line or 'CREATE FUNCTION' in line:
            in_function = True
        
        if in_function and ('$$ LANGUAGE' in line or '$$ language' in line):
            in_function = False
            statements.append('\n'.join(current))
            current = []
        elif not in_function and line_strip.endswith(';'):
            statements.append('\n'.join(current))
            current = []
    
    # Execute statements
    table_count = 0
    for stmt in statements:
        stmt = stmt.strip()
        if not stmt:
            continue
        
        try:
            cursor.execute(stmt)
            
            # Track progress
            if 'CREATE TABLE' in stmt:
                table_count += 1
                table_name = stmt.split('CREATE TABLE')[1].split('(')[0].strip()
                print(f"  ✓ Created table: {table_name}")
            elif 'CREATE VIEW' in stmt:
                print(f"  ✓ Created view")
            elif 'CREATE OR REPLACE FUNCTION' in stmt or 'CREATE FUNCTION' in stmt:
                print(f"  ✓ Created function")
            elif 'INSERT INTO' in stmt:
                if 'admin@hirehub.com' in stmt:
                    print(f"  ✓ Inserted admin user")
                elif 'INTO skills' in stmt:
                    print(f"  ✓ Inserted skills data")
                    
        except Exception as e:
            # Only show critical errors
            if 'already exists' not in str(e).lower():
                print(f"  ⚠️  Warning: {e}")
    
    # Verify tables
    cursor.execute("""
        SELECT tablename FROM pg_tables 
        WHERE schemaname = 'public'
        ORDER BY tablename
    """)
    tables = cursor.fetchall()
    
    print(f"\n✅ Setup complete! Created {len(tables)} tables:")
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"  • {table[0]:30} ({count} rows)")
    
    cursor.close()
    conn.close()
    
    # Step 4: Update config
    print("\n📋 Step 4: Configuration")
    print("-" * 70)
    print("✅ Your database is set up!")
    print("\n💡 If your PostgreSQL password is not 'postgres', update config.py:")
    print("   DB_CONFIG = {")
    print(f"       'password': '{postgres_password}',  # Your password")
    print("       ...")
    print("   }")
    
    # Step 5: Next steps
    print("\n📋 Next Steps")
    print("-" * 70)
    print("1. Test connection: python test_db_connection.py")
    print("2. Run application: python app.py")
    print("3. Open browser: http://localhost:5000")
    print("\n🔐 Default Admin Credentials:")
    print("   Email: admin@hirehub.com")
    print("   Password: admin123")
    
    print("\n" + "=" * 70)
    print("✅ Database setup completed successfully!")
    print("=" * 70)
    
except psycopg2.OperationalError as e:
    print(f"\n❌ Connection Error: {e}")
    print("\n💡 Possible issues:")
    print("   1. Wrong password for postgres user")
    print("   2. PostgreSQL service not running")
    print("   3. PostgreSQL not listening on localhost:5432")
    print("\n🔧 Solutions:")
    print("   • Check Windows Services for 'postgresql' service")
    print("   • Verify postgres user password")
    print("   • Try running: Get-Service postgresql*")
    sys.exit(1)
    
except FileNotFoundError:
    print("\n❌ Error: database/schema.sql not found!")
    print("   Make sure you're running this from the project root directory")
    sys.exit(1)
    
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
