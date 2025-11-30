# Hospital Management System

A comprehensive web application built with Flask for managing hospital operations including patient appointments, doctor schedules, and treatment records.

## Features

### Admin Features
- Dashboard with statistics (total doctors, patients, appointments)
- Add, edit, and manage doctor profiles
- View and manage patient information
- View all appointments with filtering
- Search functionality for doctors and patients

### Doctor Features
- Dashboard with upcoming appointments
- View and manage assigned appointments
- Mark appointments as completed with treatment records
- Add diagnosis, prescriptions, and notes
- Manage weekly availability schedule
- View patient treatment history

### Patient Features
- Register and manage profile
- Search doctors by specialization
- Book appointments with conflict prevention
- View appointment history
- Cancel appointments
- View treatment records and prescriptions

## Technology Stack

- **Backend**: Flask 3.0.0
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login
- **Frontend**: Jinja2 Templates, Bootstrap 5, HTML5, CSS3, JavaScript
- **Icons**: Bootstrap Icons

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone or navigate to the project directory**
   ```bash
   cd Hospital-management-system
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Initialize the database**
   ```bash
   python init_db.py
   ```
   
   When prompted, enter 'y' to create sample doctors and patients for testing.

6. **Run the application**
   ```bash
   python run.py
   ```

7. **Access the application**
   Open your browser and navigate to: `http://localhost:5000`

## Default Credentials

### Admin
- **Username**: admin
- **Password**: admin123

### Sample Doctors (if created during initialization)
- **Username**: dr.smith | **Password**: doctor123
- **Username**: dr.johnson | **Password**: doctor123
- **Username**: dr.williams | **Password**: doctor123

### Sample Patients (if created during initialization)
- **Username**: patient1 | **Password**: patient123
- **Username**: patient2 | **Password**: patient123

## Project Structure

```
Hospital-management-system/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models/                  # Database models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── department.py
│   │   ├── doctor.py
│   │   ├── appointment.py
│   │   └── treatment.py
│   ├── routes/                  # Route blueprints
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── admin.py
│   │   ├── doctor.py
│   │   └── patient.py
│   ├── templates/               # Jinja2 templates
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── auth/
│   │   ├── admin/
│   │   ├── doctor/
│   │   ├── patient/
│   │   └── errors/
│   ├── static/                  # Static files
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── main.js
│   └── utils/                   # Utility functions
│       ├── __init__.py
│       ├── decorators.py
│       └── helpers.py
├── config.py                    # Application configuration
├── run.py                       # Application entry point
├── init_db.py                   # Database initialization script
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Database Schema

### Tables
1. **users** - Stores all users (Admin, Doctors, Patients)
2. **departments** - Medical specializations
3. **doctor_profiles** - Extended doctor information
4. **doctor_availability** - Weekly availability schedules
5. **appointments** - Appointment bookings
6. **treatments** - Medical records for completed appointments

## Key Features Implementation

### Appointment Conflict Prevention
The system prevents double-booking by checking for existing appointments at the same date/time for the same doctor before allowing new bookings.

### Role-Based Access Control
- Decorators ensure users can only access routes appropriate for their role
- Automatic redirection to role-specific dashboards after login

### Treatment History Tracking
- Doctors can add diagnosis, prescriptions, and notes for each completed appointment
- Patients can view their complete treatment history
- Doctors can view patient history for informed consultations

## Usage Guide

### For Patients
1. Register a new account or login
2. Browse departments and search for doctors
3. Book an appointment by selecting doctor, date, and time
4. View your appointments and treatment history
5. Cancel appointments if needed

### For Doctors
1. Login with doctor credentials
2. View upcoming appointments on dashboard
3. Set your weekly availability schedule
4. Complete appointments by adding treatment records
5. View patient treatment history

### For Administrators
1. Login with admin credentials
2. View system statistics on dashboard
3. Add new doctors with specialization details
4. Manage patient and doctor information
5. View all appointments across the system

## Development Notes

- The database is created programmatically using SQLAlchemy
- Admin user is automatically created on first initialization
- All passwords are hashed using Werkzeug security
- Bootstrap 5 is used for responsive design
- Custom CSS provides enhanced styling

## Security Features

- Password hashing with Werkzeug
- Session-based authentication with Flask-Login
- Role-based access control with custom decorators
- CSRF protection (Flask default)
- Input validation on both frontend and backend

## Future Enhancements

- Email notifications for appointments
- SMS reminders
- Payment integration for consultation fees
- Medical report uploads
- Advanced search and filtering
- Analytics and reporting dashboard
- API endpoints for mobile app integration

## Troubleshooting

### Database Issues
If you encounter database errors, delete the `hospital.db` file and run `python init_db.py` again.

### Port Already in Use
If port 5000 is already in use, modify the port in `run.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Module Not Found Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## License

This project is created for educational purposes.

## Contact

For issues or questions, please refer to the project documentation.
