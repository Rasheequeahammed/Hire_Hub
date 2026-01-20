"""
HireHub - Main Flask Application
BCA Final Year Project
Web-based Job Portal System
"""

from flask import Flask, render_template, session, redirect, url_for, flash, request, jsonify, send_from_directory
from flask_session import Session
from config import get_config
from utils.db import db
import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)

# Load configuration
config = get_config()
app.config.from_object(config)

# Initialize Flask-Session
Session(app)

# Ensure upload directories exist
os.makedirs(app.config['RESUME_FOLDER'], exist_ok=True)

# Test database connection on startup
try:
    if db.test_connection():
        logger.info("✓ Database connection successful")
    else:
        logger.error("✗ Database connection failed")
except Exception as e:
    logger.error(f"Database initialization error: {e}")

# =============================================
# HELPER FUNCTIONS
# =============================================

def get_current_user():
    """Get current logged-in user data from session"""
    if 'user_id' in session:
        return {
            'user_id': session.get('user_id'),
            'email': session.get('email'),
            'role': session.get('role'),
            'is_active': session.get('is_active'),
            'is_approved': session.get('is_approved')
        }
    return None

# Make current_user available in all templates
@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())

# =============================================
# PUBLIC ROUTES
# =============================================

@app.route('/')
def index():
    """Homepage"""
    try:
        from models.job import Job
        
        # Get recent jobs for homepage
        recent_jobs = Job.get_all(limit=6)
        
        return render_template('index.html', recent_jobs=recent_jobs)
    except Exception as e:
        logger.error(f"Error loading homepage: {e}")
        return render_template('index.html', recent_jobs=[])

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

# =============================================
# IMPORT CONTROLLERS
# =============================================

# Import controller blueprints
try:
    from controllers.auth_controller import auth_bp
    from controllers.jobseeker_controller import jobseeker_bp
    from controllers.employer_controller import employer_bp
    from controllers.admin_controller import admin_bp
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(jobseeker_bp, url_prefix='/jobseeker')
    app.register_blueprint(employer_bp, url_prefix='/employer')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    logger.info("✓ All controllers registered successfully")
except Exception as e:
    logger.error(f"Error registering controllers: {e}")

# =============================================
# FILE SERVING ROUTES
# =============================================

@app.route('/uploads/resumes/<filename>')
def download_resume(filename):
    """Serve resume files (protected)"""
    try:
        # Check if user is logged in and has permission
        if 'user_id' not in session:
            flash('Please log in to access this resource.', 'warning')
            return redirect(url_for('login'))
        
        # Employers and admins can download resumes
        if session.get('role') not in ['employer', 'admin']:
            flash('You do not have permission to access this resource.', 'danger')
            return redirect(url_for('index'))
        
        return send_from_directory(app.config['RESUME_FOLDER'], filename)
    except Exception as e:
        logger.error(f"Error serving resume: {e}")
        flash('File not found.', 'danger')
        return redirect(url_for('index'))

# =============================================
# ERROR HANDLERS
# =============================================

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return render_template('errors/500.html'), 500

@app.errorhandler(403)
def forbidden_error(error):
    """Handle 403 errors"""
    return render_template('errors/403.html'), 403

# =============================================
# CUSTOM TEMPLATE FILTERS
# =============================================

@app.template_filter('format_date')
def format_date(date):
    """Format date for display"""
    if not date:
        return ''
    if isinstance(date, str):
        from dateutil import parser
        date = parser.parse(date)
    return date.strftime('%B %d, %Y')

@app.template_filter('format_datetime')
def format_datetime(dt):
    """Format datetime for display"""
    if not dt:
        return ''
    if isinstance(dt, str):
        from dateutil import parser
        dt = parser.parse(dt)
    return dt.strftime('%B %d, %Y at %I:%M %p')

@app.template_filter('format_currency')
def format_currency(amount, currency='INR'):
    """Format currency for display"""
    if not amount:
        return 'Not specified'
    return f"{currency} {amount:,.2f}"

@app.template_filter('time_ago')
def time_ago(dt):
    """Show time ago (e.g., '2 days ago')"""
    if not dt:
        return ''
    
    if isinstance(dt, str):
        from dateutil import parser
        dt = parser.parse(dt)
    
    now = datetime.now()
    diff = now - dt
    
    if diff.days > 365:
        years = diff.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "Just now"

# =============================================
# MAIN ENTRY POINT
# =============================================

if __name__ == '__main__':
    print("""
    ========================================
    HireHub - Job Portal System
    ========================================
    BCA Final Year Project
    
    Server running on: http://localhost:5000
    
    Default admin credentials:
    Email: admin@hirehub.com
    Password: admin123
    ========================================
    """)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
