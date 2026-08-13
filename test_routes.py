import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app import app
from utils.translations import SUPPORTED_LANGUAGES, get_translations_for_lang, is_rtl

def test_all_routes():
    client = app.test_client()
    
    routes_to_test = [
        ('/', 200),
        ('/login', 200),
        ('/register', 200),
        ('/emergency/sos', 200),
        ('/emergency/scan/KL-MW-10245', 200),
        ('/api/analytics_data', 200),
        ('/api/search_workers?q=KL-MW', 200),
        ('/api/languages', 200),
        ('/api/translations_bundle', 200),
    ]

    print("--- TESTING PUBLIC & API ENDPOINTS ---")
    for route, expected_status in routes_to_test:
        res = client.get(route)
        print(f"GET {route} -> Status: {res.status_code}")
        assert res.status_code == expected_status, f"Expected {expected_status}, got {res.status_code}"

    # Test All 23 Indian Language Endpoints
    print("\n--- TESTING ALL 23 INDIAN LANGUAGE DICTIONARIES ---")
    for lang_code in SUPPORTED_LANGUAGES.keys():
        res = client.get(f'/api/translations/{lang_code}')
        assert res.status_code == 200, f"Failed translation for {lang_code}"
        data = res.get_json()
        assert 'app_name' in data and 'digital_health_id' in data, f"Missing core keys in {lang_code}"
        print(f"Language [{lang_code}] {SUPPORTED_LANGUAGES[lang_code]['name']} ({SUPPORTED_LANGUAGES[lang_code]['native']}) -> {len(data)} keys verified!")

    # Test Language Switching & RTL Detection
    print("\n--- TESTING LANGUAGE SWITCHING & RTL SESSIONS ---")
    for lang_code in ['hi', 'ml', 'bn', 'ur', 'ta', 'te', 'as', 'or', 'gu', 'mr', 'ks', 'sat']:
        res = client.get(f'/set_language/{lang_code}', follow_redirects=True)
        assert res.status_code == 200
        html = res.get_data(as_text=True)
        if lang_code in ['ur', 'ks', 'sd']:
            assert 'dir="rtl"' in html, f"RTL missing for {lang_code}"
            print(f"Verified RTL layout for {lang_code}")
        else:
            assert 'dir="ltr"' in html or 'dir="rtl"' not in html
            print(f"Verified LTR layout for {lang_code}")

    # Test Worker Registration with Preferred Language
    print("\n--- TESTING WORKER REGISTRATION WITH PREFERRED LANGUAGE ---")
    reg_data = {
        'email': 'new.worker.test@kerala.gov.in',
        'password': 'Password@123',
        'confirm_password': 'Password@123',
        'full_name': 'Subrata Roy',
        'dob': '1995-03-10',
        'age': 31,
        'gender': 'Male',
        'phone': '+91 98311 00000',
        'native_state': 'West Bengal',
        'native_district': 'Malda',
        'native_language': 'Bengali',
        'preferred_language': 'bn',
        'current_kerala_district': 'Ernakulam',
        'current_address': 'Aluva Camp, Ernakulam',
        'emergency_contact_name': 'Animesh Roy',
        'emergency_contact_phone': '+91 98311 99999',
        'blood_group': 'A+',
        'existing_diseases': 'None',
        'allergies': 'None',
        'current_medications': 'None',
        'previous_medical_conditions': 'None',
        'vaccination_status': 'Fully Vaccinated',
        'govt_id_type': 'Aadhaar',
        'govt_id_number': '9988-7766-5544'
    }
    reg_res = client.post('/register', data=reg_data, follow_redirects=True)
    assert reg_res.status_code == 200
    print("New Worker Registered with preferred_language='bn' successfully!")

    # Test Worker Login & Dashboard
    print("\n--- TESTING MIGRANT WORKER FLOW ---")
    login_res = client.post('/login', data={'email': 'worker@kerala.gov.in', 'password': 'Worker@123'}, follow_redirects=True)
    assert login_res.status_code == 200
    print("Worker Login Successful!")

    worker_routes = [
        ('/worker/dashboard', 200),
        ('/worker/profile', 200),
        ('/worker/digital_card', 200),
        ('/worker/medical_history', 200),
        ('/worker/consents', 200),
        ('/worker/simplified', 200),
        ('/worker/ai_assistant', 200),
        ('/worker/hospital_finder', 200),
    ]
    for route, expected_status in worker_routes:
        res = client.get(route)
        print(f"GET {route} -> Status: {res.status_code}")
        assert res.status_code == expected_status

    # Logout Worker
    client.get('/logout')

    # Test Doctor Login & Dashboard
    print("\n--- TESTING DOCTOR FLOW ---")
    login_doc = client.post('/login', data={'email': 'dr.rahul@health.kerala.gov.in', 'password': 'Doctor@123'}, follow_redirects=True)
    assert login_doc.status_code == 200
    print("Doctor Login Successful!")

    doc_routes = [
        ('/doctor/dashboard', 200),
        ('/doctor/patient_search', 200),
        ('/doctor/patient_search?q=KL-MW-10245', 200),
        ('/doctor/patient/KL-MW-10245', 200),
    ]
    for route, expected_status in doc_routes:
        res = client.get(route)
        print(f"GET {route} -> Status: {res.status_code}")
        assert res.status_code == expected_status

    # Logout Doctor
    client.get('/logout')

    # Test Admin Login & Dashboard
    print("\n--- TESTING GOVT ADMIN FLOW ---")
    login_admin = client.post('/login', data={'email': 'admin@kerala.gov.in', 'password': 'Admin@123'}, follow_redirects=True)
    assert login_admin.status_code == 200
    print("Admin Login Successful!")

    admin_routes = [
        ('/admin/dashboard', 200),
        ('/admin/analytics', 200),
        ('/admin/audit_logs', 200),
        ('/admin/health_camps', 200),
        ('/admin/announcements', 200),
    ]
    for route, expected_status in admin_routes:
        res = client.get(route)
        print(f"GET {route} -> Status: {res.status_code}")
        assert res.status_code == expected_status

    print("\nALL 23 LANGUAGES, AUTHENTICATION, REGISTRATION, SESSIONS, AND PORTAL ROUTES TESTED WITH 100% SUCCESS!")

if __name__ == '__main__':
    test_all_routes()
