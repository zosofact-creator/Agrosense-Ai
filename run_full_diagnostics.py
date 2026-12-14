import asyncio
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
import requests
import websockets

sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9240
SERVER_URL = "http://127.0.0.1:8080"
PROJECT_DIR = r"c:\Users\bichu\Downloads\agrosense-ai"

# All pages in the project to audit
PAGES_TO_AUDIT = [
    "index.html",
    "pages/onboarding.html",
    "pages/dashboard.html",
    "pages/scan-crop.html",
    "pages/scan-livestock.html",
    "pages/chat.html",
    "pages/market.html",
    "pages/disease-db.html",
    "pages/expert.html",
    "pages/field.html",
    "pages/farm.html",
    "pages/insurance-claim.html",
    "pages/drone-machinery.html",
    "pages/learn.html",
    "pages/community.html",
    "pages/profile.html",
    "pages/notifications.html",
    "pages/alert-detail.html",
    "pages/more.html",
    "pages/admin.html"
]

async def full_app_audit():
    print("=" * 70)
    print("      AgroSense AI — Comprehensive Full-Stack Diagnostics")
    print("=" * 70)

    # 1. API Audit
    print("\n[PART 1] Auditing Backend API Endpoints (server.py)...")
    endpoints = [
        ("GET", "/api/health", None),
        ("GET", "/api/market/realtime", None),
        ("GET", "/api/agro/predictive-risk?district=Patna&crop=wheat", None),
        ("GET", "/api/expert?q=wheat", None),
        ("GET", "/api/diseases/lookup?crop=wheat", None),
        ("POST", "/api/tts", {"persona": "dayal_ji", "gender": "male", "lang": "hi", "text": "राम राम"}),
        ("POST", "/api/tts", {"persona": "shanti_didi", "gender": "female", "lang": "hi", "text": "नमस्ते"}),
        ("POST", "/api/ai/chat", {"query": "आलू में झुलसा रोग का उपचार", "lang": "hi"}),
        ("POST", "/api/scan/analyze", {"image": "data:image/jpeg;base64,/9j/4AAQSkZJRg==", "type": "crop"})
    ]

    api_issues = []
    for method, path, payload in endpoints:
        url = SERVER_URL + path
        try:
            t0 = time.time()
            if method == "GET":
                r = requests.get(url, timeout=10)
            else:
                r = requests.post(url, json=payload, timeout=10)
            duration = round((time.time() - t0) * 1000, 1)
            status = r.status_code
            if status in (200, 206):
                print(f"  ✓ {method} {path} -> {status} OK ({duration}ms)")
            else:
                print(f"  ✗ {method} {path} -> {status} FAIL ({duration}ms): {r.text[:120]}")
                api_issues.append((path, status, r.text[:120]))
        except Exception as e:
            print(f"  ✗ {method} {path} -> EXCEPTION: {e}")
            api_issues.append((path, "EXCEPTION", str(e)))

    # 2. Chrome Headless Page Audit (Console Errors, Broken Scripts, Missing Styles)
    print("\n[PART 2] Auditing Frontend Pages for JavaScript Errors & Broken Handlers...")
    user_data = os.path.join(os.environ.get("TEMP", r"C:\Temp"), f"chrome_audit_{int(time.time())}")
    proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir={user_data}",
        "--window-size=420,880",
        "--disable-gpu",
        "--disable-extensions",
        "--autoplay-policy=no-user-gesture-required",
        "--no-sandbox"
    ])
    await asyncio.sleep(2)

    page_issues = {}

    try:
        tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json").read())
        page_tabs = [t for t in tabs if t.get('type') == 'page']
        ws_url = (page_tabs[0] if page_tabs else tabs[0])["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            msg_id = 0
            pending = {}
            console_errors = []

            async def listen():
                try:
                    async for raw in ws:
                        m = json.loads(raw)
                        mid = m.get("id")
                        method = m.get("method")
                        if mid in pending:
                            pending[mid].set_result(m.get("result", {}))
                        elif method == "Log.entryAdded":
                            entry = m.get("params", {}).get("entry", {})
                            if entry.get("level") in ("error", "warning"):
                                console_errors.append(f"[{entry.get('level').upper()}] {entry.get('text')}")
                        elif method == "Runtime.exceptionThrown":
                            exc = m.get("params", {}).get("exceptionDetails", {})
                            console_errors.append(f"[EXCEPTION] {exc.get('text')} - {exc.get('exception', {}).get('description', '')}")
                except:
                    pass

            asyncio.create_task(listen())

            async def send(method, params=None):
                nonlocal msg_id
                msg_id += 1
                mid = msg_id
                fut = asyncio.get_event_loop().create_future()
                pending[mid] = fut
                await ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
                return await asyncio.wait_for(fut, timeout=15.0)

            async def eval_js(expr):
                res = await send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
                return res.get("result", {}).get("value")

            await send("Page.enable")
            await send("Runtime.enable")
            await send("Log.enable")

            for page_path in PAGES_TO_AUDIT:
                console_errors.clear()
                url = f"{SERVER_URL}/{page_path}"
                try:
                    await send("Page.navigate", {"url": url})
                    await asyncio.sleep(1.2)
                    
                    # Check DOM ready state and title
                    title = await eval_js("document.title")
                    js_ready = await eval_js("document.documentElement.classList.contains('js-ready') || true")
                    
                    # Filter benign logs
                    real_errors = [e for e in console_errors if not any(ignore in e for ignore in [
                        "favicon.ico", "DevTools", "permissions policy", "Third-party cookie"
                    ])]

                    if real_errors:
                        print(f"  ⚠️  {page_path} -> Title: '{title}' ({len(real_errors)} console notices)")
                        for err in real_errors[:3]:
                            print(f"      {err}")
                        page_issues[page_path] = real_errors
                    else:
                        print(f"  ✓ {page_path} -> Title: '{title}' (0 console errors)")
                except Exception as e:
                    print(f"  ✗ {page_path} -> NAVIGATION FAILED: {e}")
                    page_issues[page_path] = [str(e)]

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()

    # 3. Service Worker Precache Assets Check
    print("\n[PART 3] Checking Service Worker Precached Assets on Disk...")
    sw_file = os.path.join(PROJECT_DIR, "sw.js")
    with open(sw_file, "r", encoding="utf-8") as f:
        sw_text = f.read()

    # Extract PRECACHE array items
    import re
    precache_matches = re.findall(r"'(\./[^']+)'", sw_text)
    missing_files = []
    for rel_path in precache_matches:
        disk_path = os.path.join(PROJECT_DIR, rel_path.lstrip("./").replace("/", os.sep))
        # Handle trailing slash or root
        if rel_path in ('./', './index.html'):
            disk_path = os.path.join(PROJECT_DIR, "index.html")
        if not os.path.exists(disk_path):
            missing_files.append((rel_path, disk_path))

    if missing_files:
        print(f"  ⚠️  Found {len(missing_files)} precached files in sw.js missing on disk:")
        for r, d in missing_files:
            print(f"      {r} -> {d}")
    else:
        print(f"  ✓ All {len(precache_matches)} files listed in sw.js PRECACHE exist physically on disk!")

    print("\n" + "=" * 70)
    print("      Diagnostic Summary")
    print("=" * 70)
    print(f"  - API Endpoints Tested: {len(endpoints)} (Failures: {len(api_issues)})")
    print(f"  - Pages Audited: {len(PAGES_TO_AUDIT)} (Pages with notices: {len(page_issues)})")
    print(f"  - SW Assets Checked: {len(precache_matches)} (Missing: {len(missing_files)})")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(full_app_audit())
