/* Multilingual Translation System & Speech Engine for Kerala Migrant Health Portal */

let currentLang = 'en';
let translationBundles = {};

// RTL language codes
const RTL_LANGUAGES = ['ur', 'ks', 'sd'];

// Speech Synthesis Locale Mapping for Indian Languages
const SPEECH_LOCALES = {
  en: 'en-IN',
  hi: 'hi-IN',
  ml: 'ml-IN',
  bn: 'bn-IN',
  ta: 'ta-IN',
  te: 'te-IN',
  kn: 'kn-IN',
  gu: 'gu-IN',
  mr: 'mr-IN',
  pa: 'pa-IN',
  or: 'or-IN',
  as: 'as-IN',
  ur: 'ur-IN',
  kok: 'kok-IN',
  ne: 'ne-NP',
  mai: 'hi-IN',
  sa: 'sa-IN',
  sd: 'sd-IN',
  mni: 'mni-IN',
  brx: 'brx-IN',
  doi: 'doi-IN',
  sat: 'sat-IN'
};

async function initTranslations() {
  try {
    const res = await fetch('/api/translations_bundle');
    if (res.ok) {
      const data = await res.json();
      translationBundles = data.bundles || {};
      currentLang = data.current || localStorage.getItem('selected_lang') || 'en';
    }
  } catch (err) {
    console.warn('Could not fetch translation bundles from API, using cached/fallback:', err);
  }

  // Check saved or html lang
  const htmlLang = document.documentElement.lang || 'en';
  const savedLang = localStorage.getItem('selected_lang') || htmlLang || 'en';
  currentLang = savedLang;

  const selector = document.getElementById('languageSelector');
  if (selector) {
    selector.value = currentLang;
    selector.addEventListener('change', (e) => {
      changeLanguage(e.target.value);
    });
  }

  applyTranslations(currentLang);
}

async function changeLanguage(langCode) {
  currentLang = langCode;
  localStorage.setItem('selected_lang', langCode);

  const isRtl = RTL_LANGUAGES.includes(langCode);
  document.documentElement.dir = isRtl ? 'rtl' : 'ltr';
  document.documentElement.lang = langCode;

  // Inform backend session
  try {
    await fetch(`/set_language/${langCode}`, {
      method: 'POST',
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'Content-Type': 'application/json'
      }
    });
  } catch (err) {
    console.error('Error notifying backend of language change:', err);
  }

  // Load language bundle if not loaded
  if (!translationBundles[langCode]) {
    try {
      const res = await fetch(`/api/translations/${langCode}`);
      if (res.ok) {
        translationBundles[langCode] = await res.json();
      }
    } catch (e) {
      console.warn('Failed to load dictionary for ' + langCode);
    }
  }

  applyTranslations(langCode);
}

function applyTranslations(langCode) {
  const dict = translationBundles[langCode] || translationBundles['en'] || {};

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) {
      if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
        el.placeholder = dict[key];
      } else {
        el.textContent = dict[key];
      }
    }
  });

  document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
    const key = el.getAttribute('data-i18n-placeholder');
    if (dict[key]) {
      el.placeholder = dict[key];
    }
  });

  document.querySelectorAll('[data-i18n-title]').forEach((el) => {
    const key = el.getAttribute('data-i18n-title');
    if (dict[key]) {
      el.title = dict[key];
    }
  });

  // Update speak buttons if any
  initSpeechButtons(langCode);
}

function initSpeechButtons(langCode) {
  document.querySelectorAll('.speak-btn').forEach((btn) => {
    btn.onclick = (e) => {
      e.preventDefault();
      e.stopPropagation();
      const textToSpeak = btn.getAttribute('data-speak-text') || btn.innerText;
      speakText(textToSpeak, langCode);
    };
  });
}

function speakText(text, langCode) {
  if (!('speechSynthesis' in window)) {
    console.warn('Web Speech API is not supported in this browser.');
    return;
  }

  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = SPEECH_LOCALES[langCode] || 'en-IN';
  utterance.rate = 0.9;
  utterance.pitch = 1.0;
  window.speechSynthesis.speak(utterance);
}

document.addEventListener('DOMContentLoaded', () => {
  initTranslations();
});
