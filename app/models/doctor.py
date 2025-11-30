"""Doctor profile and availability models"""
from datetime import datetime, time
from app.models import db


class DoctorProfile(db.Model):
    """Extended profile information for doctors"""
    
    __tablename__ = 'doctor_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)
    
    # Professional information
    qualification = db.Column(db.String(200), nullable=False)
    experience_years = db.Column(db.Integer, default=0)
    consultation_fee = db.Column(db.Float, default=0.0)
    
    # Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    availability_slots = db.relationship('DoctorAvailability', backref='doctor', lazy='dynamic', 
                                        cascade='all, delete-orphan')
    
    def get_availability_for_day(self, day_of_week):
        """Get availability for a specific day (0=Monday, 6=Sunday)"""
        return self.availability_slots.filter_by(day_of_week=day_of_week, is_available=True).first()
    
    def is_available_on_day(self, day_of_week):
        """Check if doctor is available on a specific day"""
        return self.availability_slots.filter_by(day_of_week=day_of_week, is_available=True).count() > 0
    
    def __repr__(self):
        return f'<DoctorProfile {self.user.full_name}>'


class DoctorAvailability(db.Model):
    """Doctor availability schedule for the week"""
    
    __tablename__ = 'doctor_availability'
    
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor_profiles.id'), nullable=False)
    
    # Day and time
    day_of_week = db.Column(db.Integer, nullable=False)  # 0=Monday, 6=Sunday
    start_time = db.Column(db.Time, nullable=False, default=time(9, 0))
    end_time = db.Column(db.Time, nullable=False, default=time(17, 0))
    
    # Status
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    
    # Ensure unique constraint for doctor and day
    __table_args__ = (
        db.UniqueConstraint('doctor_id', 'day_of_week', name='unique_doctor_day'),
    )
    
    def get_day_name(self):
        """Return day name"""
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        return days[self.day_of_week]
    
    def __repr__(self):
        return f'<DoctorAvailability {self.get_day_name()} {self.start_time}-{self.end_time}>'
