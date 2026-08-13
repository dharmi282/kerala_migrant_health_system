import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_from_directory, session
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db
from models.worker import WorkerProfile
from models.medical import MedicalRecord, PrescriptionItem, Vaccination, HealthScreening, MedicalDocument
from models.consent import Consent
from models.hospital import Hospital
from models.health_camp import HealthCamp, CampRegistration
from models.announcement import Announcement
from utils.security import roles_required, log_audit_event
from utils.qr import generate_health_qr_base64
from utils.helpers import evaluate_health_alerts, calculate_bmi

worker_bp = Blueprint('worker', __name__, url_prefix='/worker')

@worker_bp.route('/dashboard')
@login_required
@roles_required('migrant_worker')
def dashboard():
    worker = current_user.worker_profile
    if not worker:
        flash('Worker profile not found. Please contact administration.', 'danger')
        return redirect(url_for('index'))
        
    qr_code = generate_health_qr_base64(worker.health_id, request.host_url)
    alerts = evaluate_health_alerts(worker)
    
    recent_records = MedicalRecord.query.filter_by(worker_id=worker.id).order_by(MedicalRecord.id.desc()).limit(3).all()
    active_prescriptions = PrescriptionItem.query.filter_by(worker_id=worker.id, is_active=True).all()
    vaccinations = Vaccination.query.filter_by(worker_id=worker.id).all()
    pending_consents = Consent.query.filter_by(worker_id=worker.id, status='pending').all()
    announcements = Announcement.query.order_by(Announcement.id.desc()).limit(4).all()
    upcoming_camps = HealthCamp.query.filter_by(status='Upcoming').limit(3).all()
    
    return render_template(
        'worker/dashboard.html',
        worker=worker,
        qr_code=qr_code,
        alerts=alerts,
        recent_records=recent_records,
        active_prescriptions=active_prescriptions,
        vaccinations=vaccinations,
        pending_consents=pending_consents,
        announcements=announcements,
        upcoming_camps=upcoming_camps
    )


@worker_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@roles_required('migrant_worker')
def profile():
    worker = current_user.worker_profile
    if request.method == 'POST':
        worker.phone = request.form.get('phone', worker.phone)
        worker.current_kerala_district = request.form.get('current_kerala_district', worker.current_kerala_district)
        worker.current_address = request.form.get('current_address', worker.current_address)
        worker.emergency_contact_name = request.form.get('emergency_contact_name', worker.emergency_contact_name)
        worker.emergency_contact_phone = request.form.get('emergency_contact_phone', worker.emergency_contact_phone)
        worker.existing_diseases = request.form.get('existing_diseases', worker.existing_diseases)
        worker.allergies = request.form.get('allergies', worker.allergies)
        worker.current_medications = request.form.get('current_medications', worker.current_medications)
        
        pref_lang = request.form.get('preferred_language')
        if pref_lang:
            worker.preferred_language = pref_lang
            session['language'] = pref_lang
        
        db.session.commit()
        log_audit_event('migrant_worker', worker.full_name, 'Updated Profile Information', target_health_id=worker.health_id)
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('worker.profile'))
        
    return render_template('worker/profile.html', worker=worker)


@worker_bp.route('/digital_card')
@login_required
@roles_required('migrant_worker')
def digital_card():
    worker = current_user.worker_profile
    qr_code = generate_health_qr_base64(worker.health_id, request.host_url)
    return render_template('worker/digital_card.html', worker=worker, qr_code=qr_code)


@worker_bp.route('/medical_history')
@login_required
@roles_required('migrant_worker')
def medical_history():
    worker = current_user.worker_profile
    records = MedicalRecord.query.filter_by(worker_id=worker.id).order_by(MedicalRecord.id.desc()).all()
    documents = MedicalDocument.query.filter_by(worker_id=worker.id).order_by(MedicalDocument.id.desc()).all()
    screenings = HealthScreening.query.filter_by(worker_id=worker.id).order_by(HealthScreening.id.desc()).all()
    return render_template('worker/medical_records.html', worker=worker, records=records, documents=documents, screenings=screenings)


@worker_bp.route('/upload_document', methods=['POST'])
@login_required
@roles_required('migrant_worker')
def upload_document():
    worker = current_user.worker_profile
    if 'file' not in request.files:
        flash('No file selected.', 'warning')
        return redirect(url_for('worker.medical_history'))
        
    file = request.files['file']
    doc_type = request.form.get('document_type', 'Medical Report')
    
    if file.filename == '':
        flash('No file selected.', 'warning')
        return redirect(url_for('worker.medical_history'))
        
    if file:
        filename = secure_filename(file.filename)
        timestamp_prefix = datetime.now().strftime('%Y%m%d%H%M%S_')
        unique_name = f"{timestamp_prefix}{filename}"
        
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        
        file_path = os.path.join(upload_folder, unique_name)
        file.save(file_path)
        
        file_size = round(os.path.getsize(file_path) / 1024)  # KB
        
        doc = MedicalDocument(
            worker_id=worker.id,
            file_name=filename,
            file_path=f"/static/uploads/{unique_name}",
            document_type=doc_type,
            file_size_kb=file_size,
            uploaded_by=worker.full_name,
            upload_date=datetime.now().strftime('%Y-%m-%d')
        )
        db.session.add(doc)
        db.session.commit()
        
        log_audit_event('migrant_worker', worker.full_name, f'Uploaded Document ({doc_type})', target_health_id=worker.health_id)
        flash('Document uploaded successfully!', 'success')
        
    return redirect(url_for('worker.medical_history'))


@worker_bp.route('/consents')
@login_required
@roles_required('migrant_worker')
def consents():
    worker = current_user.worker_profile
    consent_requests = Consent.query.filter_by(worker_id=worker.id).order_by(Consent.id.desc()).all()
    return render_template('worker/consent_requests.html', worker=worker, consents=consent_requests)


@worker_bp.route('/consent/action/<int:consent_id>/<action>')
@login_required
@roles_required('migrant_worker')
def consent_action(consent_id, action):
    consent = Consent.query.get_or_404(consent_id)
    if consent.worker_id != current_user.worker_profile.id:
        flash('Unauthorized consent action.', 'danger')
        return redirect(url_for('worker.consents'))
        
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M')
    if action == 'approve':
        consent.status = 'approved'
        consent.granted_at = now_str
        consent.expires_at = '24 Hours from grant'
        flash(f'Granted 24-hour access to Dr. {consent.doctor_name}.', 'success')
        log_audit_event('migrant_worker', current_user.worker_profile.full_name, f'Approved Consent Request (Dr. {consent.doctor_name})', target_health_id=current_user.worker_profile.health_id)
    elif action == 'deny':
        consent.status = 'rejected'
        flash('Access request denied.', 'info')
        log_audit_event('migrant_worker', current_user.worker_profile.full_name, f'Rejected Consent Request (Dr. {consent.doctor_name})', target_health_id=current_user.worker_profile.health_id)
    elif action == 'revoke':
        consent.status = 'expired'
        flash('Medical record access revoked.', 'warning')
        log_audit_event('migrant_worker', current_user.worker_profile.full_name, f'Revoked Consent Access (Dr. {consent.doctor_name})', target_health_id=current_user.worker_profile.health_id)
        
    db.session.commit()
    return redirect(url_for('worker.consents'))


@worker_bp.route('/simplified')
@login_required
@roles_required('migrant_worker')
def simplified():
    worker = current_user.worker_profile
    qr_code = generate_health_qr_base64(worker.health_id, request.host_url)
    active_prescriptions = PrescriptionItem.query.filter_by(worker_id=worker.id, is_active=True).all()
    return render_template('worker/simplified.html', worker=worker, qr_code=qr_code, active_prescriptions=active_prescriptions)


@worker_bp.route('/ai_assistant')
@login_required
@roles_required('migrant_worker')
def ai_assistant():
    worker = current_user.worker_profile
    return render_template('worker/ai_assistant.html', worker=worker)


@worker_bp.route('/hospital_finder')
@login_required
def hospital_finder():
    district = request.args.get('district', '')
    query = Hospital.query
    if district:
        query = query.filter(Hospital.district.ilike(f'%{district}%'))
    hospitals = query.all()
    return render_template('worker/hospital_finder.html', hospitals=hospitals, selected_district=district)


@worker_bp.route('/register_camp/<int:camp_id>')
@login_required
@roles_required('migrant_worker')
def register_camp(camp_id):
    worker = current_user.worker_profile
    camp = HealthCamp.query.get_or_404(camp_id)
    
    existing = CampRegistration.query.filter_by(camp_id=camp.id, worker_id=worker.id).first()
    if existing:
        flash('You are already registered for this Health Camp!', 'info')
    else:
        reg = CampRegistration(camp_id=camp.id, worker_id=worker.id)
        db.session.add(reg)
        db.session.commit()
        log_audit_event('migrant_worker', worker.full_name, f'Registered for Health Camp ({camp.title})', target_health_id=worker.health_id)
        flash('Successfully registered for the Free Health Screening Camp!', 'success')
        
    return redirect(url_for('worker.dashboard'))
