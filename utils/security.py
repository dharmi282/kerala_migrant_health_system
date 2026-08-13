import random
import string
from functools import wraps
from flask import flash, redirect, url_for, request
from flask_login import current_user
from models import db
from models.audit import AuditLog

def roles_required(*roles):
    """Decorator to enforce role-based access control."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please login to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            if current_user.role not in roles:
                flash('Access denied: You do not have permission to view this resource.', 'danger')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def generate_unique_health_id():
    """Generate a unique health ID in format KL-MW-10245."""
    from models.worker import WorkerProfile
    while True:
        num = random.randint(10000, 99999)
        health_id = f'KL-MW-{num}'
        existing = WorkerProfile.query.filter_by(health_id=health_id).first()
        if not existing:
            return health_id

def log_audit_event(user_role, user_name, action, target_health_id=None, user_id=None, details=None):
    """Log security and access events into AuditLog model."""
    try:
        ip = request.remote_addr if request else '127.0.0.1'
        log = AuditLog(
            user_id=user_id or (current_user.id if current_user and current_user.is_authenticated else None),
            user_role=user_role,
            user_name=user_name,
            action=action,
            target_health_id=target_health_id,
            ip_address=ip,
            details=details
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error writing audit log: {e}")
