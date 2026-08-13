from models import db

class Hospital(db.Model):
    __tablename__ = 'hospitals'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    facility_type = db.Column(db.String(50), default='Government Hospital')  # Government Hospital, PHC, Clinic, Specialty Hospital
    emergency_available = db.Column(db.Boolean, default=True)
    opening_hours = db.Column(db.String(100), default='24/7 Emergency')
    latitude = db.Column(db.Float, default=9.9816)
    longitude = db.Column(db.Float, default=76.2999)
    specialties = db.Column(db.String(255), default='General Medicine, Trauma, Pediatrics, Cardiology')

    def __repr__(self):
        return f'<Hospital {self.name} ({self.district})>'
