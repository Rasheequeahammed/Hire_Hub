"""
Database utility module for HireHub
Handles PostgreSQL connection and query execution
"""

import psycopg2
from psycopg2 import pool, Error
from psycopg2.extras import RealDictCursor
from config import Config
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Database:
    """Database connection and query execution class"""
    
    _connection_pool = None
    
    @classmethod
    def initialize_pool(cls):
        """Initialize connection pool for better performance"""
        try:
            if cls._connection_pool is None:
                # Build PostgreSQL connection string
                db_config = Config.DB_CONFIG
                cls._connection_pool = pool.SimpleConnectionPool(
                    1,  # minconn
                    10,  # maxconn
                    host=db_config['host'],
                    port=db_config['port'],
                    user=db_config['user'],
                    password=db_config['password'],
                    database=db_config['database']
                )
                logger.info("Database connection pool created successfully")
        except Error as e:
            logger.error(f"Error creating connection pool: {e}")
            raise
    
    @classmethod
    def get_connection(cls):
        """Get a connection from the pool"""
        try:
            if cls._connection_pool is None:
                cls.initialize_pool()
            return cls._connection_pool.getconn()
        except Error as e:
            logger.error(f"Error getting connection from pool: {e}")
            raise
    
    @classmethod
    def return_connection(cls, connection):
        """Return a connection to the pool"""
        if cls._connection_pool and connection:
            cls._connection_pool.putconn(connection)
    
    @classmethod
    def execute_query(cls, query, params=None, fetch=False):
        """
        Execute a single query
        
        Args:
            query (str): SQL query to execute
            params (tuple): Parameters for the query
            fetch (bool): Whether to fetch results
            
        Returns:
            list/int: Query results or affected row count
        """
        connection = None
        cursor = None
        
        try:
            connection = cls.get_connection()
            cursor = connection.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute(query, params or ())
            
            if fetch:
                results = cursor.fetchall()
                # Convert RealDictRow to regular dict
                return [dict(row) for row in results]
            else:
                connection.commit()
                return cursor.rowcount
                
        except Error as e:
            logger.error(f"Database error: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            if connection:
                connection.rollback()
            raise
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                cls.return_connection(connection)
    
    @classmethod
    def execute_many(cls, query, params_list):
        """
        Execute multiple queries with different parameters
        
        Args:
            query (str): SQL query template
            params_list (list): List of parameter tuples
            
        Returns:
            int: Total affected rows
        """
        connection = None
        cursor = None
        
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            
            cursor.executemany(query, params_list)
            connection.commit()
            
            return cursor.rowcount
            
        except Error as e:
            logger.error(f"Database error in execute_many: {e}")
            if connection:
                connection.rollback()
            raise
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                cls.return_connection(connection)
    
    @classmethod
    def fetch_one(cls, query, params=None):
        """
        Fetch a single row
        
        Args:
            query (str): SQL query
            params (tuple): Query parameters
            
        Returns:
            dict: Single row result or None
        """
        connection = None
        cursor = None
        
        try:
            connection = cls.get_connection()
            cursor = connection.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute(query, params or ())
            result = cursor.fetchone()
            
            # Convert RealDictRow to regular dict
            return dict(result) if result else None
            
        except Error as e:
            logger.error(f"Database error in fetch_one: {e}")
            raise
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                cls.return_connection(connection)
    
    @classmethod
    def fetch_all(cls, query, params=None):
        """
        Fetch all rows
        
        Args:
            query (str): SQL query
            params (tuple): Query parameters
            
        Returns:
            list: List of dictionary rows
        """
        return cls.execute_query(query, params, fetch=True)
    
    @classmethod
    def insert(cls, query, params):
        """
        Insert a record and return the last inserted ID
        
        Args:
            query (str): INSERT query
            params (tuple): Query parameters
            
        Returns:
            int: Last inserted ID
        """
        connection = None
        cursor = None
        
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            
            cursor.execute(query, params)
            connection.commit()
            
            # For PostgreSQL, we need to use RETURNING id or get the last inserted id differently
            # This assumes the query uses RETURNING id
            if cursor.description:
                result = cursor.fetchone()
                return result[0] if result else cursor.rowcount
            
            return cursor.rowcount
            
        except Error as e:
            logger.error(f"Database error in insert: {e}")
            if connection:
                connection.rollback()
            raise
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                cls.return_connection(connection)
    
    @classmethod
    def test_connection(cls):
        """Test database connection"""
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            cls.return_connection(connection)
            logger.info("Database connection test successful")
            return True
        except Error as e:
            logger.error(f"Database connection test failed: {e}")
            return False

# Initialize the connection pool when module is imported
try:
    Database.initialize_pool()
except Exception as e:
    logger.warning(f"Database pool initialization failed: {e}")
    logger.warning("Database will be initialized on first use")

# Convenience alias
db = Database
