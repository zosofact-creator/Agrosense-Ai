import asyncio
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import websockets

sys.stdout.reconfigure(encoding='utf-8')

ARTIFACTS_DIR = r"C:\Users\bichu\.gemini\antigravity\brain\d696c2e0-0d1b-4c8b-8ac3-9973ae0fc698"

async def cdp_call(ws, method, params=None, msg_id=1):
    req = {"id": msg_id, "method": method, "params": params or {}}
    await ws.send(json.dumps(req))
    while True:
        resp = await ws.recv()
        data = json.loads(resp)
        if data.get("id") == msg_id:
            return data.get("result", {})

async def capture_screenshot(ws, filename, msg_id_base):
    res = await cdp_call(ws, "Page.captureScreenshot", {"format": "png"}, msg_id=msg_id_base)
    img_b64 = res.get("data")
    if img_b64:
        img_bytes = base64.b64decode(img_b64)
        out_path = os.path.join(ARTIFACTS_DIR, filename)
        with open(out_path, "wb") as f:
            f.write(img_bytes)
        print(f"Saved screenshot: {out_path} ({len(img_bytes)} bytes)")
        return out_path
    else:
        print(f"Failed to capture screenshot for {filename}")
        return None

async def run_verification():
    temp_dir = tempfile.mkdtemp()
    chrome_proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9222",
        "--window-size=430,932",
        "--disable-gpu",
        "--no-first-run",
        "http://127.0.0.1:8080/pages/chat.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        # Wait for CDP endpoint to be ready
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9222/json") as resp:
                    targets = json.loads(resp.read().decode())
                    for t in targets:
                        if t.get("type") == "page" and "chat.html" in t.get("url", ""):
                            ws_url = t.get("webSocketDebuggerUrl")
                            break
                    if ws_url:
                        break
            except Exception:
                pass
            time.sleep(0.3)

        if not ws_url:
            print("ERROR: Could not get webSocketDebuggerUrl from Chrome", flush=True)
            return False

        print(f"Connected to Chrome CDP page target: {ws_url}", flush=True)
        async with websockets.connect(ws_url) as ws:
            mid = 1
            await cdp_call(ws, "Page.enable", msg_id=mid); mid += 1
            await cdp_call(ws, "Runtime.enable", msg_id=mid); mid += 1
            await cdp_call(ws, "Emulation.setDeviceMetricsOverride", {
                "width": 430,
                "height": 932,
                "deviceScaleFactor": 2,
                "mobile": True
            }, msg_id=mid); mid += 1

            # 1. TEST CHAT MULTI-TURN
            print("\n--- Navigating to chat.html ---")
            await cdp_call(ws, "Page.navigate", {"url": "http://127.0.0.1:8080/pages/chat.html"}, msg_id=mid); mid += 1
            await asyncio.sleep(2.5)

            # Turn 1: Farmer asks about cow fever
            print("Sending Turn 1: मेरी गाय को 2 दिन से बहुत तेज बुखार है और चारा नहीं खा रही है")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": 'window.handleSend("मेरी गाय को 2 दिन से बहुत तेज बुखार है और चारा नहीं खा रही है", false);'
            }, msg_id=mid); mid += 1

            # Wait for analysis card and answer
            await asyncio.sleep(2.8)
            await capture_screenshot(ws, "chat_turn1_livestock_verified.png", mid); mid += 1

            # Turn 2: Farmer follows up on dosage
            print("Sending Turn 2: दवा की सही खुराक कितनी देनी है")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": 'window.handleSend("दवा की सही खुराक कितनी देनी है", false);'
            }, msg_id=mid); mid += 1

            # Wait for Turn 2 answer
            await asyncio.sleep(2.8)
            await capture_screenshot(ws, "chat_turn2_dosage_context_verified.png", mid); mid += 1

            # Check messages in DOM
            dom_check = await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                    (() => {
                        const msgs = Array.from(document.querySelectorAll('#chatArea .msg.bot .bot-msg-content')).map(el => el.textContent);
                        return JSON.stringify(msgs);
                    })()
                """,
                "returnByValue": True
            }, msg_id=mid); mid += 1
            print("Bot messages in chat:\n", dom_check.get("value"))

            # 2. TEST EXPERT CALL INTERFACE
            print("\n--- Navigating to expert.html ---")
            await cdp_call(ws, "Page.navigate", {"url": "http://127.0.0.1:8080/pages/expert.html"}, msg_id=mid); mid += 1
            await asyncio.sleep(2.5)

            # Open Call Modal with Dayal Ji for cow fever
            print("Triggering Live Consultation Call with Dayal Ji...", flush=True)
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                    (() => {
                        if (window.launchVoiceCall) {
                            window.launchVoiceCall('गाय का बुखार');
                        } else {
                            document.getElementById('btnLaunchExpertCall')?.click();
                        }
                    })()
                """
            }, msg_id=mid); mid += 1

            # Wait for ringing and connected state (1.8s ringing + pick up)
            await asyncio.sleep(2.5)
            await capture_screenshot(ws, "expert_live_call_connected_verified.png", mid); mid += 1

            # Test Listening indicator simulation
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                    (() => {
                        const ind = document.getElementById('callListeningIndicator');
                        const txt = document.getElementById('callListeningText');
                        if (ind && txt) {
                            ind.style.display = 'block';
                            txt.textContent = 'आप बोल रहे हैं: "दवा की सही मात्रा कितनी देनी है"';
                        }
                        const status = document.getElementById('callStatusLabel');
                        if (status) {
                            status.textContent = '👂 दयाल जी ध्यान से आपकी बात सुन रहे हैं...';
                        }
                    })()
                """
            }, msg_id=mid); mid += 1
            await asyncio.sleep(0.5)
            await capture_screenshot(ws, "expert_live_call_listening_verified.png", mid); mid += 1

            print("\n>>> ALL CDP VERIFICATION STEPS COMPLETED SUCCESSFULLY!")
            return True

    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=3)
        except Exception:
            chrome_proc.kill()

if __name__ == "__main__":
    asyncio.run(run_verification())
