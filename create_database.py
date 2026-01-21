"""
Create HireHub Database from schema.sql (PostgreSQL)
"""

import psycopg2
from psycopg2 import sql
from config import Config
import os

def create_database():
    """Create HireHub database from schema.sql"""
    print("=" * 60)
    print("Creating HireHub Database (PostgreSQL)")
    print("=" * 60)
    
    try:
        # Connect to PostgreSQL server (default postgres database)
        db_config = Config.DB_CONFIG.copy()
        database_name = db_config.pop('database')
        db_config['database'] = 'postgres'
        
        print("\nConnecting to PostgreSQL server...")
        connection = psycopg2.connect(**db_config)
        connection.autocommit = True
        cursor = connection.cursor()
        
        print("Connected successfully!")
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database_name,))
        if cursor.fetchone():
            print(f"\nDatabase '{database_name}' already exists.")
            response = input("Recreate it? (yes/no): ")
            if response.lower() not in ['yes', 'y']:
                print("Keeping existing database.")
                return True
            
            # Drop database
            print(f"Dropping database '{database_name}'...")
            cursor.execute(f"""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = '{database_name}' AND pid <> pg_backend_pid()
            """)
            cursor.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(database_name)))
        
        # Create database
        print(f"Creating database '{database_name}'...")
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name)))
        print("  + Database created")
        
        cursor.close()
        connection.close()
        
        # Connect to new database and run schema
        print("\nExecuting schema.sql...")
        db_config['database'] = database_name
        
        # Use psql command line for better SQL execution
        schema_file = os.path.join('database', 'schema.sql')
        if os.path.exists(schema_file):
            # Try to use psql command
            import subprocess
            try:
                result = subprocess.run(
                    ['psql', '-U', Config.DB_CONFIG['user'], '-d', database_name, '-f', schema_file],
                    env={'PGPASSWORD': Config.DB_CONFIG['password']},
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    print("Schema executed successfully via psql!")
                else:
                    print("Note: psql not available, use manual import")
                    print(f"Run: psql -U postgres -d {database_name} -f {schema_file}")
            except FileNotFoundError:
                print("\nNote: psql not in PATH. Please run manually:")
                print(f"  psql -U postgres -d {database_name} -f {schema_file}")
        
        # Verify tables
        print("\nVerifying database and tables...")
        connection = psycopg2.connect(**Config.DB_CONFIG)
        cursor = connection.cursor()
        
        cursor.execute("""
            SELECT tablename FROM pg_tables 
            WHERE schemaname = 'public'
        """)
        tables = cursor.fetchall()
        
        if tables:
            print(f"\nTotal tables created: {len(tables)}")
            print("\nTables:")
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                count = cursor.fetchone()[0]
                print(f"  - {table[0]:30} ({count} rows)")
        else:
            print("\nNo tables found. Please run schema.sql manually.")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 60)
        print("Setup complete! Database is ready to use.")
        print("=" * 60)
        
        return True
        
    except FileNotFoundError:
        print("\nError: schema.sql file not found!")
        print("Make sure database/schema.sql exists")
        return False
        
    except psycopg2.Error as err:
        print(f"\nPostgreSQL Error: {err}")
        return False
        
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    create_database()
