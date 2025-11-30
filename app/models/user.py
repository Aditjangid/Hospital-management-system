"""User model for Admin, Doctor, and Patient roles"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.models import db


class User(UserMixin, db.Model):
    """User model for all roles (Admin, Doctor, Patient)"""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'doctor', 'patient'
    
    # Personal information
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20))
    gender = db.Column(db.String(10))  # 'Male', 'Female', 'Other'
    date_of_birth = db.Column(db.Date)
    address = db.Column(db.Text)
    
    # Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    doctor_profile = db.relationship('DoctorProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    appointments_as_patient = db.relationship('Appointment', foreign_keys='Appointment.patient_id', 
                                             backref='patient', lazy='dynamic', cascade='all, delete-orphan')
    appointments_as_doctor = db.relationship('Appointment', foreign_keys='Appointment.doctor_id',
                                            backref='doctor', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        """Return full name"""
        return self.full_name
    
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'
    
    def is_doctor(self):
        """Check if user is doctor"""
        return self.role == 'doctor'
    
    def is_patient(self):
        """Check if user is patient"""
        return self.role == 'patient'
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'
