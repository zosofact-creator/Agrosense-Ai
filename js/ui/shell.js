/**
 * AgroSense AI — page shell
 *
 * Every page calls `boot()` once. It replaces the SW-registration snippet, the
 * `showToast` copy and the `<style>` block that used to be pasted into each file.
 */

import { initI18n, applyTranslations, onLanguageChange, t, currentLang, SPEECH_LOCALE, setLanguage, LANGUAGES, LANGUAGE_WELCOME_VOICE } from '../core/i18n.js';
import { getProfile, setSetting, getSetting } from '../core/store.js';
import { registerServiceWorker, watchConnection } from '../core/sw-register.js';
import { renderBottomNav, renderDesktopNav, initHeader, bindNavLinks, currentRoute, navigateTo } from '../core/nav.js';
import { requireUnlocked, touchSession } from '../core/auth.js';
import { translateBatch } from '../core/translator.js';

export { setLanguage, currentLang, SPEECH_LOCALE, LANGUAGES, LANGUAGE_WELCOME_VOICE, t };

let bootProfile = null;

/**
 * @param {object} opts
 *   route        override the auto-detected route (affects nav highlighting)
 *   titleKey     i18n key for #pageTitle
 *   requireAuth  redirect to onboarding / lock when there is no unlocked profile
 *   nav          render the bottom navigation
 *   backTo       route for the header back button
 * Returns { profile, route } or null when the page redirected.
 */
export async function boot({
  titleKey = null,
  requireAuth = true,
  nav = true,
  backTo = 'dashboard',
} = {}) {
  document.documentElement.classList.add('js-ready');

  if (requireAuth && !(await requireUnlocked())) return null;

  await initI18n();
  bootProfile = await getProfile();
  applyAccessibility();
  initMobileApp();

  if (nav) {
    renderBottomNav();
  }
  await initHeader({ backTo, titleKey });
  bindNavLinks(document);
  registerServiceWorker();
  mountOfflineBanner();
  trackActivity();
  enableNativeHaptics();
  enableGlobalShortcuts();

  applyTranslations();
  mountDemoNotices();
  onLanguageChange(() => mountDemoNotices());
  const activeLangId = (currentLang() || localStorage.getItem('agro_preferred_lang') || 'hi').split('-')[0].trim().toLowerCase();
  const pName = (window.location.pathname || '').split('/').pop() || '';
  if (activeLangId !== 'hi' && pName && !/^(login|dashboard|admin)\.html$/i.test(pName)) {
    applyUniversalPageTranslation(activeLangId).catch(() => {});
  }
  document.body.classList.add('page-ready');
  return { profile: bootProfile, route: currentRoute() };
}

let _uTrObserver = null;
let _uTrDebounce = null;
let _uTrInFlight = false;
let _uTrRescanQueued = false;
let _uTrPassCount = 0;
let _uTrActiveLang = '';
const _uTrTried = new Set();

export async function applyUniversalPageTranslation(langId) {
  const root = document.getElementById('app') || document.body;
  const cleanLang = (langId || 'hi').split('-')[0].trim().toLowerCase();
  if (!root || !cleanLang || cleanLang === 'hi') return;

  if (_uTrActiveLang !== cleanLang) {
    _uTrActiveLang = cleanLang;
    _uTrPassCount = 0;
    _uTrTried.clear();
  }

  // Ensure observer is armed immediately so dynamic cards rendered while pass 1 is in flight queue a follow-up scan
  if (typeof MutationObserver !== 'undefined') {
    if (!_uTrObserver) {
      _uTrObserver = new MutationObserver(() => {
        clearTimeout(_uTrDebounce);
        _uTrDebounce = setTimeout(() => {
          if (_uTrInFlight) {
            _uTrRescanQueued = true;
          } else {
            applyUniversalPageTranslation(_uTrActiveLang || cleanLang).catch(() => {});
          }
        }, 180);
      });
    }
    try { _uTrObserver.disconnect(); } catch (_) {}
  }

  const hasDeva = (s) => /[\u0900-\u097F]/.test(s);
  const isTranslatable = (s) => {
    if (!s) return false;
    const t = s.trim();
    if (t.length < 2) return false;
    return cleanLang === 'en' ? hasDeva(t) : /[A-Za-z\u0900-\u0DFF]/.test(t);
  };

  const scanNodes = () => {
    const visibleText = [];
    const hiddenText = [];
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!isTranslatable(node.nodeValue)) return NodeFilter.FILTER_REJECT;
        let p = node.parentElement;
        while (p && p !== root) {
          if (['SCRIPT', 'STYLE', 'SELECT', 'OPTION', 'CODE', 'TEXTAREA', 'SVG'].includes(p.tagName) || p.dataset?.noTranslate || p.id === 'mobileStatusBar' || p.id === 'langQuickBar' || p.id === 'langSelectorScroll' || p.id === 'agroToast') {
            return NodeFilter.FILTER_REJECT;
          }
          p = p.parentElement;
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    let n;
    while ((n = walker.nextNode())) {
      const p = n.parentElement;
      if (p && p.offsetParent !== null) visibleText.push(n);
      else hiddenText.push(n);
    }
    const textNodes = [...visibleText, ...hiddenText];
    const phInputs = Array.from(root.querySelectorAll('input[placeholder], textarea[placeholder]'))
      .filter(inp => isTranslatable(inp.getAttribute('placeholder') || ''));
    return { textNodes, phInputs };
  };

  const cacheKey = `agro_page_tr_v2_${cleanLang}`;
  let map = {};
  try { map = JSON.parse(localStorage.getItem(cacheKey) || '{}'); } catch (_) {}

  const applyMap = (nodesObj) => {
    nodesObj.textNodes.forEach(node => {
      const raw = node.nodeValue || '';
      const tr = map[raw.trim()];
      if (tr && (cleanLang !== 'en' || !hasDeva(raw) || tr !== raw.trim())) {
        const lead = raw.match(/^\s*/)?.[0] || '';
        const trail = raw.match(/\s*$/)?.[0] || '';
        node.nodeValue = `${lead}${tr}${trail}`;
      }
    });
    nodesObj.phInputs.forEach(inp => {
      const ph = (inp.getAttribute('placeholder') || '').trim();
      const tr = map[ph];
      if (tr && (cleanLang !== 'en' || !hasDeva(ph) || tr !== ph)) {
        inp.setAttribute('placeholder', tr);
      }
    });
  };

  const collectMissing = (nodesObj) => {
    const missing = [];
    const seen = new Set();
    const collect = (raw) => {
      const t = (raw || '').trim();
      if (!t || seen.has(t) || _uTrTried.has(t)) return;
      const cached = map[t];
      if (cached && !(cleanLang === 'en' && hasDeva(t) && cached === t)) return;
      seen.add(t);
      missing.push(t);
    };
    nodesObj.textNodes.forEach(node => collect(node.nodeValue));
    nodesObj.phInputs.forEach(inp => collect(inp.getAttribute('placeholder')));
    return missing;
  };

  const initialNodes = scanNodes();
  applyMap(initialNodes);
  const missing = collectMissing(initialNodes);

  // Re-attach observer immediately BEFORE network await so mutations during fetch trigger rescan
  if (_uTrObserver) {
    try { _uTrObserver.observe(root, { childList: true, subtree: true }); } catch (_) {}
  }

  if (missing.length > 0 && !_uTrInFlight) {
    _uTrInFlight = true;
    try {
      const slice = missing.slice(0, 180);
      slice.forEach(s => _uTrTried.add(s));
      const fresh = await translateBatch(slice, cleanLang);
      Object.assign(map, fresh);
      try { localStorage.setItem(cacheKey, JSON.stringify(map)); } catch (_) {}
      if (_uTrObserver) {
        try { _uTrObserver.disconnect(); } catch (_) {}
      }
      const postNodes = scanNodes();
      applyMap(postNodes);
      const stillMissing = collectMissing(postNodes);
      if (stillMissing.length > 0 && _uTrPassCount < 8) {
        _uTrPassCount++;
        _uTrRescanQueued = true;
      }
      if (_uTrObserver) {
        try { _uTrObserver.observe(root, { childList: true, subtree: true }); } catch (_) {}
      }
    } catch (_) {
    } finally {
      _uTrInFlight = false;
      if (_uTrRescanQueued) {
        _uTrRescanQueued = false;
        setTimeout(() => applyUniversalPageTranslation(cleanLang).catch(() => {}), 50);
      }
    }
  } else if (missing.length > 0 && _uTrInFlight) {
    _uTrRescanQueued = true;
  }
}

// ------------------------------------------------------------- Dedicated Native Mobile Software Shell

export function initMobileApp() {
  try {
    localStorage.removeItem('agrosense_view_mode');
  } catch (_) {}
  document.documentElement.classList.remove('view-desktop');
  document.documentElement.classList.add('view-mobile');

  // Remove any obsolete switcher bar or desktop navbar
  const bar = document.getElementById('viewModeBar');
  if (bar) bar.remove();
  const dNav = document.getElementById('desktopNav');
  if (dNav) dNav.remove();

  renderNativeStatusBar();
}

export function renderNativeStatusBar() {
  const farmerApp = document.querySelector('.farmer-app');
  if (!farmerApp || document.getElementById('mobileStatusBar')) return;

  const bar = document.createElement('div');
  bar.id = 'mobileStatusBar';
  bar.className = 'mobile-status-bar';

  function formatTime() {
    const d = new Date();
    let hours = d.getHours();
    const minutes = String(d.getMinutes()).padStart(2, '0');
    return `${hours}:${minutes}`;
  }

  bar.innerHTML = `
    <div class="status-time" id="statusLiveTime">${formatTime()}</div>
    <div class="status-dynamic-island" title="AgroSense AI • Official Mobile Edition">
      <span class="dynamic-pill-dot"></span>
      <span class="dynamic-pill-text">AgroSense Mobile AI</span>
    </div>
    <div class="status-icons">
      <span class="status-network">5G</span>
      <svg class="status-wifi" width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
        <path d="M12 4C7.31 4 3.07 5.9 0 8.98L12 21 24 8.98C20.93 5.9 16.69 4 12 4zm0 3.5c3.55 0 6.78 1.45 9.15 3.8L12 18.5 2.85 11.3C5.22 8.95 8.45 7.5 12 7.5z"/>
      </svg>
      <div class="status-battery" title="Battery 100% Charged">
        <div class="battery-level"></div>
      </div>
    </div>
  `;

  farmerApp.insertBefore(bar, farmerApp.firstChild);

  // Keep time ticking
  setInterval(() => {
    const el = document.getElementById('statusLiveTime');
    if (el) el.textContent = formatTime();
  }, 30000);
}

function enableGlobalShortcuts() {
  if (window.__shortcutsInitialized) return;
  window.__shortcutsInitialized = true;
  window.addEventListener('keydown', (e) => {
    if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName) || document.activeElement?.isContentEditable) return;
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const k = e.key.toLowerCase();
    if (k === 's') {
      navigateTo('scan-crop');
    } else if (k === 'm') {
      navigateTo('market');
    } else if (k === 'c') {
      navigateTo('chat');
    } else if (k === 'h') {
      navigateTo('dashboard');
    } else if (k === 'd') {
      navigateTo('expert');
    } else if (k === 'f') {
      navigateTo('field');
    }
  });
}

function enableNativeHaptics() {
  if (window.__hapticsInitialized) return;
  window.__hapticsInitialized = true;
  document.addEventListener('click', (e) => {
    const target = e.target.closest('button, .btn, .nav-item, .chip, .card, [data-nav], .quick-action-card, .visual-issue-card, .map-control-btn, .store-launch-pill');
    if (target && 'vibrate' in navigator && (!navigator.userActivation || navigator.userActivation.hasBeenActive)) {
      try { navigator.vibrate(12); } catch (_) {}
    }
  }, { passive: true });
}

export function profile() { return bootProfile; }

/** Re-read the profile after an edit so later renders see the new values. */
export async function refreshProfile() {
  bootProfile = await getProfile();
  return bootProfile;
}

// ------------------------------------------------------------- accessibility

export async function applyAccessibility() {
  const a11y = (await getSetting('a11y', null)) || bootProfile?.accessibility || {};
  document.documentElement.classList.toggle('high-contrast', Boolean(a11y.highContrast));
  document.documentElement.classList.toggle('large-text', Boolean(a11y.largeText));
  return a11y;
}

export async function setAccessibility(patch) {
  const current = (await getSetting('a11y', null)) || {};
  const next = { ...current, ...patch };
  await setSetting('a11y', next);
  document.documentElement.classList.toggle('high-contrast', Boolean(next.highContrast));
  document.documentElement.classList.toggle('large-text', Boolean(next.largeText));
  return next;
}

// -------------------------------------------------------------------- toast

let toastTimer = null;

/** kind: 'success' | 'warning' | 'danger' | 'info' */
export function toast(message, kind = 'success', { duration = 2600 } = {}) {
  let el = document.getElementById('agroToast');
  if (!el) {
    el = document.createElement('div');
    el.id = 'agroToast';
    el.className = 'toast';
    el.setAttribute('role', 'status');
    el.setAttribute('aria-live', 'polite');
    document.body.appendChild(el);
  }
  const icon = { success: '✓', warning: '⚠', danger: '✕', info: 'ℹ' }[kind] || '✓';
  el.className = `toast toast-${kind} show`;
  el.innerHTML = `<span class="toast-icon" aria-hidden="true">${icon}</span><span class="toast-text"></span>`;
  el.querySelector('.toast-text').textContent = message;

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), duration);
}

// ----------------------------------------------------------- offline banner

function mountOfflineBanner() {
  let el = document.getElementById('offlineBanner');
  if (!el) {
    el = document.createElement('div');
    el.id = 'offlineBanner';
    el.className = 'offline-banner';
    el.setAttribute('role', 'status');
    document.body.appendChild(el);
  }
  watchConnection((online) => {
    el.textContent = online ? '' : t('common.offline');
    el.classList.toggle('show', !online);
  });
}

// ------------------------------------------------------------------ session

function trackActivity() {
  let queued = false;
  const bump = () => {
    if (queued) return;
    queued = true;
    setTimeout(() => { touchSession(); queued = false; }, 30000);
  };
  ['click', 'keydown', 'touchstart'].forEach((ev) =>
    document.addEventListener(ev, bump, { passive: true }));
}

// ------------------------------------------------------------------ helpers

/** The `DEMO` chip. Anything not backed by real data must carry one of these. */
export function demoBadge(note = null) {
  const label = t('common.demoBadge');
  const title = note || t('common.demoNote');
  return `<span class="demo-badge" title="${escapeAttr(title)}" aria-label="${escapeAttr(`${label}: ${title}`)}">${label}</span>`;
}

/**
 * A plain sentence saying that a screen is simulated. Put `<div data-demo="shop"></div>`
 * on a page and boot() fills it from the `demo.*` strings. Remove the div only when the
 * screen is connected to a real service.
 *
 * The full sentences exist in Hindi and English. Other languages also get their own
 * short "sample data" line, so the point is clear even if translation is offline.
 */
export function demoNotice(kind) {
  const lang = (currentLang() || 'hi').split('-')[0];
  const short = lang === 'hi' || lang === 'en' ? '' : `${t('common.demoNote')} `;
  return `<strong>${t('common.demoBadge')}</strong> <span>${short}${t(`demo.${kind}`)}</span>`;
}

function mountDemoNotices(root = document) {
  root.querySelectorAll('[data-demo]').forEach((el) => {
    el.classList.add('demo-notice');
    el.setAttribute('role', 'note');
    el.innerHTML = demoNotice(el.dataset.demo);
  });
}

export function liveBadge(note = null) {
  const label = t('common.liveBadge');
  const title = note || '';
  return `<span class="live-badge"${title ? ` title="${escapeAttr(title)}"` : ''}>${label}</span>`;
}

function escapeAttr(str) {
  return String(str ?? '').replace(/"/g, '&quot;').replace(/</g, '&lt;');
}

/** Swap a container for N skeleton rows while data loads. */
export function skeleton(count = 3, height = 72) {
  return Array.from({ length: count }, () =>
    `<div class="skeleton" style="height:${height}px;border-radius:var(--radius-lg);margin-bottom:var(--space-3)"></div>`,
  ).join('');
}

export function emptyState({ icon = '🌱', title = null, body = null, actionLabel = null, actionRoute = null }) {
  return `
    <div class="empty-state">
      <div class="empty-icon" aria-hidden="true">${icon}</div>
      <p class="empty-title">${title || t('common.empty')}</p>
      ${body ? `<p class="empty-body">${body}</p>` : ''}
      ${actionLabel && actionRoute
      ? `<button type="button" class="btn-primary btn-sm" data-nav="${actionRoute}">${actionLabel}</button>`
      : ''}
    </div>`;
}

import {
  speakNatural,
  stopSpeaking as stopNaturalSpeaking,
  isSpeaking,
  playChime,
  renderVoiceReaderBtn,
  getAdvisorGender,
  setAdvisorGender,
  getActivePersonaId,
  getActivePersona,
  setActivePersona,
  PERSONA_PROFILES,
  unlockAudioPlayback,
  AgroVoice
} from './voice.js';

export {
  speakNatural,
  isSpeaking,
  playChime,
  renderVoiceReaderBtn,
  getAdvisorGender,
  setAdvisorGender,
  getActivePersonaId,
  getActivePersona,
  setActivePersona,
  PERSONA_PROFILES,
  unlockAudioPlayback,
  AgroVoice
};

/** Speech synthesis in the active language, used by the voice-guide buttons. */
export function speak(text) {
  return speakNatural(text);
}

export function stopSpeaking() {
  stopNaturalSpeaking();
}

if (typeof window !== 'undefined') {
  window.AgroVoice = AgroVoice;
  window.__agroSpeakNatural = speakNatural;
  window.__agroStopSpeaking = stopSpeaking;
}

/** Open WhatsApp with a prefilled message. Works on phone and desktop web. */
export function shareOnWhatsApp(text) {
  window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, '_blank', 'noopener');
}

/** Native share sheet where available, WhatsApp otherwise. */
export async function share({ title, text }) {
  if (navigator.share) {
    try {
      await navigator.share({ title, text });
      return true;
    } catch { /* user dismissed — fall through */ }
  }
  shareOnWhatsApp(`${title}\n\n${text}`);
  return false;
}

export function tel(number) {
  window.location.href = `tel:${String(number).replace(/[^\d+]/g, '')}`;
}
