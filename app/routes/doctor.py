"""Doctor routes and controllers"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db
from app.models.appointment import Appointment
from app.models.treatment import Treatment
from app.models.doctor import DoctorAvailability
from app.utils.decorators import doctor_required
from app.utils.helpers import get_next_7_days
from datetime import datetime, time

doctor_bp = Blueprint('doctor', __name__)


@doctor_bp.route('/dashboard')
@login_required
@doctor_required
def dashboard():
    """Doctor dashboard with upcoming appointments"""
    # Get doctor profile
    doctor_profile = current_user.doctor_profile
    
    if not doctor_profile:
        flash('Doctor profile not found.', 'danger')
        return redirect(url_for('auth.logout'))
    
    # Get upcoming appointments
    today = datetime.now().date()
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == current_user.id,
        Appointment.appointment_date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).limit(10).all()
    
    # Get patient count
    total_patients = Appointment.query.filter_by(
        doctor_id=current_user.id,
        status='Completed'
    ).distinct(Appointment.patient_id).count()
    
    # Get today's appointments count
    today_appointments = Appointment.query.filter(
        Appointment.doctor_id == current_user.id,
        Appointment.appointment_date == today,
        Appointment.status == 'Booked'
    ).count()
    
    return render_template('doctor/dashboard.html',
                         doctor_profile=doctor_profile,
                         upcoming_appointments=upcoming_appointments,
                         total_patients=total_patients,
                         today_appointments=today_appointments)


@doctor_bp.route('/appointments')
@login_required
@doctor_required
def appointments():
    """View all appointments"""
    status_filter = request.args.get('status', '')
    
    query = Appointment.query.filter_by(doctor_id=current_user.id)
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    appointments_list = query.order_by(
        Appointment.appointment_date.desc(),
        Appointment.appointment_time.desc()
    ).all()
    
    return render_template('doctor/appointments.html',
                         appointments=appointments_list,
                         status_filter=status_filter)


@doctor_bp.route('/appointments/<int:id>/complete', methods=['GET', 'POST'])
@login_required
@doctor_required
def complete_appointment(id):
    """Mark appointment as completed and add treatment"""
    appointment = Appointment.query.get_or_404(id)
    
    # Verify this appointment belongs to current doctor
    if appointment.doctor_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('doctor.appointments'))
    
    if not appointment.can_complete():
        flash('This appointment cannot be completed.', 'warning')
        return redirect(url_for('doctor.appointments'))
    
    if request.method == 'POST':
        diagnosis = request.form.get('diagnosis')
        prescription = request.form.get('prescription')
        notes = request.form.get('notes')
        
        if not diagnosis:
            flash('Diagnosis is required.', 'danger')
            return render_template('doctor/treatment_form.html', appointment=appointment)
        
        try:
            # Mark appointment as completed
            appointment.mark_completed()
            
            # Create treatment record
            treatment = Treatment(
                appointment_id=appointment.id,
                diagnosis=diagnosis,
                prescription=prescription,
                notes=notes
            )
            
            db.session.add(treatment)
            db.session.commit()
            
            flash('Appointment completed and treatment recorded successfully!', 'success')
            return redirect(url_for('doctor.appointments'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while completing the appointment.', 'danger')
    
    return render_template('doctor/treatment_form.html', appointment=appointment)


@doctor_bp.route('/appointments/<int:id>/cancel', methods=['POST'])
@login_required
@doctor_required
def cancel_appointment(id):
    """Cancel appointment"""
    appointment = Appointment.query.get_or_404(id)
    
    if appointment.doctor_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('doctor.appointments'))
    
    if appointment.cancel():
        try:
            db.session.commit()
            flash('Appointment cancelled successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while cancelling the appointment.', 'danger')
    else:
        flash('This appointment cannot be cancelled.', 'warning')
    
    return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/availability', methods=['GET', 'POST'])
@login_required
@doctor_required
def availability():
    """Manage doctor availability"""
    doctor_profile = current_user.doctor_profile
    
    if not doctor_profile:
        flash('Doctor profile not found.', 'danger')
        return redirect(url_for('doctor.dashboard'))
    
    if request.method == 'POST':
        # Update availability for each day
        for day in range(7):  # 0=Monday to 6=Sunday
            is_available = request.form.get(f'available_{day}') == 'on'
            start_time_str = request.form.get(f'start_time_{day}')
            end_time_str = request.form.get(f'end_time_{day}')
            
            # Get or create availability record
            availability_record = DoctorAvailability.query.filter_by(
                doctor_id=doctor_profile.id,
                day_of_week=day
            ).first()
            
            if not availability_record:
                availability_record = DoctorAvailability(
                    doctor_id=doctor_profile.id,
                    day_of_week=day
                )
                db.session.add(availability_record)
            
            availability_record.is_available = is_available
            
            if start_time_str:
                availability_record.start_time = datetime.strptime(start_time_str, '%H:%M').time()
            if end_time_str:
                availability_record.end_time = datetime.strptime(end_time_str, '%H:%M').time()
        
        try:
            db.session.commit()
            flash('Availability updated successfully!', 'success')
            return redirect(url_for('doctor.availability'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating availability.', 'danger')
    
    # Get current availability
    availability_records = {}
    for record in doctor_profile.availability_slots:
        availability_records[record.day_of_week] = record
    
    # Get next 7 days
    next_7_days = get_next_7_days()
    
    return render_template('doctor/availability.html',
                         availability_records=availability_records,
                         next_7_days=next_7_days)


@doctor_bp.route('/patients/<int:id>/history')
@login_required
@doctor_required
def patient_history(id):
    """View patient's treatment history"""
    # Get all completed appointments for this patient with current doctor
    appointments = Appointment.query.filter_by(
        patient_id=id,
        doctor_id=current_user.id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).all()
    
    if not appointments:
        flash('No treatment history found for this patient.', 'info')
        return redirect(url_for('doctor.appointments'))
    
    patient = appointments[0].patient
    
    return render_template('doctor/patient_history.html',
                         patient=patient,
                         appointments=appointments)
