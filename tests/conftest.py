"""Starts the real server once, on a free port, with its data in a temporary folder."""

import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

ADMIN_KEY = "test-admin-key-0123456789"
CLOUD_AND_KEY_SETTINGS = (
    "GEMINI_API_KEY", "DATABASE_URL", "SUPABASE_URL", "SUPABASE_SERVICE_KEY", "AGRO_LOGINS_GIST_ID",
    "AGRO_LOGINS_GITHUB_TOKEN", "FAST2SMS_API_KEY", "TWILIO_ACCOUNT_SID", "AGRO_HIDE_DEV_OTP",
)


class Client:
    def __init__(self, base):
        self.base = base

    def request(self, path, body=None, headers=None):
        """Returns (status, headers, bytes) and never raises for an error status."""
        data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
        head = {"Content-Type": "application/json"} if data is not None else {}
        req = urllib.request.Request(self.base + path, data=data, headers={**head, **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read()

    def json(self, path, body=None, headers=None):
        status, _, raw = self.request(path, body, headers)
        return status, json.loads(raw)


@pytest.fixture(scope="session")
def client(tmp_path_factory):
    patch = pytest.MonkeyPatch()
    for name in CLOUD_AND_KEY_SETTINGS:
        patch.delenv(name, raising=False)
    patch.setenv("AGRO_ADMIN_KEY", ADMIN_KEY)
    patch.setenv("AGRO_SESSION_SECRET", "test-session-secret-0123456789")

    import server

    db = tmp_path_factory.mktemp("logins") / "logins.db"
    patch.setattr(server, "_get_logins_db_path", lambda: str(db))
    patch.setattr(server, "_check_rate_limit", lambda *a, **k: True)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.AgroServerHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield Client(f"http://127.0.0.1:{httpd.server_port}")
    httpd.shutdown()
    patch.undo()
