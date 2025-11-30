"""Database models package initialization"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models to ensure they're registered with SQLAlchemy
from app.models.user import User
from app.models.department import Department
from app.models.doctor import DoctorProfile, DoctorAvailability
from app.models.appointment import Appointment
from app.models.treatment import Treatment

__all__ = ['db', 'User', 'Department', 'DoctorProfile', 'DoctorAvailability', 'Appointment', 'Treatment']
