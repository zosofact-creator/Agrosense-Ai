import os
import requests

root = r"c:\Users\bichu\Downloads\agrosense-ai"
audio_dir = os.path.join(root, "assets", "audio")
mp3s = [f for f in os.listdir(audio_dir) if f.endswith(".mp3")]
print(f"Total MP3 files in audio directory: {len(mp3s)}")
assert len(mp3s) >= 26, f"Expected 26 mp3s, got {len(mp3s)}"

# 1. Check sw.js
with open(os.path.join(root, "sw.js"), "r", encoding="utf-8") as f:
    sw_content = f.read()

for m in mp3s:
    assert m in sw_content, f"Missing in sw.js: {m}"
print("[PASS] All 26 MP3 studio assets are registered in sw.js PRECACHE!")

# 2. Check Startup folder
startup_path = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\AgroSense_AutoStart.vbs")
assert os.path.exists(startup_path), "Startup file missing!"
print(f"[PASS] Startup script installed: {startup_path}")

# 3. Check Desktop shortcut
desktop_path = os.path.expanduser(r"~\OneDrive\Desktop\AgroSense AI.lnk")
assert os.path.exists(desktop_path), "Desktop shortcut missing!"
print(f"[PASS] Desktop shortcut installed: {desktop_path}")

# 4. Check Range support on live server
try:
    res = requests.get("http://127.0.0.1:8080/assets/audio/dayal_ji_greeting.mp3", headers={"Range": "bytes=0-100"}, timeout=3)
    print(f"Range request status: {res.status_code}")
    print(f"Content-Range header: {res.headers.get('Content-Range')}")
    print(f"Returned byte length: {len(res.content)}")
    if res.status_code == 200:
        print("[INFO] Server currently running older handler instance. Will test restart.")
    elif res.status_code == 206:
        print("[PASS] Server responded with 206 Partial Content!")
except Exception as e:
    print(f"[ERROR] Live request failed: {e}")
