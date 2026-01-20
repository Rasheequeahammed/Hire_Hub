"""
Authentication Controller for HireHub
Handles login, registration, and logout operations
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user import User
from models.company import Company, JobSeeker
from utils.validators import validator
import logging

logger = logging.getLogger(__name__)

# Create blueprint
auth_bp = Blueprint('auth', __name__)

# =============================================
# AUTHENTICATION ROUTES
# =============================================

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    # Redirect if already logged in
    if 'user_id' in session:
        return redirect_to_dashboard()
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validate inputs
        if not email or not password:
            flash('Please provide both email and password.', 'danger')
            return render_template('auth/login.html')
        
        # Authenticate user
        user = User.authenticate(email, password)
        
        if user:
            # Check if account is active
            if not user['is_active']:
                flash('Your account has been deactivated. Please contact admin.', 'danger')
                return render_template('auth/login.html')
            
            # Check if employer is approved
            if user['role'] == 'employer' and not user['is_approved']:
                flash('Your employer account is pending admin approval.', 'warning')
                # Still allow login to see pending status
            
            # Set session
            session['user_id'] = user['user_id']
            session['email'] = user['email']
            session['role'] = user['role']
            session['is_active'] = user['is_active']
            session['is_approved'] = user['is_approved']
            
            # Get profile_id based on role
            if user['role'] == 'jobseeker':
                jobseeker = JobSeeker.get_by_user_id(user['user_id'])
                if jobseeker:
                    session['profile_id'] = jobseeker['jobseeker_id']
            elif user['role'] == 'employer':
                employer = Company.get_by_user_id(user['user_id'])
                if employer:
                    session['profile_id'] = employer['employer_id']
            
            flash(f'Welcome back, {email}!', 'success')
            logger.info(f"User logged in: {email}")
            
            # Redirect to next URL or dashboard
            next_url = session.pop('next_url', None)
            if next_url:
                return redirect(next_url)
            
            return redirect_to_dashboard()
        else:
            flash('Invalid email or password.', 'danger')
            return render_template('auth/login.html')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration - Choose role"""
    # Redirect if already logged in
    if 'user_id' in session:
        return redirect_to_dashboard()
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        role = request.form.get('role', '')
        
        # Validate inputs
        if not all([email, password, confirm_password, role]):
            flash('Please fill in all fields.', 'danger')
            return render_template('auth/register.html')
        
        # Validate role
        if role not in ['jobseeker', 'employer']:
            flash('Invalid role selected.', 'danger')
            return render_template('auth/register.html')
        
        # Validate email
        if not validator.validate_email(email):
            flash('Please provide a valid email address.', 'danger')
            return render_template('auth/register.html')
        
        # Validate password
        is_valid, error_msg = validator.validate_password(password)
        if not is_valid:
            flash(error_msg, 'danger')
            return render_template('auth/register.html')
        
        # Check password match
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')
        
        # Create user
        user_id = User.create(email, password, role)
        
        if user_id:
            flash('Registration successful! Please log in.', 'success')
            logger.info(f"New user registered: {email} as {role}")
            return redirect(url_for('auth.login'))
        else:
            flash('Registration failed. Email may already be in use.', 'danger')
            return render_template('auth/register.html')
    
    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    """User logout"""
    if 'user_id' in session:
        logger.info(f"User logged out: {session.get('email')}")
    
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('index'))

# =============================================
# HELPER FUNCTIONS
# =============================================

def redirect_to_dashboard():
    """Redirect user to appropriate dashboard based on role"""
    role = session.get('role')
    
    if role == 'admin':
        return redirect(url_for('admin.dashboard'))
    elif role == 'employer':
        # Check if employer needs to complete profile
        if 'profile_id' not in session:
            return redirect(url_for('employer.create_profile'))
        return redirect(url_for('employer.dashboard'))
    elif role == 'jobseeker':
        # Check if job seeker needs to complete profile
        if 'profile_id' not in session:
            return redirect(url_for('jobseeker.create_profile'))
        return redirect(url_for('jobseeker.dashboard'))
    else:
        return redirect(url_for('index'))

# =============================================
# PASSWORD RESET (Optional - For future)
# =============================================

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password page (placeholder)"""
    if request.method == 'POST':
        flash('Password reset functionality will be available soon.', 'info')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html')
