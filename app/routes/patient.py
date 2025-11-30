"""Patient routes and controllers"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db
from app.models.user import User
from app.models.department import Department
from app.models.doctor import DoctorProfile
from app.models.appointment import Appointment
from app.models.treatment import Treatment
from app.utils.decorators import patient_required
from app.utils.helpers import check_appointment_conflict, get_next_7_days, get_day_of_week
from datetime import datetime

patient_bp = Blueprint('patient', __name__)


@patient_bp.route('/dashboard')
@login_required
@patient_required
def dashboard():
    """Patient dashboard"""
    # Get all departments
    departments = Department.query.all()
    
    # Get upcoming appointments
    today = datetime.now().date()
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == current_user.id,
        Appointment.appointment_date >= today
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).limit(5).all()
    
    # Get available doctors (sample)
    available_doctors = User.query.filter_by(role='doctor', is_active=True).limit(6).all()
    
    return render_template('patient/dashboard.html',
                         departments=departments,
                         upcoming_appointments=upcoming_appointments,
                         available_doctors=available_doctors)


@patient_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@patient_required
def profile():
    """View and edit patient profile"""
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.email = request.form.get('email')
        current_user.phone = request.form.get('phone')
        current_user.gender = request.form.get('gender')
        current_user.address = request.form.get('address')
        
        date_of_birth = request.form.get('date_of_birth')
        if date_of_birth:
            current_user.date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('patient.profile'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating your profile.', 'danger')
    
    return render_template('patient/profile.html')


@patient_bp.route('/doctors')
@login_required
@patient_required
def doctors():
    """Search doctors by specialization"""
    department_id = request.args.get('department_id', type=int)
    search_query = request.args.get('search', '')
    
    query = User.query.filter_by(role='doctor', is_active=True)
    
    if department_id:
        query = query.join(DoctorProfile).filter(DoctorProfile.department_id == department_id)
    
    if search_query:
        query = query.filter(User.full_name.ilike(f'%{search_query}%'))
    
    doctors_list = query.all()
    departments = Department.query.all()
    
    # Get next 7 days for availability display
    next_7_days = get_next_7_days()
    
    return render_template('patient/doctors.html',
                         doctors=doctors_list,
                         departments=departments,
                         selected_department=department_id,
                         search_query=search_query,
                         next_7_days=next_7_days)


@patient_bp.route('/appointments/book', methods=['GET', 'POST'])
@login_required
@patient_required
def book_appointment():
    """Book new appointment"""
    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id', type=int)
        appointment_date_str = request.form.get('appointment_date')
        appointment_time_str = request.form.get('appointment_time')
        reason = request.form.get('reason')
        
        if not all([doctor_id, appointment_date_str, appointment_time_str]):
            flash('Please fill in all required fields.', 'danger')
            return redirect(url_for('patient.book_appointment'))
        
        # Parse date and time
        appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%d').date()
        appointment_time = datetime.strptime(appointment_time_str, '%H:%M').time()
        
        # Check if doctor exists and is active
        doctor = User.query.filter_by(id=doctor_id, role='doctor', is_active=True).first()
        if not doctor:
            flash('Invalid doctor selected.', 'danger')
            return redirect(url_for('patient.book_appointment'))
        
        # Check for conflicts
        if check_appointment_conflict(doctor_id, appointment_date, appointment_time):
            flash('This time slot is already booked. Please choose another time.', 'warning')
            doctors = User.query.filter_by(role='doctor', is_active=True).all()
            return render_template('patient/book_appointment.html', doctors=doctors)
        
        # Check doctor availability for the day
        day_of_week = get_day_of_week(appointment_date)
        if doctor.doctor_profile:
            availability = doctor.doctor_profile.get_availability_for_day(day_of_week)
            if not availability:
                flash('Doctor is not available on this day.', 'warning')
                doctors = User.query.filter_by(role='doctor', is_active=True).all()
                return render_template('patient/book_appointment.html', doctors=doctors)
        
        # Create appointment
        appointment = Appointment(
            patient_id=current_user.id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=reason,
            status='Booked'
        )
        
        try:
            db.session.add(appointment)
            db.session.commit()
            flash('Appointment booked successfully!', 'success')
            return redirect(url_for('patient.appointments'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while booking the appointment.', 'danger')
    
    # GET request
    doctors = User.query.filter_by(role='doctor', is_active=True).all()
    next_7_days = get_next_7_days()
    
    # Pre-select doctor if provided in query params
    selected_doctor_id = request.args.get('doctor_id', type=int)
    
    return render_template('patient/book_appointment.html',
                         doctors=doctors,
                         next_7_days=next_7_days,
                         selected_doctor_id=selected_doctor_id)


@patient_bp.route('/appointments')
@login_required
@patient_required
def appointments():
    """View appointment history"""
    status_filter = request.args.get('status', '')
    
    query = Appointment.query.filter_by(patient_id=current_user.id)
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    appointments_list = query.order_by(
        Appointment.appointment_date.desc(),
        Appointment.appointment_time.desc()
    ).all()
    
    return render_template('patient/appointments.html',
                         appointments=appointments_list,
                         status_filter=status_filter)


@patient_bp.route('/appointments/<int:id>/cancel', methods=['POST'])
@login_required
@patient_required
def cancel_appointment(id):
    """Cancel appointment"""
    appointment = Appointment.query.get_or_404(id)
    
    # Verify this appointment belongs to current patient
    if appointment.patient_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('patient.appointments'))
    
    if appointment.cancel():
        try:
            db.session.commit()
            flash('Appointment cancelled successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while cancelling the appointment.', 'danger')
    else:
        flash('This appointment cannot be cancelled.', 'warning')
    
    return redirect(url_for('patient.appointments'))


@patient_bp.route('/treatments')
@login_required
@patient_required
def treatments():
    """View treatment history"""
    # Get all completed appointments with treatments
    appointments = Appointment.query.filter_by(
        patient_id=current_user.id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).all()
    
    # Filter appointments that have treatment records
    appointments_with_treatment = [apt for apt in appointments if apt.treatment]
    
    return render_template('patient/treatments.html',
                         appointments=appointments_with_treatment)
