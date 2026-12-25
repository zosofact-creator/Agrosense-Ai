/**
 * AgroSense AI — service worker
 *
 * The prototype precached absolute paths ("/index.html") with a network-first
 * strategy and no offline fallback, so it broke on any subpath deployment and
 * showed a blank page with no network. This version:
 *   - uses relative URLs, resolved against the SW scope, so GitHub Pages project
 *     sites and the domain root both work
 *   - precaches per-file with allSettled, so one missing asset cannot fail install
 *   - serves the app shell stale-while-revalidate (instant, then updates)
 *   - caches Open-Meteo responses so weather, soil and ET0 survive going offline
 *   - falls back to offline.html for any navigation it cannot satisfy
 */

const VERSION = 'v3.10.0';
const SHELL_CACHE = `agrosense-shell-${VERSION}`;
const ASSET_CACHE = `agrosense-assets-${VERSION}`;
const FONT_CACHE = 'agrosense-fonts-v1';   // fonts are immutable; keep across versions
const API_CACHE = 'agrosense-api-v1';      // weather data; pruned by age, not version

const OWNED_CACHES = [SHELL_CACHE, ASSET_CACHE, FONT_CACHE, API_CACHE];

const API_HOSTS = ['api.open-meteo.com', 'geocoding-api.open-meteo.com'];
const FONT_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com'];

const API_MAX_AGE = 6 * 60 * 60 * 1000; // serve cached weather up to 6h old when offline

/** Must-have shell. If any of these fail, the app cannot boot, so install fails. */
const CRITICAL = [
  './',
  './index.html',
  './offline.html',
  './styles.css',
  './css/app.css',
  './manifest.json',
];

/** Everything else: precached best-effort so the first offline load still works. */
const PRECACHE = [
  // pages
  './pages/login.html',
  './pages/onboarding.html',
  './pages/dashboard.html',
  './pages/scan-crop.html',
  './pages/scan-livestock.html',
  './pages/disease-db.html',
  './pages/market.html',
  './pages/chat.html',
  './pages/field.html',
  './pages/farm.html',
  './pages/insurance-claim.html',
  './pages/drone-machinery.html',
  './pages/expert.html',
  './pages/learn.html',
  './pages/community.html',
  './pages/profile.html',
  './pages/notifications.html',
  './pages/alert-detail.html',
  './pages/more.html',
  './pages/admin.html',

  // core
  './js/core/format.js',
  './js/core/store.js',
  './js/core/i18n.js',
  './js/core/nav.js',
  './js/core/auth.js',
  './js/core/sw-register.js',
  './js/core/translator.js',

  // api
  './js/api/net.js',
  './js/api/weather.js',
  './js/api/geocode.js',

  // data
  './js/data/diseases.js',
  './js/data/crops.js',
  './js/data/geo.js',
  './js/data/locale/hi.js',
  './js/data/locale/en.js',
  './js/data/locale/mr.js',
  './js/data/locale/bn.js',
  './js/data/locale/pa.js',
  './js/data/locale/te.js',
  './js/data/locale/ta.js',
  './js/data/locale/gu.js',
  './js/data/locale/bho.js',
  './js/data/locale/kn.js',
  './js/data/locale/mai.js',
  './js/data/locale/ml.js',
  './js/data/locale/or.js',
  './js/data/universal-diseases.js',
  './js/data/disease-i18n.js',
  './js/data/outbreaks.js',
  './js/data/agri-products.js',
  './js/ai/live-camera-coach.js',

  // ui & avatar engine
  './js/ui/shell.js',
  './js/ui/sheet.js',
  './js/ui/voice.js',
  './js/ui/avatar.js',
  './js/gis/farm-gis.js',
  './js/data/predictive-engine.js',
  './lib/leaflet/leaflet.css',
  './lib/leaflet/leaflet.js',
  './js/data/expert-knowledge.js',

  // avatars & icons (private farmer media is never precached publicly)
  './assets/avatars/dayal_ji.jpg',
  './assets/avatars/shanti_didi.jpg',
  './assets/icons/icon-192.png',
  './assets/icons/icon-512.png',
  './assets/icons/maskable-192.png',
  './assets/icons/favicon-32.png',
  './assets/icons/apple-touch-icon.png',

  // 100% Offline Pre-Rendered Studio Audio Suite (Dayal Ji & Shanti Didi)
  './assets/audio/dayal_ji_greeting.mp3',
  './assets/audio/dayal_ji_dashboard_welcome.mp3',
  './assets/audio/dayal_ji_chat_welcome.mp3',
  './assets/audio/dayal_ji_chat_intro.mp3',
  './assets/audio/dayal_ji_scan_prompt.mp3',
  './assets/audio/dayal_ji_welcome_voice.mp3',
  './assets/audio/dayal_ji_dash_summary.mp3',
  './assets/audio/dayal_ji_daily_advisory.mp3',
  './assets/audio/dayal_ji_emergency_virus.mp3',
  './assets/audio/dayal_ji_wheat_advice.mp3',
  './assets/audio/dayal_ji_potato_advice.mp3',
  './assets/audio/dayal_ji_organic_advice.mp3',
  './assets/audio/dayal_ji_market_advice.mp3',
  './assets/audio/shanti_didi_greeting.mp3',
  './assets/audio/shanti_didi_dashboard_welcome.mp3',
  './assets/audio/shanti_didi_chat_welcome.mp3',
  './assets/audio/shanti_didi_chat_intro.mp3',
  './assets/audio/shanti_didi_scan_prompt.mp3',
  './assets/audio/shanti_didi_welcome_voice.mp3',
  './assets/audio/shanti_didi_dash_summary.mp3',
  './assets/audio/shanti_didi_daily_advisory.mp3',
  './assets/audio/shanti_didi_emergency_virus.mp3',
  './assets/audio/shanti_didi_wheat_advice.mp3',
  './assets/audio/shanti_didi_potato_advice.mp3',
  './assets/audio/shanti_didi_organic_advice.mp3',
  './assets/audio/shanti_didi_market_advice.mp3',
];

// ------------------------------------------------------------------- install

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(SHELL_CACHE);
    // Critical assets: a failure here means a broken install, so let it throw.
    await cache.addAll(CRITICAL.map(bust));

    // Best-effort for the rest — a page that does not exist yet must not block install.
    const results = await Promise.allSettled(PRECACHE.map((url) => cache.add(bust(url))));
    const failed = results.filter((r) => r.status === 'rejected').length;
    if (failed) console.warn(`[sw] ${failed}/${PRECACHE.length} optional assets not precached`);

    await self.skipWaiting();
  })());
});

/** Cache-bust the precache fetch itself so an update never reuses an HTTP-cached copy. */
function bust(url) {
  return new Request(url, { cache: 'reload' });
}

// ------------------------------------------------------------------ activate

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(
      names
        .filter((n) => n.startsWith('agrosense-') && !OWNED_CACHES.includes(n))
        .map((n) => caches.delete(n)),
    );
    if (self.registration.navigationPreload) {
      await self.registration.navigationPreload.enable().catch(() => { });
    }
    await self.clients.claim();
  })());
});

self.addEventListener('message', (event) => {
  if (event.data === 'SKIP_WAITING') self.skipWaiting();
  if (event.data === 'CLEAR_API_CACHE') caches.delete(API_CACHE);
});

// --------------------------------------------------------------------- fetch

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);

  // Never touch chrome-extension:, data:, blob: and friends.
  if (!url.protocol.startsWith('http')) return;

  if (request.mode === 'navigate') {
    event.respondWith(handleNavigation(event));
    return;
  }
  if (API_HOSTS.includes(url.hostname)) {
    event.respondWith(handleApi(request));
    return;
  }
  if (FONT_HOSTS.includes(url.hostname)) {
    event.respondWith(cacheFirst(request, FONT_CACHE));
    return;
  }
  if (url.origin === self.location.origin) {
    if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/assets/farmers/')) {
      return;
    }
    if (request.headers.has('range') || url.pathname.endsWith('.mp3')) {
      event.respondWith(handleRangeRequest(request, ASSET_CACHE));
      return;
    }
    // Always try network first for app code/styles/manifests so updates apply on first open
    if (/\.(js|css|json|html)$/i.test(url.pathname)) {
      event.respondWith(networkFirstAsset(request, ASSET_CACHE, event));
      return;
    }
    event.respondWith(staleWhileRevalidate(request, ASSET_CACHE));
  }
  // Anything else (e.g. wa.me) goes straight to the network.
});

function sleepMs(ms) {
  return new Promise((resolve) => setTimeout(() => resolve(null), ms));
}

/**
 * App shell: serve fresh page quickly when online; if server is sleeping/slow (>1.8s),
 * return cached page immediately while letting the wake-up fetch complete in background.
 */
async function handleNavigation(event) {
  const { request } = event;
  const shellCache = await caches.open(SHELL_CACHE);
  const assetCache = await caches.open(ASSET_CACHE);

  const cached = (await shellCache.match(request, { ignoreSearch: true }))
    || (await assetCache.match(request, { ignoreSearch: true }));

  const bgNetwork = (async () => {
    try {
      const preloaded = await event.preloadResponse;
      if (preloaded && preloaded.ok) {
        shellCache.put(stripQuery(request), preloaded.clone());
        return preloaded;
      }
      const response = await fetch(request);
      if (response && response.ok) {
        shellCache.put(stripQuery(request), response.clone());
        return response;
      }
    } catch {
      // Network slow/sleeping or offline
    }
    return null;
  })();

  if (typeof event.waitUntil === 'function') {
    event.waitUntil(bgNetwork);
  }

  const fresh = cached
    ? await Promise.race([bgNetwork, sleepMs(1800)])
    : await Promise.race([bgNetwork, sleepMs(35000)]);
  if (fresh) return fresh;
  if (cached) return cached;

  // Fallback to cached dashboard or index page before showing offline screen
  const appShellFallback = (await shellCache.match('./pages/dashboard.html'))
    || (await shellCache.match('./index.html'));
  if (appShellFallback) return appShellFallback;

  // Final fallback: offline screen
  return (await shellCache.match('./offline.html'))
    || new Response('Offline', { status: 503, headers: { 'Content-Type': 'text/plain' } });
}

/**
 * Open-Meteo: try the network, cache what comes back, and on failure serve the
 * last good response with an `X-From-Cache` header the app can surface as "as of…".
 */
async function handleApi(request) {
  const cache = await caches.open(API_CACHE);
  try {
    const response = await fetch(request);
    if (response.ok) {
      const stamped = await withTimestamp(response.clone());
      await cache.put(request, stamped);
    }
    return response;
  } catch {
    const cached = await cache.match(request);
    if (!cached) {
      return new Response(JSON.stringify({ error: 'offline' }), {
        status: 503,
        headers: { 'Content-Type': 'application/json' },
      });
    }
    const savedAt = Number(cached.headers.get('X-Cached-At') || 0);
    const age = Date.now() - savedAt;
    const headers = new Headers(cached.headers);
    headers.set('X-From-Cache', '1');
    headers.set('X-Cache-Age', String(age));
    // Still returned when older than API_MAX_AGE — stale weather beats no weather —
    // but the header lets the UI say how old it is.
    return new Response(await cached.blob(), { status: 200, headers });
  }
}

async function withTimestamp(response) {
  const headers = new Headers(response.headers);
  headers.set('X-Cached-At', String(Date.now()));
  return new Response(await response.blob(), { status: response.status, headers });
}

async function cacheFirst(request, cacheName) {
  const cache = await caches.open(cacheName);
  const cached = await cache.match(request);
  if (cached) return cached;
  try {
    const response = await fetch(request);
    if (response.ok || response.type === 'opaque') await cache.put(request, response.clone());
    return response;
  } catch {
    return cached || Response.error();
  }
}

async function networkFirstAsset(request, cacheName, event = null) {
  const cache = await caches.open(cacheName);
  const shell = await caches.open(SHELL_CACHE);
  const cached = (await cache.match(request)) || (await shell.match(request));
  const bgFetch = (async () => {
    try {
      const response = await fetch(request, { cache: 'no-cache' });
      if (response && response.ok) {
        cache.put(request, response.clone());
        return response;
      }
    } catch {
      // Offline fallback
    }
    return null;
  })();

  if (event && typeof event.waitUntil === 'function') {
    event.waitUntil(bgFetch);
  }

  const fresh = cached
    ? await Promise.race([bgFetch, sleepMs(900)])
    : await Promise.race([bgFetch, sleepMs(25000)]);
  if (fresh) return fresh;
  return cached || new Response('', { status: 504, statusText: 'Offline' });
}

async function staleWhileRevalidate(request, cacheName) {
  const cache = await caches.open(cacheName);
  const shell = await caches.open(SHELL_CACHE);
  const cached = (await cache.match(request)) || (await shell.match(request));

  const network = fetch(request)
    .then((response) => {
      if (response.ok) cache.put(request, response.clone());
      return response;
    })
    .catch(() => null);

  if (cached) return cached;
  const fresh = await network;
  return fresh || new Response('', { status: 504, statusText: 'Offline' });
}

async function handleRangeRequest(request, cacheName) {
  const cache = await caches.open(cacheName);
  const shell = await caches.open(SHELL_CACHE);
  let response = (await cache.match(request, { ignoreSearch: true })) || (await shell.match(request, { ignoreSearch: true }));

  if (!response) {
    try {
      response = await fetch(request);
      if (response && response.ok) {
        cache.put(stripQuery(request), response.clone());
      }
      return response;
    } catch {
      return new Response('', { status: 504, statusText: 'Offline Audio' });
    }
  }

  const rangeHeader = request.headers.get('range');
  if (!rangeHeader) {
    return response;
  }

  const arrayBuffer = await response.arrayBuffer();
  const total = arrayBuffer.byteLength;
  const bytes = rangeHeader.replace(/bytes=/, '').split('-');
  const start = parseInt(bytes[0], 10) || 0;
  const end = bytes[1] ? parseInt(bytes[1], 10) : total - 1;

  if (start >= total || end >= total || start > end) {
    return new Response('', {
      status: 416,
      statusText: 'Range Not Satisfiable',
      headers: { 'Content-Range': `bytes */${total}` }
    });
  }

  const sliced = arrayBuffer.slice(start, end + 1);
  return new Response(sliced, {
    status: 206,
    statusText: 'Partial Content',
    headers: {
      'Content-Type': response.headers.get('Content-Type') || 'audio/mpeg',
      'Content-Range': `bytes ${start}-${end}/${total}`,
      'Content-Length': String(sliced.byteLength),
      'Accept-Ranges': 'bytes',
      'X-From-Cache': '1'
    }
  });
}

function stripQuery(request) {
  const url = new URL(request.url);
  url.search = '';
  return new Request(url.toString(), { credentials: 'same-origin' });
}

// Keep the weather cache from growing without bound.
self.addEventListener('periodicsync', (event) => {
  if (event.tag !== 'prune-api-cache') return;
  event.waitUntil((async () => {
    const cache = await caches.open(API_CACHE);
    for (const request of await cache.keys()) {
      const hit = await cache.match(request);
      const savedAt = Number(hit?.headers.get('X-Cached-At') || 0);
      if (Date.now() - savedAt > API_MAX_AGE * 4) await cache.delete(request);
    }
  })());
});
