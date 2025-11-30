"""Department/Specialization model"""
from datetime import datetime
from app.models import db


class Department(db.Model):
    """Department/Specialization model"""
    
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    doctors = db.relationship('DoctorProfile', backref='department', lazy='dynamic')
    
    def get_doctor_count(self):
        """Return number of active doctors in this department"""
        return self.doctors.filter_by(is_active=True).count()
    
    def __repr__(self):
        return f'<Department {self.name}>'
