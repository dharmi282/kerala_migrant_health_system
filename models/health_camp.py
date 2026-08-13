from datetime import datetime
from models import db

class HealthCamp(db.Model):
    __tablename__ = 'health_camps'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    camp_date = db.Column(db.String(20), nullable=False)
    camp_time = db.Column(db.String(50), default='09:00 AM - 04:00 PM')
    available_services = db.Column(db.Text, nullable=False)  # e.g., Blood Test, BP Check, Vaccination, General Consultation
    description = db.Column(db.Text)
    organizer = db.Column(db.String(100), default='National Health Mission Kerala & Labour Dept')
    status = db.Column(db.String(30), default='Upcoming')  # Upcoming, Ongoing, Completed

    # Relationship
    registrations = db.relationship('CampRegistration', backref='camp', cascade="all, delete-orphan")


class CampRegistration(db.Model):
    __tablename__ = 'camp_registrations'

    id = db.Column(db.Integer, primary_key=True)
    camp_id = db.Column(db.Integer, db.ForeignKey('health_camps.id'), nullable=False)
    worker_id = db.Column(db.Integer, db.ForeignKey('worker_profiles.id'), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
