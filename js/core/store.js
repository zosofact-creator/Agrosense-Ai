/**
 * AgroSense AI — persistence layer
 *
 * Raw IndexedDB (no library) with versioned migrations, a tiny pub/sub so screens
 * re-render on write, and a localStorage mirror of the profile so the splash screen
 * can make a routing decision synchronously before IndexedDB opens.
 */

const DB_NAME = 'agrosense';
const DB_VERSION = 1;

/** store name -> { keyPath, indexes: [[name, keyPath, unique?]] } */
const SCHEMA = {
  profile: { keyPath: 'id' },
  settings: { keyPath: 'key' },
  fields: { keyPath: 'id', indexes: [['createdAt', 'createdAt']] },
  scans: { keyPath: 'id', indexes: [['createdAt', 'createdAt'], ['fieldId', 'fieldId'], ['crop', 'crop']] },
  ledger: { keyPath: 'id', indexes: [['date', 'date'], ['kind', 'kind'], ['fieldId', 'fieldId']] },
  prices: { keyPath: 'id', indexes: [['date', 'date'], ['commodity', 'commodity']] },
  notifications: { keyPath: 'id', indexes: [['createdAt', 'createdAt'], ['read', 'read']] },
  community: { keyPath: 'id', indexes: [['createdAt', 'createdAt'], ['kind', 'kind']] },
  progress: { keyPath: 'id' },
  consults: { keyPath: 'id', indexes: [['createdAt', 'createdAt'], ['status', 'status']] },
  inventory: { keyPath: 'id', indexes: [['category', 'category']] },
  tasks: { keyPath: 'id', indexes: [['dueDate', 'dueDate'], ['done', 'done']] },
  messages: { keyPath: 'id', indexes: [['timestamp', 'timestamp']] },
  produce: { keyPath: 'id', indexes: [['date', 'date']] },
  cache: { keyPath: 'key' },
};

export const STORES = Object.keys(SCHEMA);

const MIRROR_KEY = 'agro_profile_mirror';
/** Legacy key that the original prototype pages read directly. Kept in sync. */
const LEGACY_NAME_KEY = 'agro_user_name';
const AUTH_VERSION_KEY = 'agro_auth_version';
const CURRENT_AUTH_VERSION = 'v2_fresh_login';

let dbPromise = null;

function openDb() {
  if (dbPromise) return dbPromise;
  dbPromise = new Promise((resolve, reject) => {
    if (!('indexedDB' in globalThis)) {
      reject(new Error('IndexedDB unavailable'));
      return;
    }
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = (event) => {
      const db = req.result;
      // Migrations are additive: creating any store/index that does not exist yet.
      for (const [name, def] of Object.entries(SCHEMA)) {
        const store = db.objectStoreNames.contains(name)
          ? req.transaction.objectStore(name)
          : db.createObjectStore(name, { keyPath: def.keyPath });
        for (const [idxName, keyPath, unique] of def.indexes || []) {
          if (!store.indexNames.contains(idxName)) {
            store.createIndex(idxName, keyPath, { unique: Boolean(unique) });
          }
        }
      }
      void event;
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
    req.onblocked = () => reject(new Error('IndexedDB blocked by another tab'));
  }).catch((err) => {
    console.warn('[store] IndexedDB unavailable, falling back to memory:', err.message);
    dbPromise = null;
    return null;
  });
  return dbPromise;
}

// In-memory fallback so the app still runs in private-mode browsers that block IDB.
const memory = new Map();
function memKey(store, key) { return `${store}::${key}`; }

function tx(storeName, mode) {
  return openDb().then((db) => {
    if (!db) return null;
    return db.transaction(storeName, mode).objectStore(storeName);
  });
}

function request(idbRequest) {
  return new Promise((resolve, reject) => {
    idbRequest.onsuccess = () => resolve(idbRequest.result);
    idbRequest.onerror = () => reject(idbRequest.error);
  });
}

// ------------------------------------------------------------------ pub/sub

const listeners = new Map(); // storeName -> Set<fn>

/** Subscribe to writes on a store. Returns an unsubscribe function. */
export function subscribe(storeName, fn) {
  if (!listeners.has(storeName)) listeners.set(storeName, new Set());
  listeners.get(storeName).add(fn);
  return () => listeners.get(storeName)?.delete(fn);
}

function emit(storeName, detail) {
  listeners.get(storeName)?.forEach((fn) => {
    try { fn(detail); } catch (err) { console.error('[store] listener failed', err); }
  });
  listeners.get('*')?.forEach((fn) => {
    try { fn({ store: storeName, ...detail }); } catch (err) { console.error(err); }
  });
}

// ------------------------------------------------------------------- CRUD

export async function put(storeName, value) {
  const store = await tx(storeName, 'readwrite');
  if (store) {
    await request(store.put(value));
  } else {
    memory.set(memKey(storeName, value[SCHEMA[storeName].keyPath]), value);
  }
  emit(storeName, { type: 'put', value });
  return value;
}

export const add = put;

export async function putAll(storeName, values) {
  if (!values.length) return values;
  const store = await tx(storeName, 'readwrite');
  if (store) {
    await Promise.all(values.map((v) => request(store.put(v))));
  } else {
    values.forEach((v) => memory.set(memKey(storeName, v[SCHEMA[storeName].keyPath]), v));
  }
  emit(storeName, { type: 'putAll', values });
  return values;
}

export async function get(storeName, key) {
  const store = await tx(storeName, 'readonly');
  if (!store) return memory.get(memKey(storeName, key)) ?? null;
  return (await request(store.get(key))) ?? null;
}

export async function all(storeName) {
  const store = await tx(storeName, 'readonly');
  if (!store) {
    const prefix = `${storeName}::`;
    return [...memory.entries()].filter(([k]) => k.startsWith(prefix)).map(([, v]) => v);
  }
  return (await request(store.getAll())) || [];
}

export async function remove(storeName, key) {
  const store = await tx(storeName, 'readwrite');
  if (store) await request(store.delete(key));
  else memory.delete(memKey(storeName, key));
  emit(storeName, { type: 'remove', key });
}

export async function clear(storeName) {
  const store = await tx(storeName, 'readwrite');
  if (store) await request(store.clear());
  else {
    const prefix = `${storeName}::`;
    [...memory.keys()].filter((k) => k.startsWith(prefix)).forEach((k) => memory.delete(k));
  }
  emit(storeName, { type: 'clear' });
}

export async function count(storeName) {
  const store = await tx(storeName, 'readonly');
  if (!store) return (await all(storeName)).length;
  return request(store.count());
}

// ------------------------------------------------------------------ profile

export const DEFAULT_FARMER_PROFILE = {
  id: 'me',
  name: 'रमेश कुमार',
  phone: '9876543210',
  lang: 'hi',
  state: 'Bihar',
  district: 'Patna',
  village: 'दानापुर (Danapur)',
  land: 2.5,
  crops: 'धान, गेहूं, मक्का, आलू, टमाटर',
  livestock: 'गाय (2), भैंस (1)',
  areaUnit: 'Acre',
  hasPin: false,
  createdAt: Date.now(),
};

/**
 * The single farmer profile. Shape:
 * { id:'me', name, phone, lang, state, district, lat, lon, crops[], livestock[],
 *   areaUnit, pinHash, pinSalt, createdAt, updatedAt, accessibility:{largeText,highContrast} }
 */
function isLegacyUnverifiedSeed(profile) {
  if (!profile || !profile.name) return true;
  try {
    if (localStorage.getItem(AUTH_VERSION_KEY) !== CURRENT_AUTH_VERSION) return true;
  } catch { /* ignore */ }
  return profile.name === 'रमेश कुमार' && String(profile.phone || '') === '9876543210' && !profile.phoneVerified;
}

export async function getProfile() {
  try {
    if (localStorage.getItem(AUTH_VERSION_KEY) !== CURRENT_AUTH_VERSION) {
      await wipeAll().catch(() => {});
      return null;
    }
  } catch { /* ignore */ }
  const stored = await get('profile', 'me');
  if (stored && stored.name && !isLegacyUnverifiedSeed(stored)) {
    writeMirror(stored);
    return stored;
  }
  const mirror = readMirror();
  if (mirror && mirror.name && !isLegacyUnverifiedSeed(mirror)) return mirror;
  return null;
}

/** Synchronous best-effort read for the splash screen route guard. */
export function readMirror() {
  try {
    if (localStorage.getItem(AUTH_VERSION_KEY) !== CURRENT_AUTH_VERSION) {
      return null;
    }
    const raw = localStorage.getItem(MIRROR_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && parsed.name && !isLegacyUnverifiedSeed(parsed)) return parsed;
    }
    const legacyName = localStorage.getItem(LEGACY_NAME_KEY);
    if (legacyName && legacyName.trim() && legacyName.trim() !== 'रमेश कुमार') {
      return {
        id: 'me',
        name: legacyName.trim(),
        phone: localStorage.getItem('agro_user_phone') || '',
        lang: localStorage.getItem('agro_lang') || 'hi',
        state: localStorage.getItem('agro_user_state') || '',
        district: localStorage.getItem('agro_user_district') || '',
        village: localStorage.getItem('agro_user_village') || '',
        land: localStorage.getItem('agro_user_land') || '',
        crops: localStorage.getItem('agro_user_crops') || '',
        hasPin: false,
      };
    }
  } catch {
    return null;
  }
  return null;
}

export async function saveProfile(patch) {
  const current = (await getProfile()) || { id: 'me', createdAt: Date.now() };
  const next = { ...current, ...patch, id: 'me', updatedAt: Date.now() };
  if (next.name) {
    try { localStorage.setItem(AUTH_VERSION_KEY, CURRENT_AUTH_VERSION); } catch { /* ignore */ }
  }
  writeMirror(next);
  try {
    await put('profile', next);
  } catch (e) {
    console.warn('[store] IndexedDB profile write note:', e);
  }
  return next;
}

function writeMirror(profile) {
  try {
    // Mirror only what the splash guard and legacy pages need — never the PIN hash.
    const { pinHash, pinSalt, ...safe } = profile;
    localStorage.setItem(MIRROR_KEY, JSON.stringify({ ...safe, hasPin: Boolean(pinHash) }));
    if (profile.name) localStorage.setItem(LEGACY_NAME_KEY, profile.name);
    if (profile.phone !== undefined) localStorage.setItem('agro_user_phone', String(profile.phone || ''));
    if (profile.state !== undefined) localStorage.setItem('agro_user_state', String(profile.state || ''));
    if (profile.district !== undefined) localStorage.setItem('agro_user_district', String(profile.district || ''));
    if (profile.village !== undefined) localStorage.setItem('agro_user_village', String(profile.village || ''));
    if (profile.land !== undefined) localStorage.setItem('agro_user_land', String(profile.land || ''));
    if (profile.crops !== undefined) localStorage.setItem('agro_user_crops', String(profile.crops || ''));
    if (profile.lang) localStorage.setItem('agro_lang', profile.lang);
  } catch { /* storage full or blocked — non-fatal */ }
}

// ----------------------------------------------------------------- settings

export async function getSetting(key, fallback = null) {
  const row = await get('settings', key);
  return row ? row.value : fallback;
}

export async function setSetting(key, value) {
  await put('settings', { key, value, updatedAt: Date.now() });
  return value;
}

// -------------------------------------------------------------- TTL cache

export async function cacheGet(key, maxAgeMs) {
  const row = await get('cache', key);
  if (!row) return null;
  if (maxAgeMs && Date.now() - row.savedAt > maxAgeMs) return { ...row, stale: true };
  return row;
}

export async function cacheSet(key, value) {
  const row = { key, value, savedAt: Date.now() };
  await put('cache', row);
  return row;
}

// ----------------------------------------------------- export / import / wipe

export async function exportAll() {
  const data = {};
  for (const name of STORES) {
    if (name === 'cache') continue; // derived, no value in a backup
    data[name] = await all(name);
  }
  return {
    app: 'AgroSense AI',
    schemaVersion: DB_VERSION,
    exportedAt: new Date().toISOString(),
    data,
  };
}

export async function importAll(payload, { merge = false } = {}) {
  if (!payload || typeof payload !== 'object' || !payload.data) {
    throw new Error('Not an AgroSense backup file');
  }
  for (const [name, rows] of Object.entries(payload.data)) {
    if (!STORES.includes(name) || !Array.isArray(rows)) continue;
    if (!merge) await clear(name);
    await putAll(name, rows);
  }
  const profile = await getProfile();
  if (profile) writeMirror(profile);
  return true;
}

export async function wipeAll() {
  for (const name of STORES) await clear(name);
  try {
    const keysToClear = [
      MIRROR_KEY,
      LEGACY_NAME_KEY,
      'agro_user_phone',
      'agro_user_state',
      'agro_user_district',
      'agro_user_village',
      'agro_user_land',
      'agro_user_crops',
      'agro_user_lat',
      'agro_user_lon',
      'agro_auth_phone',
      'agro_auth_token',
      'agro_lang',
      'agro_session_until',
      AUTH_VERSION_KEY,
    ];
    keysToClear.forEach((k) => localStorage.removeItem(k));
    sessionStorage.removeItem('agro_session_until');
  } catch { /* ignore */ }
  memory.clear();
}

// ------------------------------------------------------------ notifications

export async function notify({ title, body, kind = 'info', icon = '🔔', link = null, meta = null }) {
  const row = {
    id: `n_${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`,
    title, body, kind, icon, link, meta,
    read: 0, // IndexedDB indexes cannot key on booleans
    createdAt: Date.now(),
  };
  await put('notifications', row);
  return row;
}

export async function unreadCount() {
  const rows = await all('notifications');
  return rows.filter((r) => !r.read).length;
}

export async function markRead(id) {
  const row = await get('notifications', id);
  if (row && !row.read) await put('notifications', { ...row, read: 1, readAt: Date.now() });
}

export async function markAllRead() {
  const rows = await all('notifications');
  await putAll('notifications', rows.map((r) => (r.read ? r : { ...r, read: 1, readAt: Date.now() })));
}

/** De-duplicates advisory notifications so the engine can run on every page load. */
export async function notifyOnce(dedupeKey, payload) {
  const seen = (await getSetting('notifyDedupe', {})) || {};
  const today = new Date().toISOString().slice(0, 10);
  if (seen[dedupeKey] === today) return null;
  seen[dedupeKey] = today;
  // Keep the ledger small — drop keys older than 30 days.
  const cutoff = new Date(Date.now() - 30 * 86400000).toISOString().slice(0, 10);
  for (const [k, v] of Object.entries(seen)) if (v < cutoff) delete seen[k];
  await setSetting('notifyDedupe', seen);
  return notify(payload);
}
