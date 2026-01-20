# HireHub - Web Based Job Portal System

## BCA Final Year Project

HireHub is a comprehensive web-based job portal system that connects job seekers with employers. The platform features role-based access control, AI-powered job recommendations, and a complete application management system.

---

## 🚀 Features

### For Job Seekers:
- ✅ Create and manage professional profiles
- ✅ Upload and manage resumes (PDF)
- ✅ Add skills with proficiency levels
- ✅ Search and filter jobs
- ✅ Apply for jobs with cover letters
- ✅ Track application status
- ✅ Get AI-powered job recommendations based on skills


### For Employers:
- ✅ Create company profiles
- ✅ Post and manage job openings
- ✅ View and manage applicants
- ✅ Shortlist/reject candidates
- ✅ Download candidate resumes
- ✅ Track hiring statistics

### For Administrators:
- ✅ Manage all users (job seekers & employers)
- ✅ Approve employer registrations
- ✅ Oversee all job postings
- ✅ View system analytics
- ✅ Monitor platform activity



---

## 📋 Technology Stack

- **Backend:** Python 3.8+ with Flask framework
- **Database:** MySQL 8.0+
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Architecture:** MVC (Model-View-Controller)
- **Authentication:** Session-based with bcrypt password hashing
- **File Handling:** Resume uploads (PDF only)

---

## 📁 Project Structure

```
HireHub/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
│
├── models/                     # Database models
│   ├── user.py
│   ├── job.py
│   ├── application.py
│   └── company.py
│
├── controllers/                # Route controllers
│   ├── auth_controller.py
│   ├── jobseeker_controller.py
│   ├── employer_controller.py
│   └── admin_controller.py
│
├── views/                      # HTML templates
│   ├── auth/
│   ├── jobseeker/
│   ├── employer/
│   └── admin/
│
├── static/                     # Static files
│   ├── css/
│   ├── js/
│   └── img/
│
├── utils/                      # Utility functions
│   ├── db.py
│   ├── validators.py
│   ├── decorators.py
│   └── ai_recommender.py
│
├── database/                   # Database files
│   ├── schema.sql
│   └── seed_data.sql
│
└── uploads/                    # User uploads
    └── resumes/
```

---

## 🛠️ Installation & Setup

### Prerequisites:
1. Python 3.8 or higher
2. MySQL 8.0 or higher
3. pip (Python package manager)

### Step 1: Clone/Download the Project
```bash
cd "Hire HUB"
```

### Step 2: Create Virtual Environment (Recommended)
```bash
python -m venv venv

# Activate virtual environment:
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Setup MySQL Database

1. Start MySQL server
2. Create database and import schema:

```bash
# Login to MySQL
mysql -u root -p

# Then run:
source database/schema.sql
```

Or manually:
```sql
CREATE DATABASE hirehub_db;
USE hirehub_db;
-- Copy and paste schema.sql contents
```

### Step 5: Configure Database Connection

Edit `config.py` and update database credentials:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD',
    'database': 'hirehub_db',
    'port': 3306
}
```

### Step 6: Run the Application
```bash
python app.py
```

The application will start on: `http://localhost:5000`

---

## 🔐 Default Admin Credentials

After setting up the database, you can log in as admin:

- **Email:** admin@hirehub.com
- **Password:** admin123

⚠️ **Remember to change this password after first login!**

---

## 📖 Usage Guide

### For Job Seekers:

1. **Register**: Go to `/register` and select "Job Seeker"
2. **Complete Profile**: Fill in personal details, education, experience
3. **Add Skills**: Select your skills with proficiency levels
4. **Upload Resume**: Upload your resume in PDF format
5. **Search Jobs**: Browse and search for jobs
6. **Apply**: Submit applications with cover letters
7. **Track Applications**: Monitor application status

### For Employers:

1. **Register**: Go to `/register` and select "Employer"
2. **Wait for Approval**: Admin will approve your account
3. **Create Company Profile**: Add company details
4. **Post Jobs**: Create job postings with requirements
5. **Manage Applicants**: Review, shortlist, or reject candidates
6. **Download Resumes**: Access candidate resumes

### For Admins:

1. **Login**: Use admin credentials
2. **Approve Employers**: Review and approve new employer registrations
3. **Manage Users**: Activate/deactivate user accounts
4. **Monitor Jobs**: Oversee all job postings
5. **View Analytics**: Check system statistics

---



## 📊 Database Schema

### Main Tables:
- **users** - Authentication (all roles)
- **jobseekers** - Job seeker profiles
- **employers** - Company profiles
- **jobs** - Job postings
- **applications** - Job applications
- **skills** - Master skill list
- **jobseeker_skills** - User skills (many-to-many)
- **job_skills** - Required skills (many-to-many)
- **notifications** - System notifications
- **saved_jobs** - Bookmarked jobs

---

## 🐛 Troubleshooting

### Database Connection Error:
- Verify MySQL is running
- Check database credentials in `config.py`
- Ensure database `hirehub_db` exists

### Import Error:
- Activate virtual environment
- Install all dependencies: `pip install -r requirements.txt`

### File Upload Error:
- Check `uploads/resumes/` directory exists
- Verify folder permissions

### Port Already in Use:
- Change port in `app.py`: `app.run(port=5001)`

---

## 📝 Project Documentation

Additional documentation available in `/docs` folder:
- `project_report.md` - Complete project report
- `srs_document.md` - Software Requirements Specification
- `uml_diagrams.md` - UML diagrams explanation
- `viva_questions.md` - Viva preparation Q&A

---

## 🎓 Viva Preparation Tips

1. **Understand MVC Architecture**: Be able to explain how Model, View, Controller interact
2. **Know the Database Schema**: Understand relationships between tables
3. **Explain AI Algorithm**: The rule-based matching is simple and explainable
4. **Security Features**: Password hashing, session management, role-based access
5. **Future Enhancements**: Email notifications, advanced search, chat feature

---

## 📧 Contact

For any queries regarding this project, contact:
- Project Team: BCA Final Year Students
- Institution: [Your College Name]
- Year: 2024-2025

---

## 📄 License

This is an academic project developed for educational purposes.

---

## ⭐ Key Highlights for Presentation

1. **Complete CRUD Operations** for all entities
2. **Three-tier Architecture** (Database → Backend → Frontend)
3. **Role-based Access Control**
4. **AI-powered Recommendations**
5. **RESTful Route Design**
6. **Secure Authentication**
7. **Professional Code Structure**
8. **Easy to Deploy and Demo**

---

**Good Luck with your Project! 🚀**
