/* Multilingual Translation System for Kerala Migrant Health Portal */

const translations = {
  en: {
    title: "ArogyaSethu Kerala - Digital Health Record Management",
    tagline: "Your Health. Your Digital Identity. Anywhere in Kerala.",
    home: "Home",
    dashboard: "Dashboard",
    my_health_card: "My Health Card",
    medical_records: "Medical Records",
    hospital_finder: "Nearby Hospitals",
    emergency_sos: "Emergency SOS",
    ai_assistant: "AI Health Assistant",
    simple_mode: "Simple / Low Literacy Mode",
    consents: "Consent Access",
    health_camps: "Health Camps",
    login: "Login",
    register: "Register Worker",
    logout: "Logout",
    blood_group: "Blood Group",
    allergies: "Allergies",
    medications: "Current Medicines",
    emergency_contact: "Emergency Contact",
    health_id: "Digital Health ID",
    quick_actions: "Quick Actions",
    upcoming_camp: "Upcoming Health Camp",
    announcements: "Government Announcements",
    sdg_title: "Aligned with UN Sustainable Development Goals",
    language: "Language"
  },
  ml: {
    title: "ആരോഗ്യസേതു കേരളം - ഡിജിറ്റൽ ഹെൽത്ത് റെക്കോർഡ്",
    tagline: "നിങ്ങളുടെ ആരോഗ്യം. നിങ്ങളുടെ ഡിജിറ്റൽ തിരിച്ചറിയൽ രേഖ. കേരളത്തിൽ എവിടെയും.",
    home: "ഹോം",
    dashboard: "ഡാഷ്‌ബോർഡ്",
    my_health_card: "എന്റെ ഹെൽത്ത് കാർഡ്",
    medical_records: "ചികിത്സാ രേഖകൾ",
    hospital_finder: "അടുത്തുള്ള ആശുപത്രികൾ",
    emergency_sos: "അടിയന്തിര സഹായം (SOS)",
    ai_assistant: "എഐ ആരോഗ്യ സഹായി",
    simple_mode: "ലളിത മാതൃക",
    consents: "അനുമതി നിയന്ത്രണം",
    health_camps: "ആരോഗ്യ ക്യാമ്പുകൾ",
    login: "ലോഗിൻ",
    register: "തൊഴിലാളി രജിസ്ട്രേഷൻ",
    logout: "ലോഗ് ഔട്ട്",
    blood_group: "രക്തഗ്രൂപ്പ്",
    allergies: "അലർജികൾ",
    medications: "കഴിക്കുന്ന മരുന്നുകൾ",
    emergency_contact: "അടിയന്തിര ബന്ധപ്പെടൽ നമ്പർ",
    health_id: "ഡിജിറ്റൽ ഹെൽത്ത് ഐഡി",
    quick_actions: "പെട്ടെന്നുള്ള സേവനങ്ങൾ",
    upcoming_camp: "വരാനിരിക്കുന്ന ആരോഗ്യ ക്യാമ്പ്",
    announcements: "സര്ക്കാര് അറിയിപ്പുകള്",
    sdg_title: "സുസ്ഥിര വികസന ലക്ഷ്യങ്ങൾ (SDG) അനുസരിച്ച്",
    language: "ഭാഷ"
  },
  hi: {
    title: "आरोग्यसेतु केरल - डिजिटल स्वास्थ्य रिकॉर्ड प्रबंधन",
    tagline: "आपका स्वास्थ्य। आपकी डिजिटल पहचान। केरल में कहीं भी।",
    home: "होम",
    dashboard: "डैशबोर्ड",
    my_health_card: "मेरा डिजिटल स्वास्थ्य कार्ड",
    medical_records: "चिकित्सा रिकॉर्ड",
    hospital_finder: "निकटतम अस्पताल",
    emergency_sos: "आपातकालीन SOS",
    ai_assistant: "एआई स्वास्थ्य सहायक",
    simple_mode: "सरल मोड (कम साक्षरता)",
    consents: "अनुमति प्रबंधन",
    health_camps: "स्वास्थ्य शिविर",
    login: "लॉगिन",
    register: "श्रमिक पंजीकरण",
    logout: "लॉगआउट",
    blood_group: "रक्त समूह",
    allergies: "एलर्जी",
    medications: "वर्तमान दवाएं",
    emergency_contact: "आपातकालीन संपर्क",
    health_id: "डिजिटल हेल्थ आईडी",
    quick_actions: "त्वरित कार्रवाई",
    upcoming_camp: "आगामी स्वास्थ्य शिविर",
    announcements: "सरकारी सूचनाएं",
    sdg_title: "संयुक्त राष्ट्र सतत विकास लक्ष्यों (SDG) के अनुरूप",
    language: "भाषा"
  }
};

function changeLanguage(lang) {
  localStorage.setItem('selected_lang', lang);
  const dict = translations[lang] || translations.en;
  
  document.querySelectorAll('[data-i18n]').forEach(element => {
    const key = element.getAttribute('data-i18n');
    if (dict[key]) {
      if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
        element.placeholder = dict[key];
      } else {
        element.textContent = dict[key];
      }
    }
  });
}

document.addEventListener('DOMContentLoaded', () => {
  const savedLang = localStorage.getItem('selected_lang') || 'en';
  const langSelect = document.getElementById('languageSelector');
  if (langSelect) {
    langSelect.value = savedLang;
    langSelect.addEventListener('change', (e) => {
      changeLanguage(e.target.value);
    });
  }
  changeLanguage(savedLang);
});
