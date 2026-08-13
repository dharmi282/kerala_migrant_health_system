from datetime import datetime
from models import db

class Consent(db.Model):
    __tablename__ = 'consents'

    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor_profiles.id'), nullable=False)
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.id'), nullable=False)
    
    hospital_name = db.Column(db.String(150), nullable=False)
    doctor_name = db.Column(db.String(100), nullable=False)
    requested_at = db.Column(db.String(30), nullable=False)
    access_duration = db.Column(db.String(50), default='24 hours')
    access_type = db.Column(db.String(100), default='Medical History & Test Reports')
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected, expired
    granted_at = db.Column(db.String(30))
    expires_at = db.Column(db.String(30))

    def __repr__(self):
        return f'<Consent {self.id} Doctor:{self.doctor_id} Worker:{self.worker_id} Status:{self.status}>'
