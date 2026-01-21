# HireHub Configuration File
# Contains all application settings

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration class"""
    
    # Flask Secret Key (Change this in production!)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hirehub-secret-key-bca-2024'
    
    # Database Configuration (PostgreSQL)
    DB_CONFIG = {
        'host': os.environ.get('DB_HOST') or 'localhost',
        'user': os.environ.get('DB_USER') or 'postgres',
        'password': os.environ.get('DB_PASSWORD') or 'postgres',
        'database': os.environ.get('DB_NAME') or 'hirehub_db',
        'port': int(os.environ.get('DB_PORT', 5432))
    }
    
    # Session Configuration
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False  # Set True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # File Upload Configuration
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    RESUME_FOLDER = os.path.join(UPLOAD_FOLDER, 'resumes')
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB max file size
    ALLOWED_RESUME_EXTENSIONS = {'pdf'}
    ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png'}
    
    # Pagination
    JOBS_PER_PAGE = 10
    APPLICATIONS_PER_PAGE = 20
    USERS_PER_PAGE = 20
    
    # AI Recommendation Settings
    MIN_MATCH_SCORE = 30  # Minimum percentage for recommendations
    MAX_RECOMMENDATIONS = 10
    
    # Email Configuration (Optional - for future use)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # Application Settings
    DEBUG = True  # Set False in production
    TESTING = False
    
    # Logging
    LOG_FILE = 'hirehub.log'
    LOG_LEVEL = 'INFO'
    
    # Security Headers (for production)
    SECURITY_HEADERS = {
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block'
    }

class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True

class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'postgres',
        'password': 'postgres',
        'database': 'hirehub_test_db',
        'port': 5432
    }

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

# Get current configuration
def get_config(config_name=None):
    """Get configuration based on environment"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    return config.get(config_name, DevelopmentConfig)
