from app import app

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
    ]

    print("--- TESTING PUBLIC & API ENDPOINTS ---")
    for route, expected_status in routes_to_test:
        res = client.get(route)
        print(f"GET {route} -> Status: {res.status_code}")
        assert res.status_code == expected_status, f"Expected {expected_status}, got {res.status_code}"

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

    print("\nALL ROUTES AND ENDPOINTS TESTED SUCCESSFULLY WITH 100% PASS RATE!")

if __name__ == '__main__':
    test_all_routes()
