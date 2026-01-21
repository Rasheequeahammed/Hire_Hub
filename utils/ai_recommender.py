"""
AI Recommendation Engine for HireHub
Simple rule-based job matching system for college project
Easy to explain in viva!
"""

from utils.db import db
import re
from collections import Counter
import logging

logger = logging.getLogger(__name__)

class AIRecommender:
    """
    Rule-based AI recommendation engine
    Matches job seekers with jobs based on skills and experience
    """
    
    @staticmethod
    def calculate_skill_match_score(jobseeker_skills, job_skills):
        """
        Calculate skill matching percentage
        
        Args:
            jobseeker_skills (list): List of skill_ids the job seeker has
            job_skills (list): List of skill_ids required for the job
            
        Returns:
            float: Match percentage (0-100)
        """
        if not job_skills:
            return 0
        
        jobseeker_set = set(jobseeker_skills)
        job_set = set(job_skills)
        
        # Calculate intersection
        matching_skills = jobseeker_set.intersection(job_set)
        
        # Calculate percentage
        match_percentage = (len(matching_skills) / len(job_set)) * 100
        
        return round(match_percentage, 2)
    
    @staticmethod
    def calculate_experience_match_score(jobseeker_exp, required_min_exp, required_max_exp):
        """
        Calculate experience matching score
        
        Args:
            jobseeker_exp (float): Job seeker's years of experience
            required_min_exp (float): Minimum required experience
            required_max_exp (float): Maximum required experience
            
        Returns:
            float: Score (0-100)
        """
        if required_min_exp is None:
            required_min_exp = 0
        if required_max_exp is None:
            required_max_exp = 50  # Assume maximum
        
        jobseeker_exp = jobseeker_exp or 0
        
        # Perfect match
        if required_min_exp <= jobseeker_exp <= required_max_exp:
            return 100
        
        # Under-qualified (below minimum)
        if jobseeker_exp < required_min_exp:
            gap = required_min_exp - jobseeker_exp
            # Deduct 10 points per year below minimum, minimum score 0
            score = max(0, 100 - (gap * 10))
            return score
        
        # Over-qualified (above maximum)
        if jobseeker_exp > required_max_exp:
            gap = jobseeker_exp - required_max_exp
            # Deduct 5 points per year above maximum, minimum score 50
            score = max(50, 100 - (gap * 5))
            return score
        
        return 0
    
    @staticmethod
    def get_job_recommendations(jobseeker_id, limit=10):
        """
        Get recommended jobs for a job seeker
        
        Args:
            jobseeker_id (int): Job seeker ID
            limit (int): Maximum number of recommendations
            
        Returns:
            list: List of recommended jobs with match scores
        """
        try:
            # Get job seeker skills
            jobseeker_skills_query = """
                SELECT skill_id FROM jobseeker_skills 
                WHERE jobseeker_id = %s
            """
            jobseeker_skills_result = db.fetch_all(jobseeker_skills_query, (jobseeker_id,))
            jobseeker_skill_ids = [row['skill_id'] for row in jobseeker_skills_result]
            
            if not jobseeker_skill_ids:
                logger.info(f"No skills found for jobseeker {jobseeker_id}")
                return []
            
            # Get job seeker experience
            jobseeker_query = """
                SELECT experience_years FROM jobseekers 
                WHERE jobseeker_id = %s
            """
            jobseeker_data = db.fetch_one(jobseeker_query, (jobseeker_id,))
            jobseeker_exp = jobseeker_data['experience_years'] if jobseeker_data else 0
            
            # Get all active jobs that the job seeker hasn't applied to
            jobs_query = """
                SELECT DISTINCT
                    j.job_id,
                    j.job_title,
                    j.job_type,
                    j.work_mode,
                    j.city,
                    j.salary_min,
                    j.salary_max,
                    j.required_experience_min,
                    j.required_experience_max,
                    j.created_at,
                    e.company_name,
                    e.industry
                FROM jobs j
                JOIN employers e ON j.employer_id = e.employer_id
                WHERE j.is_active = TRUE
                AND j.job_id NOT IN (
                    SELECT job_id FROM applications WHERE jobseeker_id = %s
                )
                ORDER BY j.created_at DESC
            """
            all_jobs = db.fetch_all(jobs_query, (jobseeker_id,))
            
            # Calculate scores for each job
            recommended_jobs = []
            
            for job in all_jobs:
                # Get required skills for this job
                job_skills_query = """
                    SELECT skill_id, is_mandatory 
                    FROM job_skills 
                    WHERE job_id = %s
                """
                job_skills_result = db.fetch_all(job_skills_query, (job['job_id'],))
                job_skill_ids = [row['skill_id'] for row in job_skills_result]
                mandatory_skills = [row['skill_id'] for row in job_skills_result if row['is_mandatory']]
                
                # Skip if no skills required (unusual but possible)
                if not job_skill_ids:
                    continue
                
                # Calculate skill match score
                skill_score = AIRecommender.calculate_skill_match_score(
                    jobseeker_skill_ids, 
                    job_skill_ids
                )
                
                # Check if all mandatory skills are met
                if mandatory_skills:
                    mandatory_match = all(skill in jobseeker_skill_ids for skill in mandatory_skills)
                    if not mandatory_match:
                        # Reduce score if mandatory skills are missing
                        skill_score *= 0.5
                
                # Calculate experience match score
                exp_score = AIRecommender.calculate_experience_match_score(
                    jobseeker_exp,
                    job['required_experience_min'],
                    job['required_experience_max']
                )
                
                # Calculate overall match score (weighted average)
                # Skills: 70%, Experience: 30%
                overall_score = (skill_score * 0.7) + (exp_score * 0.3)
                
                # Only recommend if score is above threshold (30%)
                if overall_score >= 30:
                    job['match_score'] = round(overall_score, 2)
                    job['skill_match'] = round(skill_score, 2)
                    job['experience_match'] = round(exp_score, 2)
                    
                    # Count matching skills for display
                    matching_skill_count = len(set(jobseeker_skill_ids).intersection(set(job_skill_ids)))
                    job['matching_skills_count'] = matching_skill_count
                    job['total_skills_required'] = len(job_skill_ids)
                    
                    recommended_jobs.append(job)
            
            # Sort by match score (descending)
            recommended_jobs.sort(key=lambda x: x['match_score'], reverse=True)
            
            # Return top N recommendations
            return recommended_jobs[:limit]
            
        except Exception as e:
            logger.error(f"Error in get_job_recommendations: {e}")
            return []
    
    @staticmethod
    def extract_keywords_from_resume(resume_text):
        """
        Extract keywords from resume text
        Simple keyword extraction for skill matching
        
        Args:
            resume_text (str): Resume text content
            
        Returns:
            list: List of extracted keywords
        """
        # Convert to lowercase
        text = resume_text.lower()
        
        # Remove special characters and split into words
        words = re.findall(r'\b[a-z]+\b', text)
        
        # Common skills to look for
        skill_keywords = [
            'python', 'java', 'javascript', 'react', 'node', 'postgresql', 'mongodb',
            'html', 'css', 'django', 'flask', 'sql', 'git', 'leadership',
            'communication', 'management', 'analysis', 'machine learning'
        ]
        
        # Find matching skills
        found_keywords = []
        for keyword in skill_keywords:
            if keyword in words:
                found_keywords.append(keyword)
        
        return list(set(found_keywords))  # Remove duplicates
    
    @staticmethod
    def get_similar_jobseekers(job_id, limit=20):
        """
        Get job seekers who might be good fit for a job
        Used by employers to find candidates
        
        Args:
            job_id (int): Job ID
            limit (int): Maximum number of candidates
            
        Returns:
            list: List of matching job seekers with scores
        """
        try:
            # Get required skills for the job
            job_skills_query = """
                SELECT skill_id FROM job_skills WHERE job_id = %s
            """
            job_skills_result = db.fetch_all(job_skills_query, (job_id,))
            job_skill_ids = [row['skill_id'] for row in job_skills_result]
            
            if not job_skill_ids:
                return []
            
            # Get job experience requirements
            job_query = """
                SELECT required_experience_min, required_experience_max 
                FROM jobs WHERE job_id = %s
            """
            job_data = db.fetch_one(job_query, (job_id,))
            
            # Get all job seekers
            jobseekers_query = """
                SELECT 
                    js.jobseeker_id,
                    js.user_id,
                    js.full_name,
                    js.city,
                    js.experience_years,
                    js.current_designation,
                    js.resume_path
                FROM jobseekers js
                JOIN users u ON js.user_id = u.user_id
                WHERE u.is_active = TRUE
            """
            all_jobseekers = db.fetch_all(jobseekers_query)
            
            # Calculate scores for each job seeker
            matching_candidates = []
            
            for jobseeker in all_jobseekers:
                # Get job seeker skills
                js_skills_query = """
                    SELECT skill_id FROM jobseeker_skills 
                    WHERE jobseeker_id = %s
                """
                js_skills_result = db.fetch_all(js_skills_query, (jobseeker['jobseeker_id'],))
                js_skill_ids = [row['skill_id'] for row in js_skills_result]
                
                # Calculate skill match
                skill_score = AIRecommender.calculate_skill_match_score(
                    js_skill_ids,
                    job_skill_ids
                )
                
                # Calculate experience match
                exp_score = AIRecommender.calculate_experience_match_score(
                    jobseeker['experience_years'],
                    job_data['required_experience_min'],
                    job_data['required_experience_max']
                )
                
                # Overall score
                overall_score = (skill_score * 0.7) + (exp_score * 0.3)
                
                if overall_score >= 30:
                    jobseeker['match_score'] = round(overall_score, 2)
                    matching_candidates.append(jobseeker)
            
            # Sort by score
            matching_candidates.sort(key=lambda x: x['match_score'], reverse=True)
            
            return matching_candidates[:limit]
            
        except Exception as e:
            logger.error(f"Error in get_similar_jobseekers: {e}")
            return []

# Create singleton instance
ai_recommender = AIRecommender()
