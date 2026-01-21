"""
Database Setup Script for HireHub (PostgreSQL)
Creates database, tables, and seed data
"""

import psycopg2
from psycopg2 import sql
from config import Config
import os

def read_sql_file(filename):
    """Read SQL file and return content"""
    with open(filename, 'r', encoding='utf-8') as f:
        return f.read()

def setup_database():
    """Setup database with schema"""
    try:
        config = Config.DB_CONFIG.copy()
        database_name = config.pop('database')
        
        # Connect to PostgreSQL server (default postgres database)
        print("Connecting to PostgreSQL...")
        config['database'] = 'postgres'
        conn = psycopg2.connect(**config)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database_name,))
        exists = cursor.fetchone()
        
        if exists:
            print(f"Database '{database_name}' already exists!")
            response = input("Do you want to recreate it? (yes/no): ")
            if response.lower() in ['yes', 'y']:
                print(f"Dropping existing database '{database_name}'...")
                # Terminate existing connections
                cursor.execute(f"""
                    SELECT pg_terminate_backend(pid)
                    FROM pg_stat_activity
                    WHERE datname = '{database_name}' AND pid <> pg_backend_pid()
                """)
                cursor.execute(sql.SQL("DROP DATABASE {}").format(
                    sql.Identifier(database_name)
                ))
                print(f"Database '{database_name}' dropped!")
            else:
                print("Keeping existing database.")
                cursor.close()
                conn.close()
                return False
        
        # Create database
        print(f"Creating database '{database_name}'...")
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(
            sql.Identifier(database_name)
        ))
        print(f"Database '{database_name}' created successfully!")
        
        cursor.close()
        conn.close()
        
        # Connect to the new database and run schema
        print(f"\nConnecting to database '{database_name}'...")
        config['database'] = database_name
        conn = psycopg2.connect(**config)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Read and execute schema.sql
        schema_file = os.path.join('database', 'schema.sql')
        if os.path.exists(schema_file):
            print("Executing schema.sql...")
            schema_sql = read_sql_file(schema_file)
            
            # Split by statement (simple approach - split by semicolon)
            # Note: This is a simple split, the actual schema.sql should be run via psql ideally
            statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
            
            for i, statement in enumerate(statements):
                if not statement or statement.startswith('--'):
                    continue
                try:
                    # Skip connection commands meant for psql
                    if statement.strip().startswith('\\'):
                        continue
                    cursor.execute(statement)
                except Exception as err:
                    print(f"Warning on statement {i+1}: {err}")
                    continue
            
            print("Schema created successfully!")
        else:
            print(f"Warning: {schema_file} not found!")
        
        cursor.close()
        conn.close()
        
        print("\n" + "="*60)
        print("✓ Database setup completed successfully!")
        print("="*60)
        print("\nDefault Admin Credentials:")
        print("  Email: admin@hirehub.com")
        print("  Password: admin123")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure PostgreSQL is running and credentials are correct!")
        return False

if __name__ == "__main__":
    setup_database()
