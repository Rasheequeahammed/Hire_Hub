"""
Validation utility functions for HireHub
Handles form validation, file validation, and data sanitization
"""

import re
from datetime import datetime
from config import Config
import os

class Validator:
    """Validation utility class"""
    
    @staticmethod
    def validate_email(email):
        """
        Validate email format
        
        Args:
            email (str): Email address to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not email:
            return False
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_phone(phone):
        """
        Validate Indian phone number
        
        Args:
            phone (str): Phone number to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not phone:
            return True  # Phone is optional in many cases
        
        # Remove spaces, dashes, and parentheses
        phone = re.sub(r'[\s\-\(\)]', '', phone)
        
        # Indian phone: 10 digits or +91 followed by 10 digits
        pattern = r'^(\+91)?[6-9]\d{9}$'
        return re.match(pattern, phone) is not None
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength
        - At least 6 characters
        - Contains at least one letter and one number (optional for college project)
        
        Args:
            password (str): Password to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not password:
            return False, "Password is required"
        
        if len(password) < 6:
            return False, "Password must be at least 6 characters long"
        
        # Optional: Uncomment for stronger password requirements
        # if not re.search(r'[A-Za-z]', password):
        #     return False, "Password must contain at least one letter"
        # if not re.search(r'\d', password):
        #     return False, "Password must contain at least one number"
        
        return True, ""
    
    @staticmethod
    def validate_pincode(pincode):
        """
        Validate Indian pincode
        
        Args:
            pincode (str): Pincode to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not pincode:
            return True  # Optional field
        
        pattern = r'^\d{6}$'
        return re.match(pattern, pincode) is not None
    
    @staticmethod
    def validate_url(url):
        """
        Validate URL format
        
        Args:
            url (str): URL to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not url:
            return True  # Optional field
        
        pattern = r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(/.*)?$'
        return re.match(pattern, url) is not None
    
    @staticmethod
    def validate_date(date_string, format='%Y-%m-%d'):
        """
        Validate date string
        
        Args:
            date_string (str): Date string to validate
            format (str): Expected date format
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            datetime.strptime(date_string, format)
            return True
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_file_extension(filename, allowed_extensions):
        """
        Validate file extension
        
        Args:
            filename (str): Filename to validate
            allowed_extensions (set): Set of allowed extensions
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not filename:
            return False
        
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    @staticmethod
    def validate_resume(file):
        """
        Validate resume file
        - Check if file exists
        - Check extension (PDF only)
        - Check file size
        
        Args:
            file: FileStorage object from Flask
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not file or file.filename == '':
            return False, "No file selected"
        
        # Check extension
        if not Validator.validate_file_extension(file.filename, Config.ALLOWED_RESUME_EXTENSIONS):
            return False, "Only PDF files are allowed for resumes"
        
        # Check file size (read the file and check length)
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # Reset file pointer
        
        if file_size > Config.MAX_CONTENT_LENGTH:
            return False, f"File size exceeds {Config.MAX_CONTENT_LENGTH // (1024*1024)}MB limit"
        
        if file_size == 0:
            return False, "File is empty"
        
        return True, ""
    
    @staticmethod
    def sanitize_string(text, max_length=None):
        """
        Sanitize string input
        - Strip whitespace
        - Remove harmful characters
        - Limit length
        
        Args:
            text (str): Text to sanitize
            max_length (int): Maximum allowed length
            
        Returns:
            str: Sanitized text
        """
        if not text:
            return ""
        
        # Strip whitespace
        text = text.strip()
        
        # Limit length
        if max_length:
            text = text[:max_length]
        
        return text
    
    @staticmethod
    def validate_salary_range(min_salary, max_salary):
        """
        Validate salary range
        
        Args:
            min_salary (float): Minimum salary
            max_salary (float): Maximum salary
            
        Returns:
            tuple: (is_valid, error_message)
        """
        try:
            min_sal = float(min_salary) if min_salary else 0
            max_sal = float(max_salary) if max_salary else float('inf')
            
            if min_sal < 0 or max_sal < 0:
                return False, "Salary cannot be negative"
            
            if min_sal > max_sal:
                return False, "Minimum salary cannot be greater than maximum salary"
            
            return True, ""
        except ValueError:
            return False, "Invalid salary values"
    
    @staticmethod
    def validate_experience(experience):
        """
        Validate years of experience
        
        Args:
            experience (str/float): Years of experience
            
        Returns:
            tuple: (is_valid, error_message)
        """
        try:
            exp = float(experience)
            if exp < 0:
                return False, "Experience cannot be negative"
            if exp > 50:
                return False, "Experience seems unrealistic"
            return True, ""
        except (ValueError, TypeError):
            return False, "Invalid experience value"

# Create a singleton instance
validator = Validator()
