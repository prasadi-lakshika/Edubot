# Chatbot System Setup Guide

## System Overview

This is a Flask-based AI chatbot system for general education (EduBot) with:
- **AI Chatbot Interface**: Interactive chatbot for course inquiries
- **Admin Dashboard**: Manage courses, branches, and FAQs
- **SQL Server Database**: Stores dynamic content (courses, branches, FAQs)

## Prerequisites

1. **Python 3.7+** installed
2. **SQL Server** (LocalDB, Express, or Full version)
3. **ODBC Driver 17 for SQL Server** (or later)
4. **pip** (Python package manager)

## Step 1: Install Python Dependencies

Open PowerShell/Command Prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- TensorFlow 2.15.0 (AI model)
- NLTK (Natural Language Processing)
- scikit-learn
- numpy
- pyodbc (SQL Server connection)
- pickle-mixin

## Step 2: Download NLTK Data

The system requires NLTK's punkt tokenizer. Run this Python command:

```bash
python -c "import nltk; nltk.download('punkt')"
```

Or it will be downloaded automatically when you first run `train_chatbot.py`.

## Step 3: Database Setup

### 3.1 Create the Database

1. Open **SQL Server Management Studio (SSMS)** or use **sqlcmd**
2. Connect to your SQL Server instance
3. Create the database:

```sql
CREATE DATABASE chatbot_db;
GO
USE chatbot_db;
GO
```

### 3.2 Create Tables

Run the following SQL script to create the required tables:

```sql
-- Courses table
CREATE TABLE courses (
    course_id INT IDENTITY(1,1) PRIMARY KEY,
    course_name NVARCHAR(255) NOT NULL,
    category NVARCHAR(100),
    duration_months INT,
    fee DECIMAL(10,2),
    certification BIT DEFAULT 0,
    description NVARCHAR(MAX)
);

-- Branches table
CREATE TABLE branches (
    branch_id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL,
    address NVARCHAR(500),
    contact NVARCHAR(100)
);

-- FAQs table
CREATE TABLE faqs (
    faq_id INT IDENTITY(1,1) PRIMARY KEY,
    question NVARCHAR(500) NOT NULL,
    answer NVARCHAR(MAX) NOT NULL,
    tag NVARCHAR(100)
);
```

### 3.3 (Optional) Insert Sample Data

```sql
-- Sample courses
INSERT INTO courses (course_name, category, duration_months, fee, certification, description)
VALUES 
    ('Software Engineering', 'IT', 12, 50000.00, 1, 'Comprehensive software development course'),
    ('Digital Marketing', 'Business', 6, 30000.00, 1, 'Learn digital marketing strategies'),
    ('Graphic Design', 'Design', 8, 35000.00, 1, 'Creative design course');

-- Sample branches
INSERT INTO branches (name, address, contact)
VALUES 
    ('Main Support', 'Online', 'support@edubot.local'),
    ('Help Center', 'Online', '+00-000-0000');

-- Sample FAQs
INSERT INTO faqs (question, answer, tag)
VALUES 
    ('What courses do you offer?', 'We offer courses in IT, Business, Design, and Languages.', 'courses_offered'),
    ('How to apply?', 'You can apply online or visit our campus. Most programs require O/L or A/L qualifications.', 'admission_process');
```

## Step 4: Configure Database Connection

Edit `db_config.py` and update the connection string:

```python
def get_db_connection():
    connection = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'  # Or your installed driver version
        'SERVER=YOUR_SERVER_NAME;'  # e.g., localhost, localhost\SQLEXPRESS, or DESKTOP-XXX
        'DATABASE=chatbot_db;'
        'Trusted_Connection=yes;'  # Use Windows Authentication
        # OR use SQL Authentication:
        # 'UID=your_username;'
        # 'PWD=your_password;'
    )
    return connection
```

**Common Server Names:**
- `localhost` or `.` (for default instance)
- `localhost\SQLEXPRESS` (for SQL Server Express)
- `(localdb)\MSSQLLocalDB` (for LocalDB)
- Your computer name (e.g., `DESKTOP-UE1E1U7`)

### Test Database Connection

Run the test script:

```bash
python test_db_connection.py
```

If successful, you'll see: "Database connection successful"

## Step 5: Train the Chatbot Model (If Needed)

If `chatbot_model.h5`, `words.pkl`, and `classes.pkl` don't exist or you want to retrain:

```bash
python train_chatbot.py
```

**Note**: This may take several minutes. The model will be saved as `chatbot_model.h5`.

## Step 6: Run the Application

Start the Flask server:

```bash
python app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

## Step 7: Access the System

### Chatbot Interface (Public)
Open your browser and go to:
```
http://127.0.0.1:5000/
```

### Admin Dashboard
Open your browser and go to:
```
http://127.0.0.1:5000/admin/login
```

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

## Troubleshooting

### Issue: "Module not found" error
**Solution**: Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Database connection error
**Solutions**:
1. Verify SQL Server is running
2. Check server name in `db_config.py`
3. Ensure ODBC Driver 17+ is installed
4. Test connection with `test_db_connection.py`
5. Try using `localhost` or `(localdb)\MSSQLLocalDB` for LocalDB

### Issue: "chatbot_model.h5 not found"
**Solution**: Run the training script:
```bash
python train_chatbot.py
```

### Issue: NLTK data not found
**Solution**: Download punkt tokenizer:
```bash
python -c "import nltk; nltk.download('punkt')"
```

### Issue: Port 5000 already in use
**Solution**: Change the port in `app.py`:
```python
app.run(debug=True, port=5001)  # Use a different port
```

## Project Structure

```
chatbot-system-main/
├── app.py                 # Main Flask application
├── db_config.py           # Database configuration
├── train_chatbot.py       # Model training script
├── test_db_connection.py  # Database connection test
├── intents.json           # Chatbot intents/patterns
├── chatbot_model.h5       # Trained AI model
├── words.pkl              # Vocabulary pickle file
├── classes.pkl            # Intent classes pickle file
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
│   ├── index.html
│   ├── admin_login.html
│   └── admin_dashboard.html
└── static/                # CSS files
    ├── style.css
    └── admin.css
```

## Features

1. **AI Chatbot**: 
   - Natural language understanding
   - Dynamic responses from database
   - Quick reply buttons

2. **Admin Dashboard**:
   - Manage courses (Add/Edit/Delete)
   - Manage branches (Add/Edit/Delete)
   - Manage FAQs (Add/Edit/Delete)

3. **Database Integration**:
   - Real-time course information
   - Dynamic FAQ responses
   - Branch location data

## Security Notes

⚠️ **Important**: Before deploying to production:
1. Change the admin password in `app.py`
2. Use a secure secret key (replace `'your_secret_key_here'`)
3. Use environment variables for database credentials
4. Enable HTTPS
5. Implement proper authentication and authorization

## Support

For issues or questions, check:
- Database connection: `test_db_connection.py`
- Model training: `train_chatbot.py`
- Print classes: `print_classes.py`
