"""
Custom decorators for HireHub
Includes authentication and authorization decorators
"""

from functools import wraps
from flask import session, redirect, url_for, flash, request
import logging

logger = logging.getLogger(__name__)

def login_required(f):
    """
    Decorator to ensure user is logged in
    Redirects to login page if not authenticated
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            # Store the attempted URL to redirect after login
            session['next_url'] = request.url
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*allowed_roles):
    """
    Decorator to restrict access based on user role
    
    Usage:
        @role_required('admin')
        @role_required('jobseeker', 'employer')
    
    Args:
        *allowed_roles: Variable number of role strings
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('login'))
            
            user_role = session.get('role')
            
            if user_role not in allowed_roles:
                flash('You do not have permission to access this page.', 'danger')
                logger.warning(f"Unauthorized access attempt by user {session.get('user_id')} to {request.url}")
                
                # Redirect to appropriate dashboard based on role
                if user_role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user_role == 'employer':
                    return redirect(url_for('employer_dashboard'))
                elif user_role == 'jobseeker':
                    return redirect(url_for('jobseeker_dashboard'))
                else:
                    return redirect(url_for('login'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def anonymous_required(f):
    """
    Decorator to ensure user is NOT logged in
    Useful for login/register pages
    Redirects to dashboard if already logged in
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' in session:
            user_role = session.get('role')
            
            # Redirect to appropriate dashboard
            if user_role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user_role == 'employer':
                return redirect(url_for('employer_dashboard'))
            elif user_role == 'jobseeker':
                return redirect(url_for('jobseeker_dashboard'))
            else:
                return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function

def account_active_required(f):
    """
    Decorator to ensure user account is active
    Checks is_active flag from session
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_active', False):
            flash('Your account has been deactivated. Please contact admin.', 'danger')
            session.clear()
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def employer_approved_required(f):
    """
    Decorator for employer routes that require approval
    Checks is_approved flag from session
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') == 'employer' and not session.get('is_approved', False):
            flash('Your employer account is pending admin approval.', 'warning')
            return redirect(url_for('employer_pending'))
        return f(*args, **kwargs)
    return decorated_function

def ajax_required(f):
    """
    Decorator to ensure request is AJAX/JSON
    Returns 400 error for non-AJAX requests
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_json and not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return {'error': 'This endpoint only accepts AJAX requests'}, 400
        return f(*args, **kwargs)
    return decorated_function

# Example of combining decorators:
# @login_required
# @role_required('employer')
# @employer_approved_required
# def post_job():
#     pass
