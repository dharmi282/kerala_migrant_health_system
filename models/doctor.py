from datetime import datetime
from models import db

class DoctorProfile(db.Model):
    __tablename__ = 'doctor_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    full_name = db.Column(db.String(100), nullable=False)
    license_number = db.Column(db.String(50), unique=True, nullable=False)  # e.g., KMC-58492
    specialization = db.Column(db.String(100), nullable=False)
    hospital_name = db.Column(db.String(150), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    is_verified = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    medical_records = db.relationship('MedicalRecord', backref='doctor', cascade="all, delete-orphan")
    consents = db.relationship('Consent', backref='doctor', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<DoctorProfile Dr. {self.full_name} ({self.specialization})>'
