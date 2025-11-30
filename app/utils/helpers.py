"""Utility helper functions"""
from datetime import datetime, timedelta, date
from app.models import db
from app.models.appointment import Appointment


def check_appointment_conflict(doctor_id, appointment_date, appointment_time, exclude_appointment_id=None):
    """
    Check if there's a conflicting appointment for the same doctor at the same date and time
    
    Args:
        doctor_id: ID of the doctor
        appointment_date: Date of the appointment
        appointment_time: Time of the appointment
        exclude_appointment_id: Optional appointment ID to exclude from check (for updates)
    
    Returns:
        True if conflict exists, False otherwise
    """
    query = Appointment.query.filter(
        Appointment.doctor_id == doctor_id,
        Appointment.appointment_date == appointment_date,
        Appointment.appointment_time == appointment_time,
        Appointment.status == 'Booked'
    )
    
    if exclude_appointment_id:
        query = query.filter(Appointment.id != exclude_appointment_id)
    
    return query.first() is not None


def format_date(date_obj, format_str='%Y-%m-%d'):
    """Format date object to string"""
    if isinstance(date_obj, str):
        return date_obj
    if date_obj:
        return date_obj.strftime(format_str)
    return ''


def format_time(time_obj, format_str='%H:%M'):
    """Format time object to string"""
    if isinstance(time_obj, str):
        return time_obj
    if time_obj:
        return time_obj.strftime(format_str)
    return ''


def format_datetime(datetime_obj, format_str='%Y-%m-%d %H:%M:%S'):
    """Format datetime object to string"""
    if isinstance(datetime_obj, str):
        return datetime_obj
    if datetime_obj:
        return datetime_obj.strftime(format_str)
    return ''


def calculate_age(date_of_birth):
    """Calculate age from date of birth"""
    if not date_of_birth:
        return None
    
    if isinstance(date_of_birth, str):
        date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
    
    today = date.today()
    age = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
    return age


def get_next_7_days():
    """Generate list of next 7 days with day names"""
    days = []
    today = date.today()
    
    for i in range(7):
        current_date = today + timedelta(days=i)
        day_name = current_date.strftime('%A')
        days.append({
            'date': current_date,
            'day_name': day_name,
            'day_of_week': current_date.weekday(),  # 0=Monday, 6=Sunday
            'formatted': current_date.strftime('%Y-%m-%d')
        })
    
    return days


def get_day_of_week(date_obj):
    """Get day of week (0=Monday, 6=Sunday) from date"""
    if isinstance(date_obj, str):
        date_obj = datetime.strptime(date_obj, '%Y-%m-%d').date()
    return date_obj.weekday()
