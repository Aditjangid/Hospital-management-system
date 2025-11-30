"""Appointment model"""
from datetime import datetime
from app.models import db


class Appointment(db.Model):
    """Appointment booking model"""
    
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Appointment details
    appointment_date = db.Column(db.Date, nullable=False, index=True)
    appointment_time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Booked')  # 'Booked', 'Completed', 'Cancelled'
    reason = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    treatment = db.relationship('Treatment', backref='appointment', uselist=False, cascade='all, delete-orphan')
    
    def is_conflicting(self):
        """Check if there's a conflicting appointment for the same doctor at the same time"""
        conflicting = Appointment.query.filter(
            Appointment.doctor_id == self.doctor_id,
            Appointment.appointment_date == self.appointment_date,
            Appointment.appointment_time == self.appointment_time,
            Appointment.status == 'Booked',
            Appointment.id != self.id  # Exclude current appointment
        ).first()
        return conflicting is not None
    
    def can_cancel(self):
        """Check if appointment can be cancelled"""
        return self.status == 'Booked'
    
    def can_complete(self):
        """Check if appointment can be marked as completed"""
        return self.status == 'Booked'
    
    def mark_completed(self):
        """Mark appointment as completed"""
        if self.can_complete():
            self.status = 'Completed'
            self.updated_at = datetime.utcnow()
            return True
        return False
    
    def cancel(self):
        """Cancel appointment"""
        if self.can_cancel():
            self.status = 'Cancelled'
            self.updated_at = datetime.utcnow()
            return True
        return False
    
    def __repr__(self):
        return f'<Appointment {self.id} - {self.status}>'
