from datetime import datetime
from models import db

class MedicalRecord(db.Model):
    __tablename__ = 'medical_records'

    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor_profiles.id'), nullable=False)
    
    visit_date = db.Column(db.String(20), nullable=False)  # e.g., 2026-08-10
    hospital_name = db.Column(db.String(150), nullable=False)
    doctor_name = db.Column(db.String(100), nullable=False)
    
    symptoms = db.Column(db.Text, nullable=False)
    diagnosis = db.Column(db.Text, nullable=False)
    tests_performed = db.Column(db.Text)
    test_results = db.Column(db.Text)
    prescription_summary = db.Column(db.Text)
    doctor_notes = db.Column(db.Text)
    follow_up_date = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    prescriptions = db.relationship('PrescriptionItem', backref='record', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<MedicalRecord {self.id} Worker:{self.worker_id} Date:{self.visit_date}>'


class PrescriptionItem(db.Model):
    __tablename__ = 'prescription_items'

    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('medical_records.id'), nullable=False)
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.id'), nullable=False)
    
    medicine_name = db.Column(db.String(100), nullable=False)
    dosage = db.Column(db.String(50), nullable=False)  # e.g. 500mg
    frequency = db.Column(db.String(100), nullable=False)  # e.g. Twice daily (After meals)
    schedule_times = db.Column(db.String(100), default='08:00 AM, 08:00 PM')  # e.g. 08:00 AM, 02:00 PM, 08:00 PM
    start_date = db.Column(db.String(20), nullable=False)
    end_date = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)


class Vaccination(db.Model):
    __tablename__ = 'vaccinations'

    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.id'), nullable=False)
    
    vaccine_name = db.Column(db.String(100), nullable=False)  # e.g., Tetanus, COVID-19, Hepatitis B
    dose_number = db.Column(db.String(30), nullable=False)  # e.g. Dose 1, Booster
    date_administered = db.Column(db.String(20), nullable=False)
    next_dose_date = db.Column(db.String(20))
    vaccination_center = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(30), default='Completed')  # Completed, Pending, Due Soon


class HealthScreening(db.Model):
    __tablename__ = 'health_screenings'

    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor_profiles.id'))
    
    height_cm = db.Column(db.Float, nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    bmi = db.Column(db.Float, nullable=False)
    bp_systolic = db.Column(db.Integer, nullable=False)
    bp_diastolic = db.Column(db.Integer, nullable=False)
    blood_sugar = db.Column(db.Float, nullable=False)  # mg/dL
    temperature = db.Column(db.Float, default=98.6)
    hemoglobin = db.Column(db.Float, default=14.0)
    screening_date = db.Column(db.String(20), nullable=False)
    screening_location = db.Column(db.String(150), nullable=False)
    observations = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class MedicalDocument(db.Model):
    __tablename__ = 'medical_documents'

    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.id'), nullable=False)
    
    file_name = db.Column(db.String(150), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    document_type = db.Column(db.String(50), nullable=False)  # Blood Report, X-Ray, Prescriptions, Vaccination Cert, etc.
    file_size_kb = db.Column(db.Integer, default=500)
    uploaded_by = db.Column(db.String(100), nullable=False)
    upload_date = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
