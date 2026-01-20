"""
Company/Employer Model for HireHub
Handles company profile and employer operations
"""

from utils.db import db
import logging

logger = logging.getLogger(__name__)

class Company:
    """Company/Employer model class"""
    
    @staticmethod
    def create(user_id, company_data):
        """
        Create company profile for an employer
        
        Args:
            user_id (int): User ID of employer
            company_data (dict): Company details
            
        Returns:
            int: Employer ID if successful, None otherwise
        """
        try:
            query = """
                INSERT INTO employers (
                    user_id, company_name, company_description, industry,
                    company_size, contact_person, phone, website,
                    address, city, state, country, pincode
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            params = (
                user_id,
                company_data.get('company_name'),
                company_data.get('company_description'),
                company_data.get('industry'),
                company_data.get('company_size'),
                company_data.get('contact_person'),
                company_data.get('phone'),
                company_data.get('website'),
                company_data.get('address'),
                company_data.get('city'),
                company_data.get('state'),
                company_data.get('country', 'India'),
                company_data.get('pincode')
            )
            
            employer_id = db.insert(query, params)
            logger.info(f"Company profile created: ID={employer_id}")
            return employer_id
            
        except Exception as e:
            logger.error(f"Error creating company profile: {e}")
            return None
    
    @staticmethod
    def get_by_user_id(user_id):
        """
        Get company profile by user ID
        
        Args:
            user_id (int): User ID
            
        Returns:
            dict: Company data or None
        """
        try:
            query = "SELECT * FROM employers WHERE user_id = %s"
            return db.fetch_one(query, (user_id,))
        except Exception as e:
            logger.error(f"Error fetching company by user ID: {e}")
            return None
    
    @staticmethod
    def get_by_id(employer_id):
        """
        Get company profile by employer ID
        
        Args:
            employer_id (int): Employer ID
            
        Returns:
            dict: Company data or None
        """
        try:
            query = "SELECT * FROM employers WHERE employer_id = %s"
            return db.fetch_one(query, (employer_id,))
        except Exception as e:
            logger.error(f"Error fetching company by ID: {e}")
            return None
    
    @staticmethod
    def update(employer_id, company_data):
        """
        Update company profile
        
        Args:
            employer_id (int): Employer ID
            company_data (dict): Updated company data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = """
                UPDATE employers SET
                    company_name = %s,
                    company_description = %s,
                    industry = %s,
                    company_size = %s,
                    contact_person = %s,
                    phone = %s,
                    website = %s,
                    address = %s,
                    city = %s,
                    state = %s,
                    country = %s,
                    pincode = %s
                WHERE employer_id = %s
            """
            
            params = (
                company_data.get('company_name'),
                company_data.get('company_description'),
                company_data.get('industry'),
                company_data.get('company_size'),
                company_data.get('contact_person'),
                company_data.get('phone'),
                company_data.get('website'),
                company_data.get('address'),
                company_data.get('city'),
                company_data.get('state'),
                company_data.get('country'),
                company_data.get('pincode'),
                employer_id
            )
            
            rows_affected = db.execute_query(query, params)
            return rows_affected > 0
            
        except Exception as e:
            logger.error(f"Error updating company profile: {e}")
            return False
    
    @staticmethod
    def get_all(limit=50, offset=0):
        """
        Get all companies
        
        Args:
            limit (int): Results limit
            offset (int): Pagination offset
            
        Returns:
            list: List of companies
        """
        try:
            query = """
                SELECT e.*, u.email, u.is_approved, u.is_active,
                       (SELECT COUNT(*) FROM jobs WHERE employer_id = e.employer_id) as total_jobs
                FROM employers e
                JOIN users u ON e.user_id = u.user_id
                ORDER BY e.created_at DESC
                LIMIT %s OFFSET %s
            """
            return db.fetch_all(query, (limit, offset))
            
        except Exception as e:
            logger.error(f"Error fetching companies: {e}")
            return []
    
    @staticmethod
    def get_dashboard_stats(employer_id):
        """
        Get dashboard statistics for employer
        
        Args:
            employer_id (int): Employer ID
            
        Returns:
            dict: Dashboard statistics
        """
        try:
            # Total jobs
            total_jobs_query = """
                SELECT COUNT(*) as count FROM jobs WHERE employer_id = %s
            """
            total_jobs = db.fetch_one(total_jobs_query, (employer_id,))
            
            # Active jobs
            active_jobs_query = """
                SELECT COUNT(*) as count FROM jobs WHERE employer_id = %s AND is_active = TRUE
            """
            active_jobs = db.fetch_one(active_jobs_query, (employer_id,))
            
            # Total applications
            total_applications_query = """
                SELECT COUNT(*) as count FROM applications a
                JOIN jobs j ON a.job_id = j.job_id
                WHERE j.employer_id = %s
            """
            total_applications = db.fetch_one(total_applications_query, (employer_id,))
            
            # Pending applications
            pending_applications_query = """
                SELECT COUNT(*) as count FROM applications a
                JOIN jobs j ON a.job_id = j.job_id
                WHERE j.employer_id = %s AND a.status = 'pending'
            """
            pending_applications = db.fetch_one(pending_applications_query, (employer_id,))
            
            # Shortlisted candidates
            shortlisted_query = """
                SELECT COUNT(*) as count FROM applications a
                JOIN jobs j ON a.job_id = j.job_id
                WHERE j.employer_id = %s AND a.status = 'shortlisted'
            """
            shortlisted = db.fetch_one(shortlisted_query, (employer_id,))
            
            return {
                'total_jobs': total_jobs['count'] if total_jobs else 0,
                'active_jobs': active_jobs['count'] if active_jobs else 0,
                'total_applications': total_applications['count'] if total_applications else 0,
                'pending_applications': pending_applications['count'] if pending_applications else 0,
                'shortlisted_candidates': shortlisted['count'] if shortlisted else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting employer dashboard stats: {e}")
            return {}

class JobSeeker:
    """JobSeeker model class"""
    
    @staticmethod
    def create(user_id, profile_data):
        """
        Create job seeker profile
        
        Args:
            user_id (int): User ID
            profile_data (dict): Profile details
            
        Returns:
            int: JobSeeker ID if successful, None otherwise
        """
        try:
            query = """
                INSERT INTO jobseekers (
                    user_id, full_name, phone, date_of_birth, gender,
                    address, city, state, country, pincode,
                    highest_qualification, university, graduation_year,
                    experience_years, current_designation, profile_summary
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            params = (
                user_id,
                profile_data.get('full_name'),
                profile_data.get('phone'),
                profile_data.get('date_of_birth'),
                profile_data.get('gender'),
                profile_data.get('address'),
                profile_data.get('city'),
                profile_data.get('state'),
                profile_data.get('country', 'India'),
                profile_data.get('pincode'),
                profile_data.get('highest_qualification'),
                profile_data.get('university'),
                profile_data.get('graduation_year'),
                profile_data.get('experience_years', 0),
                profile_data.get('current_designation'),
                profile_data.get('profile_summary')
            )
            
            jobseeker_id = db.insert(query, params)
            logger.info(f"Job seeker profile created: ID={jobseeker_id}")
            return jobseeker_id
            
        except Exception as e:
            logger.error(f"Error creating job seeker profile: {e}")
            return None
    
    @staticmethod
    def get_by_user_id(user_id):
        """
        Get job seeker profile by user ID
        
        Args:
            user_id (int): User ID
            
        Returns:
            dict: Job seeker data or None
        """
        try:
            query = "SELECT * FROM jobseekers WHERE user_id = %s"
            return db.fetch_one(query, (user_id,))
        except Exception as e:
            logger.error(f"Error fetching job seeker by user ID: {e}")
            return None
    
    @staticmethod
    def get_by_id(jobseeker_id):
        """
        Get job seeker profile by ID
        
        Args:
            jobseeker_id (int): Job seeker ID
            
        Returns:
            dict: Job seeker data or None
        """
        try:
            query = """
                SELECT js.*, u.email FROM jobseekers js
                JOIN users u ON js.user_id = u.user_id
                WHERE js.jobseeker_id = %s
            """
            return db.fetch_one(query, (jobseeker_id,))
        except Exception as e:
            logger.error(f"Error fetching job seeker by ID: {e}")
            return None
    
    @staticmethod
    def update(jobseeker_id, profile_data):
        """
        Update job seeker profile
        
        Args:
            jobseeker_id (int): Job seeker ID
            profile_data (dict): Updated profile data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = """
                UPDATE jobseekers SET
                    full_name = %s,
                    phone = %s,
                    date_of_birth = %s,
                    gender = %s,
                    address = %s,
                    city = %s,
                    state = %s,
                    pincode = %s,
                    highest_qualification = %s,
                    university = %s,
                    graduation_year = %s,
                    experience_years = %s,
                    current_designation = %s,
                    profile_summary = %s
                WHERE jobseeker_id = %s
            """
            
            params = (
                profile_data.get('full_name'),
                profile_data.get('phone'),
                profile_data.get('date_of_birth'),
                profile_data.get('gender'),
                profile_data.get('address'),
                profile_data.get('city'),
                profile_data.get('state'),
                profile_data.get('pincode'),
                profile_data.get('highest_qualification'),
                profile_data.get('university'),
                profile_data.get('graduation_year'),
                profile_data.get('experience_years'),
                profile_data.get('current_designation'),
                profile_data.get('profile_summary'),
                jobseeker_id
            )
            
            rows_affected = db.execute_query(query, params)
            return rows_affected > 0
            
        except Exception as e:
            logger.error(f"Error updating job seeker profile: {e}")
            return False
    
    @staticmethod
    def update_resume(jobseeker_id, resume_path):
        """
        Update resume file path
        
        Args:
            jobseeker_id (int): Job seeker ID
            resume_path (str): Path to resume file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = "UPDATE jobseekers SET resume_path = %s WHERE jobseeker_id = %s"
            rows_affected = db.execute_query(query, (resume_path, jobseeker_id))
            return rows_affected > 0
        except Exception as e:
            logger.error(f"Error updating resume: {e}")
            return False
    
    @staticmethod
    def add_skill(jobseeker_id, skill_id, proficiency_level='intermediate'):
        """
        Add a skill to job seeker profile
        
        Args:
            jobseeker_id (int): Job seeker ID
            skill_id (int): Skill ID
            proficiency_level (str): Proficiency level
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            query = """
                INSERT INTO jobseeker_skills (jobseeker_id, skill_id, proficiency_level)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE proficiency_level = %s
            """
            db.execute_query(query, (jobseeker_id, skill_id, proficiency_level, proficiency_level))
            return True
        except Exception as e:
            logger.error(f"Error adding skill: {e}")
            return False
    
    @staticmethod
    def get_skills(jobseeker_id):
        """
        Get all skills for a job seeker
        
        Args:
            jobseeker_id (int): Job seeker ID
            
        Returns:
            list: List of skills
        """
        try:
            query = """
                SELECT s.skill_id, s.skill_name, s.category, js.proficiency_level
                FROM skills s
                JOIN jobseeker_skills js ON s.skill_id = js.skill_id
                WHERE js.jobseeker_id = %s
            """
            return db.fetch_all(query, (jobseeker_id,))
        except Exception as e:
            logger.error(f"Error fetching job seeker skills: {e}")
            return []
    
    @staticmethod
    def get_all(limit=50, offset=0):
        """
        Get all job seekers
        
        Args:
            limit (int): Results limit
            offset (int): Pagination offset
            
        Returns:
            list: List of job seekers
        """
        try:
            query = """
                SELECT js.*, u.email, u.is_active,
                       (SELECT COUNT(*) FROM applications WHERE jobseeker_id = js.jobseeker_id) as total_applications
                FROM jobseekers js
                JOIN users u ON js.user_id = u.user_id
                ORDER BY js.created_at DESC
                LIMIT %s OFFSET %s
            """
            return db.fetch_all(query, (limit, offset))
        except Exception as e:
            logger.error(f"Error fetching job seekers: {e}")
            return []

class Skill:
    """Skill model class"""
    
    @staticmethod
    def create(skill_name, category=None):
        """
        Create a new skill
        
        Args:
            skill_name (str): Skill name
            category (str): Skill category
            
        Returns:
            int: Skill ID if successful, None otherwise
        """
        try:
            query = "INSERT INTO skills (skill_name, category) VALUES (%s, %s)"
            skill_id = db.insert(query, (skill_name, category))
            return skill_id
        except Exception as e:
            logger.error(f"Error creating skill: {e}")
            return None
    
    @staticmethod
    def get_all():
        """
        Get all skills
        
        Returns:
            list: List of all skills
        """
        try:
            query = "SELECT * FROM skills ORDER BY category, skill_name"
            return db.fetch_all(query)
        except Exception as e:
            logger.error(f"Error fetching skills: {e}")
            return []
    
    @staticmethod
    def get_by_id(skill_id):
        """
        Get skill by ID
        
        Args:
            skill_id (int): Skill ID
            
        Returns:
            dict: Skill data or None
        """
        try:
            query = "SELECT * FROM skills WHERE skill_id = %s"
            return db.fetch_one(query, (skill_id,))
        except Exception as e:
            logger.error(f"Error fetching skill by ID: {e}")
            return None
    
    @staticmethod
    def search(search_term):
        """
        Search skills by name
        
        Args:
            search_term (str): Search term
            
        Returns:
            list: Matching skills
        """
        try:
            query = "SELECT * FROM skills WHERE skill_name LIKE %s ORDER BY skill_name"
            return db.fetch_all(query, (f"%{search_term}%",))
        except Exception as e:
            logger.error(f"Error searching skills: {e}")
            return []
