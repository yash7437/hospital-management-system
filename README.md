# 🏥 Ekya Hospitals - Hospital Management System

A simple, clean Hospital Management System built with Flask following MVC architecture principles.

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Populate with Indian data
python populate_indian_data.py

# Start the application
python app.py
```

**Access:** http://localhost:5000

## 🔑 Login Credentials

- **Admin**: `admin` / `admin123`
- **Doctors**: `dr_[name]` / `doctor123` (e.g., `dr_rajesh`)
- **Patients**: `[firstname_lastname]` / `patient123` (e.g., `rahul_a`)

## 🏗️ MVC Architecture

**Simple, clean separation:**

- **Models** (`models.py`): Database entities and relationships
- **Views** (`templates/`): HTML templates with Jinja2
- **Controllers** (`app.py`): Route handlers and business logic

## 📊 Features

- ✅ **Role-based Authentication** (Admin, Doctor, Patient)
- ✅ **Appointment Management** with conflict prevention
- ✅ **Doctor Management** and search functionality
- ✅ **Patient Registration** and profile management
- ✅ **Indian Healthcare Context** (names, cities, prescriptions)
- ✅ **Responsive UI** with Bootstrap 5

## 🇮🇳 Indian Data

- 8 Indian doctors across 5 departments
- 25 patients from 20+ Indian cities
- Indian phone numbers, addresses, and medical contexts
- Realistic appointment scheduling and medical records

## 📁 Project Structure

```
hospital_management_system_v2/
├── app.py                      # Main application (Controllers)
├── models.py                   # Database models (Models)
├── templates/                  # HTML templates (Views)
├── static/                     # CSS, JS, images
├── populate_indian_data.py     # Data population script
├── requirements.txt            # Dependencies
└── README.md                   # Documentation
```

**Clean, simple, and functional!**
