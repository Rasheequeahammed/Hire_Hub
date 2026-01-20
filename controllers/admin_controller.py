"""
Admin Controller for HireHub
Handles admin dashboard, user management, and system oversight
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user import User
from models.company import Company, JobSeeker
from models.job import Job
from models.application import Application
from utils.decorators import login_required, role_required
import logging

logger = logging.getLogger(__name__)

# Create blueprint
admin_bp = Blueprint('admin', __name__)

# =============================================
# DASHBOARD
# =============================================

@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    """Admin dashboard with statistics"""
    try:
        # System statistics
        stats = {
            'total_users': User.get_user_count(),
            'total_jobseekers': User.get_user_count(role='jobseeker'),
            'total_employers': User.get_user_count(role='employer'),
            'pending_employers': len([u for u in User.get_all_users(role='employer') 
                                     if not u['is_approved']]),
            'total_jobs': Job.get_job_count(),
            'active_jobs': Job.get_job_count(is_active=True),
            'total_applications': len(Application.get_recent_applications(limit=10000))
        }
        
        # Recent activities
        recent_users = User.get_all_users(limit=5)
        recent_jobs = Job.get_all(limit=5)
        recent_applications = Application.get_recent_applications(limit=10)
        pending_employers = [u for u in User.get_all_users(role='employer', limit=100) 
                           if not u['is_approved']][:5]
        
        return render_template('admin/dashboard.html',
                             stats=stats,
                             recent_users=recent_users,
                             recent_jobs=recent_jobs,
                             recent_applications=recent_applications,
                             pending_employers=pending_employers)
    except Exception as e:
        logger.error(f"Error loading admin dashboard: {e}")
        flash('Error loading dashboard.', 'danger')
        return redirect(url_for('index'))

# =============================================
# USER MANAGEMENT
# =============================================

@admin_bp.route('/users')
@login_required
@role_required('admin')
def manage_users():
    """Manage all users"""
    try:
        role_filter = request.args.get('role')
        users = User.get_all_users(role=role_filter, limit=100)
        
        return render_template('admin/manage_users.html', 
                             users=users,
                             role_filter=role_filter)
    except Exception as e:
        logger.error(f"Error loading users: {e}")
        flash('Error loading users.', 'danger')
        return redirect(url_for('admin.dashboard'))

@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@role_required('admin')
def toggle_user_status(user_id):
    """Activate/deactivate user"""
    try:
        user = User.get_by_id(user_id)
        
        if not user:
            flash('User not found.', 'danger')
            return redirect(url_for('admin.manage_users'))
        
        new_status = not user['is_active']
        
        if User.update_status(user_id, new_status):
            status_text = "activated" if new_status else "deactivated"
            flash(f'User {status_text} successfully!', 'success')
        else:
            flash('Error updating user status.', 'danger')
    except Exception as e:
        logger.error(f"Error toggling user status: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_user(user_id):
    """Delete a user"""
    try:
        # Prevent admin from deleting themselves
        if user_id == session.get('user_id'):
            flash('You cannot delete your own account.', 'danger')
            return redirect(url_for('admin.manage_users'))
        
        if User.delete_user(user_id):
            flash('User deleted successfully!', 'success')
        else:
            flash('Error deleting user.', 'danger')
    except Exception as e:
        logger.error(f"Error deleting user: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('admin.manage_users'))

# =============================================
# EMPLOYER APPROVAL
# =============================================

@admin_bp.route('/employers/pending')
@login_required
@role_required('admin')
def pending_employers():
    """View pending employer approvals"""
    try:
        all_employers = User.get_all_users(role='employer', limit=100)
        pending = [e for e in all_employers if not e['is_approved']]
        
        # Get company details for each pending employer
        for employer in pending:
            company = Company.get_by_user_id(employer['user_id'])
            employer['company'] = company
        
        return render_template('admin/pending_employers.html', 
                             pending_employers=pending)
    except Exception as e:
        logger.error(f"Error loading pending employers: {e}")
        flash('Error loading pending employers.', 'danger')
        return redirect(url_for('admin.dashboard'))

@admin_bp.route('/employers/<int:user_id>/approve', methods=['POST'])
@login_required
@role_required('admin')
def approve_employer(user_id):
    """Approve an employer"""
    try:
        if User.approve_employer(user_id):
            flash('Employer approved successfully!', 'success')
        else:
            flash('Error approving employer.', 'danger')
    except Exception as e:
        logger.error(f"Error approving employer: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('admin.pending_employers'))

# =============================================
# JOB MANAGEMENT
# =============================================

@admin_bp.route('/jobs')
@login_required
@role_required('admin')
def manage_jobs():
    """Manage all job postings"""
    try:
        jobs = Job.get_all(limit=100)
        
        return render_template('admin/manage_jobs.html', jobs=jobs)
    except Exception as e:
        logger.error(f"Error loading jobs: {e}")
        flash('Error loading jobs.', 'danger')
        return redirect(url_for('admin.dashboard'))

@admin_bp.route('/jobs/<int:job_id>/toggle', methods=['POST'])
@login_required
@role_required('admin')
def toggle_job_status(job_id):
    """Activate/deactivate a job (admin override)"""
    try:
        job = Job.get_by_id(job_id)
        
        if not job:
            flash('Job not found.', 'danger')
            return redirect(url_for('admin.manage_jobs'))
        
        new_status = not job['is_active']
        
        if Job.toggle_status(job_id, new_status):
            status_text = "activated" if new_status else "deactivated"
            flash(f'Job {status_text} successfully!', 'success')
        else:
            flash('Error updating job status.', 'danger')
    except Exception as e:
        logger.error(f"Error toggling job status: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('admin.manage_jobs'))

@admin_bp.route('/jobs/<int:job_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_job(job_id):
    """Delete a job (admin override)"""
    try:
        if Job.delete(job_id):
            flash('Job deleted successfully!', 'success')
        else:
            flash('Error deleting job.', 'danger')
    except Exception as e:
        logger.error(f"Error deleting job: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('admin.manage_jobs'))

# =============================================
# ANALYTICS
# =============================================

@admin_bp.route('/analytics')
@login_required
@role_required('admin')
def analytics():
    """System analytics and reports"""
    try:
        # Comprehensive statistics
        stats = {
            'users': {
                'total': User.get_user_count(),
                'jobseekers': User.get_user_count(role='jobseeker'),
                'employers': User.get_user_count(role='employer'),
                'admins': User.get_user_count(role='admin')
            },
            'jobs': {
                'total': Job.get_job_count(),
                'active': Job.get_job_count(is_active=True),
                'inactive': Job.get_job_count(is_active=False)
            },
            'applications': {
                'total': len(Application.get_recent_applications(limit=10000))
            }
        }
        
        # Get application statistics
        app_stats = Application.get_application_stats()
        stats['applications'].update(app_stats)
        
        # Get recent activities for charts
        recent_jobs = Job.get_all(limit=30)
        recent_applications = Application.get_recent_applications(limit=50)
        
        return render_template('admin/analytics.html',
                             stats=stats,
                             recent_jobs=recent_jobs,
                             recent_applications=recent_applications)
    except Exception as e:
        logger.error(f"Error loading analytics: {e}")
        flash('Error loading analytics.', 'danger')
        return redirect(url_for('admin.dashboard'))

# =============================================
# JOB SEEKER PROFILES
# =============================================

@admin_bp.route('/jobseekers')
@login_required
@role_required('admin')
def view_jobseekers():
    """View all job seeker profiles"""
    try:
        jobseekers = JobSeeker.get_all(limit=100)
        
        return render_template('admin/jobseekers.html', jobseekers=jobseekers)
    except Exception as e:
        logger.error(f"Error loading job seekers: {e}")
        flash('Error loading job seekers.', 'danger')
        return redirect(url_for('admin.dashboard'))

# =============================================
# COMPANY PROFILES
# =============================================

@admin_bp.route('/companies')
@login_required
@role_required('admin')
def view_companies():
    """View all company profiles"""
    try:
        companies = Company.get_all(limit=100)
        
        return render_template('admin/companies.html', companies=companies)
    except Exception as e:
        logger.error(f"Error loading companies: {e}")
        flash('Error loading companies.', 'danger')
        return redirect(url_for('admin.dashboard'))
