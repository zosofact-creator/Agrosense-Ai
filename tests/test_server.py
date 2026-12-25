import base64

import pytest
from conftest import ADMIN_KEY


def test_health(client):
    status, data = client.json("/api/health")
    assert (status, data["status"]) == (200, "ok")


@pytest.mark.parametrize("path", ["/", "/index.html", "/offline.html", "/pages/dashboard.html", "/dashboard.html", "/sw.js", "/manifest.json", "/assets/audio/dayal_ji_greeting.mp3"])
def test_public_files_are_served(client, path):
    assert client.request(path)[0] == 200


@pytest.mark.parametrize("path", [
    "/server.py", "/agro_expert.py", "/README.md", "/requirements.txt", "/.gitignore", "/.git/config", "/.agro_admin_key",
    "/data/", "/tests/conftest.py", "/scripts/make_icons.py", "/assets/farmers/1.jpg", "/pages/../server.py", "/pages/%2e%2e/server.py",
    "/.well-known/../server.py",
])
def test_private_files_are_refused(client, path):
    assert client.request(path)[0] == 403


@pytest.mark.parametrize("path", ["/.well-known/assetlinks.json", "/.well-known/apple-app-site-association"])
def test_app_link_files_are_json(client, path):
    status, headers, _ = client.request(path)
    assert status == 200
    assert headers["Content-Type"] == "application/json"


def test_other_websites_cannot_call_the_api(client):
    status, _ = client.json("/api/ai/chat", {"query": "wheat"}, {"Origin": "https://example.com"})
    assert status == 403


# ---------------------------------------------------------------- assistant

@pytest.mark.parametrize("query, lang", [("गेहूं में पीला रतुआ का इलाज क्या है?", "hi"), ("How do I treat late blight in potato?", "en")])
def test_the_assistant_answers_without_a_gemini_key(client, query, lang):
    status, data = client.json("/api/ai/chat", {"query": query, "lang": lang})
    assert (status, data["status"]) == (200, "success")
    assert len(data["solution_markdown"]) > 100
    assert data["audio_text"]


def test_an_empty_question_is_refused(client):
    assert client.json("/api/ai/chat", b"")[0] == 400


# ---------------------------------------------------------------- mandi prices

def test_sample_prices_are_not_called_live(client):
    _, data = client.json("/api/market/realtime")
    assert data["items"]
    assert data["is_sample"] is True
    assert data["enam_integrated"] is False
    assert "not a live" in data["source"]


# ---------------------------------------------------------------- login

def send_code(client, phone):
    return client.json("/api/auth/send-otp", {"phone": phone})


def test_login_with_the_right_code(client):
    phone = "9000000001"
    _, sent = send_code(client, phone)
    status, data = client.json("/api/auth/verify-otp", {"phone": phone, "otp": sent["dev_otp"], "profile": {"name": "Test Farmer"}})
    assert status == 200
    assert data["token"]
    # a code works once
    assert client.json("/api/auth/verify-otp", {"phone": phone, "otp": sent["dev_otp"]})[0] == 400

    status, logins = client.json("/api/admin/logins", headers={"X-Agro-Admin-Key": ADMIN_KEY})
    assert status == 200
    assert phone in str(logins)


def log_in(client, phone, name):
    """Logs in with a code and returns the session cookie."""
    _, sent = send_code(client, phone)
    body = {"phone": phone, "otp": sent["dev_otp"], "profile": {"name": name}}
    status, headers, _ = client.request("/api/auth/verify-otp", body)
    assert status == 200
    return headers["Set-Cookie"].split(";")[0]


def saved_farmer(client, phone):
    _, logins = client.json("/api/admin/logins", headers={"X-Agro-Admin-Key": ADMIN_KEY})
    return next((f for f in logins["farmers"] if f["phone"] == phone), None)


def save_profile(client, phone, name, cookie=None):
    headers = {"Cookie": cookie} if cookie else {}
    return client.json("/api/auth/sync-profile", {"phone": phone, "profile": {"name": name}}, headers)[0]


def test_a_logged_in_farmer_can_save_the_profile(client):
    phone = "9000000011"
    cookie = log_in(client, phone, "First Name")
    assert save_profile(client, "+91 " + phone, "New Name", cookie) == 200
    assert saved_farmer(client, phone)["name"] == "New Name"


def test_a_profile_is_not_saved_without_a_login(client):
    phone = "9000000012"
    assert save_profile(client, phone, "Stranger") == 401
    assert saved_farmer(client, phone) is None


def test_a_login_only_covers_its_own_number(client):
    phone = "9000000013"
    log_in(client, phone, "Real Farmer")
    other = log_in(client, "9000000014", "Other Farmer")
    assert save_profile(client, phone, "Changed", other) == 401
    assert saved_farmer(client, phone)["name"] == "Real Farmer"


def test_a_changed_or_expired_cookie_is_refused(client, monkeypatch):
    phone = "9000000015"
    cookie = log_in(client, phone, "Real Farmer")
    changed = cookie[:-1] + ("0" if cookie[-1] != "0" else "1")
    assert save_profile(client, phone, "Changed", changed) == 401
    import server
    in_31_days = server.time.time() + 31 * 86400
    monkeypatch.setattr(server.time, "time", lambda: in_31_days)
    assert save_profile(client, phone, "Changed", cookie) == 401
    monkeypatch.undo()
    assert saved_farmer(client, phone)["name"] == "Real Farmer"


def test_login_with_a_wrong_code(client):
    phone = "9000000002"
    _, sent = send_code(client, phone)
    wrong = "000000" if sent["dev_otp"] != "000000" else "111111"
    assert client.json("/api/auth/verify-otp", {"phone": phone, "otp": wrong})[0] == 400


def test_a_number_that_is_not_indian_is_refused(client):
    assert send_code(client, "12345")[0] == 400


def test_the_code_stays_hidden_on_a_public_server(client, monkeypatch):
    monkeypatch.setenv("AGRO_HIDE_DEV_OTP", "1")
    status, sent = send_code(client, "9000000003")
    assert status == 200
    assert "dev_otp" not in sent


@pytest.mark.parametrize("headers", [{}, {"X-Agro-Admin-Key": "wrong"}])
def test_the_login_list_needs_the_admin_key(client, headers):
    assert client.json("/api/admin/logins", headers=headers)[0] == 403


# ---------------------------------------------------------------- photo check

def photo(draw=None, colour=(200, 200, 200)):
    cv2 = pytest.importorskip("cv2")
    import numpy as np

    img = np.full((480, 480, 3), colour, np.uint8)
    img = (img + np.random.default_rng(1).integers(0, 18, img.shape)).clip(0, 255).astype("uint8")
    if draw:
        draw(cv2, img)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", img)[1].tobytes()).decode()


def spotted_leaf(cv2, img):
    cv2.ellipse(img, (240, 240), (210, 110), 20, 0, 360, (45, 140, 60), -1)
    cv2.line(img, (60, 180), (420, 300), (80, 180, 110), 4)
    for x, y in ((180, 210), (240, 260), (300, 250), (210, 270), (330, 290)):
        cv2.circle(img, (x, y), 14, (30, 70, 120), -1)


def test_a_photo_without_a_plant_or_animal_is_refused(client):
    status, data = client.json("/api/scan/analyze", {"image": photo(colour=(190, 120, 40)), "kingdom": "crop"})
    assert status == 200
    assert data["valid"] is False


def test_a_spotted_leaf_gets_a_result(client):
    status, data = client.json("/api/scan/analyze", {"image": photo(spotted_leaf), "kingdom": "crop", "hint": "wheat"})
    assert status == 200
    assert data["valid"] is True, data


def test_the_report_does_not_pose_as_a_government_certificate(client):
    _, data = client.json("/api/scan/analyze", {"image": photo(spotted_leaf), "kingdom": "crop", "hint": "wheat"})
    certificate = data["dossier"]["certificate"]
    assert certificate["is_sample"] is True
    assert not [v for v in certificate.values() if "ICAR" in str(v) or "NABL" in str(v) or "gov.in" in str(v)]


def test_a_scan_without_a_photo_is_refused(client):
    assert client.json("/api/scan/analyze", b"")[0] == 400
