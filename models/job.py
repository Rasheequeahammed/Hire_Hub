"""
Job Model for HireHub
Handles job posting operations
"""

from utils.db import db
import logging

logger = logging.getLogger(__name__)

class Job:
    """Job model class for job postings"""
    
    @staticmethod
    def create(employer_id, job_data):
        """
        Create a new job posting
        
        Args:
            employer_id (int): Employer ID
            job_data (dict): Job details
            
        Returns:
            int: Job ID if successful, None otherwise
        """
        try:
            query = """
                INSERT INTO jobs (
                    employer_id, job_title, job_description, job_type, work_mode,
                    salary_min, salary_max, salary_currency,
                    job_location, city, state, country,
                    required_experience_min, required_experience_max,
                    required_qualification, number_of_openings, application_deadline
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            params = (
                employer_id,
                job_data.get('job_title'),
                job_data.get('job_description'),
                job_data.get('job_type', 'full-time'),
                job_data.get('work_mode', 'onsite'),
                job_data.get('salary_min'),
                job_data.get('salary_max'),
                job_data.get('salary_currency', 'INR'),
                job_data.get('job_location'),
                job_data.get('city'),
                job_data.get('state'),
                job_data.get('country', 'India'),
                job_data.get('required_experience_min', 0),
                job_data.get('required_experience_max'),
                job_data.get('required_qualification'),
                job_data.get('number_of_openings', 1),
                job_data.get('application_deadline')
            )
            
            job_id = db.insert(query, params)
            logger.info(f"Job created successfully: ID={job_id}")
            return job_id
            
        except Exception as e:
            logger.error(f"Error creating job: {e}")
            return None
    
    @staticmethod
    def get_by_id(job_id):
        """
        Get job by ID with employer details
        
        Args:
            job_id (int): Job ID
            
        Returns:
            dict: Job data or None
        """
        try:
            query = """
                SELECT j.*, e.company_name, e.company_description, e.city as company_city,
                       e.industry, e.company_size, e.website
                FROM jobs j
                JOIN employers e ON j.employer_id = e.employer_id
                WHERE j.job_id = %s
            """
            return db.fetch_one(query, (job_id,))
        except Exception as e:
            logger.error(f"Error fetching job by ID: {e}")
            return None
    
    @staticmethod
    def get_all(filters=None, limit=20, offset=0):
        """
        Get all jobs with optional filters
        
        Args:
            filters (dict): Optional filters (city, job_type, etc.)
            limit (int): Results limit
            offset (int): Pagination offset
            
        Returns:
            list: List of jobs
        """
        try:
            query = """
                SELECT j.*, e.company_name, e.industry,
                       (SELECT COUNT(*) FROM applications WHERE job_id = j.job_id) as application_count
                FROM jobs j
                JOIN employers e ON j.employer_id = e.employer_id
                WHERE j.is_active = TRUE
            """
            params = []
            
            if filters:
                if filters.get('city'):
                    query += " AND j.city = %s"
                    params.append(filters['city'])
                
                if filters.get('job_type'):
                    query += " AND j.job_type = %s"
                    params.append(filters['job_type'])
                
                if filters.get('work_mode'):
                    query += " AND j.work_mode = %s"
                    params.append(filters['work_mode'])
                
                if filters.get('search'):
                    query += " AND (j.job_title LIKE %s OR j.job_description LIKE %s)"
                    search_term = f"%{filters['search']}%"
                    params.extend([search_term, search_term])
            
            query += " ORDER BY j.created_at DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])
            
            return db.fetch_all(query, tuple(params))
            
        except Exception as e:
            logger.error(f"Error fetching jobs: {e}")
            return []
    
    @staticmethod
    def get_by_employer(employer_id, include_inactive=False):
        """
        Get all jobs posted by an employer
        
        Args:
            employer_id (int): Employer ID
            include_inactive (bool): Include inactive jobs
            
        Returns:
            list: List of jobs
        """
        try:
            query = """
                SELECT j.*,
                       (SELECT COUNT(*) FROM applications WHERE job_id = j.job_id) as application_count
                FROM jobs j
                WHERE j.employer_id = %s
            """
            
            if not include_inactive:
                query += " AND j.is_active = TRUE"
            
            query += " ORDER BY j.created_at DESC"
            
            return db.fetch_all(query, (employer_id,))
            
        except Exception as e:
            logger.error(f"Error fetching jobs by employer: {e}")
            return []
    
    @staticmethod
    def update(job_id, job_data):
        """
        Update job details
        
        Args:
            job_id (int): Job ID
            job_data (dict): Updated job data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = """
                UPDATE jobs SET
                    job_title = %s,
                    job_description = %s,
                    job_type = %s,
                    work_mode = %s,
                    salary_min = %s,
                    salary_max = %s,
                    job_location = %s,
                    city = %s,
                    state = %s,
                    required_experience_min = %s,
                    required_experience_max = %s,
                    required_qualification = %s,
                    number_of_openings = %s,
                    application_deadline = %s
                WHERE job_id = %s
            """
            
            params = (
                job_data.get('job_title'),
                job_data.get('job_description'),
                job_data.get('job_type'),
                job_data.get('work_mode'),
                job_data.get('salary_min'),
                job_data.get('salary_max'),
                job_data.get('job_location'),
                job_data.get('city'),
                job_data.get('state'),
                job_data.get('required_experience_min'),
                job_data.get('required_experience_max'),
                job_data.get('required_qualification'),
                job_data.get('number_of_openings'),
                job_data.get('application_deadline'),
                job_id
            )
            
            rows_affected = db.execute_query(query, params)
            return rows_affected > 0
            
        except Exception as e:
            logger.error(f"Error updating job: {e}")
            return False
    
    @staticmethod
    def toggle_status(job_id, is_active):
        """
        Activate or deactivate a job
        
        Args:
            job_id (int): Job ID
            is_active (bool): Active status
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = "UPDATE jobs SET is_active = %s WHERE job_id = %s"
            rows_affected = db.execute_query(query, (is_active, job_id))
            
            status = "activated" if is_active else "deactivated"
            logger.info(f"Job {job_id} {status}")
            
            return rows_affected > 0
            
        except Exception as e:
            logger.error(f"Error toggling job status: {e}")
            return False
    
    @staticmethod
    def delete(job_id):
        """
        Delete a job posting
        
        Args:
            job_id (int): Job ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = "DELETE FROM jobs WHERE job_id = %s"
            rows_affected = db.execute_query(query, (job_id,))
            
            if rows_affected > 0:
                logger.info(f"Job {job_id} deleted")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error deleting job: {e}")
            return False
    
    @staticmethod
    def add_required_skill(job_id, skill_id, is_mandatory=False):
        """
        Add a required skill to a job
        
        Args:
            job_id (int): Job ID
            skill_id (int): Skill ID
            is_mandatory (bool): Whether skill is mandatory
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = """
                INSERT INTO job_skills (job_id, skill_id, is_mandatory)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE is_mandatory = %s
            """
            db.execute_query(query, (job_id, skill_id, is_mandatory, is_mandatory))
            return True
            
        except Exception as e:
            logger.error(f"Error adding skill to job: {e}")
            return False
    
    @staticmethod
    def get_required_skills(job_id):
        """
        Get all required skills for a job
        
        Args:
            job_id (int): Job ID
            
        Returns:
            list: List of skills
        """
        try:
            query = """
                SELECT s.skill_id, s.skill_name, s.category, js.is_mandatory
                FROM skills s
                JOIN job_skills js ON s.skill_id = js.skill_id
                WHERE js.job_id = %s
            """
            return db.fetch_all(query, (job_id,))
            
        except Exception as e:
            logger.error(f"Error fetching job skills: {e}")
            return []
    
    @staticmethod
    def get_job_count(employer_id=None, is_active=None):
        """
        Get total job count
        
        Args:
            employer_id (int): Optional employer filter
            is_active (bool): Optional active status filter
            
        Returns:
            int: Job count
        """
        try:
            query = "SELECT COUNT(*) as count FROM jobs WHERE 1=1"
            params = []
            
            if employer_id is not None:
                query += " AND employer_id = %s"
                params.append(employer_id)
            
            if is_active is not None:
                query += " AND is_active = %s"
                params.append(is_active)
            
            result = db.fetch_one(query, tuple(params) if params else None)
            return result['count'] if result else 0
            
        except Exception as e:
            logger.error(f"Error getting job count: {e}")
            return 0
