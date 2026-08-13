import os
from datetime import datetime
from app import app
from models import db
from models.user import User
from models.worker import WorkerProfile
from models.doctor import DoctorProfile
from models.medical import MedicalRecord, PrescriptionItem, Vaccination, HealthScreening, MedicalDocument
from models.consent import Consent
from models.hospital import Hospital
from models.health_camp import HealthCamp, CampRegistration
from models.announcement import Announcement
from models.audit import AuditLog

def seed_database():
    with app.app_context():
        print("Clearing existing tables and creating schema...")
        db.drop_all()
        db.create_all()

        print("Seeding Government Admin Account...")
        admin_user = User(email='admin@kerala.gov.in', role='admin')
        admin_user.set_password('Admin@123')
        db.session.add(admin_user)

        print("Seeding Doctors...")
        doctors_data = [
            {
                'email': 'dr.rahul@health.kerala.gov.in',
                'password': 'Doctor@123',
                'name': 'Rahul Sharma',
                'license': 'KMC-48201',
                'spec': 'General Medicine & Infectious Diseases',
                'hospital': 'Government General Hospital, Ernakulam',
                'district': 'Ernakulam',
                'phone': '+91 94471 23456'
            },
            {
                'email': 'dr.anjali@health.kerala.gov.in',
                'password': 'Doctor@123',
                'name': 'Anjali Nair',
                'license': 'KMC-52109',
                'spec': 'Pulmonology & Occupational Health',
                'hospital': 'Government Medical College, Thiruvananthapuram',
                'district': 'Thiruvananthapuram',
                'phone': '+91 94472 34567'
            },
            {
                'email': 'dr.sidharth@health.kerala.gov.in',
                'password': 'Doctor@123',
                'name': 'Sidharth Menon',
                'license': 'KMC-61023',
                'spec': 'Community Medicine & Screening',
                'hospital': 'General Hospital, Kozhikode',
                'district': 'Kozhikode',
                'phone': '+91 94473 45678'
            },
            {
                'email': 'dr.priya@health.kerala.gov.in',
                'password': 'Doctor@123',
                'name': 'Priya Das',
                'license': 'KMC-39182',
                'spec': 'Dermatology & Allergy Specialist',
                'hospital': 'District Hospital, Thrissur',
                'district': 'Thrissur',
                'phone': '+91 94474 56789'
            },
            {
                'email': 'dr.subhash@health.kerala.gov.in',
                'password': 'Doctor@123',
                'name': 'Subhash Roy',
                'license': 'KMC-74910',
                'spec': 'Trauma & Emergency Care',
                'hospital': 'Taluk Headquarters Hospital, Perumbavoor',
                'district': 'Ernakulam',
                'phone': '+91 94475 67890'
            }
        ]

        doctors_objs = []
        for d in doctors_data:
            u = User(email=d['email'], role='doctor')
            u.set_password(d['password'])
            db.session.add(u)
            db.session.flush()
            
            doc = DoctorProfile(
                user_id=u.id,
                full_name=d['name'],
                license_number=d['license'],
                specialization=d['spec'],
                hospital_name=d['hospital'],
                district=d['district'],
                phone=d['phone']
            )
            db.session.add(doc)
            doctors_objs.append(doc)

        print("Seeding Hospitals & Healthcare Facilities...")
        hospitals_data = [
            {
                'name': 'Government General Hospital, Ernakulam',
                'district': 'Ernakulam',
                'address': 'Hospital Road, Ernakulam South, Kochi, Kerala 682011',
                'phone': '0484-2360051',
                'type': 'Government Hospital',
                'emergency': True,
                'hours': '24/7 Emergency & ICU',
                'lat': 9.9701,
                'lng': 76.2804,
                'spec': 'General Medicine, Surgery, Trauma, Pulmonology'
            },
            {
                'name': 'Taluk Headquarters Hospital, Perumbavoor',
                'district': 'Ernakulam',
                'address': 'AM Road, Perumbavoor, Ernakulam 683542',
                'phone': '0484-2523265',
                'type': 'Primary Health Center / Taluk',
                'emergency': True,
                'hours': '24/7 Casualty Available',
                'lat': 10.1147,
                'lng': 76.4789,
                'spec': 'General OPD, Migrant Health Screening Unit, Vaccination'
            },
            {
                'name': 'Government Medical College, Thiruvananthapuram',
                'district': 'Thiruvananthapuram',
                'address': 'Medical College PO, Thiruvananthapuram 695011',
                'phone': '0471-2528300',
                'type': 'Government Super Specialty Hospital',
                'emergency': True,
                'hours': '24 Hours Emergency & Trauma Care',
                'lat': 8.5241,
                'lng': 76.9366,
                'spec': 'All Specialties, Cardiology, Pulmonology, Dermatology'
            },
            {
                'name': 'General Hospital, Kozhikode',
                'district': 'Kozhikode',
                'address': 'Beach Road, Kozhikode, Kerala 673001',
                'phone': '0495-2365360',
                'type': 'Government Hospital',
                'emergency': True,
                'hours': '24/7 Casualty',
                'lat': 11.2588,
                'lng': 75.7804,
                'spec': 'General Medicine, Orthopedics, Infectious Disease Wing'
            },
            {
                'name': 'District Hospital, Thrissur',
                'district': 'Thrissur',
                'address': 'Palakkad Road, Round East, Thrissur 680001',
                'phone': '0487-2422000',
                'type': 'Government Hospital',
                'emergency': True,
                'hours': '24 Hours OPD & Casualty',
                'lat': 10.5276,
                'lng': 76.2144,
                'spec': 'General Medicine, Skin Care, Vaccination Center'
            }
        ]
        for h in hospitals_data:
            hosp = Hospital(
                name=h['name'],
                district=h['district'],
                address=h['address'],
                phone=h['phone'],
                facility_type=h['type'],
                emergency_available=h['emergency'],
                opening_hours=h['hours'],
                latitude=h['lat'],
                longitude=h['lng'],
                specialties=h['spec']
            )
            db.session.add(hosp)

        print("Seeding 10 Migrant Workers across Kerala...")
        workers_data = [
            {
                'email': 'worker@kerala.gov.in', # Main demo login worker
                'password': 'Worker@123',
                'health_id': 'KL-MW-10245',
                'name': 'Rajesh Kumar Mondal',
                'dob': '1996-04-12',
                'age': 30,
                'gender': 'Male',
                'phone': '+91 98312 45678',
                'native_state': 'West Bengal',
                'native_district': 'Murshidabad',
                'native_lang': 'Bengali',
                'kerala_dist': 'Ernakulam',
                'address': 'Koyas Labour Camp, Perumbavoor, Ernakulam',
                'emerg_name': 'Subhash Mondal (Brother)',
                'emerg_phone': '+91 98312 99887',
                'blood': 'B+',
                'diseases': 'Mild Asthma',
                'allergies': 'Penicillin Allergy',
                'meds': 'Salbutamol Inhaler (as needed)',
                'prev_cond': 'Bronchitis in 2024',
                'vaccine_status': 'Partially Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '7890-1234-5678'
            },
            {
                'email': 'amit.mahto@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10246',
                'name': 'Amit Mahto',
                'dob': '1998-08-20',
                'age': 28,
                'gender': 'Male',
                'phone': '+91 97321 88990',
                'native_state': 'Bihar',
                'native_district': 'Katihar',
                'native_lang': 'Hindi',
                'kerala_dist': 'Ernakulam',
                'address': 'Plywood Factory Quarter, Perumbavoor',
                'emerg_name': 'Ramesh Mahto (Father)',
                'emerg_phone': '+91 97321 00112',
                'blood': 'O+',
                'diseases': 'Hypertension (High BP)',
                'allergies': 'None',
                'meds': 'Amlodipine 5mg (Daily morning)',
                'prev_cond': 'None',
                'vaccine_status': 'Fully Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '4567-8901-2345'
            },
            {
                'email': 'bikas.gogoi@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10247',
                'name': 'Bikas Gogoi',
                'dob': '1995-11-05',
                'age': 31,
                'gender': 'Male',
                'phone': '+91 94350 11223',
                'native_state': 'Assam',
                'native_district': 'Tinsukia',
                'native_lang': 'Assamese',
                'kerala_dist': 'Kozhikode',
                'address': 'Construction Site Colony, West Hill, Kozhikode',
                'emerg_name': 'Jitu Gogoi (Cousin)',
                'emerg_phone': '+91 94350 44556',
                'blood': 'A+',
                'diseases': 'None',
                'allergies': 'Dust & Cement Dust',
                'meds': 'Cetirizine 10mg',
                'prev_cond': 'Skin rash in 2025',
                'vaccine_status': 'Fully Vaccinated',
                'govt_id_type': 'Labour Registration Card',
                'govt_id': 'AS-LBR-88901'
            },
            {
                'email': 'sanjay.yadav@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10248',
                'name': 'Sanjay Yadav',
                'dob': '2001-02-14',
                'age': 25,
                'gender': 'Male',
                'phone': '+91 91234 56780',
                'native_state': 'Uttar Pradesh',
                'native_district': 'Gorakhpur',
                'native_lang': 'Hindi',
                'kerala_dist': 'Thiruvananthapuram',
                'address': 'Vizhinjam Port Worker Barracks, Thiruvananthapuram',
                'emerg_name': 'Vijay Yadav (Brother)',
                'emerg_phone': '+91 91234 88776',
                'blood': 'AB+',
                'diseases': 'Type 2 Diabetes',
                'allergies': 'None',
                'meds': 'Metformin 500mg (After lunch)',
                'prev_cond': 'Fever & Dehydration',
                'vaccine_status': 'Partially Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '1122-3344-5566'
            },
            {
                'email': 'manoj.patra@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10249',
                'name': 'Manoj Patra',
                'dob': '1992-09-30',
                'age': 34,
                'gender': 'Male',
                'phone': '+91 99370 65432',
                'native_state': 'Odisha',
                'native_district': 'Ganjam',
                'native_lang': 'Odia',
                'kerala_dist': 'Thrissur',
                'address': 'Textile Mill Staff Colony, Kuttanellur, Thrissur',
                'emerg_name': 'Sunita Patra (Wife)',
                'emerg_phone': '+91 99370 12345',
                'blood': 'O-',
                'diseases': 'None',
                'allergies': 'Sulfa Drugs',
                'meds': 'None',
                'prev_cond': 'None',
                'vaccine_status': 'Fully Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '9988-7766-5544'
            },
            {
                'email': 'sunita.devi@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10250',
                'name': 'Sunita Devi',
                'dob': '1997-06-18',
                'age': 29,
                'gender': 'Female',
                'phone': '+91 98011 22334',
                'native_state': 'Bihar',
                'native_district': 'Darbhanga',
                'native_lang': 'Hindi',
                'kerala_dist': 'Palakkad',
                'address': 'Brick Kiln Quarter, Kanjikode, Palakkad',
                'emerg_name': 'Deepak Sharma (Husband)',
                'emerg_phone': '+91 98011 55667',
                'blood': 'A-',
                'diseases': 'Mild Anemia',
                'allergies': 'None',
                'meds': 'Iron & Folic Acid Tablets',
                'prev_cond': 'Underweight',
                'vaccine_status': 'Pending',
                'govt_id_type': 'Voter ID',
                'govt_id': 'BR-VTR-99012'
            },
            {
                'email': 'tapan.dutta@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10251',
                'name': 'Tapan Dutta',
                'dob': '1999-01-25',
                'age': 27,
                'gender': 'Male',
                'phone': '+91 98300 77889',
                'native_state': 'West Bengal',
                'native_district': 'Nadia',
                'native_lang': 'Bengali',
                'kerala_dist': 'Ernakulam',
                'address': 'Kaloor Catering Workers Room, Ernakulam',
                'emerg_name': 'Gopal Dutta (Brother)',
                'emerg_phone': '+91 98300 11223',
                'blood': 'B-',
                'diseases': 'Gastritis',
                'allergies': 'None',
                'meds': 'Pantoprazole 40mg',
                'prev_cond': 'Acid Reflux',
                'vaccine_status': 'Fully Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '3344-5566-7788'
            },
            {
                'email': 'rahim.sk@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10252',
                'name': 'Rahim Sheikh',
                'dob': '1994-07-10',
                'age': 32,
                'gender': 'Male',
                'phone': '+91 97355 44332',
                'native_state': 'West Bengal',
                'native_district': 'Birbhum',
                'native_lang': 'Bengali',
                'kerala_dist': 'Kozhikode',
                'address': 'Timber Yard Camp, Feroke, Kozhikode',
                'emerg_name': 'Khadija Sheikh (Wife)',
                'emerg_phone': '+91 97355 11998',
                'blood': 'O+',
                'diseases': 'None',
                'allergies': 'None',
                'meds': 'None',
                'prev_cond': 'Tetanus Shot in 2025',
                'vaccine_status': 'Fully Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '5566-7788-9900'
            },
            {
                'email': 'dilip.karoa@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10253',
                'name': 'Dilip Karoa',
                'dob': '2002-03-05',
                'age': 24,
                'gender': 'Male',
                'phone': '+91 94361 88776',
                'native_state': 'Assam',
                'native_district': 'Dibrugarh',
                'native_lang': 'Assamese',
                'kerala_dist': 'Kannur',
                'address': 'Tea Plantation Worker Staff Room, Iritty, Kannur',
                'emerg_name': 'Mohesh Karoa (Father)',
                'emerg_phone': '+91 94361 22334',
                'blood': 'A+',
                'diseases': 'None',
                'allergies': 'None',
                'meds': 'None',
                'prev_cond': 'None',
                'vaccine_status': 'Partially Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '8877-6655-4433'
            },
            {
                'email': 'pankaj.shaw@gmail.com',
                'password': 'Worker@123',
                'health_id': 'KL-MW-10254',
                'name': 'Pankaj Shaw',
                'dob': '1991-12-12',
                'age': 35,
                'gender': 'Male',
                'phone': '+91 98322 00112',
                'native_state': 'West Bengal',
                'native_district': 'Howrah',
                'native_lang': 'Bengali',
                'kerala_dist': 'Kollam',
                'address': 'Cashew Factory Labor Quarters, Kollam',
                'emerg_name': 'Anita Shaw (Wife)',
                'emerg_phone': '+91 98322 33445',
                'blood': 'AB-',
                'diseases': 'Hypertension',
                'allergies': 'Aspirin',
                'meds': 'Telmisartan 40mg',
                'prev_cond': 'High BP',
                'vaccine_status': 'Fully Vaccinated',
                'govt_id_type': 'Aadhaar Card',
                'govt_id': '1234-9988-7766'
            }
        ]

        worker_objs = []
        for w in workers_data:
            u = User(email=w['email'], role='migrant_worker')
            u.set_password(w['password'])
            db.session.add(u)
            db.session.flush()
            
            lang_map = {
                'Bengali': 'bn',
                'Hindi': 'hi',
                'Assamese': 'as',
                'Odia': 'or',
                'Malayalam': 'ml',
                'Tamil': 'ta',
                'Telugu': 'te',
                'Gujarati': 'gu',
                'Marathi': 'mr',
                'Punjabi': 'pa',
                'Urdu': 'ur'
            }
            pref_lang = w.get('preferred_lang', lang_map.get(w['native_lang'], 'en'))
            
            profile = WorkerProfile(
                user_id=u.id,
                health_id=w['health_id'],
                full_name=w['name'],
                dob=w['dob'],
                age=w['age'],
                gender=w['gender'],
                phone=w['phone'],
                email=w['email'],
                native_state=w['native_state'],
                native_district=w['native_district'],
                native_language=w['native_lang'],
                preferred_language=pref_lang,
                current_kerala_district=w['kerala_dist'],
                current_address=w['address'],
                emergency_contact_name=w['emerg_name'],
                emergency_contact_phone=w['emerg_phone'],
                blood_group=w['blood'],
                existing_diseases=w['diseases'],
                allergies=w['allergies'],
                current_medications=w['meds'],
                previous_medical_conditions=w['prev_cond'],
                vaccination_status=w['vaccine_status'],
                govt_id_type=w['govt_id_type'],
                govt_id_number=w['govt_id'],
                last_checkup_date='2026-08-01',
                health_status_summary='Stable / Routine Follow-up'
            )
            db.session.add(profile)
            worker_objs.append(profile)

        db.session.flush()

        print("Seeding Consultation Medical Records & Prescriptions for Workers...")
        # Record 1 for Rajesh Mondal
        r1 = MedicalRecord(
            worker_id=worker_objs[0].id,
            doctor_id=doctors_objs[0].id,
            visit_date='2026-08-02',
            hospital_name='Government General Hospital, Ernakulam',
            doctor_name='Dr. Rahul Sharma',
            symptoms='Shortness of breath, dry cough, wheezing after dust exposure at work site.',
            diagnosis='Mild Exacerbation of Bronchial Asthma',
            tests_performed='Spirometry / Peak Flow Meter test, Chest X-Ray',
            test_results='Lungs clear, mild airway hyperresponsiveness.',
            prescription_summary='Salbutamol Inhaler (2 puffs twice daily), Montelukast 10mg (at bedtime for 14 days).',
            doctor_notes='Advised worker to wear N95 dust mask at plywood factory site and avoid smoke.',
            follow_up_date='2026-08-25'
        )
        db.session.add(r1)
        db.session.flush()

        p1 = PrescriptionItem(
            record_id=r1.id,
            worker_id=worker_objs[0].id,
            medicine_name='Salbutamol Inhaler 100mcg',
            dosage='2 Puffs',
            frequency='Twice Daily (Morning & Evening)',
            schedule_times='08:00 AM, 08:00 PM',
            start_date='2026-08-02',
            end_date='2026-08-30',
            is_active=True
        )
        p2 = PrescriptionItem(
            record_id=r1.id,
            worker_id=worker_objs[0].id,
            medicine_name='Montelukast 10mg',
            dosage='1 Tablet',
            frequency='Once Daily (Bedtime)',
            schedule_times='09:30 PM',
            start_date='2026-08-02',
            end_date='2026-08-20',
            is_active=True
        )
        db.session.add_all([p1, p2])

        # Record for Amit Mahto
        r2 = MedicalRecord(
            worker_id=worker_objs[1].id,
            doctor_id=doctors_objs[4].id,
            visit_date='2026-07-28',
            hospital_name='Taluk Headquarters Hospital, Perumbavoor',
            doctor_name='Dr. Subhash Roy',
            symptoms='Occasional morning headache, fatigue, elevated BP during routine camp checkup.',
            diagnosis='Essential Stage 1 Hypertension',
            tests_performed='ECG, Renal Function Panel, Blood Glucose',
            test_results='ECG Normal, Creatinine 0.9 mg/dL, Fasting Sugar 94 mg/dL',
            prescription_summary='Tab Amlodipine 5mg once daily.',
            doctor_notes='Low sodium diet advised. Recheck BP in 3 weeks.',
            follow_up_date='2026-08-20'
        )
        db.session.add(r2)

        print("Seeding Health Screenings...")
        s1 = HealthScreening(
            worker_id=worker_objs[0].id,
            doctor_id=doctors_objs[0].id,
            height_cm=168.0,
            weight_kg=65.0,
            bmi=23.0,
            bp_systolic=122,
            bp_diastolic=80,
            blood_sugar=98.0,
            temperature=98.4,
            hemoglobin=14.2,
            screening_date='2026-08-01',
            screening_location='Ernakulam Migrant Worker Camp Unit',
            observations='Overall stable. Asthmatic wheeze resolved after inhaler therapy.'
        )
        s2 = HealthScreening(
            worker_id=worker_objs[1].id,
            doctor_id=doctors_objs[4].id,
            height_cm=172.0,
            weight_kg=78.0,
            bmi=26.4,
            bp_systolic=148,
            bp_diastolic=92,
            blood_sugar=112.0,
            temperature=98.6,
            hemoglobin=13.8,
            screening_date='2026-07-28',
            screening_location='Perumbavoor Health Camp',
            observations='Elevated Blood Pressure (148/92 mmHg). Overweight BMI (26.4).'
        )
        s3 = HealthScreening(
            worker_id=worker_objs[3].id,
            doctor_id=doctors_objs[1].id,
            height_cm=175.0,
            weight_kg=82.0,
            bmi=26.8,
            bp_systolic=130,
            bp_diastolic=84,
            blood_sugar=192.0,
            temperature=98.6,
            hemoglobin=14.0,
            screening_date='2026-08-05',
            screening_location='Vizhinjam Port Medical Screening Camp',
            observations='High Blood Glucose (192 mg/dL). Fasting blood sugar recheck advised.'
        )
        db.session.add_all([s1, s2, s3])

        print("Seeding Vaccinations...")
        v1 = Vaccination(
            worker_id=worker_objs[0].id,
            vaccine_name='Tetanus Toxoid (TT)',
            dose_number='Booster Dose',
            date_administered='2025-10-15',
            next_dose_date='2028-10-15',
            vaccination_center='Taluk Hospital Perumbavoor',
            status='Completed'
        )
        v2 = Vaccination(
            worker_id=worker_objs[0].id,
            vaccine_name='COVID-19 (Covishield)',
            dose_number='Dose 2',
            date_administered='2024-03-20',
            next_dose_date='2026-09-01',
            vaccination_center='Ernakulam GH Vaccination Hub',
            status='Due Soon'
        )
        v3 = Vaccination(
            worker_id=worker_objs[1].id,
            vaccine_name='Hepatitis B',
            dose_number='Dose 3 (Final)',
            date_administered='2026-01-10',
            next_dose_date='Completed',
            vaccination_center='Perumbavoor PHC',
            status='Completed'
        )
        db.session.add_all([v1, v2, v3])

        print("Seeding Medical Documents...")
        doc1 = MedicalDocument(
            worker_id=worker_objs[0].id,
            file_name='Chest_XRay_Report_Aug2026.pdf',
            file_path='/static/uploads/demo_xray.pdf',
            document_type='X-Ray Report',
            file_size_kb=420,
            uploaded_by='Dr. Rahul Sharma',
            upload_date='2026-08-02'
        )
        doc2 = MedicalDocument(
            worker_id=worker_objs[0].id,
            file_name='Spirometry_Pulmonary_Report.pdf',
            file_path='/static/uploads/demo_spirometry.pdf',
            document_type='Blood / Diagnostic Report',
            file_size_kb=310,
            uploaded_by='Rajesh Kumar Mondal',
            upload_date='2026-08-05'
        )
        db.session.add_all([doc1, doc2])

        print("Seeding Consents...")
        c1 = Consent(
            doctor_id=doctors_objs[0].id,
            worker_id=worker_objs[0].id,
            hospital_name='Government General Hospital, Ernakulam',
            doctor_name='Dr. Rahul Sharma',
            requested_at='2026-08-02 09:15',
            access_duration='24 hours',
            access_type='Full Medical Records & Diagnostics',
            status='approved',
            granted_at='2026-08-02 09:20',
            expires_at='24 Hours from Grant'
        )
        c2 = Consent(
            doctor_id=doctors_objs[1].id,
            worker_id=worker_objs[3].id,
            hospital_name='Government Medical College, Thiruvananthapuram',
            doctor_name='Dr. Anjali Nair',
            requested_at='2026-08-10 11:30',
            access_duration='24 hours',
            access_type='Full Medical Records & Prescriptions',
            status='pending'
        )
        db.session.add_all([c1, c2])

        print("Seeding Health Camps...")
        camp1 = HealthCamp(
            title='MEGA FREE MIGRANT HEALTH SCREENING CAMP - ERNAKULAM',
            location='Perumbavoor Municipal Community Hall, Ernakulam',
            district='Ernakulam',
            camp_date='2026-08-30',
            camp_time='08:30 AM - 04:30 PM',
            available_services='Free Blood Pressure Check, Diabetes Blood Test, Hemoglobin Test, Asthma Screening, COVID Booster Vaccination, General Doctor Consultation',
            description='Joint initiative by Department of Labour & Skills Kerala and National Health Mission to provide free comprehensive health identity & screening to all migrant workers.',
            organizer='National Health Mission & Ernakulam District Collectorate',
            status='Upcoming'
        )
        camp2 = HealthCamp(
            title='VIZHINJAM PORT WORKERS HEALTH & VACCINATION DRIVE',
            location='Port Health Facility Centre, Vizhinjam, Thiruvananthapuram',
            district='Thiruvananthapuram',
            camp_date='2026-09-05',
            camp_time='09:00 AM - 03:00 PM',
            available_services='Cardiovascular Screening, BP Check, Tetanus & Hepatitis Vaccination, Eye Checkup',
            description='Specialized health camp for port and maritime construction migrant workers in Thiruvananthapuram district.',
            organizer='Government Medical College & Labour Department',
            status='Upcoming'
        )
        db.session.add_all([camp1, camp2])
        db.session.flush()

        cr1 = CampRegistration(camp_id=camp1.id, worker_id=worker_objs[0].id)
        cr2 = CampRegistration(camp_id=camp1.id, worker_id=worker_objs[1].id)
        db.session.add_all([cr1, cr2])

        print("Seeding Government Announcements...")
        a1 = Announcement(
            title='Free Health Screening Camp in Perumbavoor on 30 August 2026',
            content='All migrant workers in Ernakulam district are invited to attend the Mega Health Screening Camp at Perumbavoor Community Hall. Free blood tests, digital health cards, and doctor consultations will be provided.',
            target_district='Ernakulam',
            priority='High',
            created_by='Directorate of Health Services, Kerala'
        )
        a2 = Announcement(
            title='Mandatory Digital Health Identity Registration for Labour Camp Workers',
            content='Under the Kerala Migrant Health Protection Initiative (ArogyaSethu), contractors and employers must ensure all migrant workers register for their unique Digital Health ID (KL-MW-XXXXX).',
            target_district='All Districts',
            priority='Normal',
            created_by='Department of Labour & Skills, Kerala'
        )
        a3 = Announcement(
            title='24/7 Multilingual Healthcare Helpline Active (Bengali, Hindi, Odia, Assamese)',
            content='Migrant workers seeking emergency healthcare assistance or doctor appointment guidance can call 1056 / 0471-2525300.',
            target_district='All Districts',
            priority='Normal',
            created_by='National Health Mission Kerala'
        )
        db.session.add_all([a1, a2, a3])

        print("Seeding Audit Log Entries...")
        audits = [
            AuditLog(
                user_role='migrant_worker',
                user_name='Rajesh Kumar Mondal',
                action='Worker Self-Registration & Health ID Generation',
                target_health_id='KL-MW-10245',
                details='Generated digital health identity KL-MW-10245.'
            ),
            AuditLog(
                user_role='doctor',
                user_name='Dr. Rahul Sharma',
                action='Requested Consent Access',
                target_health_id='KL-MW-10245',
                details='Requested 24-hour access to full medical history.'
            ),
            AuditLog(
                user_role='migrant_worker',
                user_name='Rajesh Kumar Mondal',
                action='Granted Access Consent to Dr. Rahul Sharma',
                target_health_id='KL-MW-10245',
                details='Approved 24-hour medical record viewing consent.'
            ),
            AuditLog(
                user_role='doctor',
                user_name='Dr. Rahul Sharma',
                action='Added Medical Consultation Record',
                target_health_id='KL-MW-10245',
                details='Recorded Bronchial Asthma consultation and prescribed Salbutamol.'
            ),
            AuditLog(
                user_role='emergency_responder',
                user_name='First Responder (108 Ambulance)',
                action='Emergency QR Health Card Scanned',
                target_health_id='KL-MW-10245',
                details='Accessed minimal emergency card showing blood group B+ and Penicillin allergy.'
            )
        ]
        db.session.add_all(audits)

        db.session.commit()
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
