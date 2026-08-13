from datetime import datetime
from models import db

class WorkerProfile(db.Model):
    __tablename__ = 'worker_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    health_id = db.Column(db.String(30), unique=True, nullable=False, index=True)  # e.g., KL-MW-10245
    
    full_name = db.Column(db.String(100), nullable=False)
    photo_url = db.Column(db.String(255), default='/static/images/default_avatar.png')
    dob = db.Column(db.String(20))
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    
    native_state = db.Column(db.String(100), nullable=False)
    native_district = db.Column(db.String(100), nullable=False)
    native_language = db.Column(db.String(50), nullable=False)
    preferred_language = db.Column(db.String(50), default='en')
    
    current_kerala_district = db.Column(db.String(100), nullable=False)
    current_address = db.Column(db.Text, nullable=False)
    
    emergency_contact_name = db.Column(db.String(100), nullable=False)
    emergency_contact_phone = db.Column(db.String(20), nullable=False)
    
    blood_group = db.Column(db.String(10), nullable=False)
    existing_diseases = db.Column(db.Text, default='None')
    allergies = db.Column(db.Text, default='None')
    current_medications = db.Column(db.Text, default='None')
    previous_medical_conditions = db.Column(db.Text, default='None')
    vaccination_status = db.Column(db.String(50), default='Partially Vaccinated')  # Fully Vaccinated, Partially, Pending
    govt_id_type = db.Column(db.String(50), default='Aadhaar')
    govt_id_number = db.Column(db.String(50), default='XXXX-XXXX-XXXX')
    
    last_checkup_date = db.Column(db.String(20), default='2026-08-01')
    health_status_summary = db.Column(db.String(100), default='Good / Stable')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    medical_records = db.relationship('MedicalRecord', backref='worker', cascade="all, delete-orphan")
    medical_documents = db.relationship('MedicalDocument', backref='worker', cascade="all, delete-orphan")
    vaccinations = db.relationship('Vaccination', backref='worker', cascade="all, delete-orphan")
    screenings = db.relationship('HealthScreening', backref='worker', cascade="all, delete-orphan")
    consents = db.relationship('Consent', backref='worker', cascade="all, delete-orphan")
    camp_registrations = db.relationship('CampRegistration', backref='worker', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<WorkerProfile {self.health_id} - {self.full_name}>'
