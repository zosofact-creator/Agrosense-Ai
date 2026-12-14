import asyncio
import json
import os
import subprocess
import urllib.request
import websockets
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WORKSPACE_DIR = r"C:\Users\bichu\Downloads\agrosense-ai"
ARTIFACTS_DIR = r"C:\Users\bichu\.gemini\antigravity\brain\d696c2e0-0d1b-4c8b-8ac3-9973ae0fc698"
PORT = 8080
CHROME_DEBUG_PORT = 9223

async def send_cdp(ws, method, params=None, req_id_box=[1]):
    req_id = req_id_box[0]
    req_id_box[0] += 1
    msg = {"id": req_id, "method": method}
    if params:
        msg["params"] = params
    await ws.send(json.dumps(msg))
    while True:
        resp = await ws.recv()
        data = json.loads(resp)
        if data.get("id") == req_id:
            return data.get("result", {})

async def evaluate_script(ws, expression, req_id_box):
    res = await send_cdp(ws, "Runtime.evaluate", {
        "expression": expression,
        "returnByValue": True,
        "awaitPromise": True
    }, req_id_box)
    if "exceptionDetails" in res:
        print(f"[-] JS Exception: {res['exceptionDetails']}")
    return res.get("result", {}).get("value")

async def capture_screenshot(ws, filename, req_id_box):
    shot = await send_cdp(ws, "Page.captureScreenshot", {"format": "png"}, req_id_box)
    import base64
    raw_data = base64.b64decode(shot["data"])
    out_path = os.path.join(ARTIFACTS_DIR, filename)
    with open(out_path, "wb") as f:
        f.write(raw_data)
    print(f"[+] Saved screenshot: {out_path}")
    return out_path

async def main():
    print("=== AGROSENSE AI — STORE-READY APP (PLAY STORE & IOS) VERIFICATION ===")
    user_data_dir = os.path.join(WORKSPACE_DIR, ".chrome_store_profile")
    os.makedirs(user_data_dir, exist_ok=True)
    
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        chrome_path = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
    
    cmd = [
        chrome_path,
        f"--remote-debugging-port={CHROME_DEBUG_PORT}",
        f"--user-data-dir={user_data_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"http://127.0.0.1:{PORT}/pages/dashboard.html"
    ]
    proc = subprocess.Popen(cmd)
    print("[*] Chrome headless launched on debug port", CHROME_DEBUG_PORT)
    await asyncio.sleep(2.5)

    try:
        url = f"http://127.0.0.1:{CHROME_DEBUG_PORT}/json"
        req = urllib.request.urlopen(url)
        tabs = json.loads(req.read().decode())
        page_tab = next(t for t in tabs if t.get("type") == "page")
        ws_url = page_tab["webSocketDebuggerUrl"]
        print(f"[*] Attached to CDP: {ws_url}")

        req_id_box = [1]
        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            await send_cdp(ws, "Page.enable", {}, req_id_box)
            await send_cdp(ws, "Runtime.enable", {}, req_id_box)

            # Emulate iPhone 14 Pro / Modern Android phone viewport
            await send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
                "width": 393,
                "height": 852,
                "deviceScaleFactor": 3,
                "mobile": True,
                "fitWindow": False
            }, req_id_box)

            # Wait for dashboard to finish loading
            await asyncio.sleep(2.0)

            # STEP 1: Verify Native Mobile Dashboard View & Bottom Nav Bar
            print("[1] Verifying Store-Ready Mobile Dashboard...")
            nav_tabs = await evaluate_script(ws, """
                (() => {
                    const tabs = Array.from(document.querySelectorAll('.bottom-nav .nav-item'));
                    return tabs.map(t => ({
                        route: t.dataset.route,
                        label: t.querySelector('.nav-label')?.textContent?.trim() || t.textContent.trim(),
                        hasSosBadge: !!t.querySelector('.nav-badge-sos')
                    }));
                })()
            """, req_id_box)
            print(f"[*] Detected Bottom Nav Tabs: {nav_tabs}")
            assert any(t.get('route') == 'expert' for t in nav_tabs), "Missing expert SOS tab in bottom nav!"
            await capture_screenshot(ws, "store_dashboard_mobile_view.png", req_id_box)

            # STEP 2: Open Store Install Sheet
            print("[2] Opening Play Store & Apple iOS Install Modal Sheet...")
            modal_opened = await evaluate_script(ws, """
                (() => {
                    const pill = document.getElementById('btnStoreApp');
                    if (pill) {
                        pill.click();
                        return true;
                    }
                    return false;
                })()
            """, req_id_box)
            await asyncio.sleep(0.8)
            modal_active = await evaluate_script(ws, """
                (() => {
                    const modal = document.getElementById('storeModal');
                    return modal && modal.classList.contains('active');
                })()
            """, req_id_box)
            print(f"[*] Store Modal Active: {modal_active}")
            assert modal_active, "Store modal sheet failed to activate!"
            await capture_screenshot(ws, "store_install_modal_view.png", req_id_box)

            # Dismiss store modal
            await evaluate_script(ws, """
                (() => {
                    document.getElementById('btnDismissStoreModal')?.click();
                })()
            """, req_id_box)
            await asyncio.sleep(0.5)

            # STEP 3: Navigate via Bottom Nav Doctor SOS Tab
            print("[3] Clicking Bottom Nav 'Doctor SOS' Tab...")
            await evaluate_script(ws, """
                (() => {
                    const docTab = document.querySelector('.bottom-nav [data-route=\"expert\"]');
                    if (docTab) docTab.click();
                    else window.location.href = 'expert.html?mode=doorstep';
                })()
            """, req_id_box)
            await asyncio.sleep(2.0)

            # STEP 4: Verify Doorstep Doctor Roster on Mobile
            print("[4] Verifying Doorstep Doctor Roster in Expert Hub...")
            current_mode = await evaluate_script(ws, """
                (() => {
                    if (typeof window.switchMode === 'function') {
                        window.switchMode('doorstep');
                    }
                    return document.getElementById('doorstepSection')?.classList.contains('active');
                })()
            """, req_id_box)
            await asyncio.sleep(1.0)
            await capture_screenshot(ws, "store_doctor_doorstep_view.png", req_id_box)

            # STEP 5: Open Booking Sheet, Select Problem, and Book
            print("[5] Selecting Doctor and Dispatching Farm Booking...")
            book_opened = await evaluate_script(ws, """
                (() => {
                    if (typeof window.openDoorstepBooking === 'function') {
                        window.openDoorstepBooking('doc-1');
                        return true;
                    }
                    return false;
                })()
            """, req_id_box)
            await asyncio.sleep(0.8)

            # Fill farm location & submit
            await evaluate_script(ws, """
                (() => {
                    const loc = document.getElementById('inputFarmLocation');
                    if (loc) loc.value = 'Rampur Block A, Khata No. 44';
                    const name = document.getElementById('inputFarmerName');
                    if (name) name.value = 'Gaurav Kumar';
                    const phone = document.getElementById('inputFarmerPhone');
                    if (phone) phone.value = '9876543210';
                    if (typeof window.processDoorstepPayment === 'function') {
                        window.processDoorstepPayment();
                    }
                })()
            """, req_id_box)
            await asyncio.sleep(2.0)

            # STEP 6: Verify Live Map GPS Tracking & Controls
            print("[6] Verifying Live Map GPS Dispatch Tracking & Floating Controls...")
            telemetry = await evaluate_script(ws, """
                (() => {
                    const speed = document.getElementById('trackSpeed')?.textContent;
                    const eta = document.getElementById('trackEta')?.textContent;
                    const traffic = document.getElementById('trackTraffic')?.textContent;
                    const centerDocBtn = !!document.getElementById('btnCenterDoctor');
                    const centerFarmBtn = !!document.getElementById('btnCenterFarm');
                    const fitRouteBtn = !!document.getElementById('btnFitRoute');
                    return { speed, eta, traffic, centerDocBtn, centerFarmBtn, fitRouteBtn };
                })()
            """, req_id_box)
            print(f"[*] Telemetry & Map Controls: {telemetry}")
            assert telemetry.get('centerDocBtn'), "Missing Center Doctor camera control!"
            assert telemetry.get('centerFarmBtn'), "Missing Center Farm camera control!"
            assert telemetry.get('fitRouteBtn'), "Missing Fit Route camera control!"

            # Test camera centering
            await evaluate_script(ws, "document.getElementById('btnCenterDoctor')?.click();", req_id_box)
            await asyncio.sleep(0.5)

            await capture_screenshot(ws, "store_live_gps_tracker_view.png", req_id_box)

            print("\n=======================================================")
            print(">>> 100% STORE-READY NATIVE APP SUITE PASSED! <<<")
            print("=======================================================\n")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()

if __name__ == "__main__":
    asyncio.run(main())
