/**
 * AgroSense AI — local authentication
 *
 * There is no server and no account. The farmer's data lives in IndexedDB on this
 * device, and the PIN gates access to it. The PIN is never stored — only a
 * PBKDF2-SHA-256 hash of it with a per-device random salt, so reading the database
 * does not reveal the PIN.
 *
 * WebCrypto needs a secure context (https or localhost). Opening the app straight
 * from file:// gives no crypto.subtle, so we fall back to a clearly-labelled weaker
 * digest rather than storing the PIN in the clear.
 */

import { getProfile, saveProfile, getSetting, setSetting, wipeAll, readMirror } from './store.js';

const ITERATIONS = 150000;
const MAX_ATTEMPTS = 5;
const LOCKOUT_MS = 60000;
const SESSION_KEY = 'agro_session_until';
const SESSION_MS = 30 * 60 * 1000; // re-ask for the PIN after 30 idle minutes

const subtle = globalThis.crypto?.subtle || null;

function randomSalt() {
  const bytes = new Uint8Array(16);
  (globalThis.crypto || { getRandomValues: (b) => b.forEach((_, i) => { b[i] = Math.floor(Math.random() * 256); }) })
    .getRandomValues(bytes);
  return [...bytes].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function hex(buffer) {
  return [...new Uint8Array(buffer)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

/** FNV-1a over pin+salt, iterated. Only used where crypto.subtle is unavailable. */
function weakHash(pin, salt) {
  let out = `${salt}:${pin}`;
  for (let round = 0; round < 5000; round++) {
    let h = 2166136261;
    for (let i = 0; i < out.length; i++) {
      h ^= out.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    out = `${(h >>> 0).toString(16)}${salt}`;
  }
  return `weak$${out}`;
}

async function hashPin(pin, salt) {
  if (!subtle) return weakHash(pin, salt);
  const enc = new TextEncoder();
  const key = await subtle.importKey('raw', enc.encode(pin), 'PBKDF2', false, ['deriveBits']);
  const bits = await subtle.deriveBits(
    { name: 'PBKDF2', salt: enc.encode(salt), iterations: ITERATIONS, hash: 'SHA-256' },
    key,
    256,
  );
  return `pbkdf2$${ITERATIONS}$${hex(bits)}`;
}

/** Constant-time-ish string compare so timing does not leak the hash. */
function sameHash(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

export function isValidPin(pin) {
  return /^\d{4}$/.test(String(pin ?? ''));
}

/** True once onboarding has stored a name. */
export async function hasProfile() {
  const profile = await getProfile();
  return Boolean(profile?.name);
}

/** Synchronous variant for the splash screen, before IndexedDB opens. */
export function hasProfileSync() {
  const mirror = readMirror();
  return Boolean(mirror?.name);
}

export async function hasPin() {
  const profile = await getProfile();
  return Boolean(profile?.pinHash);
}

export function hasPinSync() {
  return Boolean(readMirror()?.hasPin);
}

export async function setPin(pin) {
  if (!isValidPin(pin)) throw new Error('PIN must be exactly 4 digits');
  const salt = randomSalt();
  const pinHash = await hashPin(pin, salt);
  await saveProfile({ pinSalt: salt, pinHash });
  startSession();
  return true;
}

export async function changePin(currentPin, nextPin) {
  const ok = await verifyPin(currentPin, { countAttempt: false });
  if (!ok.ok) return { ok: false, reason: 'wrong' };
  if (!isValidPin(nextPin)) return { ok: false, reason: 'invalid' };
  await setPin(nextPin);
  return { ok: true };
}

/**
 * Check a PIN. Returns { ok, attemptsLeft, lockedForMs }.
 * Failed attempts are counted in the settings store so a page reload cannot reset them.
 */
export async function verifyPin(pin, { countAttempt = true } = {}) {
  const lock = (await getSetting('pinLock', null)) || { failures: 0, until: 0 };
  const now = Date.now();
  if (lock.until && lock.until > now) {
    return { ok: false, attemptsLeft: 0, lockedForMs: lock.until - now };
  }

  const profile = await getProfile();
  if (!profile?.pinHash || !profile?.pinSalt) return { ok: true, attemptsLeft: MAX_ATTEMPTS, lockedForMs: 0 };

  const candidate = await hashPin(String(pin), profile.pinSalt);
  if (sameHash(candidate, profile.pinHash)) {
    await setSetting('pinLock', { failures: 0, until: 0 });
    startSession();
    return { ok: true, attemptsLeft: MAX_ATTEMPTS, lockedForMs: 0 };
  }

  if (!countAttempt) return { ok: false, attemptsLeft: MAX_ATTEMPTS - lock.failures, lockedForMs: 0 };

  const failures = lock.failures + 1;
  const lockedOut = failures >= MAX_ATTEMPTS;
  await setSetting('pinLock', {
    failures: lockedOut ? 0 : failures,
    until: lockedOut ? now + LOCKOUT_MS : 0,
  });
  return {
    ok: false,
    attemptsLeft: Math.max(0, MAX_ATTEMPTS - failures),
    lockedForMs: lockedOut ? LOCKOUT_MS : 0,
  };
}

// --------------------------------------------------------------- session

export function startSession() {
  try { sessionStorage.setItem(SESSION_KEY, String(Date.now() + SESSION_MS)); } catch { /* ignore */ }
}

export function touchSession() {
  if (isSessionActive()) startSession();
}

export function isSessionActive() {
  try {
    const until = Number(sessionStorage.getItem(SESSION_KEY) || 0);
    return until > Date.now();
  } catch {
    return false;
  }
}

export function endSession() {
  try { sessionStorage.removeItem(SESSION_KEY); } catch { /* ignore */ }
}

/**
 * What the splash screen should do. Synchronous on purpose — it runs before the
 * database is open, from the localStorage mirror.
 *   'login' | 'lock' | 'dashboard'
 */
export function bootTarget() {
  if (!hasProfileSync()) return 'login';
  if (hasPinSync() && !isSessionActive()) return 'lock';
  return 'dashboard';
}

/**
 * Guard a page. Returns true when the caller may render.
 * Redirects to login or the lock screen otherwise.
 */
export async function requireUnlocked({ redirect = true } = {}) {
  if (!(await hasProfile())) {
    if (redirect) {
      const curPage = window.location.pathname.split('/').pop() || 'dashboard.html';
      window.location.replace(`login.html?next=${encodeURIComponent(curPage)}`);
    }
    return false;
  }
  if ((await hasPin()) && !isSessionActive()) {
    if (redirect) window.location.replace(`onboarding.html?lock=1&next=${encodeURIComponent(window.location.pathname.split('/').pop())}`);
    return false;
  }
  touchSession();
  return true;
}

/** Sign out keeps the farm data; only the session and PIN gate are cleared. */
export function signOut() {
  endSession();
}

/** Destructive: erases every local record. Used by "forgot PIN" and profile reset. */
export async function resetEverything() {
  endSession();
  await wipeAll();
}
