import asyncio
import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sys
import threading
import time
import unicodedata
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

_LAZY_MOD_LOCK = threading.Lock()
_EDGE_TTS_MOD = None
_CV_ANALYZE_FN = None
_EXPERT_SOLVE_FN = None
_GEMINI_MOD = None


def _get_edge_tts():
    global _EDGE_TTS_MOD
    if _EDGE_TTS_MOD is None:
        with _LAZY_MOD_LOCK:
            if _EDGE_TTS_MOD is None:
                import edge_tts as _et
                _EDGE_TTS_MOD = _et
    return _EDGE_TTS_MOD


def _get_cv_analyze():
    global _CV_ANALYZE_FN
    if _CV_ANALYZE_FN is None:
        with _LAZY_MOD_LOCK:
            if _CV_ANALYZE_FN is None:
                from agro_cv import analyze_crop_livestock_image as _fn
                _CV_ANALYZE_FN = _fn
    return _CV_ANALYZE_FN


def _get_expert_solve():
    global _EXPERT_SOLVE_FN
    if _EXPERT_SOLVE_FN is None:
        with _LAZY_MOD_LOCK:
            if _EXPERT_SOLVE_FN is None:
                from agro_expert import solve_query as _fn
                _EXPERT_SOLVE_FN = _fn
    return _EXPERT_SOLVE_FN


def _get_gemini_expert():
    global _GEMINI_MOD
    if _GEMINI_MOD is None:
        with _LAZY_MOD_LOCK:
            if _GEMINI_MOD is None:
                import gemini_expert as _gm
                _GEMINI_MOD = _gm
    return _GEMINI_MOD

MAX_BODY_BYTES = 10 * 1024 * 1024  # 10 MB cap to prevent memory DoS
_RATE_LOCK = threading.Lock()
_RATE_BUCKETS = {}
_PUBLIC_ROOT_FILES = {
    "", "/", "/index.html", "/offline.html", "/styles.css",
    "/manifest.json", "/sw.js", "/favicon.ico",
}
_PUBLIC_DIR_PREFIXES = ("/pages/", "/css/", "/js/", "/assets/", "/lib/")

# Android and iOS read these to check that the installed app belongs to this site.
_PUBLIC_WELL_KNOWN = {
    "/.well-known/assetlinks.json",
    "/.well-known/apple-app-site-association",
}

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
try:
    os.chdir(ROOT_DIR)
except Exception:
    pass
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

if sys.stdout is None:
    try:
        sys.stdout = open(os.path.join(ROOT_DIR, ".server_out.log"), "a", encoding="utf-8")
    except Exception:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    try:
        sys.stderr = open(os.path.join(ROOT_DIR, ".server_err.log"), "a", encoding="utf-8")
    except Exception:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")

CACHE_DIR = os.path.join(ROOT_DIR, ".audio_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# === OTP AUTH MODULE (REVERSIBLE ON REQUEST) ===
OTP_CACHE = {}
# === END OTP AUTH CACHE ===

# Predefined high-fidelity neural voices across Pan-Indian languages
VOICES = {
    # Hindi (हिन्दी)
    'hi_male': 'hi-IN-MadhurNeural',
    'hi_female': 'hi-IN-SwaraNeural',
    # Marathi (मराठी)
    'mr_male': 'mr-IN-ManoharNeural',
    'mr_female': 'mr-IN-AarohiNeural',
    # Telugu (తెలుగు)
    'te_male': 'te-IN-MohanNeural',
    'te_female': 'te-IN-ShrutiNeural',
    # Bengali (বাংলা)
    'bn_male': 'bn-IN-BashkarNeural',
    'bn_female': 'bn-IN-TanishaaNeural',
    # Tamil (தமிழ்)
    'ta_male': 'ta-IN-ValluvarNeural',
    'ta_female': 'ta-IN-PallaviNeural',
    # Gujarati (ગુજરાતી)
    'gu_male': 'gu-IN-NiranjanNeural',
    'gu_female': 'gu-IN-DhwaniNeural',
    # Kannada (ಕನ್ನಡ)
    'kn_male': 'kn-IN-GaganNeural',
    'kn_female': 'kn-IN-SapnaNeural',
    # Malayalam (മലയാളം)
    'ml_male': 'ml-IN-MidhunNeural',
    'ml_female': 'ml-IN-SobhanaNeural',
    # English (Indian)
    'en_male': 'en-IN-PrabhatNeural',
    'en_female': 'en-IN-NeerjaNeural',
    # Bhojpuri (भोजपुरी - Devanagari regional dialect)
    'bho_male': 'hi-IN-MadhurNeural',
    'bho_female': 'hi-IN-SwaraNeural',
    # Maithili (मैथिली - Devanagari regional dialect)
    'mai_male': 'hi-IN-MadhurNeural',
    'mai_female': 'hi-IN-SwaraNeural',
    # Punjabi (ਪੰਜਾਬੀ)
    'pa_male': 'hi-IN-MadhurNeural',
    'pa_female': 'hi-IN-SwaraNeural',
    # Odia (ଓଡ଼ିଆ)
    'or_male': 'hi-IN-MadhurNeural',
    'or_female': 'hi-IN-SwaraNeural',
}

SCRIPT_LANG_MAP = [
    (r'[\u0C00-\u0C7F]', 'te'), # Telugu
    (r'[\u0980-\u09FF]', 'bn'), # Bengali
    (r'[\u0B80-\u0BFF]', 'ta'), # Tamil
    (r'[\u0A80-\u0AFF]', 'gu'), # Gujarati
    (r'[\u0C80-\u0CFF]', 'kn'), # Kannada
    (r'[\u0D00-\u0D7F]', 'ml'), # Malayalam
    (r'[\u0A00-\u0A7F]', 'pa'), # Gurmukhi / Punjabi
    (r'[\u0B00-\u0B7F]', 'or'), # Odia
    (r'[\u0900-\u097F]', 'hi'), # Devanagari (Hindi, Marathi, Bhojpuri, Maithili)
]

def detect_script_lang(text):
    for pattern, lang in SCRIPT_LANG_MAP:
        if re.search(pattern, text):
            return lang
    return 'en'

def has_devanagari(text):
    return bool(re.search(r'[\u0900-\u097F]', text))

def clean_text_for_tts(text, lang='hi'):
    if not text:
        return ""
    # Strip emojis (Unicode supplementary + BMP symbol blocks)
    text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
    text = re.sub(r'[\u2600-\u27bf]', '', text)
    # Strip markdown formatting
    text = re.sub(r'[*_#`~]', '', text)
    text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
    # Normalize NPK fertilizer ratios like 19:19:19, 0:52:34, 13:0:45 so TTS does not pronounce them as clock time
    text = re.sub(r'(\d+)\s*:\s*(\d+)\s*:\s*(\d+)', r'\1 \2 \3', text)

    clean_lang = (lang or 'hi').split('-')[0].strip().lower()
    is_pure_english = (clean_lang == 'en') and (not has_devanagari(text))

    # Smooth out formatted numbers (e.g., 1,250 -> 1250) and price/temperature ranges
    text = re.sub(r'(?<=\d),(?=\d{3}\b)', '', text)
    text = re.sub(r'₹\s*(\d+(?:\.\d+)?)', (r'\1 rupees' if is_pure_english else r'\1 रुपये'), text)
    text = text.replace('°C', ' degrees Celsius' if is_pure_english else ' डिग्री सेल्सियस')
    text = text.replace('%', ' percent' if is_pure_english else ' प्रतिशत')
    text = text.replace('km/h', ' kilometers per hour' if is_pure_english else ' किलोमीटर प्रति घंटा')
    text = re.sub(r'\s*[–—]\s*', ' to ' if is_pure_english else ' से ', text)

    if not is_pure_english:
        # Expand compound slash units first
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:ml|ML)\s*/\s*(?:l|L|ltr|Ltr)\b', r'\1 मिलीलीटर प्रति लीटर', text)
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:gm|g|GM)\s*/\s*(?:l|L|ltr|Ltr)\b', r'\1 ग्राम प्रति लीटर', text)
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:kg|KG)\s*/\s*(?:acre|एकड़)', r'\1 किलो प्रति एकड़', text, flags=re.IGNORECASE)
        # Standardize agricultural abbreviations into natural spoken Hindi
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:l|L|ltr|Ltr)\b', r'\1 लीटर', text)
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:ml|ML)\b', r'\1 मिलीलीटर', text)
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:kg|KG)\b', r'\1 किलो', text)
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:gm|g|GM)\b', r'\1 ग्राम', text)
        text = re.sub(r'(\d+(?:\.\d+)?)\s*(?:ha|HA)\b', r'\1 हेक्टेयर', text)
        text = re.sub(r'\bI/M\b', 'मांस में', text, flags=re.IGNORECASE)
        text = re.sub(r'\bMSP\b', 'एमएसपी', text, flags=re.IGNORECASE)
        text = re.sub(r'\bICAR\b', 'आईकार', text, flags=re.IGNORECASE)
        text = re.sub(r'\bIVRI\b', 'आईवीआरआई', text, flags=re.IGNORECASE)
        text = re.sub(r'\bCIBRC\b', 'सीआईबीआरसी', text, flags=re.IGNORECASE)
        text = re.sub(r'\bKVK\b', 'केवीके', text, flags=re.IGNORECASE)
        text = re.sub(r'\bCRI\b', 'सीआरआई', text, flags=re.IGNORECASE)
        text = re.sub(r'\bKCC\b', 'केसीसी', text, flags=re.IGNORECASE)
        text = re.sub(r'\bNPK\b', 'एनपीके', text, flags=re.IGNORECASE)
        text = re.sub(r'\bDAP\b', 'डीएपी', text, flags=re.IGNORECASE)
        text = re.sub(r'\be-KYC\b', 'ई केवाईसी', text, flags=re.IGNORECASE)
    # Strip bullet marks and slash separators inside prose
    text = re.sub(r'^[•\-\*]\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s+/\s+', ', ', text)
    # Replace multiple spaces/newlines
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def get_persisted_gemini_key():
    # Read strictly from backend environment variables — never persist or serve keys from disk
    k = os.environ.get("GEMINI_API_KEY", "")
    if k and len(k.strip()) > 10:
        return k.strip()
    return ""


def _check_rate_limit(ip, bucket, limit, window_sec=60):
    now = time.time()
    key = f"{bucket}:{ip or 'unknown'}"
    with _RATE_LOCK:
        hits = [t for t in _RATE_BUCKETS.get(key, []) if (now - t) < window_sec]
        if len(hits) >= limit:
            _RATE_BUCKETS[key] = hits
            return False
        hits.append(now)
        _RATE_BUCKETS[key] = hits
        if len(_RATE_BUCKETS) > 5000:
            expired = [k for k, v in _RATE_BUCKETS.items() if not v or (now - v[-1]) >= window_sec]
            for ek in expired[:2000]:
                _RATE_BUCKETS.pop(ek, None)
        return True


def _is_allowed_static_path(raw_path):
    clean = unquote(raw_path.split("?", 1)[0]).replace("\\", "/")
    if clean in _PUBLIC_WELL_KNOWN:
        return True
    parts = [p for p in clean.split("/") if p]
    if any(p == ".." or p.startswith(".") for p in parts):
        return False
    lower = "/" + "/".join(parts).lower() if parts else "/"
    # Never expose private farmer showcase photos, login database, or vault files via public static paths
    if (
        lower in ("/farmer_media.json", "/.agro_admin_key", "/.agro_session_secret")
        or lower.startswith("/assets/farmers")
        or lower.startswith("/data/")
        or lower == "/data"
    ):
        return False
    if lower in _PUBLIC_ROOT_FILES:
        return True
    if any(lower.startswith(pref) for pref in _PUBLIC_DIR_PREFIXES):
        return not lower.endswith((".py", ".pyc", ".env", ".key", ".pem", ".log", ".bat", ".vbs", ".db", ".sqlite", ".sqlite3"))
    return False


_MEDIA_VAULT_LOCK = threading.Lock()
_MEDIA_VAULT_CACHE = None
_SESSION_SECRET_LOCK = threading.Lock()
_SESSION_SECRET_VAL = None


def _get_media_session_secret():
    global _SESSION_SECRET_VAL
    if _SESSION_SECRET_VAL is not None:
        return _SESSION_SECRET_VAL
    with _SESSION_SECRET_LOCK:
        if _SESSION_SECRET_VAL is not None:
            return _SESSION_SECRET_VAL
        env_secret = os.environ.get("AGRO_SESSION_SECRET", "").strip()
        if len(env_secret) >= 16:
            _SESSION_SECRET_VAL = env_secret.encode("utf-8")
            return _SESSION_SECRET_VAL
        secret_file = os.path.join(ROOT_DIR, ".agro_session_secret")
        try:
            if os.path.isfile(secret_file):
                with open(secret_file, "r", encoding="utf-8") as f:
                    saved = f.read().strip()
                if len(saved) >= 32:
                    _SESSION_SECRET_VAL = saved.encode("utf-8")
                    return _SESSION_SECRET_VAL
            generated = secrets.token_hex(32)
            with open(secret_file, "w", encoding="utf-8") as f:
                f.write(generated)
            try:
                os.chmod(secret_file, 0o600)
            except Exception:
                pass
            _SESSION_SECRET_VAL = generated.encode("utf-8")
            return _SESSION_SECRET_VAL
        except Exception:
            _SESSION_SECRET_VAL = secrets.token_bytes(32)
            return _SESSION_SECRET_VAL


def _load_farmer_media_vault():
    """Load private trusted farmer media ONLY from server-private sources (never GitHub)."""
    global _MEDIA_VAULT_CACHE
    if _MEDIA_VAULT_CACHE:
        return _MEDIA_VAULT_CACHE
    with _MEDIA_VAULT_LOCK:
        if _MEDIA_VAULT_CACHE:
            return _MEDIA_VAULT_CACHE
        loaded = {}
        candidate_files = [
            "/etc/secrets/farmer_media.json",
            os.path.join(ROOT_DIR, "farmer_media.json"),
        ]
        for path in candidate_files:
            if os.path.isfile(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        payload = json.load(f)
                    items = payload.get("items") if isinstance(payload, dict) else None
                    if isinstance(items, dict):
                        for pid, entry in items.items():
                            b64 = (entry or {}).get("data", "")
                            mime = (entry or {}).get("mime", "image/webp")
                            if b64:
                                loaded[str(pid)] = {
                                    "mime": mime,
                                    "bytes": base64.b64decode(b64),
                                }
                    if loaded:
                        _MEDIA_VAULT_CACHE = loaded
                        return _MEDIA_VAULT_CACHE
                except Exception:
                    loaded = {}

        env_bundle = os.environ.get("AGRO_FARMER_MEDIA_JSON", "").strip()
        if env_bundle:
            try:
                payload = json.loads(env_bundle)
                items = payload.get("items") if isinstance(payload, dict) else payload
                if isinstance(items, dict):
                    for pid, entry in items.items():
                        b64 = (entry or {}).get("data", "") if isinstance(entry, dict) else str(entry)
                        mime = (entry or {}).get("mime", "image/webp") if isinstance(entry, dict) else "image/webp"
                        if b64:
                            loaded[str(pid)] = {"mime": mime, "bytes": base64.b64decode(b64)}
                    if loaded:
                        _MEDIA_VAULT_CACHE = loaded
                        return _MEDIA_VAULT_CACHE
            except Exception:
                loaded = {}

        for idx in range(1, 7):
            raw_b64 = os.environ.get(f"AGRO_FARMER_MEDIA_{idx}", "").strip()
            if raw_b64:
                try:
                    loaded[str(idx)] = {"mime": "image/webp", "bytes": base64.b64decode(raw_b64)}
                except Exception:
                    pass
        if loaded:
            _MEDIA_VAULT_CACHE = loaded
            return _MEDIA_VAULT_CACHE

        local_dir = os.path.join(ROOT_DIR, "assets", "farmers")
        for idx in range(1, 7):
            lp = os.path.join(local_dir, f"farmer_{idx}.jpg")
            if os.path.isfile(lp):
                try:
                    with open(lp, "rb") as f:
                        loaded[str(idx)] = {"mime": "image/jpeg", "bytes": f.read()}
                except Exception:
                    pass
        if loaded:
            _MEDIA_VAULT_CACHE = loaded
        return loaded


def _session_phone_hash(phone):
    return hashlib.sha256(str(phone).encode("utf-8")).hexdigest()[:16]


def _sign_media_session(phone):
    sid = secrets.token_hex(12)
    ph = _session_phone_hash(phone)
    exp = int(time.time()) + 30 * 86400
    payload = f"{sid}.{ph}.{exp}"
    sig = hmac.new(_get_media_session_secret(), payload.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def _read_session(cookie_header):
    """The (session id, phone hash) of a signed cookie that is still valid, or None."""
    if not cookie_header:
        return None
    m = re.search(r'(?:^|;\s*)agro_media_sess=([^;]+)', cookie_header)
    if not m:
        return None
    token = m.group(1).strip().strip('"')
    parts = token.split(".")
    if len(parts) != 4:
        return None
    sid, ph, exp_s, sig = parts
    try:
        if int(exp_s) <= int(time.time()):
            return None
    except ValueError:
        return None
    payload = f"{sid}.{ph}.{exp_s}"
    expected = hmac.new(_get_media_session_secret(), payload.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    return sid, ph


def _verify_media_session(cookie_header):
    session = _read_session(cookie_header)
    return session[0] if session else None


def _session_is_for_phone(cookie_header, phone):
    """True when this browser entered the login code that was sent to this phone number."""
    session = _read_session(cookie_header)
    return bool(session) and hmac.compare_digest(session[1], _session_phone_hash(phone))


def _sign_farmer_media_ticket(sid, photo_id, exp):
    msg = f"{sid}:{photo_id}:{exp}".encode("ascii")
    return hmac.new(_get_media_session_secret(), msg, hashlib.sha256).hexdigest()


_ADMIN_KEY_LOCK = threading.Lock()
_ADMIN_KEY_VAL = None
_LOGINS_DB_LOCK = threading.Lock()
_LOGINS_CLOUD_PULLED = False


def _get_admin_key():
    global _ADMIN_KEY_VAL
    if _ADMIN_KEY_VAL is not None:
        return _ADMIN_KEY_VAL
    with _ADMIN_KEY_LOCK:
        if _ADMIN_KEY_VAL is not None:
            return _ADMIN_KEY_VAL
        env_key = os.environ.get("AGRO_ADMIN_KEY", "").strip()
        if len(env_key) >= 16:
            _ADMIN_KEY_VAL = env_key
            return _ADMIN_KEY_VAL
        key_file = os.path.join(ROOT_DIR, ".agro_admin_key")
        try:
            if os.path.isfile(key_file):
                with open(key_file, "r", encoding="utf-8") as f:
                    saved = f.read().strip()
                if len(saved) >= 16:
                    _ADMIN_KEY_VAL = saved
                    return _ADMIN_KEY_VAL
            generated = secrets.token_hex(24)
            with open(key_file, "w", encoding="utf-8") as f:
                f.write(generated)
            try:
                os.chmod(key_file, 0o600)
            except Exception:
                pass
            _ADMIN_KEY_VAL = generated
            return _ADMIN_KEY_VAL
        except Exception:
            _ADMIN_KEY_VAL = secrets.token_hex(24)
            return _ADMIN_KEY_VAL


def _ist_now_str():
    from datetime import datetime, timedelta, timezone
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d %H:%M:%S IST")


def _get_logins_db_path():
    data_dir = os.path.join(ROOT_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, "farmer_logins.db")


def _connect_logins_db():
    import sqlite3
    conn = sqlite3.connect(_get_logins_db_path(), timeout=10)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS farmer_logins (
            phone TEXT PRIMARY KEY,
            name TEXT NOT NULL DEFAULT '',
            district TEXT NOT NULL DEFAULT '',
            state TEXT NOT NULL DEFAULT '',
            crops TEXT NOT NULL DEFAULT '',
            land TEXT NOT NULL DEFAULT '',
            lang TEXT NOT NULL DEFAULT 'hi',
            first_login_at TEXT NOT NULL,
            last_login_at TEXT NOT NULL,
            login_count INTEGER NOT NULL DEFAULT 1,
            last_ip TEXT NOT NULL DEFAULT '',
            last_user_agent TEXT NOT NULL DEFAULT '',
            events_json TEXT NOT NULL DEFAULT '[]'
        )
        """
    )
    return conn


def _cloud_login_storage_mode():
    if os.environ.get("DATABASE_URL", "").strip():
        return "postgres_encrypted+sqlite"
    if os.environ.get("AGRO_LOGINS_GIST_ID", "").strip() and os.environ.get("AGRO_LOGINS_GITHUB_TOKEN", "").strip():
        return "github_gist+sqlite"
    if os.environ.get("SUPABASE_URL", "").strip() and os.environ.get("SUPABASE_SERVICE_KEY", "").strip():
        return "supabase+sqlite"
    return "sqlite_local"


def _row_to_login_dict(row):
    try:
        events = json.loads(row[12] or "[]")
    except Exception:
        events = []
    return {
        "phone": row[0],
        "name": row[1],
        "district": row[2],
        "state": row[3],
        "crops": row[4],
        "land": row[5],
        "lang": row[6],
        "first_login_at": row[7],
        "last_login_at": row[8],
        "login_count": int(row[9] or 1),
        "last_ip": row[10],
        "last_user_agent": row[11],
        "events": events,
    }


def _export_all_logins_locked(conn):
    cur = conn.execute(
        "SELECT phone, name, district, state, crops, land, lang, first_login_at, last_login_at, login_count, last_ip, last_user_agent, events_json "
        "FROM farmer_logins ORDER BY last_login_at DESC"
    )
    return [_row_to_login_dict(r) for r in cur.fetchall()]


def _upsert_login_row_locked(conn, item):
    events_json = json.dumps(item.get("events", []), ensure_ascii=False)
    conn.execute(
        """
        INSERT INTO farmer_logins (
            phone, name, district, state, crops, land, lang,
            first_login_at, last_login_at, login_count, last_ip, last_user_agent, events_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(phone) DO UPDATE SET
            name = CASE WHEN excluded.name != '' THEN excluded.name ELSE farmer_logins.name END,
            district = CASE WHEN excluded.district != '' THEN excluded.district ELSE farmer_logins.district END,
            state = CASE WHEN excluded.state != '' THEN excluded.state ELSE farmer_logins.state END,
            crops = CASE WHEN excluded.crops != '' THEN excluded.crops ELSE farmer_logins.crops END,
            land = CASE WHEN excluded.land != '' THEN excluded.land ELSE farmer_logins.land END,
            lang = CASE WHEN excluded.lang != '' THEN excluded.lang ELSE farmer_logins.lang END,
            last_login_at = excluded.last_login_at,
            login_count = MAX(farmer_logins.login_count, excluded.login_count),
            last_ip = excluded.last_ip,
            last_user_agent = excluded.last_user_agent,
            events_json = excluded.events_json
        """,
        (
            str(item.get("phone", "")),
            str(item.get("name", "")),
            str(item.get("district", "")),
            str(item.get("state", "")),
            str(item.get("crops", "")),
            str(item.get("land", "")),
            str(item.get("lang", "hi")),
            str(item.get("first_login_at", "")),
            str(item.get("last_login_at", "")),
            int(item.get("login_count", 1) or 1),
            str(item.get("last_ip", "")),
            str(item.get("last_user_agent", "")),
            events_json,
        ),
    )


def _derive_vault_keys():
    master = _get_admin_key().encode("utf-8")
    enc_k = hmac.new(master, b"agrosense-logins-enc-v1", hashlib.sha256).digest()
    mac_k = hmac.new(master, b"agrosense-logins-mac-v1", hashlib.sha256).digest()
    return enc_k, mac_k


def _vault_ctr_xor(enc_k, nonce, data_bytes):
    out = bytearray(len(data_bytes))
    block_idx = 0
    pos = 0
    while pos < len(data_bytes):
        ks = hashlib.sha256(enc_k + nonce + block_idx.to_bytes(4, "big")).digest()
        chunk = data_bytes[pos:pos + 32]
        for j, b in enumerate(chunk):
            out[pos + j] = b ^ ks[j]
        pos += len(chunk)
        block_idx += 1
    return bytes(out)


def _encrypt_logins_vault(payload_obj):
    enc_k, mac_k = _derive_vault_keys()
    nonce = secrets.token_bytes(16)
    pt = json.dumps(payload_obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ct = _vault_ctr_xor(enc_k, nonce, pt)
    mac = hmac.new(mac_k, b"enc-v1:" + nonce + ct, hashlib.sha256).hexdigest()
    return {
        "v": "enc-v1",
        "nonce": nonce.hex(),
        "ct": base64.b64encode(ct).decode("ascii"),
        "mac": mac,
        "updated_at": payload_obj.get("updated_at", ""),
    }


def _decrypt_logins_vault(parsed):
    if not isinstance(parsed, dict):
        return None
    if parsed.get("v") == "enc-v1":
        try:
            enc_k, mac_k = _derive_vault_keys()
            nonce = bytes.fromhex(str(parsed.get("nonce", "")))
            ct = base64.b64decode(str(parsed.get("ct", "")))
            mac = str(parsed.get("mac", ""))
            expected = hmac.new(mac_k, b"enc-v1:" + nonce + ct, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(mac, expected):
                print("[LOGIN VAULT MAC MISMATCH]")
                return None
            pt = _vault_ctr_xor(enc_k, nonce, ct)
            inner = json.loads(pt.decode("utf-8"))
            if isinstance(inner, dict) and isinstance(inner.get("farmers"), list):
                return inner["farmers"]
        except Exception as err:
            print(f"[LOGIN VAULT DECRYPT ERROR]: {err}")
        return None
    if isinstance(parsed.get("farmers"), list):
        return parsed["farmers"]
    return None


def _connect_pg_logins():
    db_url = os.environ.get("DATABASE_URL", "").strip()
    if not db_url:
        return None
    if db_url.startswith("postgres://"):
        db_url = "postgresql://" + db_url[len("postgres://"):]
    import psycopg
    conn = psycopg.connect(db_url, connect_timeout=6)
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS farmer_logins_vault (
                phone_hash TEXT PRIMARY KEY,
                enc_blob TEXT NOT NULL,
                last_login_at TEXT NOT NULL
            )
            """
        )
    conn.commit()
    return conn


def _pull_logins_from_cloud(force=False):
    global _LOGINS_CLOUD_PULLED
    if _LOGINS_CLOUD_PULLED and not force:
        return
    db_url = os.environ.get("DATABASE_URL", "").strip()
    gist_id = os.environ.get("AGRO_LOGINS_GIST_ID", "").strip()
    gh_tok = os.environ.get("AGRO_LOGINS_GITHUB_TOKEN", "").strip()
    supa_url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    supa_key = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()

    remote_items = None
    if db_url:
        pg_conn = None
        try:
            pg_conn = _connect_pg_logins()
            if pg_conn is not None:
                with pg_conn.cursor() as cur:
                    cur.execute("SELECT enc_blob FROM farmer_logins_vault ORDER BY last_login_at DESC")
                    rows = cur.fetchall()
                extracted = []
                for (blob_s,) in rows:
                    try:
                        dec = _decrypt_logins_vault(json.loads(blob_s))
                        if dec:
                            extracted.extend(dec)
                    except Exception:
                        pass
                remote_items = extracted
        except Exception as err:
            print(f"[LOGIN PG PULL ERROR]: {err}")
        finally:
            if pg_conn is not None:
                try:
                    pg_conn.close()
                except Exception:
                    pass
    elif gist_id and gh_tok:
        try:
            import urllib.request
            req = urllib.request.Request(
                f"https://api.github.com/gists/{gist_id}",
                headers={
                    "Authorization": f"Bearer {gh_tok}",
                    "Accept": "application/vnd.github+json",
                    "User-Agent": "AgroSense-Server",
                },
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                gdata = json.loads(resp.read().decode("utf-8"))
            fobj = (gdata.get("files") or {}).get("farmer_logins.json")
            if fobj and fobj.get("content"):
                parsed = json.loads(fobj["content"])
                remote_items = _decrypt_logins_vault(parsed)
        except Exception as err:
            print(f"[LOGIN GIST PULL ERROR]: {err}")
    elif supa_url and supa_key:
        try:
            import urllib.request
            req = urllib.request.Request(
                f"{supa_url}/rest/v1/farmer_logins?select=*&order=last_login_at.desc",
                headers={
                    "apikey": supa_key,
                    "Authorization": f"Bearer {supa_key}",
                },
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                parsed = json.loads(resp.read().decode("utf-8"))
            if isinstance(parsed, list):
                remote_items = parsed
        except Exception as err:
            print(f"[LOGIN SUPABASE PULL ERROR]: {err}")

    with _LOGINS_DB_LOCK:
        _LOGINS_CLOUD_PULLED = True
        if remote_items:
            conn = _connect_logins_db()
            try:
                for it in remote_items:
                    if isinstance(it, dict) and it.get("phone"):
                        _upsert_login_row_locked(conn, it)
                conn.commit()
            finally:
                conn.close()


def _push_logins_to_cloud_async(snapshot_items):
    db_url = os.environ.get("DATABASE_URL", "").strip()
    gist_id = os.environ.get("AGRO_LOGINS_GIST_ID", "").strip()
    gh_tok = os.environ.get("AGRO_LOGINS_GITHUB_TOKEN", "").strip()
    supa_url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    supa_key = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()
    if not (db_url or (gist_id and gh_tok) or (supa_url and supa_key)):
        return

    def _worker():
        import urllib.request
        if db_url:
            pg_conn = None
            try:
                pg_conn = _connect_pg_logins()
                if pg_conn is not None:
                    with pg_conn.cursor() as cur:
                        for item in snapshot_items:
                            ph = hmac.new(
                                _get_admin_key().encode("utf-8"),
                                str(item.get("phone", "")).encode("utf-8"),
                                hashlib.sha256,
                            ).hexdigest()
                            enc_blob = json.dumps(
                                _encrypt_logins_vault({
                                    "updated_at": _ist_now_str(),
                                    "farmers": [item],
                                }),
                                ensure_ascii=False,
                            )
                            cur.execute(
                                """
                                INSERT INTO farmer_logins_vault (phone_hash, enc_blob, last_login_at)
                                VALUES (%s, %s, %s)
                                ON CONFLICT (phone_hash) DO UPDATE SET
                                    enc_blob = EXCLUDED.enc_blob,
                                    last_login_at = EXCLUDED.last_login_at
                                """,
                                (ph, enc_blob, str(item.get("last_login_at", ""))),
                            )
                    pg_conn.commit()
            except Exception as err:
                print(f"[LOGIN PG PUSH ERROR]: {err}")
            finally:
                if pg_conn is not None:
                    try:
                        pg_conn.close()
                    except Exception:
                        pass
        if gist_id and gh_tok:
            try:
                encrypted_envelope = _encrypt_logins_vault(
                    {
                        "updated_at": _ist_now_str(),
                        "total_farmers": len(snapshot_items),
                        "farmers": snapshot_items,
                    }
                )
                content_str = json.dumps(encrypted_envelope, ensure_ascii=False, indent=2)
                payload = json.dumps(
                    {"files": {"farmer_logins.json": {"content": content_str}}},
                    ensure_ascii=False,
                ).encode("utf-8")
                req = urllib.request.Request(
                    f"https://api.github.com/gists/{gist_id}",
                    data=payload,
                    method="PATCH",
                    headers={
                        "Authorization": f"Bearer {gh_tok}",
                        "Accept": "application/vnd.github+json",
                        "Content-Type": "application/json",
                        "User-Agent": "AgroSense-Server",
                    },
                )
                with urllib.request.urlopen(req, timeout=10) as _:
                    pass
            except Exception as err:
                print(f"[LOGIN GIST PUSH ERROR]: {err}")
        elif supa_url and supa_key:
            try:
                payload = json.dumps(snapshot_items, ensure_ascii=False).encode("utf-8")
                req = urllib.request.Request(
                    f"{supa_url}/rest/v1/farmer_logins?on_conflict=phone",
                    data=payload,
                    method="POST",
                    headers={
                        "apikey": supa_key,
                        "Authorization": f"Bearer {supa_key}",
                        "Content-Type": "application/json",
                        "Prefer": "resolution=merge-duplicates",
                    },
                )
                with urllib.request.urlopen(req, timeout=10) as _:
                    pass
            except Exception as err:
                print(f"[LOGIN SUPABASE PUSH ERROR]: {err}")

    threading.Thread(target=_worker, daemon=True).start()


def _record_verified_login(phone, profile, ip, user_agent):
    _pull_logins_from_cloud(force=False)
    prof = profile if isinstance(profile, dict) else {}
    now_str = _ist_now_str()
    name = str(prof.get("name", "")).strip()[:120]
    district = str(prof.get("district", "")).strip()[:120]
    state = str(prof.get("state", "")).strip()[:120]
    crops = str(prof.get("crops", "")).strip()[:200]
    land = str(prof.get("land", "")).strip()[:40]
    lang = str(prof.get("lang", "hi")).strip()[:16] or "hi"
    ua = str(user_agent or "").strip()[:240]
    ip_s = str(ip or "").strip()[:64]

    new_event = {
        "at": now_str,
        "name": name,
        "district": district,
        "state": state,
        "crops": crops,
        "land": land,
        "lang": lang,
        "ip": ip_s,
        "user_agent": ua,
    }

    with _LOGINS_DB_LOCK:
        conn = _connect_logins_db()
        try:
            cur = conn.execute(
                "SELECT first_login_at, login_count, events_json, name, district, state, crops, land, lang FROM farmer_logins WHERE phone = ?",
                (phone,),
            )
            existing = cur.fetchone()
            if existing:
                first_at = existing[0]
                count = int(existing[1] or 0) + 1
                try:
                    events = json.loads(existing[2] or "[]")
                    if not isinstance(events, list):
                        events = []
                except Exception:
                    events = []
                events.append(new_event)
                events = events[-50:]
                name = name or existing[3]
                district = district or existing[4]
                state = state or existing[5]
                crops = crops or existing[6]
                land = land or existing[7]
                lang = lang or existing[8]
            else:
                first_at = now_str
                count = 1
                events = [new_event]

            _upsert_login_row_locked(
                conn,
                {
                    "phone": phone,
                    "name": name,
                    "district": district,
                    "state": state,
                    "crops": crops,
                    "land": land,
                    "lang": lang,
                    "first_login_at": first_at,
                    "last_login_at": now_str,
                    "login_count": count,
                    "last_ip": ip_s,
                    "last_user_agent": ua,
                    "events": events,
                },
            )
            conn.commit()
            snapshot = _export_all_logins_locked(conn)
        finally:
            conn.close()

    _push_logins_to_cloud_async(snapshot)
    return snapshot


def _list_verified_logins():
    _pull_logins_from_cloud(force=True)
    with _LOGINS_DB_LOCK:
        conn = _connect_logins_db()
        try:
            return _export_all_logins_locked(conn)
        finally:
            conn.close()

_SAPI_LOCK = threading.Lock()
_EDGE_TTS_SEM = threading.Semaphore(4)
_LAST_LIVE_TTS_AT = 0.0

_DEVANAGARI_VOWELS = {
    'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ee', 'उ': 'u', 'ऊ': 'oo', 'ऋ': 'ri',
    'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au', 'अं': 'an', 'अः': 'ah'
}
_DEVANAGARI_MATRAS = {
    'ा': 'aa', 'ि': 'i', 'ी': 'ee', 'ु': 'u', 'ू': 'oo', 'ृ': 'ri',
    'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ं': 'n', 'ँ': 'n', 'ः': 'h', '्': ''
}
_DEVANAGARI_CONSONANTS = {
    'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'n',
    'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'ny',
    'ट': 't', 'ठ': 'th', 'ड': 'd', 'ढ': 'dh', 'ण': 'n',
    'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n',
    'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm',
    'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v', 'श': 'sh', 'ष': 'sh', 'स': 's', 'ह': 'h',
    'क़': 'q', 'ख़': 'kh', 'ग़': 'gh', 'ज़': 'z', 'ड़': 'r', 'ढ़': 'rh', 'फ़': 'f', 'य़': 'y',
    'ळ': 'l', 'क्ष': 'ksh', 'त्र': 'tr', 'ज्ञ': 'gy'
}
_DEVANAGARI_DIGITS = str.maketrans('०१२३४५६७८९।', '0123456789.')

def _devanagari_to_hinglish(text):
    """Lightweight offline phoneticizer for Windows OneCore en-IN (Ravi/Heera) when offline without internet."""
    if not text:
        return ""
    text = text.translate(_DEVANAGARI_DIGITS)
    text = text.replace('क्ष', 'क\u094dष').replace('त्र', 'त\u094dर').replace('ज्ञ', 'ग\u094dय')
    words = re.split(r'(\s+)', text)
    out_parts = []
    for word in words:
        if not has_devanagari(word):
            out_parts.append(word)
            continue
        res = []
        i = 0
        n = len(word)
        while i < n:
            ch = word[i]
            if i + 1 < n and word[i + 1] == '़' and (ch + '़') in _DEVANAGARI_CONSONANTS:
                cons = _DEVANAGARI_CONSONANTS[ch + '़']
                i += 2
            elif ch in _DEVANAGARI_CONSONANTS:
                cons = _DEVANAGARI_CONSONANTS[ch]
                i += 1
            elif ch in _DEVANAGARI_VOWELS:
                res.append(_DEVANAGARI_VOWELS[ch])
                i += 1
                continue
            elif ch in _DEVANAGARI_MATRAS:
                res.append(_DEVANAGARI_MATRAS[ch])
                i += 1
                continue
            elif ch == '़':
                i += 1
                continue
            else:
                res.append(ch)
                i += 1
                continue

            if i < n and word[i] == '्':
                i += 1
                res.append(cons)
            elif i < n and word[i] in _DEVANAGARI_MATRAS:
                res.append(cons + _DEVANAGARI_MATRAS[word[i]])
                i += 1
            elif i >= n or not ('\u0900' <= word[i] <= '\u097F'):
                res.append(cons if len(res) > 0 else cons + 'a')
            else:
                res.append(cons + 'a')
        out_parts.append(''.join(res))
    return ''.join(out_parts)

def _pa_to_devanagari(text):
    """Map Gurmukhi script phonetically to Devanagari so hi-IN-MadhurNeural renders authentic Male Punjabi."""
    if not text:
        return ""
    s = unicodedata.normalize("NFC", text)
    # Decompose nukta pairs explicitly first
    nukta_pairs = {"\u0a36": "श", "\u0a38\u0a3c": "श", "\u0a59": "ख़", "\u0a16\u0a3c": "ख़", "\u0a5a": "ग़", "\u0a17\u0a3c": "ग़", "\u0a5b": "ज़", "\u0a1c\u0a3c": "ज़", "\u0a5e": "फ़", "\u0a2b\u0a3c": "फ़", "\u0a5c": "ड़", "\u0a32\u0a3c": "ळ"}
    for k, v in nukta_pairs.items():
        s = s.replace(k, v)
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        cp = ord(ch)
        if cp == 0x0A71:  # Addak geminates following consonant
            if i + 1 < len(s) and 0x0A15 <= ord(s[i + 1]) <= 0x0A39:
                out.append(chr(ord(s[i + 1]) - 0x0100) + "\u094d")
            i += 1
            continue
        if cp == 0x0A70:  # Tippi -> anusvara
            out.append("\u0902")
        elif cp == 0x0A72:
            out.append("\u0907")
        elif cp == 0x0A73:
            out.append("\u0909")
        elif 0x0A01 <= cp <= 0x0A6F:
            out.append(chr(cp - 0x0100))
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _or_to_devanagari(text):
    """Map Odia script phonetically to Devanagari so hi-IN-MadhurNeural renders authentic Male Odia."""
    if not text:
        return ""
    special = {
        0x0B0F: "ए", 0x0B10: "ऐ", 0x0B13: "ओ", 0x0B14: "औ",
        0x0B47: "\u0947", 0x0B48: "\u0948", 0x0B4B: "\u094b", 0x0B4C: "\u094c",
        0x0B5C: "ड़", 0x0B5D: "ढ़", 0x0B5F: "य", 0x0B71: "व",
    }
    out = []
    for ch in text:
        cp = ord(ch)
        if cp in special:
            out.append(special[cp])
        elif 0x0B01 <= cp <= 0x0B6F:
            out.append(chr(cp - 0x0200))
        else:
            out.append(ch)
    return "".join(out)


def _generate_offline_sapi_wav(text, gender="male"):
    """Synthesize clean Indian-accented offline WAV using Windows OneCore (Ravi Male / Heera Female)."""
    import tempfile
    spoken_text = _devanagari_to_hinglish(text) if has_devanagari(text) else text
    spoken_text = re.sub(r'\s+', ' ', spoken_text).strip()
    if not spoken_text:
        return b""

    with _SAPI_LOCK:
        temp_wav = None
        co_init = False
        try:
            import pythoncom
            import win32com.client
            pythoncom.CoInitialize()
            co_init = True
            voice = win32com.client.Dispatch("SAPI.SpVoice")
            target_token = None
            try:
                cat = win32com.client.Dispatch("SAPI.SpObjectTokenCategory")
                cat.SetId(r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices", False)
                preferred = "Heera" if gender == "female" else "Ravi"
                fallback_name = "Zira" if gender == "female" else "David"
                for tok in cat.EnumerateTokens():
                    desc = tok.GetDescription()
                    if preferred in desc:
                        target_token = tok
                        break
                    if not target_token and fallback_name in desc:
                        target_token = tok
            except Exception:
                target_token = None

            if target_token:
                voice.Voice = target_token
            voice.Rate = 0 if gender == "female" else -1
            voice.Volume = 100

            fd, temp_wav = tempfile.mkstemp(suffix=".wav")
            os.close(fd)
            fs = win32com.client.Dispatch("SAPI.SpFileStream")
            fs.Open(temp_wav, 3, False)
            voice.AudioOutputStream = fs
            voice.Speak(spoken_text)
            fs.Close()

            with open(temp_wav, "rb") as f:
                return f.read()
        except Exception as e:
            print(f"[OfflineTTS] SAPI fallback error: {e}", file=sys.stderr)
            return b""
        finally:
            if temp_wav and os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except Exception:
                    pass
            if co_init:
                try:
                    pythoncom.CoUninitialize()
                except Exception:
                    pass

def _generate_google_online_tts(text, lang='hi'):
    """Fast (~0.6s) natural online neural audio fallback (audio/mpeg) if Edge WebSocket throttles or times out."""
    import urllib.parse
    import urllib.request
    tl_map = {
        'hi': 'hi', 'bho': 'hi', 'mai': 'hi', 'mr': 'mr', 'en': 'en',
        'pa': 'pa', 'bn': 'bn', 'te': 'te', 'ta': 'ta', 'gu': 'gu',
        'kn': 'kn', 'ml': 'ml', 'or': 'hi'
    }
    tl = tl_map.get((lang or 'hi').split('-')[0].lower(), 'hi')
    if tl == 'en' and has_devanagari(text):
        tl = 'hi'
    words = (text or '').split()
    if not words:
        return b""
    chunks, cur = [], ''
    for w in words:
        if len(cur) + 1 + len(w) > 165 and cur:
            chunks.append(cur.strip())
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        chunks.append(cur.strip())
    out = bytearray()
    try:
        for ch in chunks:
            u = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl={tl}&q=" + urllib.parse.quote(ch)
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=4.0) as r:
                if r.status == 200:
                    out.extend(r.read())
        return bytes(out) if len(out) > 200 else b""
    except Exception as e:
        print(f"[GoogleOnlineTTS] Fallback error: {e}", file=sys.stderr)
        return b""


async def generate_neural_audio(text, voice, rate="+0%", pitch="+0Hz", timeout=8.5):
    edge_mod = _get_edge_tts()

    async def _stream():
        communicate = edge_mod.Communicate(text, voice, rate=rate, pitch=pitch)
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]
        return audio_data
    try:
        return await asyncio.wait_for(_stream(), timeout=timeout)
    except Exception as e:
        print(f"[NeuralTTS] {voice} generation error: {type(e).__name__}: {e}", file=sys.stderr)
        return b""

def prewarm_tts_cache():
    """Gentle background warmup for core greetings with zero WebSocket burst so live calls stay fast."""
    common_phrases = [
        ("राम राम किसान भाई! मैं दयाल जी बोल रहा हूँ।", "hi-IN-MadhurNeural", "+0Hz", "+0%"),
        ("नमस्ते किसान भाई! मैं शांति दीदी बोल रही हूँ।", "hi-IN-SwaraNeural", "+0Hz", "+0%"),
        ("हाँ किसान भाई, मैं ध्यान से सुन रहा हूँ। बताइए, क्या समस्या आ रही है?", "hi-IN-MadhurNeural", "+0Hz", "+0%"),
        ("हाँ भाई, मैं ध्यान से सुन रही हूँ। कहिए, क्या बात है?", "hi-IN-SwaraNeural", "+0Hz", "+0%"),
    ]
    time.sleep(2.0)
    for phrase, voice, pitch, rate in common_phrases:
        if (time.time() - _LAST_LIVE_TTS_AT) < 8.0:
            time.sleep(2.0)
        try:
            clean = clean_text_for_tts(phrase)
            key = f"v3_{voice}_{rate}_{pitch}_{clean}"
            cache_filename = hashlib.sha256(key.encode('utf-8')).hexdigest() + ".mp3"
            cache_path = os.path.join(CACHE_DIR, cache_filename)
            if not os.path.exists(cache_path) or os.path.getsize(cache_path) == 0:
                with _EDGE_TTS_SEM:
                    audio = asyncio.run(generate_neural_audio(clean, voice, rate=rate, pitch=pitch, timeout=8.5))
                if audio:
                    with open(cache_path, 'wb') as f:
                        f.write(audio)
                time.sleep(1.0)
        except Exception:
            pass

class AgroServerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT_DIR, **kwargs)

    def guess_type(self, path):
        # iOS only accepts this file as JSON, and it has no extension to guess from.
        if str(path).endswith("apple-app-site-association"):
            return "application/json"
        return super().guess_type(path)

    def address_string(self):
        # Prevent 2-second Windows DNS reverse lookup timeout
        return self.client_address[0]

    def _get_client_ip(self):
        xff = (self.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
        return xff or self.client_address[0]

    def _get_allowed_cors_origin(self):
        origin = (self.headers.get("Origin") or "").strip()
        if not origin:
            return None
        try:
            parsed_orig = urlparse(origin)
            orig_host = (parsed_orig.netloc or "").lower()
            req_host = (self.headers.get("Host") or "").lower()
            if orig_host and req_host and orig_host == req_host:
                return origin
            orig_hostname = (parsed_orig.hostname or "").lower()
            if orig_hostname in ("127.0.0.1", "localhost"):
                return origin
            extra = [x.strip().lower() for x in os.environ.get("ALLOWED_ORIGINS", "").split(",") if x.strip()]
            if origin.lower() in extra:
                return origin
        except Exception:
            pass
        return None

    def _is_origin_allowed_for_api(self):
        origin = (self.headers.get("Origin") or "").strip()
        if not origin:
            return True
        return self._get_allowed_cors_origin() is not None

    def send_header(self, keyword, value):
        # Suppress legacy wildcard CORS headers so third-party origins cannot hijack API quota
        if keyword.lower() == "access-control-allow-origin" and str(value).strip() == "*":
            return
        super().send_header(keyword, value)

    def end_headers(self):
        headers_str = b"".join(getattr(self, '_headers_buffer', []))
        allowed_origin = self._get_allowed_cors_origin()
        if allowed_origin and b"Access-Control-Allow-Origin" not in headers_str:
            super().send_header('Access-Control-Allow-Origin', allowed_origin)
            super().send_header('Vary', 'Origin')
        if b"X-Content-Type-Options" not in headers_str:
            super().send_header('X-Content-Type-Options', 'nosniff')
        if b"X-Frame-Options" not in headers_str:
            super().send_header('X-Frame-Options', 'SAMEORIGIN')
        if b"Referrer-Policy" not in headers_str:
            super().send_header('Referrer-Policy', 'strict-origin-when-cross-origin')
        path_only = self.path.split('?')[0].lower()
        if path_only in ('', '/', '/sw.js') or path_only.endswith(('.html', '.js', '.css')):
            if b"Cache-Control" not in headers_str:
                super().send_header('Cache-Control', 'no-cache, must-revalidate')
        super().end_headers()

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        try:
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def do_OPTIONS(self):
        if not self._is_origin_allowed_for_api():
            self._send_json(403, {"status": "error", "message": "Origin not allowed"})
            return
        self.send_response(204)
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Range, Content-Type, Authorization, X-Agro-Admin-Key')
        self.end_headers()

    def do_POST(self):
        if not self._is_origin_allowed_for_api():
            self._send_json(403, {"status": "error", "message": "Cross-origin access denied"})
            return
        try:
            cl = int(self.headers.get('Content-Length', 0) or 0)
        except ValueError:
            self._send_json(400, {"status": "error", "message": "Invalid Content-Length"})
            return
        if cl < 0 or cl > MAX_BODY_BYTES:
            self._send_json(413, {"status": "error", "message": "Payload too large"})
            return

        ip = self._get_client_ip()
        parsed = urlparse(self.path)
        if parsed.path in ('/api/auth/send-otp', '/api/auth/verify-otp', '/api/auth/sync-profile'):
            if not _check_rate_limit(ip, 'auth', 20, 60):
                self._send_json(429, {"status": "error", "message": "Too many auth requests. Please try later."})
                return
        elif parsed.path in ('/api/scan/analyze', '/api/ai/chat', '/api/expert/consult', '/api/diseases/lookup', '/api/diseases/realtime'):
            if not _check_rate_limit(ip, 'ai', 45, 60):
                self._send_json(429, {"status": "error", "message": "Too many AI requests. Please wait a minute."})
                return
        elif parsed.path in ('/api/tts', '/api/agro/translate'):
            if not _check_rate_limit(ip, 'media', 120, 60):
                self._send_json(429, {"status": "error", "message": "Rate limit exceeded."})
                return

        if parsed.path == '/api/scan/analyze':
            self.handle_scan_analyze()
        elif parsed.path in ('/api/ai/chat', '/api/expert/consult'):
            self.handle_ai_chat()
        elif parsed.path == '/api/ai/set-key':
            self.handle_gemini_set_key()
        elif parsed.path in ('/api/diseases/lookup', '/api/diseases/realtime'):
            self.handle_disease_lookup()
        elif parsed.path == '/api/auth/send-otp':
            self.handle_send_otp()
        elif parsed.path == '/api/auth/verify-otp':
            self.handle_verify_otp()
        elif parsed.path == '/api/auth/sync-profile':
            self.handle_sync_profile()
        elif parsed.path == '/api/agro/translate':
            self.handle_translate_post()
        elif parsed.path == '/api/tts':
            self.handle_tts_post()
        else:
            self._send_json(404, {"status": "error", "message": "Endpoint not found"})

    def handle_ai_chat(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b'{"status": "error", "message": "No query received"}')
                return

            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))
            query = data.get('query', '')
            lang = data.get('lang', 'auto')
            persona = data.get('persona', 'dayal_ji')
            history = data.get('history', [])
            api_key = get_persisted_gemini_key()

            # Build rich conversational context for multi-turn reasoning and deduplication
            context = data.get('context') or {}
            if 'history' not in context:
                context['history'] = history
            if 'turns_count' not in context:
                context['turns_count'] = data.get('turns_count', len(history))
            if 'active_topic' not in context and data.get('active_topic'):
                context['active_topic'] = data.get('active_topic')
            if 'spoken_texts' not in context and data.get('spoken_texts'):
                context['spoken_texts'] = data.get('spoken_texts')
            if 'district' not in context and data.get('district'):
                context['district'] = data.get('district')

            # 1. Try Google Gemini LLM first if API key is provided
            result = None
            if api_key and len(str(api_key).strip()) > 10:
                result = _get_gemini_expert().query_gemini_expert(query, persona=persona, lang=lang, history=history, api_key=api_key)

            # 2. Fallback seamlessly to local expert engine if Gemini not configured or failed
            if not result:
                result = _get_expert_solve()(query, lang=lang, persona_id=persona, context=context)
                if not result.get('source'):
                    result['source'] = 'autonomous_knowledge_engine'

            resp_bytes = json.dumps(result, ensure_ascii=False).encode('utf-8')

            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(resp_bytes)
        except Exception:
            import traceback
            traceback.print_exc()
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_expert_consult(self):
        self.handle_ai_chat()

    def handle_scan_analyze(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b'{"valid": false, "error_code": "NO_BODY", "message": "No data received"}')
                return

            body = self.rfile.read(content_length)
            content_type = self.headers.get('Content-Type', '')

            img_bytes = None
            kingdom = 'auto'
            hint = ''
            gemini_key = get_persisted_gemini_key()

            if 'application/json' in content_type:
                data = json.loads(body.decode('utf-8'))
                raw_img = data.get('image') or data.get('image_data') or ''
                kingdom = data.get('kingdom', 'auto')
                hint = data.get('hint') or data.get('crop_hint') or ''
                if raw_img and ',' in raw_img:
                    raw_img = raw_img.split(',', 1)[1]
                img_bytes = base64.b64decode(raw_img) if raw_img else b''
            else:
                img_bytes = body

            result = _get_cv_analyze()(img_bytes, selected_kingdom=kingdom, crop_hint=hint, gemini_api_key=gemini_key)

            resp_bytes = json.dumps(result, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(resp_bytes)
        except Exception:
            import traceback
            traceback.print_exc()
            self._send_json(500, {"valid": False, "error_code": "SERVER_ERROR", "message": "Analysis service error"})

    def do_GET(self):
        parsed = urlparse(self.path)
        ip = self._get_client_ip()
        if parsed.path in ('/api/tts', '/api/agro/predictive-risk', '/api/agro/critical-alert', '/api/agro/locate', '/api/trusted-farmers/ticket', '/api/trusted-farmers/media'):
            if not _check_rate_limit(ip, 'get_api', 150, 60):
                self._send_json(429, {"status": "error", "message": "Rate limit exceeded"})
                return
        if parsed.path == '/api/admin/logins':
            if not _check_rate_limit(ip, 'auth', 30, 60):
                self._send_json(429, {"status": "error", "message": "Rate limit exceeded"})
                return
            self.handle_admin_logins(parsed.query)
            return
        if parsed.path == '/api/tts':
            self.handle_tts(parsed.query)
        elif parsed.path == '/api/trusted-farmers/ticket':
            self.handle_trusted_farmers_ticket()
        elif parsed.path == '/api/trusted-farmers/media':
            self.handle_trusted_farmers_media(parsed.query)
        elif parsed.path == '/api/market/realtime':
            self.handle_realtime_market()
        elif parsed.path == '/api/agro/predictive-risk':
            self.handle_predictive_risk(parsed.query)
        elif parsed.path == '/api/agro/critical-alert':
            self.handle_critical_alert(parsed.query)
        elif parsed.path == '/api/agro/locate':
            self.handle_locate(parsed.query)
        elif parsed.path == '/api/expert':
            self.handle_expert_query(parsed.query)
        elif parsed.path == '/api/ai/key-status':
            self.handle_gemini_key_status()
        elif parsed.path in ('/api/diseases/lookup', '/api/diseases/realtime'):
            self.handle_disease_lookup_get(parsed.query)
        elif parsed.path == '/api/health':
            self._send_json(200, {"status": "ok", "neural_tts": True, "vision_ai": True, "gis_radar": True, "universal_pathology": True})
        elif parsed.path.endswith('.mp3'):
            clean_rel = parsed.path.lstrip('/')
            if not _is_allowed_static_path(parsed.path):
                self.send_error(403, "Forbidden")
                return
            file_path = os.path.join(ROOT_DIR, clean_rel.replace('/', os.sep))
            if os.path.exists(file_path) and os.path.isfile(file_path):
                self.serve_audio_file(file_path)
                return
            super().do_GET()
        else:
            if parsed.path.endswith('.html') and not parsed.path.startswith('/pages/'):
                filename = os.path.basename(parsed.path)
                target_pages = os.path.join(ROOT_DIR, 'pages', filename)
                root_file = os.path.join(ROOT_DIR, filename)
                if not os.path.exists(root_file) and os.path.exists(target_pages):
                    self.path = '/pages/' + filename + (('?' + parsed.query) if parsed.query else '')
            if not _is_allowed_static_path(self.path):
                self.send_error(403, "Access denied")
                return
            super().do_GET()

    def serve_audio_file(self, file_path):
        try:
            total = os.path.getsize(file_path)
            range_header = self.headers.get('Range')
            if range_header and range_header.startswith('bytes='):
                ranges = range_header[6:].split('-')
                start = int(ranges[0]) if ranges[0] else 0
                end = int(ranges[1]) if len(ranges) > 1 and ranges[1] else total - 1
                end = min(end, total - 1)
                length = end - start + 1
                self.send_response(206)
                self.send_header('Content-Type', 'audio/mpeg')
                self.send_header('Content-Range', f'bytes {start}-{end}/{total}')
                self.send_header('Content-Length', str(length))
                self.send_header('Accept-Ranges', 'bytes')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Cache-Control', 'public, max-age=86400')
                self.end_headers()
                with open(file_path, 'rb') as f:
                    f.seek(start)
                    self.wfile.write(f.read(length))
                return
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Content-Length', str(total))
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'public, max-age=86400')
            self.end_headers()
            with open(file_path, 'rb') as f:
                self.wfile.write(f.read())
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            pass
        except Exception:
            try:
                self.send_error(500, "Could not read the audio file")
            except Exception:
                pass

    def handle_expert_query(self, query_str):
        try:
            import agro_expert
            params = parse_qs(query_str)
            q = params.get('q', [''])[0].strip()
            lang = params.get('lang', ['auto'])[0]
            persona = params.get('persona', ['dayal_ji'])[0]
            
            result = agro_expert.solve_query(q, lang=lang, persona_id=persona)
            resp_bytes = json.dumps(result, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(resp_bytes)
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_gemini_key_status(self):
        # Never expose key prefixes/suffixes publicly; report boolean readiness only
        has_key = bool(get_persisted_gemini_key())
        self._send_json(200, {"status": "success", "configured": has_key})

    def handle_gemini_set_key(self):
        # Public API key mutation disabled; require local loopback AND valid AGRO_ADMIN_TOKEN
        admin_token = os.environ.get("AGRO_ADMIN_TOKEN", "").strip()
        auth_hdr = (self.headers.get("Authorization") or "").replace("Bearer ", "").strip()
        is_local = self.client_address[0] in ("127.0.0.1", "::1") and not self.headers.get("X-Forwarded-For")
        if not admin_token or not is_local or not hmac.compare_digest(auth_hdr, admin_token):
            self._send_json(403, {"status": "error", "message": "Forbidden: configure secrets in server environment variables"})
            return
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length) if content_length > 0 else b'{}'
            data = json.loads(body.decode('utf-8'))
            key = str(data.get('apiKey', '')).strip()
            if key and len(key) > 10:
                os.environ["GEMINI_API_KEY"] = key
                configured = True
            elif key in ('clear', ''):
                os.environ.pop("GEMINI_API_KEY", None)
                configured = False
            else:
                configured = False
            self._send_json(200, {"status": "success", "configured": configured})
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_disease_lookup(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length) if content_length > 0 else b'{}'
            data = json.loads(body.decode('utf-8'))
            crop = str(data.get('crop', '')).strip()
            disease_param = str(data.get('disease', '') or data.get('name', '')).strip()
            q_param = str(data.get('query', '') or data.get('q', '')).strip()

            if q_param:
                query = q_param
            elif crop and disease_param:
                query = f"{crop} {disease_param}"
            elif crop:
                query = crop
            else:
                query = disease_param

            lang = data.get('lang', 'hi')
            api_key = get_persisted_gemini_key()
            
            import universal_pathology_engine
            disease = universal_pathology_engine.lookup_or_generate_disease(query, lang=lang, api_key=api_key)
            if not disease:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b'{"status": "error", "message": "Disease could not be resolved"}')
                return

            resp_data = {
                "status": "success",
                "source": "universal_realtime_pathology_engine",
                "disease": disease
            }
            resp_bytes = json.dumps(resp_data, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(resp_bytes)
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_disease_lookup_get(self, query_str):
        try:
            params = parse_qs(query_str)
            crop = params.get('crop', [''])[0].strip()
            disease_param = params.get('disease', [''])[0].strip() or params.get('name', [''])[0].strip()
            q_param = params.get('q', [''])[0].strip() or params.get('query', [''])[0].strip()

            if q_param:
                query = q_param
            elif crop and disease_param:
                query = f"{crop} {disease_param}"
            elif crop:
                query = crop
            else:
                query = disease_param

            lang = params.get('lang', ['hi'])[0]
            api_key = get_persisted_gemini_key()
            
            import universal_pathology_engine
            disease = universal_pathology_engine.lookup_or_generate_disease(query, lang=lang, api_key=api_key)
            if not disease:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b'{"status": "error", "message": "Disease could not be resolved"}')
                return

            resp_data = {
                "status": "success",
                "source": "universal_realtime_pathology_engine",
                "disease": disease
            }
            resp_bytes = json.dumps(resp_data, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(resp_bytes)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    # === OTP AUTH HANDLERS (REVERSIBLE ON REQUEST) ===
    def handle_send_otp(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b'{"status": "error", "message": "No phone provided"}')
                return

            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))
            raw_phone = str(data.get('phone', '')).strip()

            clean_phone = re.sub(r'[^\d]', '', raw_phone)
            if clean_phone.startswith('91') and len(clean_phone) == 12:
                clean_phone = clean_phone[2:]
            elif clean_phone.startswith('0') and len(clean_phone) == 11:
                clean_phone = clean_phone[1:]

            if len(clean_phone) != 10 or clean_phone[0] not in '6789':
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    "status": "error",
                    "message": "कृपया एक वैध 10-अंकों का भारतीय मोबाइल नंबर दर्ज करें (6-9 से शुरू)"
                }, ensure_ascii=False).encode('utf-8'))
                return

            now = time.time()
            existing = OTP_CACHE.get(clean_phone)
            if existing and (now - existing.get('created_at', 0)) < 15:
                resend_cnt = existing.get('resend_count', 0)
                if resend_cnt >= 3:
                    wait_sec = int(15 - (now - existing.get('created_at', 0)))
                    self.send_response(429)
                    self.send_header('Content-Type', 'application/json; charset=utf-8')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({
                        "status": "error",
                        "message": f"कृपया {wait_sec} सेकंड प्रतीक्षा करें (Please wait {wait_sec}s before requesting a new OTP)"
                    }, ensure_ascii=False).encode('utf-8'))
                    return
                existing['resend_count'] = resend_cnt + 1
                existing['expires_at'] = now + 300
                otp = existing['otp']
            else:
                # Cryptographically secure 6-digit OTP
                otp = f"{secrets.randbelow(900000) + 100000}"
                OTP_CACHE[clean_phone] = {
                    "otp": otp,
                    "created_at": now,
                    "expires_at": now + 300, # 5 minutes expiry
                    "attempts": 0,
                    "resend_count": 0,
                    "pending_profile": data.get('profile') if isinstance(data.get('profile'), dict) else {}
                }

            # Real SMS Gateway dispatch check (Fast2SMS or Twilio from backend env vars ONLY)
            sms_sent = False
            sms_provider = "In-App Demo Mode"
            fast2sms_key = os.environ.get('FAST2SMS_API_KEY', '').strip()
            twilio_sid = os.environ.get('TWILIO_ACCOUNT_SID', '').strip()
            twilio_token = os.environ.get('TWILIO_AUTH_TOKEN', '').strip()
            twilio_from = os.environ.get('TWILIO_PHONE_NUMBER', '').strip()

            if fast2sms_key:
                try:
                    import urllib.request
                    sms_url = "https://www.fast2sms.com/dev/bulkV2"
                    sms_payload = json.dumps({
                        "route": "otp",
                        "variables_values": otp,
                        "numbers": clean_phone
                    }).encode('utf-8')
                    sms_req = urllib.request.Request(sms_url, data=sms_payload, headers={
                        "authorization": fast2sms_key,
                        "Content-Type": "application/json"
                    })
                    with urllib.request.urlopen(sms_req, timeout=5) as r:
                        if 200 <= getattr(r, 'status', 200) < 300:
                            sms_sent = True
                            sms_provider = "Fast2SMS India"
                except Exception as sms_err:
                    print(f"[SMS DISPATCH ERROR]: {sms_err}")
            elif twilio_sid and twilio_token and twilio_from:
                try:
                    import urllib.request
                    tw_url = f"https://api.twilio.com/2010-04-01/Accounts/{urllib.parse.quote(twilio_sid)}/Messages.json"
                    tw_body = urllib.parse.urlencode({
                        "To": f"+91{clean_phone}",
                        "From": twilio_from,
                        "Body": f"AgroSense AI: Your login OTP is {otp}. Valid for 5 minutes. Do not share."
                    }).encode('utf-8')
                    creds = base64.b64encode(f"{twilio_sid}:{twilio_token}".encode('utf-8')).decode('ascii')
                    tw_req = urllib.request.Request(tw_url, data=tw_body, headers={
                        "Authorization": f"Basic {creds}",
                        "Content-Type": "application/x-www-form-urlencoded"
                    })
                    with urllib.request.urlopen(tw_req, timeout=6) as r:
                        if 200 <= getattr(r, 'status', 200) < 300:
                            sms_sent = True
                            sms_provider = "Twilio SMS"
                except Exception as tw_err:
                    print(f"[TWILIO SMS ERROR]: {tw_err}")

            resp_payload = {
                "status": "success",
                "message": f"OTP सफलतापूर्वक +91 {clean_phone} पर भेजा गया",
                "phone": clean_phone,
                "expires_in": 300,
                "sms_dispatched": sms_sent,
                "provider": sms_provider
            }
            if not sms_sent and os.environ.get("AGRO_HIDE_DEV_OTP") != "1":
                resp_payload["dev_otp"] = otp

            self._send_json(200, resp_payload)

        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_verify_otp(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b'{"status": "error", "message": "No verification data"}')
                return

            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))
            raw_phone = str(data.get('phone', '')).strip()
            submitted_otp = str(data.get('otp', '')).strip().replace(' ', '')

            clean_phone = re.sub(r'[^\d]', '', raw_phone)
            if clean_phone.startswith('91') and len(clean_phone) == 12:
                clean_phone = clean_phone[2:]
            elif clean_phone.startswith('0') and len(clean_phone) == 11:
                clean_phone = clean_phone[1:]

            entry = OTP_CACHE.get(clean_phone)
            now = time.time()

            if not entry:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    "status": "error",
                    "message": "कोई सक्रिय OTP अनुरोध नहीं मिला। कृपया पुनः OTP भेजें। (No active OTP request)"
                }, ensure_ascii=False).encode('utf-8'))
                return

            if now > entry.get('expires_at', 0):
                OTP_CACHE.pop(clean_phone, None)
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    "status": "error",
                    "message": "यह OTP समाप्त (Expire) हो चुका है। कृपया नया OTP प्राप्त करें।"
                }, ensure_ascii=False).encode('utf-8'))
                return

            entry['attempts'] = entry.get('attempts', 0) + 1
            if entry['attempts'] > 5:
                OTP_CACHE.pop(clean_phone, None)
                self.send_response(429)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    "status": "error",
                    "message": "बहुत अधिक गलत प्रयास। कृपया 1 मिनट बाद नया OTP प्राप्त करें।"
                }, ensure_ascii=False).encode('utf-8'))
                return

            if not hmac.compare_digest(submitted_otp, str(entry.get('otp', ''))):
                remaining = max(0, 5 - entry['attempts'])
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({
                    "status": "error",
                    "message": f"अमान्य OTP कोड। कृपया पुनः प्रयास करें। ({remaining} प्रयास शेष)"
                }, ensure_ascii=False).encode('utf-8'))
                return

            # Verification Successful!
            OTP_CACHE.pop(clean_phone, None)
            merged_profile = {}
            if isinstance(entry.get('pending_profile'), dict):
                merged_profile.update(entry['pending_profile'])
            if isinstance(data.get('profile'), dict):
                for pk, pv in data['profile'].items():
                    if pv is not None and str(pv).strip():
                        merged_profile[pk] = str(pv).strip()
            try:
                _record_verified_login(
                    clean_phone,
                    merged_profile,
                    self._get_client_ip(),
                    self.headers.get('User-Agent', ''),
                )
            except Exception as rec_err:
                print(f"[LOGIN RECORD ERROR]: {rec_err}")

            auth_token = f"agro_auth_{secrets.token_hex(20)}"
            media_sess = _sign_media_session(clean_phone)
            xfp = (self.headers.get('X-Forwarded-Proto') or '').split(',')[0].strip().lower()
            cookie_val = f"agro_media_sess={media_sess}; Path=/; HttpOnly; SameSite=Strict; Max-Age=2592000"
            if xfp == 'https':
                cookie_val += "; Secure"

            resp_payload = {
                "status": "success",
                "message": "मोबाइल नंबर सफलतापूर्वक सत्यापित हो गया!",
                "phone": clean_phone,
                "token": auth_token,
                "verified_at": int(now)
            }

            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
            self.send_header('Set-Cookie', cookie_val)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(resp_payload, ensure_ascii=False).encode('utf-8'))

        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})
    # === END OTP AUTH HANDLERS ===

    def handle_sync_profile(self):
        """Saves the profile of a farmer who has already logged in with a code from this browser."""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length <= 0:
                self._send_json(400, {"status": "error", "message": "Empty body"})
                return
            data = json.loads(self.rfile.read(content_length).decode('utf-8'))
            raw_phone = str(data.get('phone', '')).strip()
            clean_phone = re.sub(r'[^\d]', '', raw_phone)
            if clean_phone.startswith('91') and len(clean_phone) == 12:
                clean_phone = clean_phone[2:]
            elif clean_phone.startswith('0') and len(clean_phone) == 11:
                clean_phone = clean_phone[1:]
            if len(clean_phone) != 10 or clean_phone[0] not in '6789':
                self._send_json(400, {"status": "error", "message": "Valid 10-digit Indian phone required"})
                return
            if not _session_is_for_phone(self.headers.get('Cookie', ''), clean_phone):
                self._send_json(401, {"status": "locked", "message": "Log in with this phone number first"})
                return
            prof = data.get('profile') if isinstance(data.get('profile'), dict) else {}
            _record_verified_login(
                clean_phone,
                prof,
                self._get_client_ip(),
                self.headers.get('User-Agent', ''),
            )
            self._send_json(200, {"status": "ok", "synced": True})
        except Exception:
            self._send_json(500, {"status": "error", "message": "Sync failed"})

    def handle_admin_logins(self, query_str):
        if not self._is_origin_allowed_for_api():
            self._send_json(403, {"status": "error", "message": "Cross-origin access denied"})
            return
        provided_key = (self.headers.get('X-Agro-Admin-Key') or '').strip()
        expected_key = _get_admin_key()
        if not provided_key or not hmac.compare_digest(provided_key, expected_key):
            self._send_json(403, {"status": "error", "message": "Admin key required"})
            return
        farmers = _list_verified_logins()
        params = parse_qs(query_str)
        fmt = (params.get('format', ['json'])[0] or 'json').lower()
        if fmt == 'csv':
            import csv
            import io
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow([
                "Phone", "Full Name", "District", "State", "Crops", "Land (Acres)",
                "Language", "First Login (IST)", "Last Login (IST)", "Login Count",
                "Last IP", "Last Device / User-Agent"
            ])
            for f_row in farmers:
                writer.writerow([
                    f_row.get("phone", ""),
                    f_row.get("name", ""),
                    f_row.get("district", ""),
                    f_row.get("state", ""),
                    f_row.get("crops", ""),
                    f_row.get("land", ""),
                    f_row.get("lang", ""),
                    f_row.get("first_login_at", ""),
                    f_row.get("last_login_at", ""),
                    f_row.get("login_count", 1),
                    f_row.get("last_ip", ""),
                    f_row.get("last_user_agent", ""),
                ])
            csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
            self.send_response(200)
            self.send_header('Content-Type', 'text/csv; charset=utf-8')
            self.send_header('Content-Disposition', 'attachment; filename="agrosense_farmer_logins.csv"')
            self.send_header('Content-Length', str(len(csv_bytes)))
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, private')
            self.send_header('X-Robots-Tag', 'noindex')
            self.end_headers()
            self.wfile.write(csv_bytes)
            return

        body = json.dumps({
            "status": "ok",
            "storage_mode": _cloud_login_storage_mode(),
            "total_farmers": len(farmers),
            "farmers": farmers,
        }, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, private')
        self.send_header('X-Robots-Tag', 'noindex')
        self.end_headers()
        self.wfile.write(body)

    def handle_trusted_farmers_ticket(self):
        if not self._is_origin_allowed_for_api():
            self._send_json(403, {"status": "error", "message": "Cross-origin access denied"})
            return
        sid = _verify_media_session(self.headers.get('Cookie', ''))
        if not sid:
            self._send_json(401, {"status": "locked", "message": "Authenticated farmer session required"})
            return
        vault = _load_farmer_media_vault()
        if not vault:
            self._send_json(200, {"status": "empty", "items": []})
            return
        exp = int(time.time()) + 90
        ordered_ids = sorted(vault.keys(), key=lambda k: int(k) if k.isdigit() else 999)
        items = [
            {
                "id": pid,
                "url": f"/api/trusted-farmers/media?id={pid}&exp={exp}&sig={_sign_farmer_media_ticket(sid, pid, exp)}"
            }
            for pid in ordered_ids
        ]
        body = json.dumps({"status": "ok", "expires_in": 90, "items": items}, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, private')
        self.send_header('Pragma', 'no-cache')
        self.send_header('X-Robots-Tag', 'noindex, noimageindex')
        self.end_headers()
        self.wfile.write(body)

    def handle_trusted_farmers_media(self, query_str):
        if not self._is_origin_allowed_for_api():
            self._send_json(403, {"status": "error", "message": "Cross-origin access denied"})
            return
        sid = _verify_media_session(self.headers.get('Cookie', ''))
        if not sid:
            self._send_json(401, {"status": "locked", "message": "Unauthorized"})
            return
        params = parse_qs(query_str)
        pid = (params.get('id', [''])[0] or '').strip()
        exp_s = (params.get('exp', [''])[0] or '').strip()
        sig = (params.get('sig', [''])[0] or '').strip()
        try:
            exp = int(exp_s)
        except ValueError:
            self._send_json(403, {"status": "error", "message": "Invalid media signature"})
            return
        if exp < int(time.time()):
            self._send_json(403, {"status": "error", "message": "Media ticket expired"})
            return
        expected_sig = _sign_farmer_media_ticket(sid, pid, exp)
        if not hmac.compare_digest(sig, expected_sig):
            self._send_json(403, {"status": "error", "message": "Invalid media signature"})
            return
        vault = _load_farmer_media_vault()
        entry = vault.get(pid)
        if not entry:
            self._send_json(404, {"status": "error", "message": "Media not found"})
            return
        img_bytes = entry["bytes"]
        self.send_response(200)
        self.send_header('Content-Type', entry.get("mime", "image/webp"))
        self.send_header('Content-Length', str(len(img_bytes)))
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, private')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Content-Disposition', 'inline')
        self.send_header('X-Robots-Tag', 'noindex, noimageindex')
        self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        self.end_headers()
        self.wfile.write(img_bytes)

    def handle_predictive_risk(self, query_str):
        try:
            import datetime
            import math
            params = parse_qs(query_str)
            district = params.get('district', [''])[0]
            crop = params.get('crop', ['wheat'])[0]

            now = datetime.datetime.now()
            hourly = []
            base_temp = 24.0
            base_rh = 72.0
            base_wind = 7.0

            accum_lwd = 0.0
            for h in range(72):
                ft = now + datetime.timedelta(hours=h)
                hour = ft.hour
                diurnal_t = math.sin(((hour - 8) / 24.0) * 2 * math.pi) * 6.0
                temp = round(base_temp + diurnal_t + math.sin(h / 12.0) * 1.5, 1)

                diurnal_rh = -math.sin(((hour - 8) / 24.0) * 2 * math.pi) * 22.0
                rh = min(96, max(45, round(base_rh + diurnal_rh + math.cos(h / 18.0) * 6)))

                # Magnus-Tetens dew point
                gamma = (17.27 * temp) / (237.7 + temp) + math.log(rh / 100.0)
                dew_point = round((237.7 * gamma) / (17.27 - gamma), 1)

                # Saturated VP & actual VP
                vp_sat = 0.61078 * math.exp((17.27 * temp) / (temp + 237.3))
                vp_act = vp_sat * (rh / 100.0)
                vpd = round(vp_sat - vp_act, 2)

                is_wet = (rh >= 84 or (temp - dew_point) <= 1.8)
                if is_wet:
                    accum_lwd = min(24.0, accum_lwd + 1.0)
                else:
                    accum_lwd = max(0.0, accum_lwd - 0.7)

                wind = round(max(2.0, base_wind + math.sin(h / 6.0) * 4.0), 1)
                rain_prob = min(95, max(5, round(15 + math.sin(h / 14.0) * 25 + (35 if rh > 88 else 0))))

                spore_risk = min(96, max(12, round(35 + accum_lwd * 4.2 + (rh - 75) * 1.1)))

                spray_safety = 'safe'
                spray_reason = 'उत्तम समय: हवा मंद (<10 km/h) व वर्षा 0%।'
                if rain_prob > 40:
                    spray_safety = 'hazardous'
                    spray_reason = 'वर्षा का खतरा (>40%): छिड़काव न करें।'
                elif wind > 14:
                    spray_safety = 'hazardous'
                    spray_reason = f'तेज हवा ({wind} km/h): दवा उड़ने का खतरा।'
                elif is_wet and hour < 8:
                    spray_safety = 'caution'
                    spray_reason = 'पत्तियों पर भारी ओस: 8 AM के बाद छिड़कें।'

                hourly.append({
                    'hour': h,
                    'time': ft.strftime('%a %d %b %I:%M %p'),
                    'temp': temp,
                    'rh': rh,
                    'dew_point': dew_point,
                    'vpd': vpd,
                    'lwd_hours': round(accum_lwd, 1),
                    'wind_speed': wind,
                    'rain_prob': rain_prob,
                    'spore_risk': spore_risk,
                    'spray_safety': spray_safety,
                    'spray_reason': spray_reason
                })

            peak_risk = max(item['spore_risk'] for item in hourly)
            resp = {
                'status': 'ok',
                'district': district,
                'crop': crop,
                'peak_risk': peak_risk,
                'hourly': hourly
            }
            resp_bytes = json.dumps(resp, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(resp_bytes)
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_critical_alert(self, query_str):
        try:
            import online_knowledge
            params = parse_qs(query_str)
            district = (params.get('district', [''])[0] or '').strip()
            state = (params.get('state', [''])[0] or '').strip()
            crop = (params.get('crop', [''])[0] or '').strip()
            lat = params.get('lat', [None])[0]
            lon = params.get('lon', [None])[0]
            lang = (params.get('lang', ['hi'])[0] or 'hi').strip()

            payload = online_knowledge.build_area_critical_alerts(
                district=district, state=state, crop=crop, lat=lat, lon=lon, lang=lang
            )
            resp_bytes = json.dumps(payload, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.end_headers()
            self.wfile.write(resp_bytes)
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_translate_post(self):
        try:
            import online_knowledge
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length) if content_length > 0 else b'{}'
            data = json.loads(body.decode('utf-8'))
            lang = str(data.get('lang', 'hi')).strip()
            texts = data.get('texts') or []
            if not isinstance(texts, list):
                texts = [str(texts)]
            translated = online_knowledge.translate_texts(texts[:120], target_lang=lang)
            self._send_json(200, {"status": "success", "lang": lang, "translations": translated})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_locate(self, query_str):
        try:
            import online_knowledge
            params = parse_qs(query_str)
            lat = params.get('lat', [None])[0]
            lon = params.get('lon', [None])[0]
            lang = (params.get('lang', ['hi'])[0] or 'hi').strip()
            xff = self.headers.get('X-Forwarded-For') or self.headers.get('CF-Connecting-IP') or ''
            client_ip = xff or (self.client_address[0] if getattr(self, 'client_address', None) else '')

            payload = online_knowledge.locate_client(lat=lat, lon=lon, client_ip=client_ip, lang=lang)
            self._send_json(200, payload)
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_tts_post(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length) if content_length > 0 else b'{}'
            data = json.loads(body.decode('utf-8'))
            raw_text = str(data.get('text', '')).strip()
            gender_param = str(data.get('gender', '') or data.get('voice', '')).lower()
            persona_param = str(data.get('persona', '')).lower()
            req_lang = str(data.get('lang', '')).lower()
            rate_param = str(data.get('rate', ''))
            pitch_param = str(data.get('pitch', ''))
            self._process_tts(raw_text, gender_param, persona_param, req_lang, rate_param, pitch_param)
        except Exception:
            self._send_json(500, {"status": "error", "message": "Internal server error"})

    def handle_tts(self, query_str):
        params = parse_qs(query_str)
        raw_text = params.get('text', [''])[0].strip()
        gender_param = (params.get('gender') or params.get('voice') or [''])[0].lower()
        persona_param = params.get('persona', [''])[0].lower()
        req_lang = params.get('lang', [''])[0].lower()
        rate_param = params.get('rate', [''])[0]
        pitch_param = params.get('pitch', [''])[0]
        self._process_tts(raw_text, gender_param, persona_param, req_lang, rate_param, pitch_param)

    def _process_tts(self, raw_text, gender_param, persona_param, req_lang, rate_param, pitch_param=''):
        # Robust gender / voice / persona resolution (Female for Shanti Didi / Sunita / Priya / Neha, Male for Dayal Ji / Alok / Manoj / Ramesh / Anand / Vikas)
        female_markers = ('shanti', 'sunita', 'priya', 'neha', 'female', 'woman')
        male_markers = ('dayal', 'alok', 'manoj', 'ramesh', 'anand', 'vikas', 'male', 'man')
        if any(m in persona_param for m in female_markers) or gender_param in ['female', 'woman']:
            persona = 'shanti_didi'
            gender = 'female'
        elif any(m in persona_param for m in male_markers) or gender_param in ['male', 'man']:
            persona = 'dayal_ji'
            gender = 'male'
        elif gender_param:
            gender = 'female' if 'female' in gender_param else 'male'
            persona = 'shanti_didi' if gender == 'female' else 'dayal_ji'
        else:
            persona = 'dayal_ji'
            gender = 'male'  # Primary default advisor is Dayal Ji (Male)
            
        clean_lang = req_lang.split('-')[0].strip() if req_lang else ''

        if not raw_text:
            self.send_error(400, "Missing 'text' parameter")
            return

        # Clean text specifically for studio-quality human TTS pronunciation
        clean_text = clean_text_for_tts(raw_text, lang=clean_lang or 'hi')
        if not clean_text:
            self.send_error(400, "Empty text")
            return

        # STRICT UNIFIED HUMAN VOICE SELECTION
        # Kisan Dayal Ji (Male): ALWAYS hi-IN-MadhurNeural (or en-IN-PrabhatNeural for pure English)
        # Shanti Didi (Female): ALWAYS hi-IN-SwaraNeural (or en-IN-NeerjaNeural for pure English)
        regional_langs = {'mr', 'te', 'bn', 'ta', 'gu', 'kn', 'ml', 'pa', 'or'}
        if clean_lang in regional_langs:
            voice_key = f"{clean_lang}_{gender}"
            voice = VOICES.get(voice_key)
            if not voice:
                voice = 'hi-IN-MadhurNeural' if gender == 'male' else 'hi-IN-SwaraNeural'
        elif clean_lang == 'en' and not has_devanagari(clean_text):
            voice = 'en-IN-PrabhatNeural' if gender == 'male' else 'en-IN-NeerjaNeural'
        else:
            voice = 'hi-IN-MadhurNeural' if gender == 'male' else 'hi-IN-SwaraNeural'

        global _LAST_LIVE_TTS_AT
        _LAST_LIVE_TTS_AT = time.time()

        # Pure native Azure Neural waveforms (+0Hz / +0% eliminates DSP pitch-shift vocoder buzz & latency)
        def_pitch = "+0Hz"
        def_rate = "+0%"

        final_rate = def_rate
        if rate_param and re.match(r'^[+-]?\d{1,2}%$', rate_param):
            final_rate = rate_param

        final_pitch = def_pitch
        if pitch_param and re.match(r'^[+-]?\d{1,2}Hz$', pitch_param):
            final_pitch = pitch_param

        cache_filename = hashlib.sha256(f"v3_{voice}_{final_rate}_{final_pitch}_{clean_text}".encode('utf-8')).hexdigest() + ".mp3"
        cache_path = os.path.join(CACHE_DIR, cache_filename)

        audio_bytes = None
        content_type = 'audio/mpeg'
        if os.path.exists(cache_path) and os.path.getsize(cache_path) > 0:
            try:
                with open(cache_path, 'rb') as f:
                    audio_bytes = f.read()
            except Exception:
                audio_bytes = None

        # For Punjabi (pa) and Odia (or) Male voice (Dayal Ji), phonetically map native Gurmukhi/Odia to Devanagari
        # (Note: '।' U+0964 is shared punctuation inside U+0900-097F, so check explicit Gurmukhi/Odia script chars)
        has_gurmukhi = any('\u0A00' <= c <= '\u0A7F' for c in clean_text)
        has_odia = any('\u0B00' <= c <= '\u0B7F' for c in clean_text)
        if gender == 'male' and ((clean_lang == 'pa' and has_gurmukhi) or (clean_lang == 'or' and has_odia)):
            if clean_lang == 'pa':
                clean_text = _pa_to_devanagari(clean_text)
            else:
                clean_text = _or_to_devanagari(clean_text)
            voice = 'hi-IN-MadhurNeural'
            cache_filename = hashlib.sha256(f"v3_{voice}_{final_rate}_{final_pitch}_{clean_text}".encode('utf-8')).hexdigest() + ".mp3"
            cache_path = os.path.join(CACHE_DIR, cache_filename)
            if os.path.exists(cache_path) and os.path.getsize(cache_path) > 0:
                try:
                    with open(cache_path, 'rb') as f:
                        audio_bytes = f.read()
                except Exception:
                    audio_bytes = None

        if not audio_bytes and gender == 'female' and ((clean_lang == 'pa' and has_gurmukhi) or (clean_lang == 'or' and has_odia)):
            # Native Punjabi/Odia script for Shanti Didi (Female) via Google Online TTS
            audio_bytes = _generate_google_online_tts(clean_text, clean_lang)
            if audio_bytes:
                try:
                    with open(cache_path, 'wb') as f:
                        f.write(audio_bytes)
                except Exception:
                    pass

        if not audio_bytes:
            # Tier 1: Primary Microsoft Neural Speech (8s cap + 1 retry so Dayal Ji / Shanti Didi keep true gender)
            for tts_try in range(2):
                try:
                    with _EDGE_TTS_SEM:
                        audio_bytes = asyncio.run(generate_neural_audio(clean_text, voice, rate=final_rate, pitch=final_pitch, timeout=8.0 if tts_try == 0 else 5.5))
                    if audio_bytes:
                        with open(cache_path, 'wb') as f:
                            f.write(audio_bytes)
                        break
                except Exception as e:
                    print(f"[NeuralTTS] Try {tts_try+1} error for {voice}: {e}", file=sys.stderr)

            # Tier 2: Fast Online Google TTS MP3 if Edge WebSocket throttles or times out
            # Never overwrite a male neural cache_path with female-only Google TTS audio
            if not audio_bytes:
                audio_bytes = _generate_google_online_tts(clean_text, clean_lang or ('en' if not has_devanagari(clean_text) else 'hi'))
                if audio_bytes:
                    content_type = 'audio/mpeg'
                    if gender == 'female':
                        try:
                            with open(cache_path, 'wb') as f:
                                f.write(audio_bytes)
                        except Exception:
                            pass

        # Offline Local Fallback: Windows OneCore Indian voices (Ravi Male / Heera Female) -> WAV
        if not audio_bytes:
            offline_wav = _generate_offline_sapi_wav(clean_text, gender=gender)
            if offline_wav:
                audio_bytes = offline_wav
                content_type = 'audio/wav'

        if audio_bytes:
            try:
                total = len(audio_bytes)
                range_header = self.headers.get('Range')
                if range_header and range_header.startswith('bytes='):
                    ranges = range_header[6:].split('-')
                    start = int(ranges[0]) if ranges[0] else 0
                    end = int(ranges[1]) if len(ranges) > 1 and ranges[1] else total - 1
                    end = min(end, total - 1)
                    sliced = audio_bytes[start:end + 1]
                    self.send_response(206)
                    self.send_header('Content-Type', content_type)
                    self.send_header('Content-Range', f'bytes {start}-{end}/{total}')
                    self.send_header('Content-Length', str(len(sliced)))
                    self.send_header('Accept-Ranges', 'bytes')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.send_header('Cache-Control', 'public, max-age=86400' if content_type == 'audio/mpeg' else 'no-store')
                    self.end_headers()
                    self.wfile.write(sliced)
                    return

                self.send_response(200)
                self.send_header('Content-Type', content_type)
                self.send_header('Content-Length', str(total))
                self.send_header('Accept-Ranges', 'bytes')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Cache-Control', 'public, max-age=86400' if content_type == 'audio/mpeg' else 'no-store')
                self.end_headers()
                self.wfile.write(audio_bytes)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass
        else:
            try:
                self.send_error(503, "TTS Generation Failed")
            except Exception:
                pass

    def handle_realtime_market(self):
        from datetime import datetime
        import online_knowledge
        now_time = datetime.now().strftime('%I:%M:%S %p')
        now_date = datetime.now().strftime('%d %b %Y')
        
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        filter_district = params.get('district', [''])[0].strip().lower()
        filter_category = params.get('category', [''])[0].strip().lower()
        
        # Fixed price table shared with agro_expert. Set is_sample to False only when a real feed replaces it.
        base_items = online_knowledge.build_realtime_market_items()

        # Apply optional filters
        filtered_items = base_items
        if filter_district:
            filtered_items = [i for i in filtered_items if filter_district in i["district"].lower() or filter_district in i["mandi"].lower()] or base_items
        if filter_category:
            filtered_items = [i for i in filtered_items if filter_category in i["category"].lower()] or filtered_items

        data = {
            "status": "success",
            "source": "Sample reference prices (not a live mandi feed)",
            "is_sample": True,
            "time": now_time,
            "date": now_date,
            "total_commodities": len(filtered_items),
            "enam_integrated": False,
            "items": filtered_items
        }

        resp_bytes = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.end_headers()
        self.wfile.write(resp_bytes)

def _background_warm_startup():
    """Warm heavy libraries & core audio after port bind so HTTP health/pages respond immediately."""
    try:
        time.sleep(0.8)
        _get_edge_tts()
        _get_expert_solve()
        _get_gemini_expert()
        _get_cv_analyze()
        prewarm_tts_cache()
    except Exception:
        pass


def run_server(port=8080):
    server = ThreadingHTTPServer(('0.0.0.0', port), AgroServerHandler)
    print(f"[AgroServer] Listening on http://0.0.0.0:{port} (instant-bind mode)...", flush=True)
    threading.Thread(target=_background_warm_startup, daemon=True).start()
    server.serve_forever()

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    run_server(port)
