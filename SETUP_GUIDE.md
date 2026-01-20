# HireHub - Quick Setup Guide
## BCA Project Installation Instructions

---

## 📋 Prerequisites

Before starting, ensure you have:

1. **Python 3.8+** installed
   - Download from: https://www.python.org/downloads/
   - Verify: `python --version`

2. **MySQL 8.0+** installed and running
   - Download from: https://dev.mysql.com/downloads/installer/
   - Remember your root password!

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
- MySQL connector
- bcrypt (password hashing)
- Flask-Session
- And other dependencies

**Wait for all packages to install** (~2-3 minutes)

### Step 4: Setup MySQL Database

**Option A: Using MySQL Command Line**

```bash
# Login to MySQL (enter your password when prompted)
mysql -u root -p

# Then run these commands:
CREATE DATABASE hirehub_db;
USE hirehub_db;
source database/schema.sql;
exit;
```

**Option B: Using MySQL Workbench**

1. Open MySQL Workbench
2. Connect to your local MySQL instance
3. Click "Server" → "Data Import"
4. Select "Import from Self-Contained File"
5. Browse to `database/schema.sql`
6. Create new schema: `hirehub_db`
7. Click "Start Import"

### Step 5: Configure Database Connection

1. Open `config.py` in a text editor
2. Find the `DB_CONFIG` section (around line 14-20)
3 Update the password:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD_HERE',  # ← Change this!
    'database': 'hirehub_db',
    'port': 3306,
    'charset': 'utf8mb4',
    'autocommit': True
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

### Error: "Access denied for user 'root'@'localhost'"
**Solution**: Wrong MySQL password in `config.py`
- Double-check your MySQL password
- Make sure MySQL server is running

### Error: "Unknown database 'hirehub_db'"
**Solution**: Database not created
```bash
mysql -u root -p
CREATE DATABASE hirehub_db;
USE hirehub_db;
source database/schema.sql;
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

### MySQL Not Starting
**Solution**: 
- Windows: Search "Services" → Find "MySQL80" → Start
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
1. Is MySQL running? (Check Windows Services)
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
