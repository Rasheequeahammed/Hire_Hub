"""
Application Model for HireHub
Handles job application operations
"""

from utils.db import db
import logging

logger = logging.getLogger(__name__)

class Application:
    """Application model class for job applications"""
    
    @staticmethod
    def create(jobseeker_id, job_id, application_data=None):
        """
        Create a new job application
        
        Args:
            jobseeker_id (int): Job seeker ID
            job_id (int): Job ID
            application_data (dict): Optional application details
            
        Returns:
            int: Application ID if successful, None otherwise
        """
        try:
            # Check if already applied
            if Application.has_applied(jobseeker_id, job_id):
                logger.warning(f"Job seeker {jobseeker_id} already applied to job {job_id}")
                return None
            
            application_data = application_data or {}
            
            query = """
                INSERT INTO applications (
                    job_id, jobseeker_id, cover_letter,
                    expected_salary, notice_period_days, match_score
                ) VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            params = (
                job_id,
                jobseeker_id,
                application_data.get('cover_letter'),
                application_data.get('expected_salary'),
                application_data.get('notice_period_days'),
                application_data.get('match_score', 0)
            )
            
            application_id = db.insert(query, params)
            logger.info(f"Application created: ID={application_id}")
            return application_id
            
        except Exception as e:
            logger.error(f"Error creating application: {e}")
            return None
    
    @staticmethod
    def get_by_id(application_id):
        """
        Get application by ID with full details
        
        Args:
            application_id (int): Application ID
            
        Returns:
            dict: Application data or None
        """
        try:
            query = """
                SELECT a.*,
                       j.job_title, j.job_type, j.work_mode, j.city as job_city,
                       j.salary_min, j.salary_max,
                       js.full_name, js.phone, js.email as jobseeker_email,
                       js.experience_years, js.resume_path, js.current_designation,
                       e.company_name
                FROM applications a
                JOIN jobs j ON a.job_id = j.job_id
                JOIN jobseekers js ON a.jobseeker_id = js.jobseeker_id
                JOIN users u ON js.user_id = u.user_id
                JOIN employers e ON j.employer_id = e.employer_id
                WHERE a.application_id = %s
            """
            return db.fetch_one(query, (application_id,))
            
        except Exception as e:
            logger.error(f"Error fetching application by ID: {e}")
            return None
    
    @staticmethod
    def get_by_jobseeker(jobseeker_id, status=None, limit=50, offset=0):
        """
        Get all applications by a job seeker
        
        Args:
            jobseeker_id (int): Job seeker ID
            status (str): Optional status filter
            limit (int): Results limit
            offset (int): Pagination offset
            
        Returns:
            list: List of applications
        """
        try:
            query = """
                SELECT a.*,
                       j.job_title, j.job_type, j.work_mode, j.city, j.is_active,
                       e.company_name, e.industry
                FROM applications a
                JOIN jobs j ON a.job_id = j.job_id
                JOIN employers e ON j.employer_id = e.employer_id
                WHERE a.jobseeker_id = %s
            """
            params = [jobseeker_id]
            
            if status:
                query += " AND a.status = %s"
                params.append(status)
            
            query += " ORDER BY a.applied_at DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])
            
            return db.fetch_all(query, tuple(params))
            
        except Exception as e:
            logger.error(f"Error fetching applications by job seeker: {e}")
            return []
    
    @staticmethod
    def get_by_job(job_id, status=None):
        """
        Get all applications for a job
        
        Args:
            job_id (int): Job ID
            status (str): Optional status filter
            
        Returns:
            list: List of applications
        """
        try:
            query = """
                SELECT a.*,
                       js.full_name, js.phone, js.experience_years,
                       js.current_designation, js.resume_path, js.city,
                       u.email
                FROM applications a
                JOIN jobseekers js ON a.jobseeker_id = js.jobseeker_id
                JOIN users u ON js.user_id = u.user_id
                WHERE a.job_id = %s
            """
            params = [job_id]
            
            if status:
                query += " AND a.status = %s"
                params.append(status)
            
            query += " ORDER BY a.match_score DESC, a.applied_at DESC"
            
            return db.fetch_all(query, tuple(params))
            
        except Exception as e:
            logger.error(f"Error fetching applications by job: {e}")
            return []
    
    @staticmethod
    def has_applied(jobseeker_id, job_id):
        """
        Check if job seeker has already applied to a job
        
        Args:
            jobseeker_id (int): Job seeker ID
            job_id (int): Job ID
            
        Returns:
            bool: True if already applied, False otherwise
        """
        try:
            query = """
                SELECT application_id FROM applications
                WHERE jobseeker_id = %s AND job_id = %s
            """
            result = db.fetch_one(query, (jobseeker_id, job_id))
            return result is not None
            
        except Exception as e:
            logger.error(f"Error checking application status: {e}")
            return False
    
    @staticmethod
    def update_status(application_id, status, employer_notes=None):
        """
        Update application status
        
        Args:
            application_id (int): Application ID
            status (str): New status ('pending', 'reviewed', 'shortlisted', 'rejected', 'accepted')
            employer_notes (str): Optional notes from employer
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = """
                UPDATE applications
                SET status = %s, reviewed_at = CURRENT_TIMESTAMP
            """
            params = [status]
            
            if employer_notes:
                query += ", employer_notes = %s"
                params.append(employer_notes)
            
            query += " WHERE application_id = %s"
            params.append(application_id)
            
            rows_affected = db.execute_query(query, tuple(params))
            
            if rows_affected > 0:
                logger.info(f"Application {application_id} status updated to {status}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error updating application status: {e}")
            return False
    
    @staticmethod
    def get_application_stats(job_id=None, employer_id=None):
        """
        Get application statistics
        
        Args:
            job_id (int): Optional job filter
            employer_id (int): Optional employer filter
            
        Returns:
            dict: Statistics
        """
        try:
            query = """
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending,
                    SUM(CASE WHEN status = 'reviewed' THEN 1 ELSE 0 END) as reviewed,
                    SUM(CASE WHEN status = 'shortlisted' THEN 1 ELSE 0 END) as shortlisted,
                    SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END) as rejected,
                    SUM(CASE WHEN status = 'accepted' THEN 1 ELSE 0 END) as accepted
                FROM applications a
            """
            params = []
            
            if job_id:
                query += " WHERE a.job_id = %s"
                params.append(job_id)
            elif employer_id:
                query += " JOIN jobs j ON a.job_id = j.job_id WHERE j.employer_id = %s"
                params.append(employer_id)
            
            result = db.fetch_one(query, tuple(params) if params else None)
            return result if result else {}
            
        except Exception as e:
            logger.error(f"Error getting application stats: {e}")
            return {}
    
    @staticmethod
    def delete(application_id):
        """
        Delete an application (withdraw)
        
        Args:
            application_id (int): Application ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = "DELETE FROM applications WHERE application_id = %s"
            rows_affected = db.execute_query(query, (application_id,))
            
            if rows_affected > 0:
                logger.info(f"Application {application_id} deleted")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error deleting application: {e}")
            return False
    
    @staticmethod
    def get_recent_applications(limit=10):
        """
        Get recent applications (for admin dashboard)
        
        Args:
            limit (int): Number of recent applications
            
        Returns:
            list: List of recent applications
        """
        try:
            query = """
                SELECT a.*, j.job_title, js.full_name, e.company_name
                FROM applications a
                JOIN jobs j ON a.job_id = j.job_id
                JOIN jobseekers js ON a.jobseeker_id = js.jobseeker_id
                JOIN employers e ON j.employer_id = e.employer_id
                ORDER BY a.applied_at DESC
                LIMIT %s
            """
            return db.fetch_all(query, (limit,))
            
        except Exception as e:
            logger.error(f"Error fetching recent applications: {e}")
            return []
