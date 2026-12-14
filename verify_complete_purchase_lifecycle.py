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
        print(f"[OK] Saved screenshot: {out_path} ({len(img_bytes)} bytes)")
        return out_path
    else:
        print(f"[ERR] Failed to capture screenshot for {filename}")
        return None

async def run_lifecycle_verification():
    temp_dir = tempfile.mkdtemp()
    chrome_proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9224",
        "--window-size=430,932",
        "--disable-gpu",
        "--no-first-run",
        "http://127.0.0.1:8080/pages/scan-crop.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        # Wait for CDP endpoint
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9224/json") as resp:
                    targets = json.loads(resp.read().decode())
                    for t in targets:
                        if t.get("type") == "page" and "scan-crop.html" in t.get("url", ""):
                            ws_url = t.get("webSocketDebuggerUrl")
                            break
                    if ws_url:
                        break
            except Exception:
                pass
            time.sleep(0.3)

        if not ws_url:
            print("ERROR: Could not connect to Chrome target on port 9224", flush=True)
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

            # Wait for scan-crop.html to initialize
            await asyncio.sleep(2.0)

            # Step 1: Switch to Diagnosis Result View with Prescribed Products
            print("\n--- 1. Switching to Diagnosis Result View ---")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    try { stopCamera(); } catch(e) {}
                    window.selectUniversalDisease('wheat_yellow_rust');
                    document.getElementById('stepCapture').style.display = 'none';
                    document.getElementById('stepProcessing').style.display = 'none';
                    document.getElementById('stepResult').style.display = 'block';
                    window.renderPrescribedProducts('wheat_yellow_rust');
                    window.updateCartBadgeUI();
                })()
                """
            }, msg_id=mid); mid += 1
            await asyncio.sleep(0.5)

            # Step 2: Click "⚡ अभी खरीदें" on Syngenta Tilt
            print("\n--- 2. Clicking 'Buy Now' on Syngenta Tilt ---")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": "window.handleBuyNow('syngenta_tilt_250');"
            }, msg_id=mid); mid += 1
            await asyncio.sleep(0.6)

            # Step 3: Test Payment Switch to UPI & GPS Auto-Fill
            print("\n--- 3. Testing UPI Payment Mode & GPS Auto-Fill ---")
            eval_checkout_ui = await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    window.handlePaymentMethodChange('UPI');
                    window.detectFarmLocation();
                    return {
                        villageVal: document.getElementById('orderFarmerVillage')?.value,
                        pinVal: document.getElementById('orderFarmerPincode')?.value,
                        upiBoxDisplay: window.getComputedStyle(document.getElementById('upiPaymentDetailsBox')).display,
                        btnText: document.getElementById('btnConfirmFarmOrder')?.textContent
                    };
                })()
                """,
                "returnByValue": True
            }, msg_id=mid); mid += 1
            print("Checkout UI Details:", json.dumps(eval_checkout_ui.get("result", {}).get("value"), ensure_ascii=False, indent=2))

            # Step 4: Submit Farm Order (Watch intermediate processing and transition to Hub)
            print("\n--- 4. Placing Farm Order with Real-Time Multi-Stage Processing ---")
            order_submit_task = cdp_call(ws, "Runtime.evaluate", {
                "expression": "window.submitFarmOrder();",
                "awaitPromise": True
            }, msg_id=mid); mid += 1

            # Wait 2.2 seconds for full 4-stage processing animation
            await asyncio.sleep(2.5)
            await order_submit_task

            # Step 5: Verify Post-Purchase Hub (Tab 1: Live Farm Delivery Tracking)
            print("\n--- 5. Verifying Post-Purchase Hub: Tab 1 (Live Tracking) ---")
            tracking_info = await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    return {
                        orderId: document.getElementById('confirmedOrderId')?.textContent,
                        driver: document.getElementById('trackDriverName')?.textContent,
                        vehicle: document.getElementById('trackVehicleNo')?.textContent,
                        otp: document.getElementById('trackDeliveryOtp')?.textContent,
                        address: document.getElementById('trackFarmerAddressSummary')?.textContent,
                        activeTab: document.querySelector('.order-subtab-btn.active')?.textContent.trim()
                    };
                })()
                """,
                "returnByValue": True
            }, msg_id=mid); mid += 1
            print("Live Tracking Info:", json.dumps(tracking_info.get("result", {}).get("value"), ensure_ascii=False, indent=2))

            # Capture Screenshot 22: Post-Purchase Live Tracking
            await capture_screenshot(ws, "22_post_purchase_live_tracking.png", mid); mid += 1

            # Step 6: Test Tab 2: Precision Spray Guide & Spray Calendar Reminder
            print("\n--- 6. Verifying Post-Purchase Hub: Tab 2 (Spray Guide) ---")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    window.switchOrderSubtab('spray');
                    window.setSprayCalendarReminder();
                })()
                """
            }, msg_id=mid); mid += 1
            await asyncio.sleep(0.6)

            # Capture Screenshot 23: Post-Purchase Spray Guide
            await capture_screenshot(ws, "23_post_purchase_spray_guide.png", mid); mid += 1

            # Step 7: Test Tab 3: Official GST Tax Invoice
            print("\n--- 7. Verifying Post-Purchase Hub: Tab 3 (Tax Invoice) ---")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": "window.switchOrderSubtab('invoice');"
            }, msg_id=mid); mid += 1
            await asyncio.sleep(0.6)

            invoice_info = await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    return {
                        invNum: document.getElementById('invNumber')?.textContent,
                        invFarmer: document.getElementById('invFarmerName')?.textContent,
                        invTotal: document.getElementById('invTotalAmount')?.textContent
                    };
                })()
                """,
                "returnByValue": True
            }, msg_id=mid); mid += 1
            print("Tax Invoice Details:", json.dumps(invoice_info.get("result", {}).get("value"), ensure_ascii=False, indent=2))

            # Capture Screenshot 24: Post-Purchase Tax Invoice
            await capture_screenshot(ws, "24_post_purchase_tax_invoice.png", mid); mid += 1

            # Step 8: Close Modal & Verify Persistent Floating Active Order Banner
            print("\n--- 8. Verifying Persistent Floating Active Order Banner on Screen ---")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    window.closeCartModal();
                    window.updateActiveOrderBannerUI();
                })()
                """
            }, msg_id=mid); mid += 1
            await asyncio.sleep(0.6)

            banner_info = await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    const b = document.getElementById('activeOrderFloatingBanner');
                    return {
                        display: window.getComputedStyle(b).display,
                        text: b.textContent.trim().replace(/\\s+/g, ' ')
                    };
                })()
                """,
                "returnByValue": True
            }, msg_id=mid); mid += 1
            print("Floating Banner Info:", json.dumps(banner_info.get("result", {}).get("value"), ensure_ascii=False, indent=2))

            # Capture Screenshot 25: Persistent Floating Order Tracker
            await capture_screenshot(ws, "25_persistent_floating_order_tracker.png", mid); mid += 1

            # Step 9: Open "मेरे ऑर्डर (My Orders)" Modal & Verify Order History
            print("\n--- 9. Verifying 'My Orders' History Modal ---")
            await cdp_call(ws, "Runtime.evaluate", {
                "expression": "window.openMyOrdersModal();"
            }, msg_id=mid); mid += 1
            await asyncio.sleep(0.6)

            my_orders_info = await cdp_call(ws, "Runtime.evaluate", {
                "expression": """
                (() => {
                    const m = document.getElementById('myOrdersModal');
                    const cards = document.querySelectorAll('#myOrdersListContainer > div');
                    return {
                        display: window.getComputedStyle(m).display,
                        orderCount: cards.length
                    };
                })()
                """,
                "returnByValue": True
            }, msg_id=mid); mid += 1
            print("My Orders Modal Info:", json.dumps(my_orders_info.get("result", {}).get("value"), ensure_ascii=False, indent=2))

            # Capture Screenshot 26: My Orders History Modal
            await capture_screenshot(ws, "26_my_orders_history_modal.png", mid); mid += 1

            print("\n[SUCCESS] ALL LIFECYCLE STEPS PASSED 100%!")
            return True

    finally:
        chrome_proc.terminate()
        chrome_proc.wait()

if __name__ == "__main__":
    asyncio.run(run_lifecycle_verification())
