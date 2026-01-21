-- HireHub Database Schema (PostgreSQL)
-- BCA Final Year Project
-- Author: Student
-- Database: hirehub_db

-- Drop database if exists and create fresh
DROP DATABASE IF EXISTS hirehub_db;
CREATE DATABASE hirehub_db;
\c hirehub_db;

-- =============================================
-- 1. USERS TABLE (Main authentication table)
-- =============================================
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) CHECK (role IN ('jobseeker', 'employer', 'admin')) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_approved BOOLEAN DEFAULT TRUE,  -- For employer approval by admin
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_email ON users(email);
CREATE INDEX idx_role ON users(role);

-- =============================================
-- 2. JOB SEEKERS TABLE (Profile information)
-- =============================================
CREATE TABLE jobseekers (
    jobseeker_id SERIAL PRIMARY KEY,
    user_id INT UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(15),
    date_of_birth DATE,
    gender VARCHAR(10) CHECK (gender IN ('male', 'female', 'other')),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'India',
    pincode VARCHAR(10),
    
    -- Education
    highest_qualification VARCHAR(100),
    university VARCHAR(255),
    graduation_year INT,
    
    -- Professional
    experience_years DECIMAL(3,1) DEFAULT 0,
    current_designation VARCHAR(100),
    resume_path VARCHAR(500),  -- Path to uploaded PDF
    profile_summary TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE INDEX idx_js_city ON jobseekers(city);
CREATE INDEX idx_experience ON jobseekers(experience_years);

-- =============================================
-- 3. SKILLS TABLE (Master list of skills)
-- =============================================
CREATE TABLE skills (
    skill_id SERIAL PRIMARY KEY,
    skill_name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(50),  -- e.g., 'Programming', 'Design', 'Management'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_skill_name ON skills(skill_name);

-- =============================================
-- 4. JOBSEEKER_SKILLS (Many-to-Many relationship)
-- =============================================
CREATE TABLE jobseeker_skills (
    id SERIAL PRIMARY KEY,
    jobseeker_id INT NOT NULL,
    skill_id INT NOT NULL,
    proficiency_level VARCHAR(20) CHECK (proficiency_level IN ('beginner', 'intermediate', 'advanced', 'expert')) DEFAULT 'intermediate',
    
    FOREIGN KEY (jobseeker_id) REFERENCES jobseekers(jobseeker_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE,
    UNIQUE (jobseeker_id, skill_id)
);

-- =============================================
-- 5. EMPLOYERS TABLE (Company profiles)
-- =============================================
CREATE TABLE employers (
    employer_id SERIAL PRIMARY KEY,
    user_id INT UNIQUE NOT NULL,
    company_name VARCHAR(255) NOT NULL,
    company_description TEXT,
    industry VARCHAR(100),
    company_size VARCHAR(20) CHECK (company_size IN ('1-10', '11-50', '51-200', '201-500', '501-1000', '1000+')),
    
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
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE INDEX idx_company_name ON employers(company_name);
CREATE INDEX idx_emp_city ON employers(city);

-- =============================================
-- 6. JOBS TABLE (Job postings)
-- =============================================
CREATE TABLE jobs (
    job_id SERIAL PRIMARY KEY,
    employer_id INT NOT NULL,
    
    -- Job Details
    job_title VARCHAR(255) NOT NULL,
    job_description TEXT NOT NULL,
    job_type VARCHAR(20) CHECK (job_type IN ('full-time', 'part-time', 'contract', 'internship')) DEFAULT 'full-time',
    work_mode VARCHAR(20) CHECK (work_mode IN ('onsite', 'remote', 'hybrid')) DEFAULT 'onsite',
    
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
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (employer_id) REFERENCES employers(employer_id) ON DELETE CASCADE
);

CREATE INDEX idx_job_title ON jobs(job_title);
CREATE INDEX idx_job_city ON jobs(city);
CREATE INDEX idx_job_type ON jobs(job_type);
CREATE INDEX idx_is_active ON jobs(is_active);
CREATE INDEX idx_created_at ON jobs(created_at DESC);

-- =============================================
-- 7. JOB_SKILLS (Required skills for jobs)
-- =============================================
CREATE TABLE job_skills (
    id SERIAL PRIMARY KEY,
    job_id INT NOT NULL,
    skill_id INT NOT NULL,
    is_mandatory BOOLEAN DEFAULT FALSE,
    
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE,
    UNIQUE (job_id, skill_id)
);

-- =============================================
-- 8. APPLICATIONS TABLE (Job applications)
-- =============================================
CREATE TABLE applications (
    application_id SERIAL PRIMARY KEY,
    job_id INT NOT NULL,
    jobseeker_id INT NOT NULL,
    
    -- Application Details
    cover_letter TEXT,
    expected_salary DECIMAL(10,2),
    notice_period_days INT,
    
    -- Status Tracking
    status VARCHAR(20) CHECK (status IN ('pending', 'reviewed', 'shortlisted', 'rejected', 'accepted')) DEFAULT 'pending',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP NULL,
    
    -- AI Matching Score (0-100)
    match_score INT DEFAULT 0,
    
    -- Employer Notes
    employer_notes TEXT,
    
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    FOREIGN KEY (jobseeker_id) REFERENCES jobseekers(jobseeker_id) ON DELETE CASCADE,
    UNIQUE (job_id, jobseeker_id)
);

CREATE INDEX idx_status ON applications(status);
CREATE INDEX idx_applied_at ON applications(applied_at DESC);
CREATE INDEX idx_match_score ON applications(match_score DESC);

-- =============================================
-- 9. SAVED_JOBS TABLE (Bookmarked jobs by job seekers)
-- =============================================
CREATE TABLE saved_jobs (
    id SERIAL PRIMARY KEY,
    jobseeker_id INT NOT NULL,
    job_id INT NOT NULL,
    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (jobseeker_id) REFERENCES jobseekers(jobseeker_id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
    UNIQUE (jobseeker_id, job_id)
);

-- =============================================
-- 10. NOTIFICATIONS TABLE (System notifications)
-- =============================================
CREATE TABLE notifications (
    notification_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(20) CHECK (notification_type IN ('application', 'job_update', 'profile', 'system')) DEFAULT 'system',
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE INDEX idx_user_read ON notifications(user_id, is_read);
CREATE INDEX idx_notif_created_at ON notifications(created_at DESC);

-- =============================================
-- TRIGGERS FOR UPDATED_AT
-- =============================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply trigger to tables with updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_jobseekers_updated_at BEFORE UPDATE ON jobseekers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_employers_updated_at BEFORE UPDATE ON employers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_jobs_updated_at BEFORE UPDATE ON jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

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
('PostgreSQL', 'Database'),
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
GROUP BY j.job_id, j.job_title, j.job_type, j.work_mode, j.city, 
         j.salary_min, j.salary_max, j.created_at, e.company_name, e.industry;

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
GROUP BY j.job_id, j.job_title, e.company_name;

-- =============================================
-- STORED FUNCTIONS
-- =============================================

-- Function: Get Job Recommendations for a Job Seeker
CREATE OR REPLACE FUNCTION sp_get_job_recommendations(p_jobseeker_id INT)
RETURNS TABLE (
    job_id INT,
    job_title VARCHAR(255),
    job_type VARCHAR(20),
    city VARCHAR(100),
    salary_max DECIMAL(10,2),
    company_name VARCHAR(255),
    matching_skills BIGINT,
    match_percentage NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT DISTINCT
        j.job_id,
        j.job_title,
        j.job_type,
        j.city,
        j.salary_max,
        e.company_name,
        COUNT(DISTINCT js.skill_id) as matching_skills,
        (COUNT(DISTINCT js.skill_id) * 100.0 / 
            (SELECT COUNT(*) FROM job_skills WHERE job_skills.job_id = j.job_id)) as match_percentage
    FROM jobs j
    JOIN employers e ON j.employer_id = e.employer_id
    JOIN job_skills jsk ON j.job_id = jsk.job_id
    JOIN jobseeker_skills js ON jsk.skill_id = js.skill_id
    WHERE js.jobseeker_id = p_jobseeker_id
        AND j.is_active = TRUE
        AND j.job_id NOT IN (
            SELECT applications.job_id FROM applications WHERE applications.jobseeker_id = p_jobseeker_id
        )
    GROUP BY j.job_id, j.job_title, j.job_type, j.city, j.salary_max, e.company_name
    HAVING (COUNT(DISTINCT js.skill_id) * 100.0 / 
            (SELECT COUNT(*) FROM job_skills WHERE job_skills.job_id = j.job_id)) >= 30
    ORDER BY match_percentage DESC, matching_skills DESC
    LIMIT 10;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- SUCCESS MESSAGE
-- =============================================
SELECT 'HireHub Database Schema Created Successfully!' as Status;
SELECT 'Total Tables Created: 10' as Info;
SELECT 'Total Views Created: 2' as Info;
SELECT 'Total Stored Functions: 1' as Info;
