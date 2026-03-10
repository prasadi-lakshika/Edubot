# EduBot - AI Chatbot for Learnix Institute

EduBot is a Flask-based AI chatbot system developed for **Learnix Institute** to provide interactive assistance with course inquiries, admissions, and general institutional information.

The system helps students and visitors get instant answers while allowing administrators to manage and update institute-related data through a web-based dashboard.

## Features

- **AI-Powered Chatbot**: Natural language processing for course and admission queries
- **Admin Dashboard**: Manage courses, branches, and FAQs through a web interface
- **Database Integration**: Dynamic content from MySQL database
- **Quick Replies**: Interactive buttons for common queries
- **Responsive Design**: Mobile-friendly web interface

## Prerequisites

- Python 3.7+
- MySQL Server
- pip (Python package manager)

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd edubot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   - Copy `.env.example` to `.env`
   - Update the database credentials in `.env`

4. **Set up the database**
   - Create a MySQL database named `chatbot_db`
   - Run the SQL script in `mysql_setup.sql` to create tables and insert sample data

5. **Train the chatbot model** (optional - model files will be generated automatically if missing)
   ```bash
   python train_chatbot.py
   ```

## Usage

1. **Start the application**
   ```bash
   python app.py
   ```

2. **Access the chatbot**
   - Open your browser to `http://127.0.0.1:5000/`

3. **Admin access**
   - Go to `http://127.0.0.1:5000/admin/login`


## Project Structure

```
edubot/
├── app.py                 # Main Flask application
├── db_config.py           # Database configuration
├── train_chatbot.py       # Chatbot model training script
├── intents.json           # Chatbot intents and patterns
├── mysql_setup.sql        # Database setup script
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore rules
├── static/                # CSS and static files
│   ├── style.css
│   └── admin.css
└── templates/             # HTML templates
    ├── index.html
    ├── admin_login.html
    └── admin_dashboard.html
```

## Configuration

### Database Configuration

Update the `.env` file with your MySQL credentials:

```env
DB_HOST=localhost
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=chatbot_db
```

### Admin Credentials

Default admin credentials (change in production):
- Username: `admin`
- Password: `admin123`

## API Endpoints

- `GET /` - Chatbot interface
- `POST /get` - Chatbot API endpoint
- `GET /admin/login` - Admin login page
- `POST /admin/login` - Admin login processing
- `GET /admin/dashboard` - Admin dashboard
- Various admin CRUD endpoints for courses, branches, and FAQs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Security Notes

⚠️ **Important**: Before deploying to production:
- Change default admin credentials
- Use strong secret keys
- Enable HTTPS
- Implement proper authentication
- Use environment variables for sensitive data

## planned Improvements
- Password hashing for admin authentication
- Role-based access control
- Improved intent classification
- Session management
- Cloud deployment (AWS / Render / Railway)

## License

This project is open source. Please check the license file for details.

## Support

For issues or questions:
- Check the setup guide in SETUP_GUIDE.md
- Ensure all dependencies are installed
- Verify database connection
- Test with the provided sample data

## Screenshots

### Chatbot Interface
![Chatbot Interface](screenshots/chatbot-interface.png)

### Admin Login
![Admin Login](screenshots/admin-login.png)

### Branch Management
![Branch Management](screenshots/admin-dashboard-branches.png)

### Course Management
![Course Management](screenshots/admin-dashboard-courses.png)

### FAQ Management
![FAQ Management](screenshots/admin-dashboard-faqs.png)


