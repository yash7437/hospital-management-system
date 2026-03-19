# CureWell Hospitals — Hospital Management System

A full-stack Hospital Management System built with Python Flask, following the MVC architecture pattern. The application supports three user roles — Admin, Doctor, and Patient — each with dedicated dashboards and workflows.

## Tech Stack

- **Backend:** Flask, SQLAlchemy, SQLite
- **Frontend:** Jinja2 templates, Bootstrap 5
- **Auth:** Session-based with role-based access control

## Features

- **Admin Portal** — Add/edit/remove doctors, view all appointments, search patients
- **Doctor Portal** — View today's & upcoming appointments, manage weekly availability, complete appointments with diagnosis & prescription, view patient history
- **Patient Portal** — Register, search doctors by name/department, book appointments (7-day window with conflict detection), edit profile, cancel appointments
- **Appointment Workflow** — Book → Complete (with treatment record) or Cancel
- **Sample Data** — Indian healthcare context with realistic doctors, patients, and medical records

## Getting Started

```bash
pip install -r requirements.txt
python populate_indian_data.py   # optional: seed with sample data
python app.py
```

Open http://localhost:5000

## Default Credentials

| Role    | Username     | Password     |
|---------|-------------|-------------|
| Admin   | `admin`     | `admin123`  |
| Doctor  | `dr_rajesh` | `doctor123` |
| Patient | `rahul_a`   | `patient123`|

## Project Structure

```
├── app.py                    # Routes and business logic (Controller)
├── models.py                 # SQLAlchemy models (Model)
├── templates/                # Jinja2 HTML templates (View)
│   ├── base.html             # Layout template
│   ├── admin_dashboard.html
│   ├── doctor_dashboard.html
│   ├── patient_dashboard.html
│   └── ...                   # 16 more templates
├── static/                   # CSS, JS, images
├── populate_indian_data.py   # Sample data seeder
└── requirements.txt
```

## Architecture

The app follows MVC separation:

- **Model** (`models.py`) — 6 entities: User, Department, Doctor, Patient, Appointment, Treatment
- **View** (`templates/`) — 19 Jinja2 templates with Bootstrap 5
- **Controller** (`app.py`) — 22 route handlers with a custom `login_required` decorator for role-based access
