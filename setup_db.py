"""
Robust Database Setup for HireHub
Properly handles multi-line SQL statements
"""

import mysql.connector
import re

def setup_database():
    print("HireHub Database Setup")
    print("=" * 60)
    
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'root',
        'port': 3306
    }
    
    try:
        # Connect to MySQL
        print("Connecting to MySQL...")
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        print("Connected!\n")
        
        # Read the entire SQL file
        with open('database/schema.sql', 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # Remove SQL comments
        sql_content = re.sub(r'--.*$', '', sql_content, flags=re.MULTILINE)
        
        # Handle DELIMITER blocks (for stored procedures)
        # Replace delimiter changes
        sql_content = sql_content.replace('DELIMITER //', '~~~PROC_START~~~')
        sql_content = sql_content.replace('DELIMITER ;', '~~~PROC_END~~~')
        sql_content = sql_content.replace('END //', 'END;')
        
        # Split into statements
        statements = []
        
        # First, extract procedure blocks
        proc_pattern = r'~~~PROC_START~~~(.*?)~~~PROC_END~~~'
        procedures = re.findall(proc_pattern, sql_content, re.DOTALL)
        
        # Remove procedure blocks from main content
        main_sql = re.sub(proc_pattern, '', sql_content, flags=re.DOTALL)
        
        # Split main SQL by semicolon
        main_statements = [s.strip() for s in main_sql.split(';') if s.strip()]
        
        # Combine all statements
        statements = main_statements + procedures
        
        print(f"Found {len(statements)} SQL statements\n")
        
        # Execute each statement
        created_tables = []
        created_views = []
        inserted_data = []
        
        for i, stmt in enumerate(statements):
            if not stmt or len(stmt) < 5:
                continue
            
            # Skip SELECT statements (status messages)
            if stmt.strip().upper().startswith('SELECT \''):
                continue
                
            try:
                cursor.execute(stmt)
                
                # Consume any results
                try:
                    cursor.fetchall()
                except:
                    pass
                
                conn.commit()
                
                # Track what was created
                stmt_upper = stmt.upper()
                if 'CREATE DATABASE' in stmt_upper:
                    print("[1] Created database: hirehub_db")
                elif 'USE HIREHUB_DB' in stmt_upper:
                    print("[2] Switched to database: hirehub_db\n")
                elif 'CREATE TABLE' in stmt_upper:
                    table_name = re.search(r'CREATE TABLE (\w+)', stmt, re.IGNORECASE)
                    if table_name:
                        created_tables.append(table_name.group(1))
                        print(f"[{len(created_tables)+2}] Created table: {table_name.group(1)}")
                elif 'INSERT INTO' in stmt_upper:
                    match = re.search(r'INSERT INTO (\w+)', stmt, re.IGNORECASE)
                    if match and match.group(1) not in inserted_data:
                        inserted_data.append(match.group(1))
                elif 'CREATE VIEW' in stmt_upper:
                    view_name = re.search(r'CREATE VIEW (\w+)', stmt, re.IGNORECASE)
                    if view_name:
                        created_views.append(view_name.group(1))
                        print(f"    Created view: {view_name.group(1)}")
                elif 'CREATE PROCEDURE' in stmt_upper:
                    proc_name = re.search(r'CREATE PROCEDURE (\w+)', stmt, re.IGNORECASE)
                    if proc_name:
                        print(f"    Created procedure: {proc_name.group(1)}")
                        
            except mysql.connector.Error as err:
                # Ignore "already exists" errors
                if err.errno not in (1007, 1050, 1062):
                    print(f"    Warning: {err}")
        
        cursor.close()
        conn.close()
        
        # Summary
        print("\n" + "=" * 60)
        print("SUMMARY:")
        print(f"  Tables created: {len(created_tables)}")
        print(f"  Views created: {len(created_views)}")
        print(f"  Sample data inserted into: {len(inserted_data)} tables")
        print("=" * 60)
        
        # Verify database
        print("\nVerifying database...")
        config['database'] = 'hirehub_db'
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"\nDatabase 'hirehub_db' contains {len(tables)} tables:")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"  - {table[0]:30} {count:4} rows")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 60)
        print("SUCCESS! Database is ready!")
        print("=" * 60)
        print("\nNext step: Run your application with 'py app.py'\n")
        
        return True
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    setup_database()
