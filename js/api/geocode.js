/**
 * AgroSense AI — geocoding
 *
 * Open-Meteo's geocoding API (keyless) resolves a district name to real coordinates,
 * replacing the prototype's hardcoded Patna lat/lon. Results are cached, and the
 * offline path falls back to the district centroids bundled in data/geo.js.
 */

import { getJson, query, isOnline } from './net.js';

const SEARCH_URL = 'https://geocoding-api.open-meteo.com/v1/search';
const CACHE_MS = 30 * 24 * 60 * 60 * 1000; // place coordinates do not move

/**
 * Look up a place. Restricted to India, so "Nashik" cannot resolve to Nashik, Ohio.
 * Returns [{ name, admin1, admin2, lat, lon, population }].
 */
export async function searchPlace(name, { count = 8 } = {}) {
  const term = String(name || '').trim();
  if (term.length < 2) return [];

  const url = `${SEARCH_URL}?${query({
    name: term,
    count,
    language: 'en',
    format: 'json',
    countryCode: 'IN',
  })}`;

  const res = await getJson(url, { cacheKey: `geo:${term.toLowerCase()}`, maxAge: CACHE_MS });
  const results = res.data?.results;
  if (!Array.isArray(results)) return [];

  return results.map((r) => ({
    name: r.name,
    admin1: r.admin1 || '',   // state
    admin2: r.admin2 || '',   // district
    lat: r.latitude,
    lon: r.longitude,
    elevation: r.elevation,
    population: r.population || 0,
    timezone: r.timezone,
  }));
}

/**
 * Resolve "district, state" to coordinates. Falls back to the bundled centroid
 * so onboarding still completes with no network.
 */
export async function resolveDistrict(district, state, fallbackCentroid = null) {
  if (isOnline()) {
    const hits = await searchPlace(`${district} ${state}`);
    // Prefer a hit whose admin1 actually matches the chosen state.
    const inState = hits.find((h) => h.admin1 && stateMatches(h.admin1, state));
    const chosen = inState || hits[0];
    if (chosen) {
      return { lat: chosen.lat, lon: chosen.lon, resolved: 'geocode', label: `${chosen.name}, ${chosen.admin1}` };
    }
  }
  if (fallbackCentroid) {
    return { lat: fallbackCentroid[0], lon: fallbackCentroid[1], resolved: 'bundled', label: `${district}, ${state}` };
  }
  return null;
}

function stateMatches(a, b) {
  const norm = (s) => String(s).toLowerCase().replace(/[^a-z]/g, '');
  return norm(a) === norm(b) || norm(a).includes(norm(b)) || norm(b).includes(norm(a));
}

/** Browser GPS, promisified, with a sane timeout. */
export function currentPosition({ timeout = 12000 } = {}) {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error('Geolocation unsupported'));
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => resolve({
        lat: pos.coords.latitude,
        lon: pos.coords.longitude,
        accuracy: pos.coords.accuracy,
      }),
      (err) => reject(new Error(err.message || 'Location unavailable')),
      { enableHighAccuracy: true, timeout, maximumAge: 300000 },
    );
  });
}

/**
 * Nearest bundled district to a GPS fix, so "use my location" can fill in the
 * state/district dropdowns without a reverse-geocoding API.
 */
export function nearestDistrict(lat, lon, districtIndex) {
  let best = null;
  let bestKm = Infinity;
  for (const entry of districtIndex) {
    const km = haversine(lat, lon, entry.lat, entry.lon);
    if (km < bestKm) { bestKm = km; best = entry; }
  }
  return best ? { ...best, distanceKm: Math.round(bestKm) } : null;
}

export function haversine(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLon = ((lon2 - lon1) * Math.PI) / 180;
  const a = Math.sin(dLat / 2) ** 2
    + Math.cos((lat1 * Math.PI) / 180) * Math.cos((lat2 * Math.PI) / 180) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
}
