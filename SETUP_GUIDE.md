# HireHub - Quick Setup Guide
## BCA Project Installation Instructions

---

## 📋 Prerequisites

Before starting, ensure you have:

1. **Python 3.8+** installed
   - Download from: https://www.python.org/downloads/
   - Verify: `python --version`

2. **PostgreSQL 12+** installed and running
   - Download from: https://www.postgresql.org/download/
   - Remember your postgres user password!

3. **pip** (Python package installer)
   - Usually comes with Python
   - Verify: `pip --version`

---

## 🚀 Step-by-Step Installation

### Step 1: Navigate to Project Directory

Open Command Prompt (CMD) or PowerShell:

```bash
cd "C:\Users\nikhi\OneDrive\Documents\Hire HUB"
```

### Step 2: Create Virtual Environment (Optional but Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# For Windows CMD:
venv\Scripts\activate.bat

# For Windows PowerShell:
venv\Scripts\Activate.ps1

# You should see (venv) in your terminal prompt
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- psycopg2-binary (PostgreSQL connector)
- bcrypt (password hashing)
- Flask-Session
- And other dependencies

**Wait for all packages to install** (~2-3 minutes)

### Step 4: Setup PostgreSQL Database

**Option A: Using PostgreSQL Command Line (psql)**

```bash
# Login to PostgreSQL (enter your password when prompted)
psql -U postgres

# Then run these commands:
\i database/schema.sql
\q
```

**Option B: From Command Prompt Directly**

```bash
psql -U postgres -f database/schema.sql
```

**Option C: Using pgAdmin**

1. Open pgAdmin
2. Connect to your local PostgreSQL server
3. Right-click on "Databases" → "Create" → "Database"
4. Name it `hirehub_db`
5. Open Query Tool
6. Open and execute `database/schema.sql`

### Step 5: Configure Database Connection

1. Open `config.py` in a text editor
2. Find the `DB_CONFIG` section (around line 14-20)
3 Update the password:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'postgres',
    'password': 'YOUR_POSTGRES_PASSWORD_HERE',  # ← Change this!
    'database': 'hirehub_db',
    'port': 5432
}
```

4. Save the file

### Step 6: Run the Application

```bash
python app.py
```

You should see:
```
========================================
🚀 HireHub - Job Portal System
========================================
BCA Final Year Project

Server running on: http://localhost:5000

Default admin credentials:
Email: admin@hirehub.com
Password: admin123
========================================
 * Running on http://127.0.0.1:5000
```

### Step 7: Access the Application

1. Open your web browser
2. Go to: `http://localhost:5000`
3. You should see the HireHub homepage!

---

## 🔐 Test Login

### Admin Account
- Email: `admin@hirehub.com`
- Password: `admin123`

### Create Test Accounts
1. Go to Register page
2. Create a Job Seeker account
3. Create an Employer account (needs admin approval)

---

## ✅ Verify Installation

Check if everything works:

1. ✅ Homepage loads without errors
2. ✅ Can register as Job Seeker
3. ✅ Can login with admin credentials
4. ✅ No database connection errors in console

---

## 🐛 Troubleshooting

### Error: "No module named 'flask'"
**Solution**: Make sure you installed requirements
```bash
pip install -r requirements.txt
```

### Error: "Access denied for user 'postgres'@'localhost'"
**Solution**: Wrong PostgreSQL password in `config.py`
- Double-check your PostgreSQL password
- Make sure PostgreSQL server is running

### Error: "Unknown database 'hirehub_db'"
**Solution**: Database not created
```bash
psql -U postgres
\i database/schema.sql
\q
```

### Error: "Address already in use" (Port 5000)
**Solution**: Port 5000 is occupied
- Option 1: Close other programs using port 5000
- Option 2: Change port in `app.py` (last line):
  ```python
  app.run(debug=True, port=5001)  # Change to 5001
  ```

### Error: "Cannot import name 'xyz'"
**Solution**: File not created or wrong directory
- Make sure all files are in correct folders
- Check folder structure matches architecture

### PostgreSQL Not Starting
**Solution**: 
- Windows: Search "Services" → Find "postgresql" → Start
- Or restart computer

---

## 📁 Verify Folder Structure

Your project should look like this:

```
Hire HUB/
├── app.py                  ✓
├── config.py              ✓
├── requirements.txt       ✓
├── README.md             ✓
│
├── models/
│   ├── __init__.py       ✓
│   ├── user.py           ✓
│   ├── job.py            ✓
│   ├── application.py    ✓
│   └── company.py        ✓
│
├── controllers/
│   ├── __init__.py           ✓
│   ├── auth_controller.py    ✓
│   ├── jobseeker_controller.py ✓
│   ├── employer_controller.py  ✓
│   └── admin_controller.py     ✓
│
├── views/
│   ├── base.html         ✓
│   ├── index.html        ✓
│   └── auth/
│       ├── login.html    ✓
│       └── register.html ✓
│
├── static/
│   ├── css/
│   │   └── style.css     ✓
│   └── js/
│       └── script.js     ✓
│
├── utils/
│   ├── __init__.py       ✓
│   ├── db.py             ✓
│   ├── validators.py     ✓
│   ├── decorators.py     ✓
│   └── ai_recommender.py ✓
│
├── database/
│   └── schema.sql         ✓
│
└── uploads/
    └── resumes/           ✓ (empty folder)
```

---

## 🎯 Next Steps After Installation

1. **Login as admin** to explore admin features
2. **Register as Job Seeker** to test job seeker flow
3. **Register as Employer** to test employer features
4. **Create remaining HTML templates** for full functionality
5. **Add sample data** for demonstration

---

## 📞 Need Help?

Common checks:
1. Is PostgreSQL running? (Check Windows Services)
2. Is port 5000 free? (Close other applications)
3. Did you activate virtual environment? (See (venv) in prompt)
4. Are all dependencies installed? (Check pip install output)
5. Is database password correct in config.py?

---

## 🎓 For College Demonstration

**Before Demo:**
1. Create sample job seeker accounts
2. Create sample employer accounts
3. Post some sample jobs
4. Submit sample applications
5. Test all features once

**During Demo:**
1. Show homepage
2. Register new user live
3. Login and show dashboard
4. Post a job (if employer)
5. Apply for job (if job seeker)
6. Show admin panel
7. Explain AI recommendations

---

**Installation Complete! 🎉**

Your HireHub project is now ready to run!

Run `python app.py` anytime to start the server.
Press `Ctrl+C` to stop the server.
