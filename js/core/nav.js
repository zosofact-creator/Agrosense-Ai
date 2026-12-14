/**
 * AgroSense AI — navigation
 *
 * Replaces the `navigateTo` + `pageMap` copy that was duplicated in every page,
 * and renders the bottom nav from one config so the active state is always right.
 */

import { t } from './i18n.js';
import { unreadCount } from './store.js';

/** Logical route -> file, relative to /pages/. */
export const ROUTES = {
  home: 'dashboard.html',
  splash: '../index.html',
  onboarding: 'onboarding.html',
  login: 'login.html',
  dashboard: 'dashboard.html',
  scan: 'scan-crop.html',
  'scan-crop': 'scan-crop.html',
  'disease-db': 'disease-db.html',
  livestock: 'scan-livestock.html',
  diseases: 'disease-db.html',
  market: 'market.html',
  chat: 'chat.html',
  field: 'field.html',
  farm: 'farm.html',
  'insurance-claim': 'insurance-claim.html',
  insurance: 'insurance-claim.html',
  'drone-machinery': 'drone-machinery.html',
  drone: 'drone-machinery.html',
  expert: 'expert.html',
  learn: 'learn.html',
  community: 'community.html',
  profile: 'profile.html',
  notifications: 'notifications.html',
  alert: 'alert-detail.html',
  'alert-detail': 'alert-detail.html',
  more: 'more.html',
  admin: 'admin.html',
};

/** The six bottom-nav slots. `match` lists routes that light this tab up. */
export const BOTTOM_NAV = [
  { route: 'dashboard', key: 'nav.home', icon: '🏠', match: ['dashboard', 'home'] },
  { route: 'scan', key: 'nav.scan', icon: '📷', match: ['scan', 'scan-crop', 'livestock', 'diseases', 'disease-db'] },
  { route: 'expert', key: 'nav.expert', icon: '🩺', badge: 'SOS', match: ['expert'] },
  { route: 'market', key: 'nav.market', icon: '🏪', match: ['market'] },
  { route: 'chat', key: 'nav.assistant', icon: '💬', match: ['chat'] },
  { route: 'more', key: 'nav.more', icon: '⚙️', match: ['more', 'profile', 'admin', 'farm', 'field', 'learn', 'community', 'insurance-claim', 'drone-machinery'] },
];

/** Resolve a route name (or a raw relative path) to a URL usable from /pages/. */
export function href(route, params = null) {
  let base = ROUTES[route] || route;
  if (!base.endsWith('.html') && !base.includes('/') && !base.includes('#')) {
    base = `${base}.html`;
  }
  if (!params) return base;
  const qs = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== undefined && v !== null),
  ).toString();
  return qs ? `${base}${base.includes('?') ? '&' : '?'}${qs}` : base;
}

export function navigateTo(route, params = null) {
  const url = href(route, params);
  if (!url) return;
  document.body.classList.add('page-leaving');
  // Long enough for the fade to be visible, short enough not to feel laggy.
  setTimeout(() => { window.location.href = url; }, 120);
}

/** Route name of the page currently open, derived from the filename. */
export function currentRoute() {
  const file = window.location.pathname.split('/').pop() || 'index.html';
  if (file === '' || file === 'index.html') return 'splash';
  const hit = Object.entries(ROUTES).find(([, path]) => path === file);
  return hit ? hit[0] : file.replace(/\.html$/, '');
}

/** Query-string reader — `param('id')`. */
export function param(name, fallback = null) {
  return new URLSearchParams(window.location.search).get(name) ?? fallback;
}

/**
 * Render the bottom navigation into `mount` (or `#bottomNav`).
 * The markup matches the existing `.bottom-nav` / `.nav-item` styles in styles.css.
 */
export function renderBottomNav(mount = null) {
  const host = mount || document.getElementById('bottomNav');
  if (!host) return;
  const active = currentRoute();

  host.className = 'bottom-nav';
  host.setAttribute('role', 'navigation');
  host.setAttribute('aria-label', t('nav.home'));
  host.innerHTML = BOTTOM_NAV.map((item) => {
    const on = item.match.includes(active);
    return `
      <button type="button" class="nav-item${on ? ' active' : ''}" data-route="${item.route}"
              aria-current="${on ? 'page' : 'false'}">
        <span class="nav-icon" aria-hidden="true">${item.icon}</span>
        ${item.badge ? `<span class="nav-badge-sos">${item.badge}</span>` : ''}
        <span class="nav-label" data-i18n="${item.key}">${t(item.key)}</span>
      </button>`;
  }).join('');

  host.querySelectorAll('[data-route]').forEach((btn) => {
    btn.addEventListener('click', () => navigateTo(btn.dataset.route));
  });
}

/** Desktop top navigation bar slots */
export const DESKTOP_NAV = [
  { route: 'dashboard', key: 'nav.home', label: 'डैशबोर्ड / Home', icon: '🏠', match: ['dashboard', 'home'] },
  { route: 'scan', key: 'nav.scan', label: 'फसल स्कैन / AI Scan', icon: '📷', match: ['scan', 'scan-crop', 'livestock', 'diseases', 'disease-db'] },
  { route: 'expert', key: 'nav.expert', label: 'विशेषज्ञ डॉक्टर / Doctor', icon: '🩺', badge: 'SOS', match: ['expert'] },
  { route: 'market', key: 'nav.market', label: 'सीधा बाज़ार / Mandi', icon: '🏪', match: ['market'] },
  { route: 'field', key: 'nav.field', label: 'खेत व IoT / Field', icon: '🌾', match: ['field', 'farm'] },
  { route: 'chat', key: 'nav.assistant', label: 'किसान साथी / Assistant', icon: '💬', match: ['chat'] },
  { route: 'more', key: 'nav.more', label: 'सेटिंग्स व अन्य / Settings', icon: '⚙️', match: ['more', 'profile', 'admin', 'learn', 'community', 'insurance-claim', 'drone-machinery'] },
];

/**
 * In pure mobile software edition, desktop navbar is disabled and removed.
 */
export function renderDesktopNav() {
  const host = document.getElementById('desktopNav');
  if (host) host.remove();
}

/**
 * Wire a page header: back button, title, and the notification bell with its
 * unread badge. Any of the ids may be absent.
 */
export async function initHeader({ backTo = 'dashboard', titleKey = null } = {}) {
  const back = document.getElementById('btnBack');
  if (back) {
    if (back.textContent.trim() === '←' || !back.querySelector('svg')) {
      back.innerHTML = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"></line><polyline points="12 19 5 12 12 5"></polyline></svg>`;
    }
    back.setAttribute('title', 'पीछे जाएं / Back');
    back.setAttribute('aria-label', 'Back');
    back.onclick = (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (window.history.length > 1 && document.referrer && document.referrer.includes(window.location.host) && !document.referrer.endsWith(window.location.pathname)) {
        window.history.back();
      } else {
        navigateTo(backTo || 'dashboard');
      }
    };
  }

  const title = document.getElementById('pageTitle');
  if (title && titleKey) {
    title.dataset.i18n = titleKey;
    title.textContent = t(titleKey);
  }

  const bell = document.getElementById('btnNotifications');
  if (bell) {
    bell.addEventListener('click', () => navigateTo('notifications'));
    await refreshBellBadge();
  }
}

export async function refreshBellBadge() {
  const bell = document.getElementById('btnNotifications');
  if (!bell) return;
  const n = await unreadCount();
  let badge = bell.querySelector('.notif-badge');
  if (!n) {
    badge?.remove();
    bell.removeAttribute('aria-label');
    return;
  }
  if (!badge) {
    badge = document.createElement('span');
    badge.className = 'notif-badge';
    bell.appendChild(badge);
  }
  badge.textContent = n > 9 ? '9+' : String(n);
  bell.setAttribute('aria-label', `${t('notif.title')}: ${n}`);
}

/** Delegated handler for any `[data-nav="route"]` element on the page. */
export function bindNavLinks(root = document) {
  root.addEventListener('click', (event) => {
    const el = event.target.closest('[data-nav]');
    if (!el) return;
    event.preventDefault();
    const params = el.dataset.navParams ? JSON.parse(el.dataset.navParams) : null;
    navigateTo(el.dataset.nav, params);
  });
}
