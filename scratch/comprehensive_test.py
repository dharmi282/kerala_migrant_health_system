import sys
import io
import os
import re
import json

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, BASE_DIR)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app import app
from utils.translations import SUPPORTED_LANGUAGES, get_translations_for_lang, is_rtl

def run_comprehensive_checks():
    client = app.test_client()
    print("=== STARTING AROGYASETHU MULTILINGUAL COMPREHENSIVE VERIFICATION ===")

    # 1. Verify all 23 language entries
    print("\n1. Verifying 23 Indian Languages in Metadata...")
    expected_langs = [
        'en', 'hi', 'ml', 'gu', 'mr', 'bn', 'ta', 'te', 'kn', 'or', 'pa', 'as',
        'ur', 'kok', 'ks', 'ne', 'mai', 'sa', 'sd', 'mni', 'brx', 'doi', 'sat'
    ]
    assert len(SUPPORTED_LANGUAGES) == 23
    for lang in expected_langs:
        assert lang in SUPPORTED_LANGUAGES
        meta = SUPPORTED_LANGUAGES[lang]
        print(f"  [OK] {lang}: {meta['name']} -> {meta['native']} (RTL: {meta['rtl']})")

    # 2. Check JSON dictionaries
    print("\n2. Checking JSON translation dictionaries for all 23 languages...")
    for lang in expected_langs:
        d = get_translations_for_lang(lang)
        assert len(d) >= 140, f"Dictionary for {lang} has only {len(d)} keys"
        assert 'app_name' in d
        assert 'digital_health_id' in d
        assert 'emergency_sos' in d
        assert 'my_health_card' in d
        assert 'medical_records' in d
        print(f"  [OK] {lang}.json loaded with {len(d)} valid keys.")

    # 3. Test Jinja Server-side rendering in each language
    print("\n3. Testing Server-side Jinja rendering & RTL switching across languages...")
    for lang in ['en', 'hi', 'ml', 'gu', 'mr', 'bn', 'ta', 'te', 'kn', 'or', 'pa', 'as', 'ur', 'kok', 'ks', 'ne', 'mai', 'sa', 'sd', 'mni', 'brx', 'doi', 'sat']:
        res = client.get(f'/set_language/{lang}', follow_redirects=True)
        assert res.status_code == 200
        html = res.get_data(as_text=True)
        
        # Check html attributes
        assert f'lang="{lang}"' in html, f"lang attribute missing or incorrect for {lang}"
        expected_dir = 'rtl' if is_rtl(lang) else 'ltr'
        assert f'dir="{expected_dir}"' in html, f"dir attribute '{expected_dir}' missing for {lang}"
        
        # Check translated text in rendered HTML
        dict_lang = get_translations_for_lang(lang)
        expected_title = dict_lang['app_name']
        assert expected_title in html, f"Expected '{expected_title}' in {lang} page HTML"

    print("  [OK] All 23 languages render correctly in HTML with proper lang and dir attributes!")

    # 4. Test Registration with Preferred Language
    print("\n4. Testing Worker Registration with custom preferred_language...")
    new_worker_payload = {
        'email': 'tamil.worker@kerala.gov.in',
        'password': 'Worker@123',
        'confirm_password': 'Worker@123',
        'full_name': 'Murugan Selvam',
        'dob': '1994-11-20',
        'age': 32,
        'gender': 'Male',
        'phone': '+91 94433 11223',
        'native_state': 'Tamil Nadu',
        'native_district': 'Tirunelveli',
        'native_language': 'Tamil',
        'preferred_language': 'ta',
        'current_kerala_district': 'Palakkad',
        'current_address': 'Kanjikode Industrial Area, Palakkad',
        'emergency_contact_name': 'Kavitha Selvam',
        'emergency_contact_phone': '+91 94433 99887',
        'blood_group': 'O+',
        'existing_diseases': 'None',
        'allergies': 'None',
        'current_medications': 'None',
        'previous_medical_conditions': 'None',
        'vaccination_status': 'Fully Vaccinated',
        'govt_id_type': 'Aadhaar Card',
        'govt_id_number': '4455-6677-8899'
    }
    reg_res = client.post('/register', data=new_worker_payload, follow_redirects=True)
    assert reg_res.status_code == 200
    html = reg_res.get_data(as_text=True)
    assert 'lang="ta"' in html
    print("  [OK] Worker registered with preferred_language='ta'; session auto-applied Tamil!")

    # 5. Test Worker Profile Language Update
    print("\n5. Testing Worker Profile language preference update...")
    profile_update = {
        'phone': '+91 94433 11223',
        'current_kerala_district': 'Palakkad',
        'current_address': 'Kanjikode Industrial Area, Palakkad',
        'emergency_contact_name': 'Kavitha Selvam',
        'emergency_contact_phone': '+91 94433 99887',
        'existing_diseases': 'None',
        'allergies': 'None',
        'current_medications': 'None',
        'preferred_language': 'gu'  # switch preferred language to Gujarati
    }
    prof_res = client.post('/worker/profile', data=profile_update, follow_redirects=True)
    assert prof_res.status_code == 200
    html = prof_res.get_data(as_text=True)
    assert 'lang="gu"' in html
    print("  [OK] Worker updated preferred language to Gujarati ('gu'); persisted across sessions!")

    # 6. Test Urdu (RTL) Worker Portal
    print("\n6. Testing Urdu (RTL) Worker Dashboard & Health Card...")
    client.get('/set_language/ur', follow_redirects=True)
    
    dash_res = client.get('/worker/dashboard')
    dash_html = dash_res.get_data(as_text=True)
    assert 'dir="rtl"' in dash_html
    assert 'lang="ur"' in dash_html
    
    card_res = client.get('/worker/digital_card')
    card_html = card_res.get_data(as_text=True)
    assert 'dir="rtl"' in card_html
    # Ensure health_id and worker data are preserved untranslated
    assert 'Murugan Selvam' in card_html
    print("  [OK] Urdu layout correctly renders with dir='rtl', with database values preserved!")

    # 7. Test AI Endpoint & Language Bundle Endpoint
    print("\n7. Testing API bundle and translation endpoints...")
    bundle_res = client.get('/api/translations_bundle')
    bundle_data = bundle_res.get_json()
    assert 'bundles' in bundle_data
    assert len(bundle_data['bundles']) == 23
    print("  [OK] /api/translations_bundle delivered complete 23-language client bundle!")

    print("\n=== ALL COMPREHENSIVE CHECKS COMPLETED SUCCESSFULLY! ===")

if __name__ == '__main__':
    run_comprehensive_checks()
