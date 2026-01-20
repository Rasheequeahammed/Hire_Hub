"""
Job Seeker Controller for HireHub
Handles job seeker dashboard, profile, job search, and application operations
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from models.company import JobSeeker, Skill
from models.job import Job
from models.application import Application
from utils.decorators import login_required, role_required
from utils.validators import validator
from utils.ai_recommender import ai_recommender
from werkzeug.utils import secure_filename
from config import Config
import os
import logging

logger = logging.getLogger(__name__)

# Create blueprint
jobseeker_bp = Blueprint('jobseeker', __name__)

# =============================================
# DASHBOARD
# =============================================

@jobseeker_bp.route('/dashboard')
@login_required
@role_required('jobseeker')
def dashboard():
    """Job seeker dashboard"""
    try:
        jobseeker_id = session.get('profile_id')
        
        if not jobseeker_id:
            return redirect(url_for('jobseeker.create_profile'))
        
        # Get job seeker info
        jobseeker = JobSeeker.get_by_id(jobseeker_id)
        
        # Get recent applications
        recent_applications = Application.get_by_jobseeker(jobseeker_id, limit=5)
        
        # Get recommended jobs
        recommended_jobs = ai_recommender.get_job_recommendations(jobseeker_id, limit=5)
        
        # Get application statistics
        all_applications = Application.get_by_jobseeker(jobseeker_id, limit=1000)
        stats = {
            'total_applications': len(all_applications),
            'pending': len([a for a in all_applications if a['status'] == 'pending']),
            'shortlisted': len([a for a in all_applications if a['status'] == 'shortlisted']),
            'rejected': len([a for a in all_applications if a['status'] == 'rejected'])
        }
        
        return render_template('jobseeker/dashboard.html',
                             jobseeker=jobseeker,
                             recent_applications=recent_applications,
                             recommended_jobs=recommended_jobs,
                             stats=stats)
    except Exception as e:
        logger.error(f"Error loading job seeker dashboard: {e}")
        flash('Error loading dashboard.', 'danger')
        return redirect(url_for('index'))

# =============================================
# PROFILE MANAGEMENT
# =============================================

@jobseeker_bp.route('/profile/create', methods=['GET', 'POST'])
@login_required
@role_required('jobseeker')
def create_profile():
    """Create job seeker profile"""
    if request.method == 'POST':
        try:
            profile_data = {
                'full_name': request.form.get('full_name'),
                'phone': request.form.get('phone'),
                'date_of_birth': request.form.get('date_of_birth') or None,
                'gender': request.form.get('gender'),
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'state': request.form.get('state'),
                'pincode': request.form.get('pincode'),
                'highest_qualification': request.form.get('highest_qualification'),
                'university': request.form.get('university'),
                'graduation_year': request.form.get('graduation_year') or None,
                'experience_years': request.form.get('experience_years') or 0,
                'current_designation': request.form.get('current_designation'),
                'profile_summary': request.form.get('profile_summary')
            }
            
            jobseeker_id = JobSeeker.create(session['user_id'], profile_data)
            
            if jobseeker_id:
                session['profile_id'] = jobseeker_id
                flash('Profile created successfully!', 'success')
                return redirect(url_for('jobseeker.profile'))
            else:
                flash('Error creating profile.', 'danger')
        except Exception as e:
            logger.error(f"Error creating profile: {e}")
            flash('An error occurred while creating your profile.', 'danger')
    
    return render_template('jobseeker/create_profile.html')

@jobseeker_bp.route('/profile')
@login_required
@role_required('jobseeker')
def profile():
    """View job seeker profile"""
    try:
        jobseeker_id = session.get('profile_id')
        
        if not jobseeker_id:
            return redirect(url_for('jobseeker.create_profile'))
        
        jobseeker = JobSeeker.get_by_id(jobseeker_id)
        skills = JobSeeker.get_skills(jobseeker_id)
        
        return render_template('jobseeker/profile.html', 
                             jobseeker=jobseeker, 
                             skills=skills)
    except Exception as e:
        logger.error(f"Error loading profile: {e}")
        flash('Error loading profile.', 'danger')
        return redirect(url_for('jobseeker.dashboard'))

@jobseeker_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
@role_required('jobseeker')
def edit_profile():
    """Edit job seeker profile"""
    jobseeker_id = session.get('profile_id')
    
    if not jobseeker_id:
        return redirect(url_for('jobseeker.create_profile'))
    
    if request.method == 'POST':
        try:
            profile_data = {
                'full_name': request.form.get('full_name'),
                'phone': request.form.get('phone'),
                'date_of_birth': request.form.get('date_of_birth') or None,
                'gender': request.form.get('gender'),
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'state': request.form.get('state'),
                'pincode': request.form.get('pincode'),
                'highest_qualification': request.form.get('highest_qualification'),
                'university': request.form.get('university'),
                'graduation_year': request.form.get('graduation_year') or None,
                'experience_years': request.form.get('experience_years') or 0,
                'current_designation': request.form.get('current_designation'),
                'profile_summary': request.form.get('profile_summary')
            }
            
            if JobSeeker.update(jobseeker_id, profile_data):
                flash('Profile updated successfully!', 'success')
                return redirect(url_for('jobseeker.profile'))
            else:
                flash('Error updating profile.', 'danger')
        except Exception as e:
            logger.error(f"Error updating profile: {e}")
            flash('An error occurred while updating your profile.', 'danger')
    
    jobseeker = JobSeeker.get_by_id(jobseeker_id)
    return render_template('jobseeker/edit_profile.html', jobseeker=jobseeker)

@jobseeker_bp.route('/profile/upload-resume', methods=['POST'])
@login_required
@role_required('jobseeker')
def upload_resume():
    """Upload resume"""
    try:
        jobseeker_id = session.get('profile_id')
        
        if 'resume' not in request.files:
            flash('No file selected.', 'danger')
            return redirect(url_for('jobseeker.profile'))
        
        file = request.files['resume']
        
        # Validate resume
        is_valid, error_msg = validator.validate_resume(file)
        if not is_valid:
            flash(error_msg, 'danger')
            return redirect(url_for('jobseeker.profile'))
        
        # Secure filename
        filename = secure_filename(f"resume_{jobseeker_id}_{file.filename}")
        filepath = os.path.join(Config.RESUME_FOLDER, filename)
        
        # Save file
        file.save(filepath)
        
        # Update database
        if JobSeeker.update_resume(jobseeker_id, filename):
            flash('Resume uploaded successfully!', 'success')
        else:
            flash('Error updating resume in database.', 'danger')
        
        return redirect(url_for('jobseeker.profile'))
        
    except Exception as e:
        logger.error(f"Error uploading resume: {e}")
        flash('An error occurred while uploading your resume.', 'danger')
        return redirect(url_for('jobseeker.profile'))

# =============================================
# SKILLS MANAGEMENT
# =============================================

@jobseeker_bp.route('/skills/add', methods=['POST'])
@login_required
@role_required('jobseeker')
def add_skill():
    """Add skill to profile"""
    try:
        jobseeker_id = session.get('profile_id')
        skill_id = request.form.get('skill_id')
        proficiency = request.form.get('proficiency', 'intermediate')
        
        if JobSeeker.add_skill(jobseeker_id, skill_id, proficiency):
            flash('Skill added successfully!', 'success')
        else:
            flash('Error adding skill.', 'danger')
    except Exception as e:
        logger.error(f"Error adding skill: {e}")
        flash('An error occurred.', 'danger')
    
    return redirect(url_for('jobseeker.profile'))

@jobseeker_bp.route('/skills/manage')
@login_required
@role_required('jobseeker')
def manage_skills():
    """Manage skills page"""
    jobseeker_id = session.get('profile_id')
    my_skills = JobSeeker.get_skills(jobseeker_id)
    all_skills = Skill.get_all()
    
    return render_template('jobseeker/manage_skills.html', 
                         my_skills=my_skills,
                         all_skills=all_skills)

# =============================================
# JOB SEARCH
# =============================================

@jobseeker_bp.route('/search-jobs')
@login_required
@role_required('jobseeker')
def search_jobs():
    """Search and browse jobs"""
    try:
        # Get filter parameters
        filters = {
            'city': request.args.get('city'),
            'job_type': request.args.get('job_type'),
            'work_mode': request.args.get('work_mode'),
            'search': request.args.get('search')
        }
        
        # Remove None values
        filters = {k: v for k, v in filters.items() if v}
        
        # Pagination
        page = int(request.args.get('page', 1))
        per_page = Config.JOBS_PER_PAGE
        offset = (page - 1) * per_page
        
        # Get jobs
        jobs = Job.get_all(filters=filters, limit=per_page, offset=offset)
        
        # Get total count for pagination
        total_jobs = Job.get_job_count()
        total_pages = (total_jobs + per_page - 1) // per_page
        
        return render_template('jobseeker/search_jobs.html',
                             jobs=jobs,
                             filters=filters,
                             page=page,
                             total_pages=total_pages)
    except Exception as e:
        logger.error(f"Error searching jobs: {e}")
        flash('Error loading jobs.', 'danger')
        return redirect(url_for('jobseeker.dashboard'))

@jobseeker_bp.route('/job/<int:job_id>')
@login_required
@role_required('jobseeker')
def view_job(job_id):
    """View job details"""
    try:
        job = Job.get_by_id(job_id)
        
        if not job:
            flash('Job not found.', 'danger')
            return redirect(url_for('jobseeker.search_jobs'))
        
        # Get required skills
        required_skills = Job.get_required_skills(job_id)
        
        # Check if already applied
        jobseeker_id = session.get('profile_id')
        has_applied = Application.has_applied(jobseeker_id, job_id)
        
        return render_template('jobseeker/job_details.html',
                             job=job,
                             required_skills=required_skills,
                             has_applied=has_applied)
    except Exception as e:
        logger.error(f"Error viewing job: {e}")
        flash('Error loading job details.', 'danger')
        return redirect(url_for('jobseeker.search_jobs'))

# =============================================
# APPLICATIONS
# =============================================

@jobseeker_bp.route('/apply/<int:job_id>', methods=['POST'])
@login_required
@role_required('jobseeker')
def apply_job(job_id):
    """Apply for a job"""
    try:
        jobseeker_id = session.get('profile_id')
        
        # Check if already applied
        if Application.has_applied(jobseeker_id, job_id):
            flash('You have already applied for this job.', 'warning')
            return redirect(url_for('jobseeker.view_job', job_id=job_id))
        
        application_data = {
            'cover_letter': request.form.get('cover_letter'),
            'expected_salary': request.form.get('expected_salary'),
            'notice_period_days': request.form.get('notice_period_days')
        }
        
        application_id = Application.create(jobseeker_id, job_id, application_data)
        
        if application_id:
            flash('Application submitted successfully!', 'success')
            return redirect(url_for('jobseeker.my_applications'))
        else:
            flash('Error submitting application.', 'danger')
            return redirect(url_for('jobseeker.view_job', job_id=job_id))
            
    except Exception as e:
        logger.error(f"Error applying for job: {e}")
        flash('An error occurred while submitting your application.', 'danger')
        return redirect(url_for('jobseeker.view_job', job_id=job_id))

@jobseeker_bp.route('/my-applications')
@login_required
@role_required('jobseeker')
def my_applications():
    """View all job applications"""
    try:
        jobseeker_id = session.get('profile_id')
        
        # Get filter
        status_filter = request.args.get('status')
        
        applications = Application.get_by_jobseeker(jobseeker_id, status=status_filter)
        
        return render_template('jobseeker/my_applications.html', 
                             applications=applications,
                             status_filter=status_filter)
    except Exception as e:
        logger.error(f"Error loading applications: {e}")
        flash('Error loading applications.', 'danger')
        return redirect(url_for('jobseeker.dashboard'))

@jobseeker_bp.route('/recommendations')
@login_required
@role_required('jobseeker')
def recommendations():
    """View AI job recommendations"""
    try:
        jobseeker_id = session.get('profile_id')
        recommended_jobs = ai_recommender.get_job_recommendations(jobseeker_id, limit=20)
        
        return render_template('jobseeker/recommendations.html', 
                             recommended_jobs=recommended_jobs)
    except Exception as e:
        logger.error(f"Error loading recommendations: {e}")
        flash('Error loading recommendations.', 'danger')
        return redirect(url_for('jobseeker.dashboard'))
