"""Treatment/Medical record model"""
from datetime import datetime
from app.models import db


class Treatment(db.Model):
    """Treatment records for completed appointments"""
    
    __tablename__ = 'treatments'
    
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False, unique=True)
    
    # Medical information
    diagnosis = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)
    
    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def get_patient(self):
        """Get patient from appointment"""
        return self.appointment.patient
    
    def get_doctor(self):
        """Get doctor from appointment"""
        return self.appointment.doctor
    
    def __repr__(self):
        return f'<Treatment for Appointment {self.appointment_id}>'
