#!/usr/bin/env python3
"""
Hospital Management System - Indian Data Population Script
Populates with Indian names, cities, and medical contexts
"""

from app import app, db, User, Doctor, Patient, Appointment, Treatment, Department
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random
import json

def populate_indian_database():
    with app.app_context():
        print("🏥 Starting Indian data population...")
        
        # Clear existing data (except admin and departments)
        Appointment.query.delete()
        Treatment.query.delete()
        Doctor.query.delete()
        Patient.query.delete()
        User.query.filter(User.username != 'admin').delete()
        
        # Get departments
        departments = Department.query.all()
        
        # Create 8 Indian doctors
        doctors_data = [
            {"name": "Rajesh Sharma", "username": "dr_rajesh", "email": "rajesh@curewellhospital.in", "specialization": "Cardiology", "experience": 15, "dept": "Cardiology"},
            {"name": "Priya Patel", "username": "dr_priya", "email": "priya@curewellhospital.in", "specialization": "Neurology", "experience": 12, "dept": "Neurology"},
            {"name": "Amit Kumar", "username": "dr_amit", "email": "amit@curewellhospital.in", "specialization": "Pediatrics", "experience": 18, "dept": "Pediatrics"},
            {"name": "Sunita Reddy", "username": "dr_sunita", "email": "sunita@curewellhospital.in", "specialization": "Orthopedics", "experience": 14, "dept": "Orthopedics"},
            {"name": "Vikram Singh", "username": "dr_vikram", "email": "vikram@curewellhospital.in", "specialization": "General Medicine", "experience": 10, "dept": "General Medicine"},
            {"name": "Kavitha Nair", "username": "dr_kavitha", "email": "kavitha@curewellhospital.in", "specialization": "Cardiology", "experience": 22, "dept": "Cardiology"},
            {"name": "Arjun Gupta", "username": "dr_arjun", "email": "arjun@curewellhospital.in", "specialization": "Neurology", "experience": 16, "dept": "Neurology"},
            {"name": "Meera Joshi", "username": "dr_meera", "email": "meera@curewellhospital.in", "specialization": "Pediatrics", "experience": 11, "dept": "Pediatrics"}
        ]
        
        created_doctors = []
        for doc_data in doctors_data:
            dept = Department.query.filter_by(name=doc_data["dept"]).first()
            
            user = User(
                username=doc_data["username"],
                email=doc_data["email"],
                password_hash=generate_password_hash("doctor123"),
                role="doctor",
                name=doc_data["name"],
                phone=f"+91-{random.randint(70000, 99999)}-{random.randint(10000, 99999)}"
            )
            db.session.add(user)
            db.session.flush()
            
            # Create availability schedule
            availability = {}
            today = datetime.now().date()
            for i in range(7):
                date = today + timedelta(days=i)
                date_str = date.strftime('%Y-%m-%d')
                availability[date_str] = ["10:00-13:00", "15:00-18:00"]
            
            doctor = Doctor(
                user_id=user.id,
                department_id=dept.id,
                specialization=doc_data["specialization"],
                experience=doc_data["experience"],
                availability=json.dumps(availability)
            )
            db.session.add(doctor)
            created_doctors.append(doctor)
        
        # Create 25 Indian patients
        patients_data = [
            {"name": "Rahul Agarwal", "username": "rahul_a", "email": "rahul@gmail.com", "age": 32, "gender": "Male", "city": "Mumbai", "state": "Maharashtra"},
            {"name": "Sneha Iyer", "username": "sneha_i", "email": "sneha@gmail.com", "age": 28, "gender": "Female", "city": "Bangalore", "state": "Karnataka"},
            {"name": "Karthik Menon", "username": "karthik_m", "email": "karthik@gmail.com", "age": 45, "gender": "Male", "city": "Chennai", "state": "Tamil Nadu"},
            {"name": "Anita Desai", "username": "anita_d", "email": "anita@gmail.com", "age": 38, "gender": "Female", "city": "Pune", "state": "Maharashtra"},
            {"name": "Suresh Pillai", "username": "suresh_p", "email": "suresh@gmail.com", "age": 52, "gender": "Male", "city": "Kochi", "state": "Kerala"},
            {"name": "Deepika Rao", "username": "deepika_r", "email": "deepika@gmail.com", "age": 29, "gender": "Female", "city": "Hyderabad", "state": "Telangana"},
            {"name": "Manoj Tiwari", "username": "manoj_t", "email": "manoj@gmail.com", "age": 41, "gender": "Male", "city": "Delhi", "state": "Delhi"},
            {"name": "Pooja Malhotra", "username": "pooja_m", "email": "pooja@gmail.com", "age": 26, "gender": "Female", "city": "Gurgaon", "state": "Haryana"},
            {"name": "Ravi Krishnan", "username": "ravi_k", "email": "ravi@gmail.com", "age": 48, "gender": "Male", "city": "Trivandrum", "state": "Kerala"},
            {"name": "Lakshmi Venkat", "username": "lakshmi_v", "email": "lakshmi@gmail.com", "age": 35, "gender": "Female", "city": "Coimbatore", "state": "Tamil Nadu"},
            {"name": "Ajay Bhatt", "username": "ajay_b", "email": "ajay@gmail.com", "age": 39, "gender": "Male", "city": "Ahmedabad", "state": "Gujarat"},
            {"name": "Nisha Kapoor", "username": "nisha_k", "email": "nisha@gmail.com", "age": 31, "gender": "Female", "city": "Chandigarh", "state": "Punjab"},
            {"name": "Sanjay Jain", "username": "sanjay_j", "email": "sanjay@gmail.com", "age": 44, "gender": "Male", "city": "Jaipur", "state": "Rajasthan"},
            {"name": "Kavya Shetty", "username": "kavya_s", "email": "kavya@gmail.com", "age": 27, "gender": "Female", "city": "Mangalore", "state": "Karnataka"},
            {"name": "Rohit Pandey", "username": "rohit_p", "email": "rohit@gmail.com", "age": 36, "gender": "Male", "city": "Lucknow", "state": "Uttar Pradesh"},
            {"name": "Priyanka Shah", "username": "priyanka_s", "email": "priyanka@gmail.com", "age": 33, "gender": "Female", "city": "Surat", "state": "Gujarat"},
            {"name": "Ashwin Reddy", "username": "ashwin_r", "email": "ashwin@gmail.com", "age": 42, "gender": "Male", "city": "Vijayawada", "state": "Andhra Pradesh"},
            {"name": "Divya Nambiar", "username": "divya_n", "email": "divya@gmail.com", "age": 30, "gender": "Female", "city": "Calicut", "state": "Kerala"},
            {"name": "Vikash Singh", "username": "vikash_s", "email": "vikash@gmail.com", "age": 37, "gender": "Male", "city": "Patna", "state": "Bihar"},
            {"name": "Shreya Ghosh", "username": "shreya_g", "email": "shreya@gmail.com", "age": 25, "gender": "Female", "city": "Kolkata", "state": "West Bengal"},
            {"name": "Arjun Pillai", "username": "arjun_p", "email": "arjun.p@gmail.com", "age": 46, "gender": "Male", "city": "Thiruvananthapuram", "state": "Kerala"},
            {"name": "Meghna Saxena", "username": "meghna_s", "email": "meghna@gmail.com", "age": 34, "gender": "Female", "city": "Indore", "state": "Madhya Pradesh"},
            {"name": "Nikhil Agrawal", "username": "nikhil_a", "email": "nikhil@gmail.com", "age": 40, "gender": "Male", "city": "Nagpur", "state": "Maharashtra"},
            {"name": "Swati Kulkarni", "username": "swati_k", "email": "swati@gmail.com", "age": 29, "gender": "Female", "city": "Nashik", "state": "Maharashtra"},
            {"name": "Varun Chopra", "username": "varun_c", "email": "varun@gmail.com", "age": 43, "gender": "Male", "city": "Noida", "state": "Uttar Pradesh"}
        ]
        
        created_patients = []
        for pat_data in patients_data:
            user = User(
                username=pat_data["username"],
                email=pat_data["email"],
                password_hash=generate_password_hash("patient123"),
                role="patient",
                name=pat_data["name"],
                phone=f"+91-{random.randint(70000, 99999)}-{random.randint(10000, 99999)}"
            )
            db.session.add(user)
            db.session.flush()
            
            patient = Patient(
                user_id=user.id,
                age=pat_data["age"],
                gender=pat_data["gender"],
                address=f"{random.randint(1, 999)}, {random.choice(['MG Road', 'Brigade Road', 'Commercial Street', 'Residency Road', 'Koramangala', 'Indiranagar', 'Jayanagar', 'Malleshwaram'])}, {pat_data['city']}, {pat_data['state']} - {random.randint(400001, 695999)}",
                emergency_contact=f"+91-{random.randint(70000, 99999)}-{random.randint(10000, 99999)}"
            )
            db.session.add(patient)
            created_patients.append(patient)
        
        db.session.commit()
        
        # Create 75 appointments with Indian medical contexts
        indian_appointment_reasons = [
            "Routine health checkup", "Diabetes follow-up", "Blood pressure monitoring", "Fever and cold",
            "Stomach pain", "Joint pain", "Headache and migraine", "Skin allergy",
            "Chest pain", "Back pain", "Thyroid checkup", "Heart palpitations",
            "Cough and breathing issues", "Eye strain", "Vaccination", "Health certificate",
            "Pre-employment medical", "Insurance medical", "Monsoon fever", "Food poisoning"
        ]
        
        statuses = ["Booked", "Completed", "Cancelled"]
        times = ["09:00", "10:00", "11:00", "12:00", "15:00", "16:00", "17:00", "18:00"]
        
        appointments_to_treat = []
        
        for i in range(75):
            doctor = random.choice(created_doctors)
            patient = random.choice(created_patients)
            
            # Random date within next 30 days only (no past dates)
            base_date = datetime.now().date()
            random_days = random.randint(1, 30)  # Only future dates
            appointment_date = base_date + timedelta(days=random_days)
            
            status = random.choice(statuses)
            appointment = Appointment(
                patient_id=patient.id,
                doctor_id=doctor.id,
                appointment_date=appointment_date,
                appointment_time=datetime.strptime(random.choice(times), "%H:%M").time(),
                status=status,
                notes=f"Appointment #{i+1} - {random.choice(indian_appointment_reasons)} - {random.choice(['Regular', 'Urgent', 'Follow-up', 'Consultation'])}"
            )
            db.session.add(appointment)
            
            # Track completed appointments for treatment creation
            if status == "Completed":
                appointments_to_treat.append((appointment, appointment_date))
        
        db.session.commit()
        
        # Create treatments for completed appointments with Indian medical context
        indian_diagnoses = [
            "Hypertension", "Type 2 Diabetes", "Viral fever", "Gastritis",
            "Migraine", "Arthritis", "Allergic rhinitis", "Acid reflux",
            "Anxiety disorder", "Vitamin D deficiency", "Iron deficiency anemia",
            "Thyroid disorder", "Common cold", "Food allergy", "Stress-related headache"
        ]
        
        indian_prescriptions = [
            "Amlodipine 5mg once daily", "Metformin 500mg twice daily", "Paracetamol 650mg SOS",
            "Omeprazole 20mg before breakfast", "Sumatriptan 50mg for migraine", "Diclofenac gel topical",
            "Cetirizine 10mg at bedtime", "Pantoprazole 40mg empty stomach", "Alprazolam 0.25mg SOS",
            "Vitamin D3 60000 IU weekly", "Iron tablets with Vitamin C", "Levothyroxine 50mcg morning",
            "Steam inhalation and rest", "Avoid allergen foods", "Stress management and yoga"
        ]
        
        for appointment, appointment_date in appointments_to_treat:
            treatment = Treatment(
                appointment_id=appointment.id,
                diagnosis=random.choice(indian_diagnoses),
                prescription=random.choice(indian_prescriptions),
                notes=f"Treatment provided on {appointment_date}. Follow-up in {random.choice([7, 14, 30])} days."
            )
            db.session.add(treatment)
        
        db.session.commit()
        
        print("✅ Indian database populated successfully!")
        print(f"📊 Created: 8 Indian doctors, 25 Indian patients, 75 appointments")
        print("🔑 Login credentials:")
        print("   Admin: username='admin', password='admin123'")
        print("   Doctors: username='dr_[name]', password='doctor123'")
        print("   Patients: username='[firstname_lastname]', password='patient123'")
        print("🏥 Hospital: CureWell Hospitals - Indian Healthcare System")

if __name__ == "__main__":
    populate_indian_database()
