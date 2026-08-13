import os
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, current_user
from config import Config
from models import db
from models.user import User
from models.worker import WorkerProfile
from models.hospital import Hospital
from utils.security import log_audit_event
from utils.helpers import evaluate_health_alerts

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['BASE_DIR'], 'instance'), exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.worker import worker_bp
    from routes.doctor import doctor_bp
    from routes.admin import admin_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(worker_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    # Index / Landing Page
    @app.route('/')
    def index():
        return render_template('index.html')

    # Emergency QR Scan Page (Public/Authorized Emergency Access)
    @app.route('/emergency/scan/<health_id>')
    def emergency_scan(health_id):
        worker = WorkerProfile.query.filter_by(health_id=health_id).first_or_404()
        
        # Log Emergency Access Event in Audit Trail
        accessor = current_user.email if current_user.is_authenticated else 'Emergency QR Scan / First Responder'
        log_audit_event(
            user_role=current_user.role if current_user.is_authenticated else 'emergency_responder',
            user_name=accessor,
            action='Emergency QR Health Card Access',
            target_health_id=worker.health_id,
            details='Emergency card viewed containing essential blood group, allergies, and emergency contact details only.'
        )
        
        alerts = evaluate_health_alerts(worker)
        return render_template('emergency.html', worker=worker, alerts=alerts, mode='qr_scan')

    # Emergency SOS Direct Page
    @app.route('/emergency/sos')
    def emergency_sos():
        hospitals = Hospital.query.filter_by(emergency_available=True).limit(5).all()
        return render_template('emergency.html', hospitals=hospitals, mode='sos')

    # Error Handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

    return app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
