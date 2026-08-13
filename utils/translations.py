import os
import json
from flask import session, request
from flask_login import current_user

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
TRANSLATIONS_DIR = os.path.join(BASE_DIR, 'translations')

# Supported Indian Languages Metadata
SUPPORTED_LANGUAGES = {
    'en': {'code': 'en', 'name': 'English', 'native': 'English', 'rtl': False, 'font': 'sans-serif'},
    'hi': {'code': 'hi', 'name': 'Hindi', 'native': 'हिन्दी', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'ml': {'code': 'ml', 'name': 'Malayalam', 'native': 'മലയാളം', 'rtl': False, 'font': '"Noto Sans Malayalam", sans-serif'},
    'gu': {'code': 'gu', 'name': 'Gujarati', 'native': 'ગુજરાતી', 'rtl': False, 'font': '"Noto Sans Gujarati", sans-serif'},
    'mr': {'code': 'mr', 'name': 'Marathi', 'native': 'मराठी', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'bn': {'code': 'bn', 'name': 'Bengali', 'native': 'বাংলা', 'rtl': False, 'font': '"Noto Sans Bengali", sans-serif'},
    'ta': {'code': 'ta', 'name': 'Tamil', 'native': 'தமிழ்', 'rtl': False, 'font': '"Noto Sans Tamil", sans-serif'},
    'te': {'code': 'te', 'name': 'Telugu', 'native': 'తెలుగు', 'rtl': False, 'font': '"Noto Sans Telugu", sans-serif'},
    'kn': {'code': 'kn', 'name': 'Kannada', 'native': 'ಕನ್ನಡ', 'rtl': False, 'font': '"Noto Sans Kannada", sans-serif'},
    'or': {'code': 'or', 'name': 'Odia', 'native': 'ଓଡ଼ିଆ', 'rtl': False, 'font': '"Noto Sans Oriya", sans-serif'},
    'pa': {'code': 'pa', 'name': 'Punjabi', 'native': 'ਪੰਜਾਬੀ', 'rtl': False, 'font': '"Noto Sans Gurmukhi", sans-serif'},
    'as': {'code': 'as', 'name': 'Assamese', 'native': 'অসমীয়া', 'rtl': False, 'font': '"Noto Sans Bengali", sans-serif'},
    'ur': {'code': 'ur', 'name': 'Urdu', 'native': 'اردو', 'rtl': True, 'font': '"Noto Nastaliq Urdu", "Noto Sans Arabic", sans-serif'},
    'kok': {'code': 'kok', 'name': 'Konkani', 'native': 'कोंकणी', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'ks': {'code': 'ks', 'name': 'Kashmiri', 'native': 'کٲشُر / कश्मीरी', 'rtl': True, 'font': '"Noto Sans Arabic", "Noto Sans Devanagari", sans-serif'},
    'ne': {'code': 'ne', 'name': 'Nepali', 'native': 'नेपाली', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'mai': {'code': 'mai', 'name': 'Maithili', 'native': 'मैथिली', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'sa': {'code': 'sa', 'name': 'Sanskrit', 'native': 'संस्कृतम्', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'sd': {'code': 'sd', 'name': 'Sindhi', 'native': 'سنڌي / सिन्धी', 'rtl': True, 'font': '"Noto Sans Arabic", "Noto Sans Devanagari", sans-serif'},
    'mni': {'code': 'mni', 'name': 'Manipuri', 'native': 'মৈতৈলোন্ / মণিপুরী', 'rtl': False, 'font': '"Noto Sans Bengali", "Noto Sans Meetei Mayek", sans-serif'},
    'brx': {'code': 'brx', 'name': 'Bodo', 'native': 'बड़ो', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'doi': {'code': 'doi', 'name': 'Dogri', 'native': 'डोगरी', 'rtl': False, 'font': '"Noto Sans Devanagari", sans-serif'},
    'sat': {'code': 'sat', 'name': 'Santali', 'native': 'ᱥᱟᱱᱛᱟᱲᱤ', 'rtl': False, 'font': '"Noto Sans Ol Chiki", sans-serif'},
}

_TRANSLATIONS_CACHE = {}

def load_translations():
    """Loads all JSON translation files into memory."""
    global _TRANSLATIONS_CACHE
    cache = {}
    if not os.path.exists(TRANSLATIONS_DIR):
        os.makedirs(TRANSLATIONS_DIR, exist_ok=True)
        
    for code in SUPPORTED_LANGUAGES.keys():
        filepath = os.path.join(TRANSLATIONS_DIR, f"{code}.json")
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    cache[code] = json.load(f)
            except Exception as e:
                print(f"Error loading translation for {code}: {e}")
                cache[code] = {}
        else:
            cache[code] = {}
            
    # Ensure English fallback
    en_dict = cache.get('en', {})
    for code, trans in cache.items():
        if code != 'en':
            for k, v in en_dict.items():
                if k not in trans:
                    trans[k] = v
                    
    _TRANSLATIONS_CACHE = cache
    return _TRANSLATIONS_CACHE

def get_translations_for_lang(lang_code):
    """Returns the translation dictionary for a specific language code."""
    if not _TRANSLATIONS_CACHE:
        load_translations()
    return _TRANSLATIONS_CACHE.get(lang_code) or _TRANSLATIONS_CACHE.get('en', {})

def get_all_translations():
    """Returns all loaded translations."""
    if not _TRANSLATIONS_CACHE:
        load_translations()
    return _TRANSLATIONS_CACHE

def get_current_language():
    """Detects active language from session, worker preference, or defaults to 'en'."""
    try:
        if 'language' in session and session['language'] in SUPPORTED_LANGUAGES:
            return session['language']
            
        if current_user and current_user.is_authenticated:
            if hasattr(current_user, 'worker_profile') and current_user.worker_profile:
                pref = getattr(current_user.worker_profile, 'preferred_language', None)
                if pref and pref in SUPPORTED_LANGUAGES:
                    session['language'] = pref
                    return pref
    except Exception:
        pass
    return 'en'

def is_rtl(lang=None):
    """Returns True if the language is Right-to-Left (e.g. Urdu, Kashmiri, Sindhi)."""
    lang_code = lang or get_current_language()
    return SUPPORTED_LANGUAGES.get(lang_code, {}).get('rtl', False)

def t(key, default=None, lang=None):
    """Translates a key for Jinja templates and Python backend."""
    lang_code = lang or get_current_language()
    dict_for_lang = get_translations_for_lang(lang_code)
    
    if key in dict_for_lang:
        return dict_for_lang[key]
        
    en_dict = get_translations_for_lang('en')
    if key in en_dict:
        return en_dict[key]
        
    return default if default is not None else key

# Alias for gettext-style translations
_ = t
