from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User
from models.worker import WorkerProfile
from models.doctor import DoctorProfile
from utils.security import generate_unique_health_id, log_audit_event

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'migrant_worker':
            return redirect(url_for('worker.dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
            
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            log_audit_event(user.role, user.email, 'User Login', user_id=user.id)
            flash('Successfully logged in!', 'success')
            
            if user.role == 'migrant_worker':
                if user.worker_profile and user.worker_profile.preferred_language:
                    session['language'] = user.worker_profile.preferred_language
                return redirect(url_for('worker.dashboard'))
            elif user.role == 'doctor':
                return redirect(url_for('doctor.dashboard'))
            elif user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid email or password. Please check your credentials.', 'danger')
            
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('auth.register'))
            
        existing = User.query.filter_by(email=email).first()
        if existing:
            flash('An account with this email already exists.', 'warning')
            return redirect(url_for('auth.register'))
            
        # Create User
        user = User(email=email, role='migrant_worker')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # get user.id
        
        # Gather Worker Profile details
        full_name = request.form.get('full_name', '').strip()
        age = int(request.form.get('age', 25))
        gender = request.form.get('gender', 'Male')
        phone = request.form.get('phone', '').strip()
        dob = request.form.get('dob', '1998-05-15')
        
        native_state = request.form.get('native_state', 'West Bengal')
        native_district = request.form.get('native_district', 'Murshidabad')
        native_language = request.form.get('native_language', 'Bengali')
        preferred_language = request.form.get('preferred_language', 'en')
        
        current_kerala_district = request.form.get('current_kerala_district', 'Ernakulam')
        current_address = request.form.get('current_address', 'Labour Camp, Perumbavoor')
        
        emergency_name = request.form.get('emergency_contact_name', 'Relative')
        emergency_phone = request.form.get('emergency_contact_phone', '9876543210')
        
        blood_group = request.form.get('blood_group', 'O+')
        existing_diseases = request.form.get('existing_diseases', 'None')
        allergies = request.form.get('allergies', 'None')
        current_medications = request.form.get('current_medications', 'None')
        previous_conditions = request.form.get('previous_medical_conditions', 'None')
        vaccination_status = request.form.get('vaccination_status', 'Partially Vaccinated')
        govt_id_type = request.form.get('govt_id_type', 'Aadhaar')
        govt_id_number = request.form.get('govt_id_number', '1234-5678-9012')
        
        health_id = generate_unique_health_id()
        
        worker = WorkerProfile(
            user_id=user.id,
            health_id=health_id,
            full_name=full_name,
            dob=dob,
            age=age,
            gender=gender,
            phone=phone,
            email=email,
            native_state=native_state,
            native_district=native_district,
            native_language=native_language,
            preferred_language=preferred_language,
            current_kerala_district=current_kerala_district,
            current_address=current_address,
            emergency_contact_name=emergency_name,
            emergency_contact_phone=emergency_phone,
            blood_group=blood_group,
            existing_diseases=existing_diseases,
            allergies=allergies,
            current_medications=current_medications,
            previous_medical_conditions=previous_conditions,
            vaccination_status=vaccination_status,
            govt_id_type=govt_id_type,
            govt_id_number=govt_id_number
        )
        
        db.session.add(worker)
        db.session.commit()
        
        session['language'] = preferred_language
        
        log_audit_event('migrant_worker', full_name, 'Registration & Digital Health ID Generated', target_health_id=health_id, user_id=user.id)
        
        login_user(user)
        flash(f'Registration successful! Your Digital Health ID is {health_id}', 'success')
        return redirect(url_for('worker.dashboard'))
        
    return render_template('register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    log_audit_event(current_user.role, current_user.email, 'User Logout', user_id=current_user.id)
    logout_user()
    flash('You have been logged out safely.', 'info')
    return redirect(url_for('index'))


@auth_bp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        flash(f'Password reset instructions have been sent to {email} if an account exists.', 'info')
        return redirect(url_for('auth.login'))
    return render_template('login.html', forgot_mode=True)
