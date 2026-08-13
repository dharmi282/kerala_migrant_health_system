from flask import Blueprint, jsonify, request
from models import db
from models.worker import WorkerProfile
from models.medical import MedicalRecord, Vaccination, HealthScreening
from models.hospital import Hospital

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/analytics_data')
def analytics_data():
    """Returns aggregated anonymized metrics for Government Dashboard Chart.js."""
    # District-wise breakdown
    districts = ['Ernakulam', 'Thiruvananthapuram', 'Kozhikode', 'Thrissur', 'Palakkad', 'Kannur', 'Kollam']
    district_counts = []
    for dist in districts:
        count = WorkerProfile.query.filter(WorkerProfile.current_kerala_district.ilike(f'%{dist}%')).count()
        district_counts.append(count)
        
    # Native State breakdown
    states = ['West Bengal', 'Bihar', 'Assam', 'Odisha', 'Uttar Pradesh', 'Other']
    state_counts = []
    for st in states:
        if st == 'Other':
            count = WorkerProfile.query.filter(~WorkerProfile.native_state.in_(states[:-1])).count()
        else:
            count = WorkerProfile.query.filter_by(native_state=st).count()
        state_counts.append(count)
        
    # Vaccination Status breakdown
    vac_full = WorkerProfile.query.filter(WorkerProfile.vaccination_status.in_(['Fully Vaccinated', 'Completed'])).count()
    vac_partial = WorkerProfile.query.filter_by(vaccination_status='Partially Vaccinated').count()
    vac_pending = WorkerProfile.query.filter_by(vaccination_status='Pending').count()
    
    # Common Health Conditions (Simulated from screening metrics)
    high_bp_count = HealthScreening.query.filter(HealthScreening.bp_systolic >= 140).count()
    high_sugar_count = HealthScreening.query.filter(HealthScreening.blood_sugar >= 180).count()
    low_hb_count = HealthScreening.query.filter(HealthScreening.hemoglobin < 11.0).count()
    normal_count = HealthScreening.query.filter(
        HealthScreening.bp_systolic < 140,
        HealthScreening.blood_sugar < 180,
        HealthScreening.hemoglobin >= 11.0
    ).count()

    return jsonify({
        'districts': {
            'labels': districts,
            'data': district_counts
        },
        'native_states': {
            'labels': states,
            'data': state_counts
        },
        'vaccination': {
            'labels': ['Fully Vaccinated', 'Partially Vaccinated', 'Pending Dose'],
            'data': [vac_full, vac_partial, vac_pending]
        },
        'screenings': {
            'labels': ['Normal Readings', 'Elevated BP', 'High Blood Sugar', 'Low Hemoglobin'],
            'data': [normal_count, high_bp_count, high_sugar_count, low_hb_count]
        }
    })


@api_bp.route('/search_workers')
def search_workers():
    query = request.args.get('q', '').strip()
    if not query or len(query) < 2:
        return jsonify([])
        
    workers = WorkerProfile.query.filter(
        (WorkerProfile.health_id.ilike(f'%{query}%')) |
        (WorkerProfile.full_name.ilike(f'%{query}%')) |
        (WorkerProfile.phone.ilike(f'%{query}%'))
    ).limit(10).all()
    
    results = []
    for w in workers:
        results.append({
            'id': w.id,
            'health_id': w.health_id,
            'full_name': w.full_name,
            'age': w.age,
            'gender': w.gender,
            'district': w.current_kerala_district,
            'blood_group': w.blood_group
        })
    return jsonify(results)


@api_bp.route('/ai_chat', methods=['POST'])
def ai_chat():
    """
    Simulated AI Health Assistant endpoint.
    Strict non-diagnostic guidelines: Explains medical terms, test preps, and dietary advice.
    """
    data = request.json or {}
    user_msg = data.get('message', '').strip().lower()
    
    if not user_msg:
        return jsonify({'reply': 'Please enter a health question.'})
        
    # Knowledge Base responses
    if 'bp' in user_msg or 'blood pressure' in user_msg:
        reply = ("**Understanding Blood Pressure (BP)**:\n\n"
                 "Normal BP is around 120/80 mmHg. A systolic reading above 140 or diastolic above 90 is considered high (Hypertension).\n\n"
                 "*Tips*: Reduce salt intake, exercise regularly, and drink plenty of water. Please visit a nearby PHC for a formal checkup.")
    elif 'sugar' in user_msg or 'diabetes' in user_msg or 'glucose' in user_msg:
        reply = ("**Understanding Blood Sugar**:\n\n"
                 "Fasting blood sugar should ideally be below 100 mg/dL. Readings above 180 mg/dL after meals indicate high glucose.\n\n"
                 "*Tips*: Limit sugary drinks, avoid refined flour, and eat high-fiber foods. Always consult your doctor for diagnostic evaluation.")
    elif 'bmi' in user_msg or 'weight' in user_msg:
        reply = ("**What is BMI (Body Mass Index)?**:\n\n"
                 "BMI measures weight relative to height:\n"
                 "• Below 18.5: Underweight\n"
                 "• 18.5 - 24.9: Healthy Normal Range\n"
                 "• 25.0 - 29.9: Overweight\n"
                 "• 30+: Obese\n\n"
                 "Maintaining a normal BMI reduces risk of heart disease and diabetes.")
    elif 'camp' in user_msg or 'checkup' in user_msg:
        reply = ("**Preparing for a Health Screening Camp**:\n\n"
                 "1. Bring your Digital Health Card / Health ID (e.g. KL-MW-XXXXX).\n"
                 "2. Fast for 8-10 hours if getting fasting blood glucose tests.\n"
                 "3. Carry any current medicines or old prescription reports.")
    elif 'vaccine' in user_msg or 'vaccination' in user_msg:
        reply = ("**Vaccination Guidance**:\n\n"
                 "Vaccinations prevent infectious diseases like Tetanus, COVID-19, and Hepatitis B. "
                 "Free vaccinations are provided at government Health Camps and Primary Health Centers across Kerala.")
    else:
        reply = (f"**Health Guidance Assistant**:\n\n"
                 f"Thank you for asking about '{user_msg}'. For best health outcomes:\n"
                 "• Keep your Digital Health Profile updated.\n"
                 "• Attend free government health screening camps.\n"
                 "• Consult a licensed doctor at a government clinic or hospital for any medical symptoms.\n\n"
                 "*Disclaimer: This assistant provides general healthcare information and cannot diagnose or prescribe treatment.*")

    return jsonify({'reply': reply})
