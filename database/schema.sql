-- HireHub Database Schema
-- BCA Final Year Project
-- Author: Student
-- Database: hirehub_db

-- Drop database if exists and create fresh
DROP DATABASE IF EXISTS hirehub_db;
CREATE DATABASE hirehub_db;
USE hirehub_db;

-- =============================================
-- 1. USERS TABLE (Main authentication table)
-- =============================================
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('jobseeker', 'employer', 'admin') NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_approved BOOLEAN DEFAULT TRUE,  -- For employer approval by admin
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 2. JOB SEEKERS TABLE (Profile information)
-- =============================================
CREATE TABLE jobseekers (
    jobseeker_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(15),
    date_of_birth DATE,
    gender ENUM('male', 'female', 'other'),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'India',
    pincode VARCHAR(10),
    
    -- Education
    highest_qualification VARCHAR(100),
    university VARCHAR(255),
    graduation_year YEAR,
    
    -- Professional
    experience_years DECIMAL(3,1) DEFAULT 0,
    current_designation VARCHAR(100),
    resume_path VARCHAR(500),  -- Path to uploaded PDF
    profile_summary TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_city (city),
    INDEX idx_experience (experience_years)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 3. SKILLS TABLE (Master list of skills)
-- =============================================
CREATE TABLE skills (
    skill_id INT AUTO_INCREMENT PRIMARY KEY,
    skill_name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(50),  -- e.g., 'Programming', 'Design', 'Management'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_skill_name (skill_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 4. JOBSEEKER_SKILLS (Many-to-Many relationship)
-- =============================================
CREATE TABLE jobseeker_skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    jobseeker_id INT NOT NULL,
    skill_id INT NOT NULL,
    proficiency_level ENUM('beginner', 'intermediate', 'advanced', 'expert') DEFAULT 'intermediate',
    
    FOREIGN KEY (jobseeker_id) REFERENCES jobseekers(jobseeker_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE,
    UNIQUE KEY unique_jobseeker_skill (jobseeker_id, skill_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 5. EMPLOYERS TABLE (Company profiles)
-- =============================================
CREATE TABLE employers (
    employer_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE NOT NULL,
    company_name VARCHAR(255) NOT NULL,
    company_description TEXT,
    industry VARCHAR(100),
    company_size ENUM('1-10', '11-50', '51-200', '201-500', '501-1000', '1000+'),
    
    -- Contact Information
    contact_person VARCHAR(255),
    phone VARCHAR(15),
    website VARCHAR(255),
    
    -- Address
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'India',
    pincode VARCHAR(10),
    
    -- Verification
    company_logo_path VARCHAR(500),
    verification_document_path VARCHAR(500),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_company_name (company_name),
    INDEX idx_city (city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 6. JOBS TABLE (Job postings)
-- =============================================
CREATE TABLE jobs (
    job_id INT AUTO_INCREMENT PRIMARY KEY,
    employer_id INT NOT NULL,
    
    -- Job Details
    job_title VARCHAR(255) NOT NULL,
    job_description TEXT NOT NULL,
    job_type ENUM('full-time', 'part-time', 'contract', 'internship') DEFAULT 'full-time',
    work_mode ENUM('onsite', 'remote', 'hybrid') DEFAULT 'onsite',
    
    -- Salary
    salary_min DECIMAL(10,2),
    salary_max DECIMAL(10,2),
    salary_currency VARCHAR(10) DEFAULT 'INR',
    
    -- Location
    job_location VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'India',
    
    -- Requirements
    required_experience_min DECIMAL(3,1) DEFAULT 0,
    required_experience_max DECIMAL(3,1),
    required_qualification VARCHAR(255),
    
    -- Vacancies
    number_of_openings INT DEFAULT 1,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    application_deadline DATE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (employer_id) REFERENCES employers(employer_id) ON DELETE CASCADE,
    INDEX idx_job_title (job_title),
    INDEX idx_city (city),
    INDEX idx_job_type (job_type),
    INDEX idx_is_active (is_active),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 7. JOB_SKILLS (Required skills for jobs)
-- =============================================
CREATE TABLE job_skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_id INT NOT NULL,
    skill_id INT NOT NULL,
    is_mandatory BOOLEAN DEFAULT FALSE,
    
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE,
    UNIQUE KEY unique_job_skill (job_id, skill_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 8. APPLICATIONS TABLE (Job applications)
-- =============================================
CREATE TABLE applications (
    application_id INT AUTO_INCREMENT PRIMARY KEY,
    job_id INT NOT NULL,
    jobseeker_id INT NOT NULL,
    
    -- Application Details
    cover_letter TEXT,
    expected_salary DECIMAL(10,2),
    notice_period_days INT,
    
    -- Status Tracking
    status ENUM('pending', 'reviewed', 'shortlisted', 'rejected', 'accepted') DEFAULT 'pending',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP NULL,
    
    -- AI Matching Score (0-100)
    match_score INT DEFAULT 0,
    
    -- Employer Notes
    employer_notes TEXT,
    
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    FOREIGN KEY (jobseeker_id) REFERENCES jobseekers(jobseeker_id) ON DELETE CASCADE,
    UNIQUE KEY unique_application (job_id, jobseeker_id),
    INDEX idx_status (status),
    INDEX idx_applied_at (applied_at DESC),
    INDEX idx_match_score (match_score DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 9. SAVED_JOBS TABLE (Bookmarked jobs by job seekers)
-- =============================================
CREATE TABLE saved_jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    jobseeker_id INT NOT NULL,
    job_id INT NOT NULL,
    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (jobseeker_id) REFERENCES jobseekers(jobseeker_id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    UNIQUE KEY unique_saved_job (jobseeker_id, job_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- 10. NOTIFICATIONS TABLE (System notifications)
-- =============================================
CREATE TABLE notifications (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    notification_type ENUM('application', 'job_update', 'profile', 'system') DEFAULT 'system',
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_read (user_id, is_read),
    INDEX idx_created_at (created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- =============================================
-- SEED DATA FOR TESTING
-- =============================================

-- Insert Admin User
INSERT INTO users (email, password_hash, role, is_approved) 
VALUES ('admin@hirehub.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIeWCrm.RG', 'admin', TRUE);
-- Password: admin123

-- Insert Sample Skills
INSERT INTO skills (skill_name, category) VALUES
('Python', 'Programming'),
('Java', 'Programming'),
('JavaScript', 'Programming'),
('React', 'Frontend'),
('Node.js', 'Backend'),
('MySQL', 'Database'),
('MongoDB', 'Database'),
('HTML/CSS', 'Frontend'),
('Django', 'Backend'),
('Flask', 'Backend'),
('Data Analysis', 'Analytics'),
('Machine Learning', 'AI/ML'),
('Communication', 'Soft Skills'),
('Team Leadership', 'Management'),
('Project Management', 'Management');

-- =============================================
-- VIEWS FOR ANALYTICS
-- =============================================

-- View: Active Jobs with Company Details
CREATE VIEW vw_active_jobs AS
SELECT 
    j.job_id,
    j.job_title,
    j.job_type,
    j.work_mode,
    j.city,
    j.salary_min,
    j.salary_max,
    j.created_at,
    e.company_name,
    e.industry,
    COUNT(DISTINCT a.application_id) as total_applications
FROM jobs j
JOIN employers e ON j.employer_id = e.employer_id
LEFT JOIN applications a ON j.job_id = a.job_id
WHERE j.is_active = TRUE
GROUP BY j.job_id;

-- View: Application Statistics
CREATE VIEW vw_application_stats AS
SELECT 
    j.job_id,
    j.job_title,
    e.company_name,
    COUNT(a.application_id) as total_applications,
    SUM(CASE WHEN a.status = 'pending' THEN 1 ELSE 0 END) as pending_count,
    SUM(CASE WHEN a.status = 'shortlisted' THEN 1 ELSE 0 END) as shortlisted_count,
    SUM(CASE WHEN a.status = 'rejected' THEN 1 ELSE 0 END) as rejected_count
FROM jobs j
JOIN employers e ON j.employer_id = e.employer_id
LEFT JOIN applications a ON j.job_id = a.job_id
GROUP BY j.job_id;

-- =============================================
-- STORED PROCEDURES
-- =============================================

DELIMITER //

-- Procedure: Get Job Recommendations for a Job Seeker
CREATE PROCEDURE sp_get_job_recommendations(IN p_jobseeker_id INT)
BEGIN
    SELECT DISTINCT
        j.job_id,
        j.job_title,
        j.job_type,
        j.city,
        j.salary_max,
        e.company_name,
        COUNT(DISTINCT js.skill_id) as matching_skills,
        (COUNT(DISTINCT js.skill_id) * 100.0 / 
            (SELECT COUNT(*) FROM job_skills WHERE job_id = j.job_id)) as match_percentage
    FROM jobs j
    JOIN employers e ON j.employer_id = e.employer_id
    JOIN job_skills jsk ON j.job_id = jsk.job_id
    JOIN jobseeker_skills js ON jsk.skill_id = js.skill_id
    WHERE js.jobseeker_id = p_jobseeker_id
        AND j.is_active = TRUE
        AND j.job_id NOT IN (
            SELECT job_id FROM applications WHERE jobseeker_id = p_jobseeker_id
        )
    GROUP BY j.job_id
    HAVING match_percentage >= 30
    ORDER BY match_percentage DESC, matching_skills DESC
    LIMIT 10;
END //

DELIMITER ;

-- =============================================
-- SUCCESS MESSAGE
-- =============================================
SELECT 'HireHub Database Schema Created Successfully!' as Status;
SELECT 'Total Tables Created: 10' as Info;
SELECT 'Total Views Created: 2' as Info;
SELECT 'Total Stored Procedures: 1' as Info;
