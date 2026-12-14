/**
 * AgroSense AI — formatting helpers
 * Indian locale conventions: lakh/crore grouping, ₹, quintal, acre/bigha.
 */

export const RUPEE = '₹';

/** Indian digit grouping: 1,23,456 not 123,456. */
export function num(value, decimals = 0) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—';
  return Number(value).toLocaleString('en-IN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

export function money(value, { decimals = 0, sign = false } = {}) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—';
  const n = Number(value);
  const prefix = sign && n > 0 ? '+' : n < 0 ? '-' : '';
  return `${prefix}${RUPEE}${num(Math.abs(n), decimals)}`;
}

/** Compact Indian scale — used on the admin dashboard. */
export function compact(value) {
  const n = Number(value) || 0;
  const abs = Math.abs(n);
  if (abs >= 1e7) return `${(n / 1e7).toFixed(abs >= 1e8 ? 0 : 1)} Cr`;
  if (abs >= 1e5) return `${(n / 1e5).toFixed(abs >= 1e6 ? 0 : 1)} L`;
  if (abs >= 1e3) return `${(n / 1e3).toFixed(abs >= 1e4 ? 0 : 1)}k`;
  return num(n);
}

export function pct(value, decimals = 0) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—';
  return `${Number(value).toFixed(decimals)}%`;
}

// ---------------------------------------------------------------- area units

/** 1 acre = 4046.8564224 m². Bigha varies by state; we use the common Bihar/UP pucca bigha. */
export const AREA_UNITS = {
  acre: { m2: 4046.8564224, label: 'acre', labelHi: 'ऐकड़' },
  hectare: { m2: 10000, label: 'hectare', labelHi: 'हेक्टेयर' },
  bigha: { m2: 2529.2852, label: 'bigha', labelHi: 'बीघा' },
  guntha: { m2: 101.171, label: 'guntha', labelHi: 'गुंठा' },
};

export function areaFromM2(m2, unit = 'acre') {
  const def = AREA_UNITS[unit] || AREA_UNITS.acre;
  return m2 / def.m2;
}

export function formatArea(m2, unit = 'acre', decimals = 2) {
  const def = AREA_UNITS[unit] || AREA_UNITS.acre;
  return `${num(areaFromM2(m2, unit), decimals)} ${def.label}`;
}

// -------------------------------------------------------------------- dates

const MONTHS_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export function toDate(value) {
  if (value instanceof Date) return value;
  if (typeof value === 'number') return new Date(value);
  if (typeof value === 'string') return new Date(value);
  return new Date();
}

export function shortDate(value) {
  const d = toDate(value);
  if (Number.isNaN(d.getTime())) return '—';
  return `${d.getDate()} ${MONTHS_EN[d.getMonth()]}`;
}

export function fullDate(value) {
  const d = toDate(value);
  if (Number.isNaN(d.getTime())) return '—';
  return `${d.getDate()} ${MONTHS_EN[d.getMonth()]} ${d.getFullYear()}`;
}

export function timeOfDay(value) {
  const d = toDate(value);
  return d.toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit', hour12: true });
}

/** "2 hrs ago" / "just now". Keys are resolved through i18n by callers that need translation. */
export function relativeTime(value, t = null) {
  const d = toDate(value);
  const seconds = Math.floor((Date.now() - d.getTime()) / 1000);
  const tr = (key, fallback, vars) => (t ? t(key, vars) : fallback);

  if (seconds < 60) return tr('time.now', 'just now');
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return tr('time.minutes', `${minutes} min ago`, { n: minutes });
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return tr('time.hours', `${hours} hr ago`, { n: hours });
  const days = Math.floor(hours / 24);
  if (days === 1) return tr('time.yesterday', 'yesterday');
  if (days < 30) return tr('time.days', `${days} days ago`, { n: days });
  return fullDate(d);
}

/** Days between two dates, positive if `to` is in the future. Inputs are never mutated. */
export function daysBetween(from, to = new Date()) {
  const a = new Date(toDate(from).getTime());
  const b = new Date(toDate(to).getTime());
  return Math.round((b.setHours(12, 0, 0, 0) - a.setHours(12, 0, 0, 0)) / 86400000);
}

export function addDays(value, days) {
  const d = new Date(toDate(value).getTime());
  d.setDate(d.getDate() + days);
  return d;
}

export function isoDay(value = new Date()) {
  const d = toDate(value);
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${d.getFullYear()}-${m}-${day}`;
}

// ------------------------------------------------------------ agri calendar

/** Indian cropping seasons. Kharif=monsoon sown, Rabi=winter sown, Zaid=summer. */
export function currentSeason(date = new Date()) {
  const m = toDate(date).getMonth() + 1;
  if (m >= 6 && m <= 10) return 'kharif';
  if (m >= 11 || m <= 3) return 'rabi';
  return 'zaid';
}

export function seasonLabel(season) {
  return { kharif: 'Kharif', rabi: 'Rabi', zaid: 'Zaid', perennial: 'Perennial' }[season] || season;
}

// ------------------------------------------------------------------- misc

export function clamp(n, min, max) {
  return Math.min(max, Math.max(min, n));
}

/** Deterministic 0..1 from a string — stable within a calendar day. */
export function dailySeed(seedId, date = new Date()) {
  const d = toDate(date);
  const str = `${seedId}|${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;
  let hash = 2166136261;
  for (let i = 0; i < str.length; i++) {
    hash ^= str.charCodeAt(i);
    hash = Math.imul(hash, 16777619);
  }
  return ((hash >>> 0) % 100000) / 100000;
}

export function escapeHtml(str) {
  return String(str ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[c]);
}

export function uid(prefix = 'id') {
  return `${prefix}_${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}`;
}

export function titleCase(str) {
  return String(str || '').replace(/\b\w/g, (c) => c.toUpperCase());
}
