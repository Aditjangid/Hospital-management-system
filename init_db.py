"""Database initialization script"""
from app import create_app
from app.models import db
from app.models.user import User
from app.models.department import Department
from app.models.doctor import DoctorProfile, DoctorAvailability
from datetime import time


def init_database():
    """Initialize database with tables and default data"""
    app = create_app()
    
    with app.app_context():
        # Drop all tables and recreate (for development)
        print("Creating database tables...")
        db.create_all()
        
        # Check if admin already exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            # Create admin user
            print("Creating admin user...")
            admin = User(
                username='admin',
                email='admin@hospital.com',
                role='admin',
                full_name='System Administrator',
                phone='1234567890',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Admin user created successfully!")
            print("Username: admin")
            print("Password: admin123")
        else:
            print("Admin user already exists.")
        
        # Create departments if they don't exist
        departments_data = [
            {'name': 'Cardiology', 'description': 'Heart and cardiovascular system'},
            {'name': 'Neurology', 'description': 'Brain and nervous system'},
            {'name': 'Orthopedics', 'description': 'Bones, joints, and muscles'},
            {'name': 'Pediatrics', 'description': 'Children\'s health'},
            {'name': 'General Medicine', 'description': 'General health and wellness'},
            {'name': 'Dermatology', 'description': 'Skin, hair, and nails'},
            {'name': 'ENT', 'description': 'Ear, Nose, and Throat'},
            {'name': 'Ophthalmology', 'description': 'Eye care and vision'}
        ]
        
        print("\nCreating departments...")
        for dept_data in departments_data:
            dept = Department.query.filter_by(name=dept_data['name']).first()
            if not dept:
                dept = Department(**dept_data)
                db.session.add(dept)
                print(f"  - {dept_data['name']}")
        
        db.session.commit()
        
        # Create sample doctors (optional)
        create_sample = input("\nDo you want to create sample doctors and patients? (y/n): ").lower()
        
        if create_sample == 'y':
            print("\nCreating sample doctors...")
            
            # Get departments
            cardiology = Department.query.filter_by(name='Cardiology').first()
            neurology = Department.query.filter_by(name='Neurology').first()
            pediatrics = Department.query.filter_by(name='Pediatrics').first()
            
            sample_doctors = [
                {
                    'username': 'dr.smith',
                    'email': 'smith@hospital.com',
                    'password': 'doctor123',
                    'full_name': 'Dr. John Smith',
                    'phone': '9876543210',
                    'gender': 'Male',
                    'department': cardiology,
                    'qualification': 'MD, Cardiology',
                    'experience_years': 15,
                    'consultation_fee': 500
                },
                {
                    'username': 'dr.johnson',
                    'email': 'johnson@hospital.com',
                    'password': 'doctor123',
                    'full_name': 'Dr. Sarah Johnson',
                    'phone': '9876543211',
                    'gender': 'Female',
                    'department': neurology,
                    'qualification': 'MD, Neurology',
                    'experience_years': 12,
                    'consultation_fee': 600
                },
                {
                    'username': 'dr.williams',
                    'email': 'williams@hospital.com',
                    'password': 'doctor123',
                    'full_name': 'Dr. Michael Williams',
                    'phone': '9876543212',
                    'gender': 'Male',
                    'department': pediatrics,
                    'qualification': 'MD, Pediatrics',
                    'experience_years': 10,
                    'consultation_fee': 400
                }
            ]
            
            for doc_data in sample_doctors:
                if not User.query.filter_by(username=doc_data['username']).first():
                    doctor_user = User(
                        username=doc_data['username'],
                        email=doc_data['email'],
                        role='doctor',
                        full_name=doc_data['full_name'],
                        phone=doc_data['phone'],
                        gender=doc_data['gender'],
                        is_active=True
                    )
                    doctor_user.set_password(doc_data['password'])
                    db.session.add(doctor_user)
                    db.session.flush()
                    
                    # Create doctor profile
                    profile = DoctorProfile(
                        user_id=doctor_user.id,
                        department_id=doc_data['department'].id,
                        qualification=doc_data['qualification'],
                        experience_years=doc_data['experience_years'],
                        consultation_fee=doc_data['consultation_fee']
                    )
                    db.session.add(profile)
                    db.session.flush()
                    
                    # Add availability (Monday to Friday, 9 AM to 5 PM)
                    for day in range(5):  # 0-4 (Monday to Friday)
                        availability = DoctorAvailability(
                            doctor_id=profile.id,
                            day_of_week=day,
                            start_time=time(9, 0),
                            end_time=time(17, 0),
                            is_available=True
                        )
                        db.session.add(availability)
                    
                    print(f"  - {doc_data['full_name']} ({doc_data['department'].name})")
            
            # Create sample patients
            print("\nCreating sample patients...")
            sample_patients = [
                {
                    'username': 'patient1',
                    'email': 'patient1@example.com',
                    'password': 'patient123',
                    'full_name': 'Alice Brown',
                    'phone': '8765432109',
                    'gender': 'Female'
                },
                {
                    'username': 'patient2',
                    'email': 'patient2@example.com',
                    'password': 'patient123',
                    'full_name': 'Bob Wilson',
                    'phone': '8765432108',
                    'gender': 'Male'
                }
            ]
            
            for patient_data in sample_patients:
                if not User.query.filter_by(username=patient_data['username']).first():
                    patient = User(
                        username=patient_data['username'],
                        email=patient_data['email'],
                        role='patient',
                        full_name=patient_data['full_name'],
                        phone=patient_data['phone'],
                        gender=patient_data['gender'],
                        is_active=True
                    )
                    patient.set_password(patient_data['password'])
                    db.session.add(patient)
                    print(f"  - {patient_data['full_name']}")
            
            db.session.commit()
            print("\nSample data created successfully!")
            print("\nSample Doctor Credentials:")
            print("  Username: dr.smith | Password: doctor123")
            print("  Username: dr.johnson | Password: doctor123")
            print("  Username: dr.williams | Password: doctor123")
            print("\nSample Patient Credentials:")
            print("  Username: patient1 | Password: patient123")
            print("  Username: patient2 | Password: patient123")
        
        print("\n" + "="*50)
        print("Database initialization complete!")
        print("="*50)


if __name__ == '__main__':
    init_database()
