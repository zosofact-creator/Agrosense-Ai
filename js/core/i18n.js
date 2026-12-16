/**
 * AgroSense AI — internationalisation
 *
 * Locales are ES modules (not fetched JSON) so the app also works from file://
 * without CORS errors. Hindi and English are complete; the six additional
 * languages cover navigation, actions, labels and alerts and fall back to Hindi
 * for long-form agronomy prose, which is deliberate — machine-translating spray
 * dosages would be unsafe.
 */

import { getProfile, saveProfile } from './store.js';

export const LANGUAGES = [
  { id: 'hi', name: 'हिन्दी', native: 'Hindi', icon: 'हि', complete: true },
  { id: 'bho', name: 'भोजपुरी', native: 'Bhojpuri', icon: 'भोज', complete: true },
  { id: 'mai', name: 'मैथिली', native: 'Maithili', icon: 'मै', complete: true },
  { id: 'mr', name: 'मराठी', native: 'Marathi', icon: 'म', complete: true },
  { id: 'te', name: 'తెలుగు', native: 'Telugu', icon: 'తె', complete: true },
  { id: 'bn', name: 'বাংলা', native: 'Bengali', icon: 'বা', complete: true },
  { id: 'ta', name: 'தமிழ்', native: 'Tamil', icon: 'த', complete: true },
  { id: 'gu', name: 'ગુજરાતી', native: 'Gujarati', icon: 'ગુ', complete: true },
  { id: 'kn', name: 'ಕನ್ನಡ', native: 'Kannada', icon: 'ಕ', complete: true },
  { id: 'ml', name: 'മലയാളം', native: 'Malayalam', icon: 'മ', complete: true },
  { id: 'pa', name: 'ਪੰਜਾਬੀ', native: 'Punjabi', icon: 'ਪੰ', complete: true },
  { id: 'or', name: 'ଓଡ଼ିଆ', native: 'Odia', icon: 'ଓ', complete: true },
  { id: 'en', name: 'English', native: 'English', icon: 'En', complete: true },
];

/** BCP-47 tags for SpeechSynthesis / SpeechRecognition. */
export const SPEECH_LOCALE = {
  hi: 'hi-IN', bho: 'hi-IN', mai: 'hi-IN', mr: 'mr-IN',
  te: 'te-IN', bn: 'bn-IN', ta: 'ta-IN', gu: 'gu-IN',
  kn: 'kn-IN', ml: 'ml-IN', pa: 'pa-IN', or: 'or-IN',
  en: 'en-IN',
};

const LOADERS = {
  hi: () => import('../data/locale/hi.js'),
  bho: () => import('../data/locale/bho.js'),
  mai: () => import('../data/locale/mai.js'),
  mr: () => import('../data/locale/mr.js'),
  te: () => import('../data/locale/te.js'),
  bn: () => import('../data/locale/bn.js'),
  ta: () => import('../data/locale/ta.js'),
  gu: () => import('../data/locale/gu.js'),
  kn: () => import('../data/locale/kn.js'),
  ml: () => import('../data/locale/ml.js'),
  pa: () => import('../data/locale/pa.js'),
  or: () => import('../data/locale/or.js'),
  en: () => import('../data/locale/en.js'),
};

/** Spoken voice greetings in 100% natural localized dialects for Dayal Ji (Male) and Shanti Didi (Female) */
export const LANGUAGE_WELCOME_VOICE = {
  hi: { female: 'नमस्ते किसान भाई, एग्रो सेंस में आपका स्वागत है।', male: 'राम राम किसान भाई, एग्रो सेंस में आपका स्वागत है।' },
  bho: { female: 'प्रणाम किसान भइया, एग्रो सेंस में राउर बहुत-बहुत स्वागत बा।', male: 'राम राम किसान भाई, एग्रो सेंस में राउर स्वागत बा।' },
  mai: { female: 'प्रणाम किसान भाई, एग्रो सेंस मे अहाँक स्वागत अछि। जय मिथिला!', male: 'राम राम किसान भाई, एग्रो सेंस मे अहाँक स्वागत अछि।' },
  mr: { female: 'नमस्कार शेतकरी मित्र, ॲग्रो सेन्स मध्ये आपले सहर्ष स्वागत आहे.', male: 'राम राम शेतकरी दादा, ॲग्रो सेन्स मध्ये आपले स्वागत आहे.' },
  te: { female: 'నమస్కారం రైతు సోదరా, ఆగ్రో సెన్స్ కు స్వాగతం.', male: 'రైతు మిత್ರమా, ఆగ్రో సెన్స్ కు స్వాగతం.' },
  bn: { female: 'নমস্কার কৃষক ভাই, এগ্রো সেন্সে আপনাকে স্বাগতম।', male: 'নমস্কার কৃষক বন্ধু, এগ্রো সেন্সে আপনাকে স্বাগত।' },
  ta: { female: 'வணக்கம் விவசாய நண்பரே, அக்ரோ சென்ஸுக்கு உங்களை வரவேற்கிறோம்.', male: 'வணக்கம் தோழரே, அக்ரோ சென்ஸுக்கு வரவேற்கிறோம்.' },
  gu: { female: 'નમસ્તે ખેડૂત મિત્ર, એગ્રો સેન્સમાં આપનું સ્વાગત છે.', male: 'રામ રામ ખેડૂત ભાઈ, એગ્રો સેન્સમાં આપનું સ્વાગત છે.' },
  kn: { female: 'ನಮಸ್ಕಾರ ರೈತ ಬಾಂಧವರೇ, ಆಗ್ರೋ ಸೆನ್ಸ್‌ಗೆ ಸುಸ್ವಾಗತ.', male: 'ನಮಸ್ಕಾರ ರೈತ ಮಿತ್ರ, ಆಗ್ರೋ ಸೆನ್ಸ್‌ಗೆ ಸುಸ್ವಾಗತ.' },
  ml: { female: 'നമസ്കാരം കർഷക സുഹൃത്തേ, അഗ്രോ സെൻസിലേക്ക് സ്വാഗതം.', male: 'നമസ്കാരം കർഷക സുഹൃത്തേ, അഗ്രോ സെൻസിലേക്ക് സ്വാഗതം.' },
  pa: { female: 'ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ ਕਿਸਾਨ ਵੀਰੋ, ਐਗਰੋ ਸੈਂਸ ਵਿੱਚ ਤੁਹਾਡਾ ਸਵਾਗਤ ਹੈ।', male: 'ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ ਕਿਸਾਨ ਭਰਾਵੋ, ਐਗਰੋ ਸੈਂਸ ਵਿੱਚ ਤੁਹਾਡਾ ਜੀ ਆਇਆਂ ਨੂੰ।' },
  or: { female: 'ନମସ୍କାର ଚାଷୀ ଭାଇ, ଏଗ୍ରୋସେନ୍ସରେ ଆପଣଙ୍କୁ ସ୍ୱାଗତ।', male: 'ନମସ୍କାର ଚାଷୀ ଭାଇ, ଏଗ୍ରୋସେନ୍ସରେ ଆପଣଙ୍କୁ ସ୍ୱାଗତ।' },
  en: { female: 'Welcome farmer friend, to AgroSense AI live farming advisory.', male: 'Welcome farmer friend, to AgroSense AI live farming advisory.' },
};

let current = 'hi';
let dict = {};
let fallbackDict = {};
const changeHandlers = new Set();

export function currentLang() { return current; }

export function isRtl() { return false; } // none of the eight supported languages is RTL

/**
 * Resolve a key. Order: active language -> Hindi -> English -> the key itself.
 * `{name}` placeholders are substituted from `vars`.
 */
export function t(key, vars = null) {
  let value = dict[key];
  if (value === undefined) value = fallbackDict[key];
  if (value === undefined) value = key;
  if (vars) {
    value = String(value).replace(/\{(\w+)\}/g, (m, name) =>
      (vars[name] === undefined ? m : String(vars[name])));
  }
  return value;
}

/** True when the key exists in the active or fallback dictionary. */
export function has(key) {
  return dict[key] !== undefined || fallbackDict[key] !== undefined;
}

export async function loadLanguage(lang) {
  const id = LANGUAGES.some((l) => l.id === lang) ? lang : 'hi';

  if (!Object.keys(fallbackDict).length) {
    const [hi, en] = await Promise.all([LOADERS.hi(), LOADERS.en()]);
    // Hindi is the primary fallback; English backs up anything Hindi is missing.
    fallbackDict = { ...en.strings, ...hi.strings };
  }

  const mod = await LOADERS[id]();
  dict = mod.strings;
  current = id;

  document.documentElement.lang = SPEECH_LOCALE[id] || 'hi-IN';
  document.documentElement.dataset.lang = id;
  applyTranslations();
  changeHandlers.forEach((fn) => {
    try { fn(id); } catch (err) { console.error('[i18n] handler failed', err); }
  });
  return id;
}

export async function setLanguage(lang) {
  const resolved = await loadLanguage(lang);
  try { localStorage.setItem('agro_preferred_lang', resolved); } catch {}
  await saveProfile({ lang: resolved });
  return resolved;
}

export function onLanguageChange(fn) {
  changeHandlers.add(fn);
  return () => changeHandlers.delete(fn);
}

/**
 * Bind the DOM.
 *   <h1 data-i18n="dash.title">            -> textContent
 *   <input data-i18n-attr="placeholder:x">  -> attribute
 *   <div data-i18n-html="scan.note">        -> innerHTML (trusted locale strings only)
 */
export function applyTranslations(root = document) {
  root.querySelectorAll('[data-i18n]').forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  root.querySelectorAll('[data-i18n-html]').forEach((el) => {
    el.innerHTML = t(el.dataset.i18nHtml);
  });
  root.querySelectorAll('[data-i18n-attr]').forEach((el) => {
    // "placeholder:market.search, aria-label:market.searchAria"
    el.dataset.i18nAttr.split(',').forEach((pair) => {
      const idx = pair.indexOf(':');
      if (idx < 0) return;
      const attr = pair.slice(0, idx).trim();
      const key = pair.slice(idx + 1).trim();
      if (attr && key) el.setAttribute(attr, t(key));
    });
  });
}

/** Initialise from the saved profile. Call once per page, before first render. */
export async function initI18n() {
  let lang = 'hi';
  try {
    const profile = await getProfile();
    const pref = localStorage.getItem('agro_preferred_lang');
    if (profile?.lang) lang = profile.lang;
    else if (pref) lang = pref;
  } catch {
    try {
      const pref = localStorage.getItem('agro_preferred_lang');
      if (pref) lang = pref;
    } catch {}
  }
  return loadLanguage(lang);
}

/**
 * Pick the right field from a multilingual data record.
 *
 * Every data record carries `name` (English) and `nameHi` (Hindi). Records may
 * additionally carry `nameMr`, `nameBn`, `namePa`, `nameTe`, `nameTa`, `nameGu`
 * — worth the bytes for short, recognition-critical strings like crop and animal
 * names, not for paragraphs of agronomy. Anything without a field for the active
 * language falls back to Hindi, which farmers in those states widely read, and
 * then to English.
 */
export function localised(record, base = 'name') {
  if (!record) return '';
  if (current === 'en') return record[base] ?? record[`${base}Hi`] ?? '';
  const exact = record[`${base}${current[0].toUpperCase()}${current.slice(1)}`];
  return exact ?? record[`${base}Hi`] ?? record[base] ?? '';
}

/** "Rice / धान" — used where showing both scripts genuinely helps recognition. */
export function bilingual(record, base = 'name') {
  if (!record) return '';
  const en = record[base];
  const hi = record[`${base}Hi`];
  if (!hi) return en || '';
  if (!en) return hi;
  return current === 'en' ? `${en} / ${hi}` : `${hi} / ${en}`;
}
