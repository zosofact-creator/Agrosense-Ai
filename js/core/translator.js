/**
 * AgroSense AI — Shared Multi-Language Translation Engine
 * Tries backend /api/agro/translate first, then falls back seamlessly to
 * direct CORS-enabled translation in the browser if cloud datacenter IPs are rate-limited.
 * Never caches untranslated fallback strings.
 */

const DELIM = '\n@@@AGRO_TR@@@\n';
const DEVA_RE = /[\u0900-\u097F]/;

function hasDevanagari(s) {
  return DEVA_RE.test(String(s || ''));
}

async function fetchDirectGoogleBatch(texts, tl) {
  const out = {};
  const chunks = [];
  let cur = [];
  let charLen = 0;

  for (const s of texts) {
    if (cur.length && (charLen + encodeURIComponent(s).length > 2200 || cur.length >= 25)) {
      chunks.push(cur);
      cur = [];
      charLen = 0;
    }
    cur.push(s);
    charLen += encodeURIComponent(s + DELIM).length;
  }
  if (cur.length) chunks.push(cur);

  const runChunk = async (batch) => {
    const joined = batch.join(DELIM);
    try {
      const url = `https://translate.googleapis.com/translate_a/single?client=gtx&sl=hi&tl=${encodeURIComponent(tl)}&dt=t&q=${encodeURIComponent(joined)}`;
      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data) && Array.isArray(data[0])) {
          const full = data[0].map((seg) => (Array.isArray(seg) && seg[0] ? seg[0] : '')).join('');
          const parts = full.split(/\s*@@@\s*AGRO_TR\s*@@@\s*/);
          if (parts.length === batch.length) {
            batch.forEach((src, i) => {
              const tr = (parts[i] || '').trim();
              if (tr && (!hasDevanagari(src) || tr !== src || tl === 'hi' || tl === 'mr' || tl === 'bho' || tl === 'mai')) {
                out[src] = tr;
              }
            });
            return;
          }
        }
      }
    } catch (_) { /* fall through to per-item if delimiter altered */ }

    await Promise.all(batch.map(async (src) => {
      try {
        const u = `https://translate.googleapis.com/translate_a/single?client=gtx&sl=hi&tl=${encodeURIComponent(tl)}&dt=t&q=${encodeURIComponent(src)}`;
        const r = await fetch(u);
        if (!r.ok) return;
        const d = await r.json();
        const tr = Array.isArray(d?.[0]) ? d[0].map((s) => s?.[0] || '').join('').trim() : '';
        if (tr && (!hasDevanagari(src) || tr !== src)) {
          out[src] = tr;
        }
      } catch (_) {}
    }));
  };

  for (let i = 0; i < chunks.length; i += 6) {
    await Promise.all(chunks.slice(i, i + 6).map(runChunk));
  }
  return out;
}

export async function translateBatch(texts, targetLang) {
  const cleanLang = String(targetLang || 'hi').split('-')[0].trim().toLowerCase() || 'hi';
  if (!Array.isArray(texts) || !texts.length || cleanLang === 'hi') {
    const identical = {};
    (texts || []).forEach((t) => { identical[String(t || '').trim()] = String(t || '').trim(); });
    return identical;
  }

  const cacheKey = `agro_tr_v3_${cleanLang}`;
  let map = {};
  try { map = JSON.parse(localStorage.getItem(cacheKey) || '{}'); } catch (_) {}

  const uniqueMissing = [];
  const seen = new Set();
  for (const raw of texts) {
    const t = String(raw || '').trim();
    if (!t || seen.has(t)) continue;
    seen.add(t);
    const cached = map[t];
    // Purge previously poisoned identical Hindi values when translating to non-Devanagari languages like en
    if (cached && !(cleanLang === 'en' && hasDevanagari(t) && cached === t)) {
      continue;
    }
    delete map[t];
    uniqueMissing.push(t);
  }

  if (uniqueMissing.length > 0) {
    // 1. Try backend /api/agro/translate unless recently observed throttled (avoids 1.6s wait on cloud IPs)
    const skipUntil = (() => { try { return Number(sessionStorage.getItem('agro_api_tr_skip_until') || 0); } catch (_) { return 0; } })();
    let backendHelped = false;
    if (Date.now() > skipUntil) {
      try {
        const apiUrl = (window.location.protocol === 'file:' ? 'http://127.0.0.1:8080' : '') + '/api/agro/translate';
        const chunks = [];
        for (let i = 0; i < uniqueMissing.length; i += 60) {
          chunks.push(uniqueMissing.slice(i, i + 60));
        }
        await Promise.all(chunks.map(async (chunk) => {
          try {
            const ctrl = new AbortController();
            const tid = setTimeout(() => ctrl.abort(), 650);
            const res = await fetch(apiUrl, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ lang: cleanLang, texts: chunk }),
              signal: ctrl.signal
            });
            clearTimeout(tid);
            if (res.ok) {
              const data = await res.json();
              const trs = data?.translations || [];
              chunk.forEach((src, idx) => {
                const tr = (trs[idx] || '').trim();
                if (tr && (!hasDevanagari(src) || tr !== src || cleanLang === 'mr' || cleanLang === 'bho' || cleanLang === 'mai')) {
                  map[src] = tr;
                  backendHelped = true;
                }
              });
            }
          } catch (_) {}
        }));
        if (!backendHelped) {
          try { sessionStorage.setItem('agro_api_tr_skip_until', String(Date.now() + 180000)); } catch (_) {}
        }
      } catch (_) {}
    }

    // 2. If backend could not translate items (e.g. cloud IP block), use browser-direct translation
    const stillMissing = uniqueMissing.filter((src) => !map[src] || (cleanLang === 'en' && hasDevanagari(src) && map[src] === src));
    if (stillMissing.length > 0) {
      const direct = await fetchDirectGoogleBatch(stillMissing, cleanLang);
      Object.assign(map, direct);
    }

    try { localStorage.setItem(cacheKey, JSON.stringify(map)); } catch (_) {}
  }

  return map;
}
