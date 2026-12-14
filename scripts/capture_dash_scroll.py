import asyncio
import json
import os
import subprocess
import urllib.request
import websockets
import base64
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WORKSPACE_DIR = r"C:\Users\bichu\Downloads\agrosense-ai"
ARTIFACTS_DIR = r"C:\Users\bichu\.gemini\antigravity\brain\d696c2e0-0d1b-4c8b-8ac3-9973ae0fc698"
PORT = 8080
CHROME_DEBUG_PORT = 9225

async def send_cdp(ws, method, params=None, req_id_box=[1]):
    req_id = req_id_box[0]
    req_id_box[0] += 1
    msg = {"id": req_id, "method": method}
    if params: msg["params"] = params
    await ws.send(json.dumps(msg))
    while True:
        resp = await ws.recv()
        data = json.loads(resp)
        if data.get("id") == req_id:
            return data.get("result", {})

async def capture_shot(ws, filename, req_id_box):
    shot = await send_cdp(ws, "Page.captureScreenshot", {"format": "png"}, req_id_box)
    raw = base64.b64decode(shot["data"])
    path = os.path.join(ARTIFACTS_DIR, filename)
    with open(path, "wb") as f:
        f.write(raw)
    print(f"[+] Saved {filename}")

async def main():
    profile = os.path.join(WORKSPACE_DIR, ".chrome_dash_shot")
    os.makedirs(profile, exist_ok=True)
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    cmd = [
        chrome_path,
        f"--remote-debugging-port={CHROME_DEBUG_PORT}",
        f"--user-data-dir={profile}",
        "--headless=new",
        "--hide-scrollbars",
        f"http://127.0.0.1:{PORT}/pages/dashboard.html"
    ]
    proc = subprocess.Popen(cmd)
    await asyncio.sleep(2.5)
    try:
        tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{CHROME_DEBUG_PORT}/json").read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]
        req_id_box = [1]
        async with websockets.connect(ws_url) as ws:
            await send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
                "width": 412,
                "height": 915,
                "deviceScaleFactor": 2,
                "mobile": True
            }, req_id_box)
            await asyncio.sleep(1.5)

            # Shot 1: Top
            await capture_shot(ws, "dash_scroll_1_top.png", req_id_box)

            # Scroll 1: 500px
            await send_cdp(ws, "Runtime.evaluate", {"expression": "window.scrollTo(0, 550);"}, req_id_box)
            await asyncio.sleep(0.8)
            await capture_shot(ws, "dash_scroll_2_mid1.png", req_id_box)

            # Scroll 2: 1200px
            await send_cdp(ws, "Runtime.evaluate", {"expression": "window.scrollTo(0, 1200);"}, req_id_box)
            await asyncio.sleep(0.8)
            await capture_shot(ws, "dash_scroll_3_mid2.png", req_id_box)

            # Scroll 3: 2000px
            await send_cdp(ws, "Runtime.evaluate", {"expression": "window.scrollTo(0, 2000);"}, req_id_box)
            await asyncio.sleep(0.8)
            await capture_shot(ws, "dash_scroll_4_bottom.png", req_id_box)
            print("Done capturing all scrolled shots!")
    finally:
        proc.terminate()
        try: proc.wait(timeout=2)
        except: proc.kill()

if __name__ == "__main__":
    asyncio.run(main())
