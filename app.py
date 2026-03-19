"""
Hospital Management System - Main Application
Controllers - Route handlers and business logic (C in MVC)
Views - HTML templates in templates/ folder (V in MVC)
Models - Database models in models.py (M in MVC)
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from models import db, User, Doctor, Patient, Appointment, Treatment, Department
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Helper function
def login_required(role=None):
    def decorator(f):
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if role and session.get('role') != role:
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        decorated_function.__name__ = f.__name__
        return decorated_function
    return decorator

# Routes (Controllers)
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            session['name'] = user.name
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'doctor':
                return redirect(url_for('doctor_dashboard'))
            else:
                return redirect(url_for('patient_dashboard'))
        else:
            flash('Invalid credentials')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        name = request.form['name']
        phone = request.form['phone']
        age = request.form['age']
        gender = request.form['gender']
        address = request.form['address']
        emergency_contact = request.form['emergency_contact']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='patient',
            name=name,
            phone=phone
        )
        db.session.add(user)
        db.session.flush()
        
        patient = Patient(
            user_id=user.id,
            age=age,
            gender=gender,
            address=address,
            emergency_contact=emergency_contact
        )
        db.session.add(patient)
        db.session.commit()
        
        flash('Registration successful')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/admin')
@login_required('admin')
def admin_dashboard():
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    pending_appointments = Appointment.query.filter_by(status='Booked').count()
    recent_appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).limit(5).all()
    
    return render_template('admin_dashboard.html',
                         total_doctors=total_doctors,
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         pending_appointments=pending_appointments,
                         recent_appointments=recent_appointments)

@app.route('/doctor')
@login_required('doctor')
def doctor_dashboard():
    user = User.query.get(session['user_id'])
    doctor = Doctor.query.filter_by(user_id=user.id).first()
    
    if not doctor:
        return redirect(url_for('login'))
    
    today_appointments = Appointment.query.filter_by(
        doctor_id=doctor.id,
        appointment_date=datetime.now().date()
    ).all()
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date > datetime.now().date()
    ).order_by(Appointment.appointment_date).limit(5).all()
    
    assigned_patients = Patient.query.join(Appointment).filter(
        Appointment.doctor_id == doctor.id
    ).distinct().all()
    
    return render_template('doctor_dashboard.html',
                         doctor=doctor,
                         today_appointments=today_appointments,
                         upcoming_appointments=upcoming_appointments,
                         assigned_patients=assigned_patients)

@app.route('/patient')
@login_required('patient')
def patient_dashboard():
    user = User.query.get(session['user_id'])
    patient = Patient.query.filter_by(user_id=user.id).first()
    
    if not patient:
        return redirect(url_for('login'))
    
    # Get all upcoming appointments (including booked ones)
    my_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date >= datetime.now().date()
    ).order_by(Appointment.appointment_date).all()
    
    completed_appointments = Appointment.query.filter_by(
        patient_id=patient.id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).limit(5).all()
    
    # Get departments and available doctors
    departments = Department.query.all()
    available_doctors = Doctor.query.join(User).all()
    
    return render_template('patient_dashboard.html',
                         patient=patient,
                         my_appointments=my_appointments,
                         completed_appointments=completed_appointments,
                         departments=departments,
                         available_doctors=available_doctors)

@app.route('/search_doctors')
@login_required('patient')
def search_doctors():
    search_query = request.args.get('search', '')
    department_id = request.args.get('department_id', '')
    
    query = Doctor.query.join(User).join(Department)
    
    # If search query provided, filter results
    if search_query.strip():
        query = query.filter(
            User.name.contains(search_query) | 
            Doctor.specialization.contains(search_query) |
            Department.name.contains(search_query)
        )
    
    if department_id.strip():
        query = query.filter(Doctor.department_id == department_id)
    
    doctors = query.all()
    departments = Department.query.all()
    
    return render_template('search_doctors.html', 
                         doctors=doctors, 
                         departments=departments,
                         search_query=search_query)

@app.route('/book_appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required('patient')
def book_appointment(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    user = User.query.get(session['user_id'])
    patient = Patient.query.filter_by(user_id=user.id).first()
    
    if request.method == 'POST':
        appointment_date_str = request.form.get('appointment_date')
        appointment_time_str = request.form.get('appointment_time')
        
        if not appointment_date_str or not appointment_time_str:
            flash('Please select both date and time for the appointment')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))
        
        try:
            appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%d').date()
            appointment_time = datetime.strptime(appointment_time_str, '%H:%M').time()
        except ValueError:
            flash('Invalid date or time format')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))
        
        # Check if date is within 7 days
        today = datetime.now().date()
        max_date = today + timedelta(days=7)
        if appointment_date < today or appointment_date > max_date:
            flash('Appointments can only be booked for the next 7 days')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))
        
        # Check for conflicts
        existing = Appointment.query.filter_by(
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time
        ).first()
        
        if existing:
            flash('This time slot is already booked')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))
        
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status='Booked',
            notes=request.form.get('notes', '')
        )
        db.session.add(appointment)
        db.session.commit()
        
        flash('Appointment booked successfully')
        return redirect(url_for('patient_dashboard'))
    
    # Get availability and date limits
    availability = json.loads(doctor.availability) if doctor.availability else {}
    default_slots = [
        ("10:00", "10:00 - 11:00"),
        ("11:00", "11:00 - 12:00"), 
        ("12:00", "12:00 - 13:00"),
        ("15:00", "15:00 - 16:00"),
        ("16:00", "16:00 - 17:00"),
        ("17:00", "17:00 - 18:00")
    ]
    
    # Set date limits (today to 7 days from now)
    today = datetime.now().date()
    min_date = today.strftime('%Y-%m-%d')
    max_date = (today + timedelta(days=7)).strftime('%Y-%m-%d')
    
    return render_template('book_appointment.html', 
                         doctor=doctor, 
                         availability=availability, 
                         default_slots=default_slots,
                         min_date=min_date,
                         max_date=max_date)

@app.route('/manage_doctors')
@login_required('admin')
def manage_doctors():
    search_query = request.args.get('search', '').strip()
    
    if search_query:
        doctors = Doctor.query.join(User).join(Department).filter(
            db.or_(
                User.name.ilike(f'%{search_query}%'),
                Doctor.specialization.ilike(f'%{search_query}%'),
                Department.name.ilike(f'%{search_query}%')
            )
        ).all()
    else:
        doctors = Doctor.query.join(User).all()
    
    return render_template('manage_doctors.html', doctors=doctors)

@app.route('/add_doctor', methods=['GET', 'POST'])
@login_required('admin')
def add_doctor():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        name = request.form['name']
        phone = request.form['phone']
        department_id = request.form['department_id']
        specialization = request.form['specialization']
        experience = request.form['experience']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('add_doctor'))
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='doctor',
            name=name,
            phone=phone
        )
        db.session.add(user)
        db.session.flush()
        
        doctor = Doctor(
            user_id=user.id,
            department_id=department_id,
            specialization=specialization,
            experience=experience
        )
        db.session.add(doctor)
        db.session.commit()
        
        flash('Doctor added successfully')
        return redirect(url_for('manage_doctors'))
    
    departments = Department.query.all()
    return render_template('add_doctor.html', departments=departments)

@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required('patient')
def edit_profile():
    user = User.query.get(session['user_id'])
    patient = Patient.query.filter_by(user_id=user.id).first()
    
    if request.method == 'POST':
        user.name = request.form['name']
        user.email = request.form['email']
        user.phone = request.form['phone']
        
        if patient:
            patient.age = request.form['age']
            patient.gender = request.form['gender']
            patient.address = request.form['address']
            patient.emergency_contact = request.form['emergency_contact']
        
        db.session.commit()
        flash('Profile updated successfully')
        return redirect(url_for('patient_dashboard'))
    
    return render_template('edit_profile.html', patient=patient, user=user)

@app.route('/search_patients', methods=['GET', 'POST'])
@login_required('admin')
def search_patients():
    patients = []
    search_query = ''
    
    if request.method == 'POST':
        search_query = request.form.get('search_query', '')
        if search_query.strip():
            patients = Patient.query.join(User).filter(
                User.name.contains(search_query) | 
                User.email.contains(search_query) |
                User.phone.contains(search_query)
            ).all()
        else:
            # Show all patients if no search query
            patients = Patient.query.join(User).all()
    
    return render_template('search_patients.html', patients=patients, search_query=search_query)

@app.route('/view_appointments')
@login_required('admin')
def view_appointments():
    appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    return render_template('view_appointments.html', appointments=appointments)

@app.route('/cancel_appointment/<int:appointment_id>')
@login_required()
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    
    # Check permissions
    if session['role'] == 'patient':
        user = User.query.get(session['user_id'])
        patient = Patient.query.filter_by(user_id=user.id).first()
        if appointment.patient_id != patient.id:
            flash('Access denied')
            return redirect(url_for('patient_dashboard'))
    elif session['role'] == 'doctor':
        user = User.query.get(session['user_id'])
        doctor = Doctor.query.filter_by(user_id=user.id).first()
        if appointment.doctor_id != doctor.id:
            flash('Access denied')
            return redirect(url_for('doctor_dashboard'))
    
    appointment.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled successfully')
    
    # Redirect based on user role
    if session['role'] == 'patient':
        return redirect(url_for('patient_dashboard'))
    elif session['role'] == 'doctor':
        return redirect(url_for('doctor_dashboard'))
    else:
        return redirect(url_for('view_appointments'))

@app.route('/complete_appointment/<int:appointment_id>', methods=['GET', 'POST'])
@login_required('doctor')
def complete_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    user = User.query.get(session['user_id'])
    doctor = Doctor.query.filter_by(user_id=user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Access denied')
        return redirect(url_for('doctor_dashboard'))
    
    if request.method == 'POST':
        diagnosis = request.form['diagnosis']
        prescription = request.form['prescription']
        notes = request.form['notes']
        
        # Update appointment status
        appointment.status = 'Completed'
        
        # Create treatment record
        treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=diagnosis,
            prescription=prescription,
            notes=notes
        )
        db.session.add(treatment)
        db.session.commit()
        
        flash('Appointment completed and treatment recorded')
        return redirect(url_for('doctor_dashboard'))
    
    return render_template('complete_appointment.html', appointment=appointment)

@app.route('/edit_doctor/<int:doctor_id>', methods=['GET', 'POST'])
@login_required('admin')
def edit_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    
    if request.method == 'POST':
        doctor.user.name = request.form['name']
        doctor.user.email = request.form['email']
        doctor.user.phone = request.form['phone']
        doctor.department_id = request.form['department_id']
        doctor.specialization = request.form['specialization']
        doctor.experience = request.form['experience']
        
        db.session.commit()
        flash('Doctor updated successfully')
        return redirect(url_for('manage_doctors'))
    
    departments = Department.query.all()
    return render_template('edit_doctor.html', doctor=doctor, departments=departments)

@app.route('/remove_doctor/<int:doctor_id>')
@login_required('admin')
def remove_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    
    # Delete all appointments for this doctor (not just cancel)
    Appointment.query.filter_by(doctor_id=doctor.id).delete()
    
    user = doctor.user
    db.session.delete(doctor)
    db.session.delete(user)
    db.session.commit()
    
    flash('Doctor removed successfully')
    return redirect(url_for('manage_doctors'))

@app.route('/manage_availability', methods=['GET', 'POST'])
@login_required('doctor')
def manage_availability():
    user = User.query.get(session['user_id'])
    doctor = Doctor.query.filter_by(user_id=user.id).first()
    
    if request.method == 'POST':
        availability_data = {}
        today = datetime.now().date()
        
        for i in range(7):
            date = today + timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            
            # Get selected time slots for this day
            selected_slots = request.form.getlist(f'slots_{i}')
            availability_data[date_str] = selected_slots
        
        doctor.availability = json.dumps(availability_data)
        db.session.commit()
        flash('Availability updated successfully')
        return redirect(url_for('manage_availability'))
    
    # Prepare data for template
    current_availability = json.loads(doctor.availability) if doctor.availability else {}
    today = datetime.now().date()
    
    # Default slots if no availability set
    default_slots = ['10:00', '11:00', '12:00', '15:00', '16:00', '17:00']
    
    days_with_dates = []
    for i in range(7):
        date = today + timedelta(days=i)
        day_name = date.strftime('%A')
        date_str = date.strftime('%Y-%m-%d')
        formatted_date = date.strftime('%B %d, %Y')
        
        # Use default slots if no availability set for this date
        selected_slots = current_availability.get(date_str, default_slots)
        
        days_with_dates.append({
            'index': i,
            'name': day_name,
            'date': formatted_date,
            'date_str': date_str,
            'selected_slots': selected_slots
        })
    
    week_start = today.strftime('%B %d, %Y')
    week_end = (today + timedelta(days=6)).strftime('%B %d, %Y')
    
    return render_template('manage_availability.html',
                         doctor=doctor,
                         days_with_dates=days_with_dates,
                         week_start=week_start,
                         week_end=week_end)

@app.route('/patient_details/<int:patient_id>')
@login_required('admin')
def patient_details(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()
    
    return render_template('patient_details.html', patient=patient, appointments=appointments)

@app.route('/patient_history/<int:patient_id>')
@login_required('doctor')
def patient_history(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()
    
    user = User.query.get(session['user_id'])
    doctor = Doctor.query.filter_by(user_id=user.id).first()
    
    return render_template('patient_history.html', patient=patient, appointments=appointments, doctor=doctor)

@app.route('/cancel_appointment_admin/<int:appointment_id>')
@login_required('admin')
def cancel_appointment_admin(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    appointment.status = 'Cancelled'
    db.session.commit()
    flash('Appointment cancelled successfully')
    return redirect(url_for('view_appointments'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin if not exists
        if not User.query.filter_by(username='admin').first():
            admin_user = User(
                username='admin',
                email='admin@hospital.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                name='Administrator',
                phone='1234567890'
            )
            db.session.add(admin_user)
        
        # Create departments if not exist
        departments = ['Cardiology', 'Neurology', 'Orthopedics', 'Pediatrics', 'General Medicine']
        for dept_name in departments:
            if not Department.query.filter_by(name=dept_name).first():
                dept = Department(name=dept_name, description=f'{dept_name} Department')
                db.session.add(dept)
        
        db.session.commit()
    
    print("🏥 Hospital Management System Starting...")
    print("📍 Server running at: http://localhost:5000")
    print("👤 Default admin login: username='admin', password='admin123'")
    app.run(debug=True)
