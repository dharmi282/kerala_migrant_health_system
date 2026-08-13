from datetime import datetime
from models import db

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer)
    user_role = db.Column(db.String(30), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)
    action = db.Column(db.String(100), nullable=False)  # e.g., 'Viewed Medical Record', 'Emergency QR Scanned', 'Consent Revoked'
    target_health_id = db.Column(db.String(30))
    ip_address = db.Column(db.String(50), default='127.0.0.1')
    details = db.Column(db.Text)

    def __repr__(self):
        return f'<AuditLog {self.action} by {self.user_name} on {self.target_health_id}>'
