/**
 * AgroSense AI — network helper
 *
 * Every remote call goes through here: timeout, one retry on transient failure,
 * and an IndexedDB cache so a page that has been opened once keeps working offline.
 * No API keys are used anywhere in this app.
 */

import { cacheGet, cacheSet } from '../core/store.js';

const DEFAULT_TIMEOUT = 12000;

export function isOnline() {
  return navigator.onLine !== false;
}

async function fetchWithTimeout(url, { timeout = DEFAULT_TIMEOUT, ...options } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res;
  } finally {
    clearTimeout(timer);
  }
}

/**
 * GET JSON with cache-first-on-failure semantics.
 *
 *   { cacheKey, maxAge }  cache the response and serve it when the network fails
 *   { staleWhileRevalidate } return the cached copy immediately if it is fresh
 *
 * Resolves to { data, fromCache, stale, savedAt } — callers can badge stale data.
 */
export async function getJson(url, { cacheKey = null, maxAge = 0, retries = 1, timeout = DEFAULT_TIMEOUT } = {}) {
  if (cacheKey && maxAge) {
    const hit = await cacheGet(cacheKey, maxAge);
    if (hit && !hit.stale) {
      return { data: hit.value, fromCache: true, stale: false, savedAt: hit.savedAt };
    }
  }

  if (!isOnline()) return cacheFallback(cacheKey, new Error('offline'));

  let lastError = null;
  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      const res = await fetchWithTimeout(url, { timeout });
      const data = await res.json();
      if (cacheKey) await cacheSet(cacheKey, data);
      return { data, fromCache: false, stale: false, savedAt: Date.now() };
    } catch (err) {
      lastError = err;
      // Back off briefly; a second immediate attempt usually fails the same way.
      if (attempt < retries) await new Promise((r) => setTimeout(r, 600 * (attempt + 1)));
    }
  }
  return cacheFallback(cacheKey, lastError);
}

async function cacheFallback(cacheKey, error) {
  if (cacheKey) {
    const hit = await cacheGet(cacheKey, 0);
    if (hit) {
      return { data: hit.value, fromCache: true, stale: true, savedAt: hit.savedAt, error };
    }
  }
  return { data: null, fromCache: false, stale: false, savedAt: 0, error };
}

/** Build a query string, dropping empty values. Arrays join with commas (Open-Meteo style). */
export function query(params) {
  const parts = [];
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === '') continue;
    parts.push(`${key}=${encodeURIComponent(Array.isArray(value) ? value.join(',') : value)}`);
  }
  return parts.join('&');
}
