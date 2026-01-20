"""
Create HireHub Database from schema.sql
"""

import mysql.connector
from config import Config

def create_database():
    """Create HireHub database from schema.sql"""
    print("=" * 60)
    print("Creating HireHub Database")
    print("=" * 60)
    
    try:
        # Connect to MySQL server
        db_config = Config.DB_CONFIG.copy()
        db_config.pop('database')  # Remove database from config for initial connection
        
        print("\nConnecting to MySQL server...")
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor()
        
        print("Connected successfully!")
        
        # Read schema file
        print("\nReading schema.sql file...")
        with open('database/schema.sql', 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        # Split by delimiter and execute each statement
        print("Executing SQL statements...")
        
        # Handle DELIMITER changes for stored procedures
        statements = []
        current_statement = []
        in_procedure = False
        
        for line in schema_sql.split('\n'):
            line = line.strip()
            
            if line.startswith('DELIMITER'):
                in_procedure = not in_procedure
                continue
            
            if line and not line.startswith('--'):
                current_statement.append(line)
                
                if not in_procedure and (line.endswith(';') or 'END //' in line):
                    stmt = ' '.join(current_statement)
                    if stmt.strip() and stmt.strip() != ';':
                        statements.append(stmt.rstrip(';'))
                    current_statement = []
        
        # Execute statements
        for i, statement in enumerate(statements):
            if statement.strip():
                try:
                    cursor.execute(statement)
                    
                    # Print progress for major operations
                    if 'CREATE DATABASE' in statement:
                        print("  + Database created")
                    elif 'CREATE TABLE' in statement:
                        # Extract table name
                        table_name = statement.split('CREATE TABLE')[1].split('(')[0].strip()
                        print(f"  + Table created: {table_name}")
                    elif 'CREATE VIEW' in statement:
                        print("  + View created")
                    elif 'CREATE PROCEDURE' in statement:
                        print("  + Stored procedure created")
                        
                except mysql.connector.Error as err:
                    # Skip if database/table already exists
                    if err.errno not in (1007, 1050):  # Database/Table already exists
                        print(f"Warning on statement {i}: {err}")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 60)
        print("Database created successfully!")
        print("=" * 60)
        
        # Now test connection to new database
        print("\nVerifying database and tables...")
        connection = mysql.connector.connect(**Config.DB_CONFIG)
        cursor = connection.cursor()
        
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"\nTotal tables created: {len(tables)}")
        print("\nTables:")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"  - {table[0]:30} ({count} rows)")
        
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
        
    except mysql.connector.Error as err:
        print(f"\nMySQL Error: {err}")
        return False
        
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    create_database()
