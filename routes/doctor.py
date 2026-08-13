import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db
from models.worker import WorkerProfile
from models.doctor import DoctorProfile
from models.medical import MedicalRecord, PrescriptionItem, Vaccination, HealthScreening, MedicalDocument
from models.consent import Consent
from utils.security import roles_required, log_audit_event
from utils.helpers import calculate_bmi, evaluate_health_alerts

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')

@doctor_bp.route('/dashboard')
@login_required
@roles_required('doctor')
def dashboard():
    doctor = current_user.doctor_profile
    if not doctor:
        flash('Doctor profile not found.', 'danger')
        return redirect(url_for('index'))
        
    recent_records = MedicalRecord.query.filter_by(doctor_id=doctor.id).order_by(MedicalRecord.id.desc()).limit(5).all()
    pending_consents = Consent.query.filter_by(doctor_id=doctor.id, status='pending').all()
    approved_consents = Consent.query.filter_by(doctor_id=doctor.id, status='approved').all()
    
    return render_template(
        'doctor/dashboard.html',
        doctor=doctor,
        recent_records=recent_records,
        pending_consents=pending_consents,
        approved_consents=approved_consents
    )


@doctor_bp.route('/patient_search')
@login_required
@roles_required('doctor')
def patient_search():
    query_str = request.args.get('q', '').strip()
    district = request.args.get('district', '').strip()
    
    workers = []
    if query_str or district:
        q = WorkerProfile.query
        if query_str:
            q = q.filter(
                (WorkerProfile.health_id.ilike(f'%{query_str}%')) |
                (WorkerProfile.full_name.ilike(f'%{query_str}%')) |
                (WorkerProfile.phone.ilike(f'%{query_str}%'))
            )
        if district:
            q = q.filter(WorkerProfile.current_kerala_district.ilike(f'%{district}%'))
        workers = q.limit(20).all()
        
    return render_template('doctor/patient_search.html', workers=workers, query=query_str, selected_district=district)


@doctor_bp.route('/request_consent/<int:worker_id>', methods=['POST'])
@login_required
@roles_required('doctor')
def request_consent(worker_id):
    doctor = current_user.doctor_profile
    worker = WorkerProfile.query.get_or_404(worker_id)
    
    existing = Consent.query.filter_by(doctor_id=doctor.id, worker_id=worker.id, status='pending').first()
    if existing:
        flash(f'An active consent request is already pending for {worker.full_name}.', 'info')
    else:
        consent = Consent(
            doctor_id=doctor.id,
            worker_id=worker.id,
            hospital_name=doctor.hospital_name,
            doctor_name=f"Dr. {doctor.full_name}",
            requested_at=datetime.now().strftime('%Y-%m-%d %H:%M'),
            access_duration='24 hours',
            access_type='Full Medical History & Diagnostic Reports',
            status='pending'
        )
        db.session.add(consent)
        db.session.commit()
        log_audit_event('doctor', f"Dr. {doctor.full_name}", f'Requested Record Access Consent', target_health_id=worker.health_id)
        flash(f'Access consent requested from {worker.full_name} ({worker.health_id}).', 'success')
        
    return redirect(url_for('doctor.patient_search', q=worker.health_id))


@doctor_bp.route('/patient/<health_id>')
@login_required
@roles_required('doctor')
def patient_detail(health_id):
    doctor = current_user.doctor_profile
    worker = WorkerProfile.query.filter_by(health_id=health_id).first_or_404()
    
    # Consent Verification System
    active_consent = Consent.query.filter_by(
        doctor_id=doctor.id,
        worker_id=worker.id,
        status='approved'
    ).first()
    
    is_authorized = active_consent is not None
    
    # Audit log access attempt
    log_audit_event(
        'doctor',
        f"Dr. {doctor.full_name}",
        'Viewed Patient Profile' + (' (Authorized)' if is_authorized else ' (Limited Access - Pending Consent)'),
        target_health_id=worker.health_id
    )
    
    records = MedicalRecord.query.filter_by(worker_id=worker.id).order_by(MedicalRecord.id.desc()).all() if is_authorized else []
    documents = MedicalDocument.query.filter_by(worker_id=worker.id).order_by(MedicalDocument.id.desc()).all() if is_authorized else []
    vaccinations = Vaccination.query.filter_by(worker_id=worker.id).all()
    screenings = HealthScreening.query.filter_by(worker_id=worker.id).order_by(HealthScreening.id.desc()).all()
    alerts = evaluate_health_alerts(worker)
    
    return render_template(
        'doctor/patient_detail.html',
        doctor=doctor,
        worker=worker,
        is_authorized=is_authorized,
        active_consent=active_consent,
        records=records,
        documents=documents,
        vaccinations=vaccinations,
        screenings=screenings,
        alerts=alerts
    )


@doctor_bp.route('/add_record/<health_id>', methods=['GET', 'POST'])
@login_required
@roles_required('doctor')
def add_record(health_id):
    doctor = current_user.doctor_profile
    worker = WorkerProfile.query.filter_by(health_id=health_id).first_or_404()
    
    # Verify active consent
    active_consent = Consent.query.filter_by(doctor_id=doctor.id, worker_id=worker.id, status='approved').first()
    if not active_consent:
        flash(f'Cannot add record: You do not have approved consent to access {worker.full_name}\'s profile.', 'danger')
        return redirect(url_for('doctor.patient_detail', health_id=health_id))
        
    if request.method == 'POST':
        visit_date = request.form.get('visit_date', datetime.now().strftime('%Y-%m-%d'))
        symptoms = request.form.get('symptoms', '').strip()
        diagnosis = request.form.get('diagnosis', '').strip()
        tests = request.form.get('tests_performed', '').strip()
        test_results = request.form.get('test_results', '').strip()
        prescription_summary = request.form.get('prescription_summary', '').strip()
        doctor_notes = request.form.get('doctor_notes', '').strip()
        follow_up = request.form.get('follow_up_date', '')
        
        record = MedicalRecord(
            worker_id=worker.id,
            doctor_id=doctor.id,
            visit_date=visit_date,
            hospital_name=doctor.hospital_name,
            doctor_name=f"Dr. {doctor.full_name}",
            symptoms=symptoms,
            diagnosis=diagnosis,
            tests_performed=tests,
            test_results=test_results,
            prescription_summary=prescription_summary,
            doctor_notes=doctor_notes,
            follow_up_date=follow_up
        )
        db.session.add(record)
        db.session.flush()
        
        # Process individual medicines if provided
        med_names = request.form.getlist('medicine_name[]')
        med_dosages = request.form.getlist('medicine_dosage[]')
        med_freqs = request.form.getlist('medicine_freq[]')
        
        for i in range(len(med_names)):
            if med_names[i].strip():
                item = PrescriptionItem(
                    record_id=record.id,
                    worker_id=worker.id,
                    medicine_name=med_names[i].strip(),
                    dosage=med_dosages[i].strip() if i < len(med_dosages) else '500mg',
                    frequency=med_freqs[i].strip() if i < len(med_freqs) else 'Twice daily',
                    start_date=visit_date,
                    end_date=follow_up if follow_up else '2026-08-30'
                )
                db.session.add(item)
                
        # Update worker summary
        worker.last_checkup_date = visit_date
        worker.health_status_summary = diagnosis[:50] if diagnosis else worker.health_status_summary
        
        db.session.commit()
        log_audit_event('doctor', f"Dr. {doctor.full_name}", 'Added Consultation Medical Record', target_health_id=worker.health_id)
        flash('Medical record added successfully!', 'success')
        return redirect(url_for('doctor.patient_detail', health_id=worker.health_id))
        
    return render_template('doctor/add_record.html', doctor=doctor, worker=worker)


@doctor_bp.route('/screening/<health_id>', methods=['GET', 'POST'])
@login_required
@roles_required('doctor')
def screening(health_id):
    doctor = current_user.doctor_profile
    worker = WorkerProfile.query.filter_by(health_id=health_id).first_or_404()
    
    if request.method == 'POST':
        height = float(request.form.get('height_cm', 170.0))
        weight = float(request.form.get('weight_kg', 68.0))
        bp_sys = int(request.form.get('bp_systolic', 120))
        bp_dia = int(request.form.get('bp_diastolic', 80))
        sugar = float(request.form.get('blood_sugar', 100.0))
        temp = float(request.form.get('temperature', 98.6))
        hb = float(request.form.get('hemoglobin', 14.0))
        location = request.form.get('location', doctor.hospital_name)
        obs = request.form.get('observations', 'Routine camp checkup')
        
        bmi_val, bmi_cat = calculate_bmi(height, weight)
        
        scr = HealthScreening(
            worker_id=worker.id,
            doctor_id=doctor.id,
            height_cm=height,
            weight_kg=weight,
            bmi=bmi_val,
            bp_systolic=bp_sys,
            bp_diastolic=bp_dia,
            blood_sugar=sugar,
            temperature=temp,
            hemoglobin=hb,
            screening_date=datetime.now().strftime('%Y-%m-%d'),
            screening_location=location,
            observations=f"{obs} (BMI: {bmi_val} - {bmi_cat})"
        )
        db.session.add(scr)
        db.session.commit()
        log_audit_event('doctor', f"Dr. {doctor.full_name}", 'Recorded Health Camp Screening', target_health_id=worker.health_id)
        flash('Health screening entry recorded successfully!', 'success')
        return redirect(url_for('doctor.patient_detail', health_id=worker.health_id))
        
    return render_template('doctor/screening.html', doctor=doctor, worker=worker)
