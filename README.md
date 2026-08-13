# ArogyaSethu Kerala - Digital Health Record Management System for Migrant Workers

> **Aligned with United Nations Sustainable Development Goals (SDG 3, SDG 8, SDG 10)**  
> *Government of Kerala Digital Health & Portable Medical Identity Platform*

---

## 📌 Problem Statement
Kerala is home to over **3.5 million interstate migrant workers** (from West Bengal, Bihar, Assam, Uttar Pradesh, Odisha, etc.) who contribute significantly to the state's infrastructure, construction, plywood, agriculture, and manufacturing sectors. However, migrant workers face severe healthcare challenges:
1. **Lack of Portable Health Records**: Frequent movement across work sites results in lost prescriptions, repeated diagnostic tests, and fragmented treatment history.
2. **Language & Literacy Barriers**: Language barriers (Bengali, Hindi, Assamese, Odia vs Malayalam) hinder effective communication with doctors.
3. **Emergency Risk**: In critical emergencies or accidents, healthcare professionals lack immediate access to blood group, drug allergies, or chronic conditions.
4. **Privacy Concerns**: Unauthorized public access to sensitive medical records leads to reluctance in seeking healthcare.

---

## 🚀 Proposed Solution: ArogyaSethu Kerala
**ArogyaSethu Kerala** is a full-stack, hackathon-ready Digital Health Record Management & Emergency Identity System built specifically for migrant workers in Kerala.

Every registered worker receives a unique **Digital Health ID** (e.g. `KL-MW-10245`) and a secure **QR-enabled Digital Health Identity Card**. Healthcare access is strictly protected using patient consent authorization, while emergency first responders can instantly view critical vitals via high-contrast Emergency QR scans.

---

## ✨ Key Features

### 1. Multi-Role User System & Security
- **Role-Based Access Control (RBAC)**: Distinct dashboards for **Migrant Worker**, **Doctor / Healthcare Professional**, and **Government Admin**.
- **Secure Password Hashing**: Werkzeug SHA-256 password security with Flask-Login session management.
- **Security Audit Trail**: Every sensitive patient record view, consent grant, and emergency QR scan is permanently logged.

### 2. Digital Health Identity & QR Generation
- **Unique Health ID**: Automatic generation of unique formatted identifiers (e.g. `KL-MW-10245`).
- **QR Code Generation**: Dynamic QR codes pointing to secure verification URLs (`/emergency/scan/KL-MW-XXXXX`).
- **Printable Health Card**: Professional printable digital health identity card.

### 3. Patient Consent Authorization System
- Doctors must request explicit permission before accessing full consultation history.
- Workers can **Approve (24-Hour Access)**, **Deny**, or **Revoke** record access at any time.

### 4. Emergency Access & SOS Center
- **Emergency QR Scan**: Displays minimal vital facts ONLY (Blood group, critical allergies, chronic conditions, emergency contact). Full medical records remain hidden.
- **Emergency SOS Center**: One-touch call buttons for Ambulance (108), Health Helpline (1056), and Labour Assistance.

### 5. Multilingual & Simple Low-Literacy Mode
- **Languages Supported**: English, Malayalam (മലയാളം), Hindi (हिंदी).
- **Low Literacy View**: Giant visual buttons, color-coded badges, and **Web Speech Text-to-Speech audio buttons**.

### 6. Medical History, Prescriptions & Document Upload
- **Timeline View**: Sequential history of doctor consultations, symptoms, diagnoses, and follow-up dates.
- **Document Manager**: Upload lab reports, X-Rays, CT scans, and prescriptions (PDF, PNG, JPG) up to 16 MB.

### 7. Health Camp & Screening Camp Module
- Record height, weight, automatic BMI calculation, Blood Pressure (systolic/diastolic), Blood Sugar, Temperature, and Hemoglobin during health camps.

### 8. Government Macro Analytics (Chart.js)
- District-wise worker population distribution bar charts.
- Native state origin demographic doughnut charts.
- Vaccination coverage pie charts.
- Screening risk indicators.

### 9. AI Health Guidance Assistant
- Non-diagnostic AI assistant helping workers understand health terms (BP, Sugar, BMI), prepare for screening camps, and follow dietary advice.

---

## 🛠️ Technology Stack
- **Backend Framework**: Python Flask (Modular Blueprints)
- **Database & ORM**: SQLite with Flask-SQLAlchemy
- **Frontend Stack**: HTML5, CSS3 (Vanilla CSS Kerala Theme), JavaScript ES6
- **UI Frameworks**: Bootstrap 5, FontAwesome 6
- **Data Visualization**: Chart.js
- **Map & Geospatial**: Leaflet.js with OpenStreetMap
- **QR Engine**: Python `qrcode` + Base64 PNG data streams
- **Speech Engine**: Web Speech API (`SpeechSynthesisUtterance`)

---

## 📂 Project Architecture
```
kerala_migrant_health_system/
├── app.py                      # Application Factory & Main Entrypoint
├── config.py                   # App Configuration & Upload Settings
├── requirements.txt            # Python Dependencies
├── seed_data.py                # Hackathon Demo Data Populator
├── README.md                   # System Documentation
│
├── models/                     # SQLAlchemy Database Models
│   ├── __init__.py
│   ├── user.py                 # User Credentials & Role Model
│   ├── worker.py               # Worker Health Profile Model
│   ├── doctor.py               # Doctor Profile Model
│   ├── medical.py              # Consultation, Prescription, Screening, Document Models
│   ├── consent.py              # Patient Consent Authorization Model
│   ├── hospital.py             # Healthcare Facility Directory Model
│   ├── health_camp.py          # Health Camp & Registration Model
│   ├── audit.py                # Security Audit Trail Log Model
│   └── announcement.py         # Government Public Notice Model
│
├── routes/                     # Flask Route Blueprints
│   ├── __init__.py
│   ├── auth.py                 # Login, Registration, Logout Routes
│   ├── worker.py               # Worker Portal & Digital Card Routes
│   ├── doctor.py               # Doctor Search & Clinical Record Routes
│   ├── admin.py                # Government Admin & Audit Log Routes
│   └── api.py                  # REST API for Chart.js Analytics & AI Chat
│
├── utils/                      # Helper & Utility Modules
│   ├── __init__.py
│   ├── security.py             # RBAC Decorators & Health ID Generator
│   ├── qr.py                   # QR Code Base64 Generator
│   └── helpers.py              # BMI Engine & Rule-Based Health Alerts
│
├── templates/                  # HTML5 Jinja Templates
│   ├── base.html               # Master Layout
│   ├── index.html              # Landing Page & SDG Section
│   ├── login.html              # Authentication UI
│   ├── register.html           # 20+ Field Worker Registration Form
│   ├── emergency.html          # Emergency Health Card & SOS
│   ├── worker/                 # Worker Views (Dashboard, Card, Records, Consent, AI)
│   ├── doctor/                 # Doctor Views (Dashboard, Search, Detail, Add Record)
│   ├── admin/                  # Admin Views (Dashboard, Analytics, Audit Logs, Camps)
│   └── errors/                 # Friendly Error Pages (403, 404, 500)
│
└── static/                     # Static Assets
    ├── css/main.css            # Kerala Health Design System CSS
    ├── js/translations.js      # Multilingual Translation Dictionary
    ├── js/low_literacy.js      # Text-to-Speech Audio Helper
    └── uploads/                # Secure Uploaded Lab Documents
```

---

## ⚡ Installation & Execution Guide

### Prerequisites
- Python 3.9+ installed on Windows / Linux / macOS

### Step 1: Navigate to Project Directory
```bash
cd C:\Users\MR\.gemini\antigravity\scratch\kerala_migrant_health_system
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Seed Realistic Hackathon Demo Data
```bash
python seed_data.py
```

### Step 4: Run Application Dev Server
```bash
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 🔑 Demo Login Credentials

| Role | Email | Password | Pre-Loaded Context |
| :--- | :--- | :--- | :--- |
| **Migrant Worker** | `worker@kerala.gov.in` | `Worker@123` | Rajesh Mondal (Health ID: `KL-MW-10245`) |
| **Doctor** | `dr.rahul@health.kerala.gov.in` | `Doctor@123` | Dr. Rahul Sharma (GH Ernakulam, License: `KMC-48201`) |
| **Govt Admin** | `admin@kerala.gov.in` | `Admin@123` | Department of Health Services, Kerala |

---

## 🌐 UN Sustainable Development Goals (SDG Alignment)

- **SDG 3: Good Health and Well-Being**: Portable digital health records ensure migrant workers receive continuous medical treatment, chronic disease monitoring (BP, Blood Glucose), and regular screening camps.
- **SDG 8: Decent Work and Economic Growth**: Protecting worker health preserves workforce productivity and shields vulnerable laborers from catastrophic out-of-pocket health expenses.
- **SDG 10: Reduced Inequalities**: Multi-language support (Bengali, Hindi, Assamese, Odia) and low-literacy audio assistance bridge digital and social divides.

---

## 🔮 Future Improvements
1. **Offline PWA Caching**: Progressive Web App service workers for low-bandwidth offline access in remote camp sites.
2. **Aadhaar / e-KYC Integration**: Direct verification via UIDAI / Government Labour Portal APIs.
3. **SMS & WhatsApp Alerts**: Automated SMS notifications for medicine schedules and camp invitations in native languages.

---

## 👥 Team Contribution & License
Developed for National Level Hackathon Demonstration.  
*Government of Kerala Open Digital Health Protection Framework.*
