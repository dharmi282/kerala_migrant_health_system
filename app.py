import os
from flask import Flask, render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import LoginManager, current_user
from config import Config
from models import db
from models.user import User
from models.worker import WorkerProfile
from models.hospital import Hospital
from utils.security import log_audit_event
from utils.helpers import evaluate_health_alerts
from utils.translations import (
    SUPPORTED_LANGUAGES,
    load_translations,
    get_current_language,
    is_rtl,
    t,
    _,
    get_translations_for_lang,
    get_all_translations
)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['BASE_DIR'], 'instance'), exist_ok=True)

    # Initialize extensions
    db.init_app(app)

    # Pre-load translation dictionaries into memory
    load_translations()

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Context processor to expose translations and active language to all Jinja templates
    @app.context_processor
    def inject_translations():
        lang = get_current_language()
        rtl = is_rtl(lang)
        return {
            'current_lang': lang,
            'is_rtl': rtl,
            'lang_meta': SUPPORTED_LANGUAGES.get(lang, SUPPORTED_LANGUAGES['en']),
            'SUPPORTED_LANGUAGES': SUPPORTED_LANGUAGES,
            't': t,
            '_': t
        }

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

    # Language Switcher Route
    @app.route('/set_language/<lang>', methods=['GET', 'POST'])
    def set_language(lang):
        if lang in SUPPORTED_LANGUAGES:
            session['language'] = lang
            if current_user.is_authenticated and current_user.role == 'migrant_worker' and current_user.worker_profile:
                current_user.worker_profile.preferred_language = lang
                db.session.commit()

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
            active_lang = session.get('language', 'en')
            return jsonify({
                'success': True,
                'language': active_lang,
                'is_rtl': is_rtl(active_lang),
                'translations': get_translations_for_lang(active_lang)
            })

        target = request.args.get('next') or request.referrer or url_for('index')
        return redirect(target)

    # API Endpoints for Translations
    @app.route('/api/translations/<lang>')
    def api_get_translation(lang):
        return jsonify(get_translations_for_lang(lang))

    @app.route('/api/translations_bundle')
    def api_get_all_translations():
        return jsonify({
            'languages': SUPPORTED_LANGUAGES,
            'current': get_current_language(),
            'is_rtl': is_rtl(),
            'bundles': get_all_translations()
        })

    @app.route('/api/languages')
    def api_languages():
        return jsonify(SUPPORTED_LANGUAGES)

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
