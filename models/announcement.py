from datetime import datetime
from models import db

class Announcement(db.Model):
    __tablename__ = 'announcements'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    target_district = db.Column(db.String(100), default='All Districts')
    priority = db.Column(db.String(20), default='Normal')  # Normal, High, Emergency
    created_by = db.Column(db.String(100), default='Kerala Health Department')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Announcement {self.title}>'
