"""
Employer Controller for HireHub
Handles employer dashboard, job posting, and applicant management
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.company import Company
from models.job import Job
from models.application import Application
from utils.decorators import login_required, role_required
from config import Config
import logging

logger = logging.getLogger(__name__)

# Create blueprint
employer_bp = Blueprint('employer', __name__)

# =============================================
# DASHBOARD
# =============================================

@employer_bp.route('/dashboard')
@login_required
@role_required('employer')
def dashboard():
    """Employer dashboard"""
    try:
        employer_id = session.get('profile_id')
        
        if not employer_id:
            return redirect(url_for('employer.create_profile'))
        
        # Check if approved
        if not session.get('is_approved'):
            return render_template('employer/pending_approval.html')
        
        # Get company info
        company = Company.get_by_id(employer_id)
        
        # Get dashboard statistics
        stats = Company.get_dashboard_stats(employer_id)
        
        # Get recent jobs
        recent_jobs = Job.get_by_employer(employer_id, include_inactive=True)[:5]
        
        # Get recent applications
        recent_applications = []
        for job in recent_jobs:
            apps = Application.get_by_job(job['job_id'])[:3]
            for app in apps:
                app['job_title'] = job['job_title']
                recent_applications.append(app)
        
        recent_applications = sorted(recent_applications, 
                                    key=lambda x: x['applied_at'], 
                                    reverse=True)[:10]
        
        return render_template('employer/dashboard.html',
                             company=company,
                             stats=stats,
                             recent_jobs=recent_jobs,
                             recent_applications=recent_applications)
    except Exception as e:
        logger.error(f"Error loading employer dashboard: {e}")
        flash('Error loading dashboard.', 'danger')
        return redirect(url_for('index'))

# =============================================
# COMPANY PROFILE
# =============================================

@employer_bp.route('/profile/create', methods=['GET', 'POST'])
@login_required
@role_required('employer')
def create_profile():
    """Create company profile"""
    if request.method == 'POST':
        try:
            company_data = {
                'company_name': request.form.get('company_name'),
                'company_description': request.form.get('company_description'),
                'industry': request.form.get('industry'),
                'company_size': request.form.get('company_size'),
                'contact_person': request.form.get('contact_person'),
                'phone': request.form.get('phone'),
                'website': request.form.get('website'),
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'state': request.form.get('state'),
                'pincode': request.form.get('pincode')
            }
            
            employer_id = Company.create(session['user_id'], company_data)
            
            if employer_id:
                session['profile_id'] = employer_id
                flash('Company profile created successfully!', 'success')
                return redirect(url_for('employer.dashboard'))
            else:
                flash('Error creating company profile.', 'danger')
        except Exception as e:
            logger.error(f"Error creating company profile: {e}")
            flash('An error occurred while creating your profile.', 'danger')
    
    return render_template('employer/create_profile.html')

@employer_bp.route('/profile')
@login_required
@role_required('employer')
def profile():
    """View company profile"""
    try:
        employer_id = session.get('profile_id')
        
        if not employer_id:
            return redirect(url_for('employer.create_profile'))
        
        company = Company.get_by_id(employer_id)
        
        return render_template('employer/company_profile.html', company=company)
    except Exception as e:
        logger.error(f"Error loading profile: {e}")
        flash('Error loading profile.', 'danger')
        return redirect(url_for('employer.dashboard'))

@employer_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
@role_required('employer')
def edit_profile():
    """Edit company profile"""
    employer_id = session.get('profile_id')
    
    if not employer_id:
        return redirect(url_for('employer.create_profile'))
    
    if request.method == 'POST':
        try:
            company_data = {
                'company_name': request.form.get('company_name'),
                'company_description': request.form.get('company_description'),
                'industry': request.form.get('industry'),
                'company_size': request.form.get('company_size'),
                'contact_person': request.form.get('contact_person'),
                'phone': request.form.get('phone'),
                'website': request.form.get('website'),
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'state': request.form.get('state'),
                'pincode': request.form.get('pincode')
            }
            
            if Company.update(employer_id, company_data):
                flash('Profile updated successfully!', 'success')
                return redirect(url_for('employer.profile'))
            else:
                flash('Error updating profile.', 'danger')
        except Exception as e:
            logger.error(f"Error updating profile: {e}")
            flash('An error occurred while updating your profile.', 'danger')
    
    company = Company.get_by_id(employer_id)
    return render_template('employer/edit_profile.html', company=company)

# =============================================
# JOB MANAGEMENT
# =============================================

@employer_bp.route('/jobs')
@login_required
@role_required('employer')
def my_jobs():
    """View all posted jobs"""
    try:
        employer_id = session.get('profile_id')
        jobs = Job.get_by_employer(employer_id, include_inactive=True)
        
        return render_template('employer/my_jobs.html', jobs=jobs)
    except Exception as e:
        logger.error(f"Error loading jobs: {e}")
        flash('Error loading jobs.', 'danger')
        return redirect(url_for('employer.dashboard'))

@employer_bp.route('/jobs/post', methods=['GET', 'POST'])
@login_required
@role_required('employer')
def post_job():
    """Post a new job"""
    if request.method == 'POST':
        try:
            employer_id = session.get('profile_id')
            
            job_data = {
                'job_title': request.form.get('job_title'),
                'job_description': request.form.get('job_description'),
                'job_type': request.form.get('job_type'),
                'work_mode': request.form.get('work_mode'),
                'salary_min': request.form.get('salary_min'),
                'salary_max': request.form.get('salary_max'),
                'job_location': request.form.get('job_location'),
                'city': request.form.get('city'),
                'state': request.form.get('state'),
                'required_experience_min': request.form.get('required_experience_min'),
                'required_experience_max': request.form.get('required_experience_max'),
                'required_qualification': request.form.get('required_qualification'),
                'number_of_openings': request.form.get('number_of_openings'),
                'application_deadline': request.form.get('application_deadline') or None
            }
            
            job_id = Job.create(employer_id, job_data)
            
            if job_id:
                # Add skills if provided
                skill_ids = request.form.getlist('skills[]')
                for skill_id in skill_ids:
                    Job.add_required_skill(job_id, skill_id)
                
                flash('Job posted successfully!', 'success')
                return redirect(url_for('employer.my_jobs'))
            else:
                flash('Error posting job.', 'danger')
        except Exception as e:
            logger.error(f"Error posting job: {e}")
            flash('An error occurred while posting the job.', 'danger')
    
    from models.company import Skill
    all_skills = Skill.get_all()
    return render_template('employer/post_job.html', all_skills=all_skills)

@employer_bp.route('/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@login_required
@role_required('employer')
def edit_job(job_id):
    """Edit a job posting"""
    job = Job.get_by_id(job_id)
    
    if not job:
        flash('Job not found.', 'danger')
        return redirect(url_for('employer.my_jobs'))
    
    # Verify ownership
    employer_id = session.get('profile_id')
    if job['employer_id'] != employer_id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('employer.my_jobs'))
    
    if request.method == 'POST':
        try:
            job_data = {
                'job_title': request.form.get('job_title'),
                'job_description': request.form.get('job_description'),
                'job_type': request.form.get('job_type'),
                'work_mode': request.form.get('work_mode'),
                'salary_min': request.form.get('salary_min'),
                'salary_max': request.form.get('salary_max'),
                'job_location': request.form.get('job_location'),
                'city': request.form.get('city'),
                'state': request.form.get('state'),
                'required_experience_min': request.form.get('required_experience_min'),
                'required_experience_max': request.form.get('required_experience_max'),
                'required_qualification': request.form.get('required_qualification'),
                'number_of_openings': request.form.get('number_of_openings'),
                'application_deadline': request.form.get('application_deadline') or None
            }
            
            if Job.update(job_id, job_data):
                flash('Job updated successfully!', 'success')
                return redirect(url_for('employer.my_jobs'))
            else:
                flash('Error updating job.', 'danger')
        except Exception as e:
            logger.error(f"Error updating job: {e}")
            flash('An error occurred while updating the job.', 'danger')
    
    from models.company import Skill
    all_skills = Skill.get_all()
    required_skills = Job.get_required_skills(job_id)
    
    return render_template('employer/edit_job.html', 
                         job=job,
                         all_skills=all_skills,
                         required_skills=required_skills)

@employer_bp.route('/jobs/<int:job_id>/toggle')
@login_required
@role_required('employer')
def toggle_job_status(job_id):
    """Activate/deactivate a job"""
    try:
        job = Job.get_by_id(job_id)
        
        if not job or job['employer_id'] != session.get('profile_id'):
            flash('Unauthorized access.', 'danger')
            return redirect(url_for('employer.my_jobs'))
        
        new_status = not job['is_active']
        Job.toggle_status(job_id, new_status)
        
        status_text = "activated" if new_status else "deactivated"
        flash(f'Job {status_text} successfully!', 'success')
    except Exception as e:
        logger.error(f"Error toggling job status: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('employer.my_jobs'))

@employer_bp.route('/jobs/<int:job_id>/delete')
@login_required
@role_required('employer')
def delete_job(job_id):
    """Delete a job"""
    try:
        job = Job.get_by_id(job_id)
        
        if not job or job['employer_id'] != session.get('profile_id'):
            flash('Unauthorized access.', 'danger')
            return redirect(url_for('employer.my_jobs'))
        
        if Job.delete(job_id):
            flash('Job deleted successfully!', 'success')
        else:
            flash('Error deleting job.', 'danger')
    except Exception as e:
        logger.error(f"Error deleting job: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('employer.my_jobs'))

# =============================================
# APPLICANT MANAGEMENT
# =============================================

@employer_bp.route('/jobs/<int:job_id>/applicants')
@login_required
@role_required('employer')
def view_applicants(job_id):
    """View all applicants for a job"""
    try:
        job = Job.get_by_id(job_id)
        
        if not job or job['employer_id'] != session.get('profile_id'):
            flash('Unauthorized access.', 'danger')
            return redirect(url_for('employer.my_jobs'))
        
        # Get filter
        status_filter = request.args.get('status')
        
        applications = Application.get_by_job(job_id, status=status_filter)
        stats = Application.get_application_stats(job_id=job_id)
        
        return render_template('employer/applicants.html', 
                             job=job,
                             applications=applications,
                             stats=stats,
                             status_filter=status_filter)
    except Exception as e:
        logger.error(f"Error loading applicants: {e}")
        flash('Error loading applicants.', 'danger')
        return redirect(url_for('employer.my_jobs'))

@employer_bp.route('/application/<int:application_id>/status', methods=['POST'])
@login_required
@role_required('employer')
def update_application_status(application_id):
    """Update application status (shortlist/reject)"""
    try:
        new_status = request.form.get('status')
        notes = request.form.get('notes')
        
        if Application.update_status(application_id, new_status, notes):
            flash(f'Application {new_status} successfully!', 'success')
        else:
            flash('Error updating application status.', 'danger')
    except Exception as e:
        logger.error(f"Error updating application status: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(request.referrer or url_for('employer.dashboard'))

@employer_bp.route('/pending')
@login_required
@role_required('employer')
def employer_pending():
    """Employer pending approval page"""
    return render_template('employer/pending_approval.html')
