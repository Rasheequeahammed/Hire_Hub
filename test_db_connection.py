"""
Test Database Connection Script (PostgreSQL)
This script tests if the PostgreSQL database connection is working properly
"""

import psycopg2
from config import Config

def test_connection():
    """Test PostgreSQL database connection"""
    print("=" * 60)
    print("HireHub Database Connection Test (PostgreSQL)")
    print("=" * 60)
    
    try:
        # Get database configuration
        db_config = Config.DB_CONFIG.copy()
        
        print(f"\nAttempting to connect to PostgreSQL server...")
        print(f"Host: {db_config['host']}")
        print(f"User: {db_config['user']}")
        print(f"Port: {db_config['port']}")
        
        # First, test connection to PostgreSQL server (without database)
        server_config = db_config.copy()
        database_name = server_config.pop('database')
        server_config['database'] = 'postgres'  # Connect to default postgres database
        
        connection = psycopg2.connect(**server_config)
        print("✓ Successfully connected to PostgreSQL server!")
        
        # Check if database exists
        cursor = connection.cursor()
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database_name,))
        result = cursor.fetchone()
        
        if result:
            print(f"✓ Database '{database_name}' exists!")
            
            # Connect to the specific database
            connection.close()
            connection = psycopg2.connect(**db_config)
            cursor = connection.cursor()
            
            # Get table count
            cursor.execute("""
                SELECT tablename 
                FROM pg_tables 
                WHERE schemaname = 'public'
            """)
            tables = cursor.fetchall()
            
            print(f"✓ Connected to database '{database_name}'")
            print(f"\nTotal Tables: {len(tables)}")
            
            if tables:
                print("\nTables found:")
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                    count = cursor.fetchone()[0]
                    print(f"  - {table[0]:30} ({count} rows)")
            else:
                print("⚠ Warning: No tables found in database!")
                print("  Please run the schema.sql file to create tables.")
                
        else:
            print(f"⚠ Warning: Database '{database_name}' does not exist!")
            print(f"  Please run the schema.sql file to create the database.")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 60)
        print("Database connection test completed successfully!")
        print("=" * 60)
        return True
        
    except psycopg2.Error as err:
        print(f"\n✗ Error: {err}")
        print("\nPossible solutions:")
        print("1. Make sure PostgreSQL server is running")
        print("2. Check if the password in config.py is correct")
        print("3. Verify that PostgreSQL is installed properly")
        print("=" * 60)
        return False
    
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    test_connection()
