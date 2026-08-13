from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db
from models.worker import WorkerProfile
from models.doctor import DoctorProfile
from models.medical import MedicalRecord, Vaccination, HealthScreening
from models.hospital import Hospital
from models.health_camp import HealthCamp, CampRegistration
from models.announcement import Announcement
from models.audit import AuditLog
from utils.security import roles_required, log_audit_event

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
@roles_required('admin')
def dashboard():
    total_workers = WorkerProfile.query.count()
    total_doctors = DoctorProfile.query.count()
    total_screenings = HealthScreening.query.count()
    total_records = MedicalRecord.query.count()
    vaccinated_workers = WorkerProfile.query.filter(WorkerProfile.vaccination_status.in_(['Fully Vaccinated', 'Completed'])).count()
    
    recent_audits = AuditLog.query.order_by(AuditLog.id.desc()).limit(10).all()
    recent_announcements = Announcement.query.order_by(Announcement.id.desc()).limit(5).all()
    upcoming_camps = HealthCamp.query.order_by(HealthCamp.id.desc()).limit(5).all()
    
    return render_template(
        'admin/dashboard.html',
        total_workers=total_workers,
        total_doctors=total_doctors,
        total_screenings=total_screenings,
        total_records=total_records,
        vaccinated_workers=vaccinated_workers,
        recent_audits=recent_audits,
        recent_announcements=recent_announcements,
        upcoming_camps=upcoming_camps
    )


@admin_bp.route('/analytics')
@login_required
@roles_required('admin')
def analytics():
    return render_template('admin/analytics.html')


@admin_bp.route('/audit_logs')
@login_required
@roles_required('admin')
def audit_logs():
    filter_role = request.args.get('role', '')
    query_str = request.args.get('q', '').strip()
    
    q = AuditLog.query
    if filter_role:
        q = q.filter_by(user_role=filter_role)
    if query_str:
        q = q.filter((AuditLog.action.ilike(f'%{query_str}%')) | (AuditLog.target_health_id.ilike(f'%{query_str}%')) | (AuditLog.user_name.ilike(f'%{query_str}%')))
        
    logs = q.order_by(AuditLog.id.desc()).limit(100).all()
    return render_template('admin/audit_logs.html', logs=logs, filter_role=filter_role, query=query_str)


@admin_bp.route('/health_camps', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def health_camps():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        location = request.form.get('location', '').strip()
        district = request.form.get('district', 'Ernakulam')
        camp_date = request.form.get('camp_date', '2026-08-30')
        camp_time = request.form.get('camp_time', '09:00 AM - 04:00 PM')
        services = request.form.get('services', 'General Consultation, BP, Diabetes, Vaccination')
        desc = request.form.get('description', '')
        
        camp = HealthCamp(
            title=title,
            location=location,
            district=district,
            camp_date=camp_date,
            camp_time=camp_time,
            available_services=services,
            description=desc,
            organizer='Government of Kerala & Health Department'
        )
        db.session.add(camp)
        db.session.commit()
        log_audit_event('admin', current_user.email, f'Created Health Camp ({title})')
        flash('Health Camp created successfully!', 'success')
        return redirect(url_for('admin.health_camps'))
        
    camps = HealthCamp.query.order_by(HealthCamp.id.desc()).all()
    return render_template('admin/health_camps.html', camps=camps)


@admin_bp.route('/announcements', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def announcements():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        district = request.form.get('target_district', 'All Districts')
        priority = request.form.get('priority', 'Normal')
        
        ann = Announcement(
            title=title,
            content=content,
            target_district=district,
            priority=priority,
            created_by='Department of Health Services, Kerala'
        )
        db.session.add(ann)
        db.session.commit()
        log_audit_event('admin', current_user.email, f'Published Public Announcement ({title})')
        flash('Government announcement published successfully!', 'success')
        return redirect(url_for('admin.announcements'))
        
    announcements_list = Announcement.query.order_by(Announcement.id.desc()).all()
    return render_template('admin/announcements.html', announcements=announcements_list)
