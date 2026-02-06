"""
User Model for HireHub
Handles all user-related database operations
"""

import bcrypt
from utils.db import db
from utils.validators import validator
import logging

logger = logging.getLogger(__name__)

class User:
    """User model class for authentication and user management"""
    
    @staticmethod
    def create(email, password, role):
        """
        Create a new user
        
        Args:
            email (str): User email
            password (str): Plain text password
            role (str): User role (jobseeker, employer, admin)
            
        Returns:
            int: User ID if successful, None otherwise
        """
        try:
            # Validate email
            if not validator.validate_email(email):
                logger.error("Invalid email format")
                return None
            
            # Validate password
            is_valid, error_msg = validator.validate_password(password)
            if not is_valid:
                logger.error(f"Invalid password: {error_msg}")
                return None
            
            # Check if email already exists
            if User.get_by_email(email):
                logger.error(f"Email already exists: {email}")
                return None
            
            # Hash password with bcrypt
            password_hash_bytes = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            # Decode to string to avoid PostgreSQL bytea storage
            password_hash = password_hash_bytes.decode('utf-8')
            
            # Set approval status (jobseekers and admins auto-approved)
            is_approved = True if role in ['jobseeker', 'admin'] else False
            
            # Insert user
            query = """
                INSERT INTO users (email, password_hash, role, is_approved)
                VALUES (%s, %s, %s, %s)
            """
            user_id = db.insert(query, (email, password_hash, role, is_approved))
            
            logger.info(f"User created successfully: ID={user_id}, Email={email}, Role={role}")
            return user_id
            
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None
    
    @staticmethod
    def get_by_id(user_id):
        """
        Get user by ID
        
        Args:
            user_id (int): User ID
            
        Returns:
            dict: User data or None
        """
        try:
            query = "SELECT * FROM users WHERE user_id = %s"
            return db.fetch_one(query, (user_id,))
        except Exception as e:
            logger.error(f"Error fetching user by ID: {e}")
            return None
    
    @staticmethod
    def get_by_email(email):
        """
        Get user by email
        
        Args:
            email (str): User email
            
        Returns:
            dict: User data or None
        """
        try:
            query = "SELECT * FROM users WHERE email = %s"
            return db.fetch_one(query, (email,))
        except Exception as e:
            logger.error(f"Error fetching user by email: {e}")
            return None
    
    @staticmethod
    def authenticate(email, password):
        """
        Authenticate user with email and password
        
        Args:
            email (str): User email
            password (str): Plain text password
            
        Returns:
            dict: User data if authenticated, None otherwise
        """
        try:
            user = User.get_by_email(email)
            
            if not user:
                logger.warning(f"Authentication failed: User not found - {email}")
                return None
            
            # Get password hash - it's a string from database
            password_hash = user['password_hash']
            
            # Convert both to bytes for bcrypt
            password_bytes = password.encode('utf-8')
            
            # If hash is a string, encode it
            if isinstance(password_hash, str):
                hash_bytes = password_hash.encode('utf-8')
            else:
                hash_bytes = password_hash
            
            # Verify password
            if bcrypt.checkpw(password_bytes, hash_bytes):
                logger.info(f"User authenticated successfully: {email}")
                return user
            else:
                logger.warning(f"Authentication failed: Invalid password - {email}")
                return None
                
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return None
    
    @staticmethod
    def update_password(user_id, new_password):
        """
        Update user password
        
        Args:
            user_id (int): User ID
            new_password (str): New plain text password
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Validate password
            is_valid, error_msg = validator.validate_password(new_password)
            if not is_valid:
                logger.error(f"Invalid new password: {error_msg}")
                return False
            
            # Hash new password
            password_hash_bytes = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
            # Decode to string to avoid PostgreSQL bytea storage
            password_hash = password_hash_bytes.decode('utf-8')
            
            query = "UPDATE users SET password_hash = %s WHERE user_id = %s"
            rows_affected = db.execute_query(query, (password_hash, user_id))
            
            return rows_affected > 0
            
        except Exception as e:
            logger.error(f"Error updating password: {e}")
            return False
    
    @staticmethod
    def update_status(user_id, is_active):
        """
        Update user active status (for admin)
        
        Args:
            user_id (int): User ID
            is_active (bool): Active status
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = "UPDATE users SET is_active = %s WHERE user_id = %s"
            rows_affected = db.execute_query(query, (is_active, user_id))
            
            status = "activated" if is_active else "deactivated"
            logger.info(f"User {user_id} {status}")
            
            return rows_affected > 0
            
        except Exception as e:
            logger.error(f"Error updating user status: {e}")
            return False
    
    @staticmethod
    def approve_employer(user_id):
        """
        Approve employer account (admin function)
        
        Args:
            user_id (int): Employer user ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = "UPDATE users SET is_approved = TRUE WHERE user_id = %s AND role = 'employer'"
            rows_affected = db.execute_query(query, (user_id,))
            
            if rows_affected > 0:
                logger.info(f"Employer {user_id} approved")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error approving employer: {e}")
            return False
    
    @staticmethod
    def get_all_users(role=None, limit=100, offset=0):
        """
        Get all users with optional role filter
        
        Args:
            role (str): Optional role filter
            limit (int): Results limit
            offset (int): Pagination offset
            
        Returns:
            list: List of users
        """
        try:
            if role:
                query = """
                    SELECT user_id, email, role, is_active, is_approved, created_at
                    FROM users
                    WHERE role = %s
                    ORDER BY created_at DESC
                    LIMIT %s OFFSET %s
                """
                return db.fetch_all(query, (role, limit, offset))
            else:
                query = """
                    SELECT user_id, email, role, is_active, is_approved, created_at
                    FROM users
                    ORDER BY created_at DESC
                    LIMIT %s OFFSET %s
                """
                return db.fetch_all(query, (limit, offset))
                
        except Exception as e:
            logger.error(f"Error fetching users: {e}")
            return []
    
    @staticmethod
    def get_user_count(role=None):
        """
        Get total user count
        
        Args:
            role (str): Optional role filter
            
        Returns:
            int: User count
        """
        try:
            if role:
                query = "SELECT COUNT(*) as count FROM users WHERE role = %s"
                result = db.fetch_one(query, (role,))
            else:
                query = "SELECT COUNT(*) as count FROM users"
                result = db.fetch_one(query)
            
            return result['count'] if result else 0
            
        except Exception as e:
            logger.error(f"Error getting user count: {e}")
            return 0
    
    @staticmethod
    def delete_user(user_id):
        """
        Delete a user (cascade deletes related data)
        
        Args:
            user_id (int): User ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = "DELETE FROM users WHERE user_id = %s"
            rows_affected = db.execute_query(query, (user_id,))
            
            if rows_affected > 0:
                logger.info(f"User {user_id} deleted")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error deleting user: {e}")
            return False
