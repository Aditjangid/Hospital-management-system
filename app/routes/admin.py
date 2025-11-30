"""Admin routes and controllers"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.models import db
from app.models.user import User
from app.models.department import Department
from app.models.doctor import DoctorProfile, DoctorAvailability
from app.models.appointment import Appointment
from app.utils.decorators import admin_required
from datetime import datetime

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with statistics"""
    # Get statistics
    total_doctors = User.query.filter_by(role='doctor', is_active=True).count()
    total_patients = User.query.filter_by(role='patient', is_active=True).count()
    total_appointments = Appointment.query.count()
    pending_appointments = Appointment.query.filter_by(status='Booked').count()
    completed_appointments = Appointment.query.filter_by(status='Completed').count()
    
    # Get recent appointments
    recent_appointments = Appointment.query.order_by(Appointment.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_doctors=total_doctors,
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         pending_appointments=pending_appointments,
                         completed_appointments=completed_appointments,
                         recent_appointments=recent_appointments)


@admin_bp.route('/doctors')
@login_required
@admin_required
def doctors():
    """List all doctors with search"""
    search_query = request.args.get('search', '')
    
    query = User.query.filter_by(role='doctor')
    
    if search_query:
        query = query.filter(
            (User.full_name.ilike(f'%{search_query}%')) |
            (User.username.ilike(f'%{search_query}%')) |
            (User.email.ilike(f'%{search_query}%'))
        )
    
    doctors_list = query.all()
    
    return render_template('admin/doctors.html', doctors=doctors_list, search_query=search_query)


@admin_bp.route('/doctors/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_doctor():
    """Add new doctor"""
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        gender = request.form.get('gender')
        date_of_birth = request.form.get('date_of_birth')
        address = request.form.get('address')
        
        department_id = request.form.get('department_id')
        qualification = request.form.get('qualification')
        experience_years = request.form.get('experience_years', 0)
        consultation_fee = request.form.get('consultation_fee', 0)
        
        # Validation
        if not all([username, email, password, full_name, department_id, qualification]):
            flash('Please fill in all required fields.', 'danger')
            departments = Department.query.all()
            return render_template('admin/doctor_form.html', departments=departments)
        
        # Check if username or email already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            departments = Department.query.all()
            return render_template('admin/doctor_form.html', departments=departments)
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            departments = Department.query.all()
            return render_template('admin/doctor_form.html', departments=departments)
        
        # Create doctor user
        user = User(
            username=username,
            email=email,
            role='doctor',
            full_name=full_name,
            phone=phone,
            gender=gender,
            address=address
        )
        
        if date_of_birth:
            user.date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.flush()  # Get user ID
            
            # Create doctor profile
            doctor_profile = DoctorProfile(
                user_id=user.id,
                department_id=department_id,
                qualification=qualification,
                experience_years=experience_years,
                consultation_fee=consultation_fee
            )
            
            db.session.add(doctor_profile)
            db.session.commit()
            
            flash(f'Doctor {full_name} added successfully!', 'success')
            return redirect(url_for('admin.doctors'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the doctor.', 'danger')
    
    departments = Department.query.all()
    return render_template('admin/doctor_form.html', departments=departments, doctor=None)


@admin_bp.route('/doctors/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_doctor(id):
    """Edit doctor details"""
    user = User.query.get_or_404(id)
    
    if user.role != 'doctor':
        flash('Invalid doctor ID.', 'danger')
        return redirect(url_for('admin.doctors'))
    
    if request.method == 'POST':
        # Update user details
        user.full_name = request.form.get('full_name')
        user.email = request.form.get('email')
        user.phone = request.form.get('phone')
        user.gender = request.form.get('gender')
        user.address = request.form.get('address')
        
        date_of_birth = request.form.get('date_of_birth')
        if date_of_birth:
            user.date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        
        # Update doctor profile
        if user.doctor_profile:
            user.doctor_profile.department_id = request.form.get('department_id')
            user.doctor_profile.qualification = request.form.get('qualification')
            user.doctor_profile.experience_years = request.form.get('experience_years', 0)
            user.doctor_profile.consultation_fee = request.form.get('consultation_fee', 0)
        
        try:
            db.session.commit()
            flash(f'Doctor {user.full_name} updated successfully!', 'success')
            return redirect(url_for('admin.doctors'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the doctor.', 'danger')
    
    departments = Department.query.all()
    return render_template('admin/doctor_form.html', departments=departments, doctor=user)


@admin_bp.route('/doctors/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_doctor(id):
    """Delete/deactivate doctor"""
    user = User.query.get_or_404(id)
    
    if user.role != 'doctor':
        flash('Invalid doctor ID.', 'danger')
        return redirect(url_for('admin.doctors'))
    
    try:
        user.is_active = False
        db.session.commit()
        flash(f'Doctor {user.full_name} has been deactivated.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deactivating the doctor.', 'danger')
    
    return redirect(url_for('admin.doctors'))


@admin_bp.route('/patients')
@login_required
@admin_required
def patients():
    """List all patients with search"""
    search_query = request.args.get('search', '')
    
    query = User.query.filter_by(role='patient')
    
    if search_query:
        query = query.filter(
            (User.full_name.ilike(f'%{search_query}%')) |
            (User.username.ilike(f'%{search_query}%')) |
            (User.email.ilike(f'%{search_query}%')) |
            (User.phone.ilike(f'%{search_query}%'))
        )
    
    patients_list = query.all()
    
    return render_template('admin/patients.html', patients=patients_list, search_query=search_query)


@admin_bp.route('/patients/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_patient(id):
    """Edit patient details"""
    user = User.query.get_or_404(id)
    
    if user.role != 'patient':
        flash('Invalid patient ID.', 'danger')
        return redirect(url_for('admin.patients'))
    
    if request.method == 'POST':
        user.full_name = request.form.get('full_name')
        user.email = request.form.get('email')
        user.phone = request.form.get('phone')
        user.gender = request.form.get('gender')
        user.address = request.form.get('address')
        
        date_of_birth = request.form.get('date_of_birth')
        if date_of_birth:
            user.date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        
        try:
            db.session.commit()
            flash(f'Patient {user.full_name} updated successfully!', 'success')
            return redirect(url_for('admin.patients'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the patient.', 'danger')
    
    return render_template('admin/patient_form.html', patient=user)


@admin_bp.route('/patients/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_patient(id):
    """Delete/deactivate patient"""
    user = User.query.get_or_404(id)
    
    if user.role != 'patient':
        flash('Invalid patient ID.', 'danger')
        return redirect(url_for('admin.patients'))
    
    try:
        user.is_active = False
        db.session.commit()
        flash(f'Patient {user.full_name} has been deactivated.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deactivating the patient.', 'danger')
    
    return redirect(url_for('admin.patients'))


@admin_bp.route('/appointments')
@login_required
@admin_required
def appointments():
    """View all appointments"""
    status_filter = request.args.get('status', '')
    
    query = Appointment.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    appointments_list = query.order_by(Appointment.appointment_date.desc(), 
                                       Appointment.appointment_time.desc()).all()
    
    return render_template('admin/appointments.html', 
                         appointments=appointments_list, 
                         status_filter=status_filter)
