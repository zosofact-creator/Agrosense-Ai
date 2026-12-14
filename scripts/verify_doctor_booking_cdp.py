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

ARTIFACT_DIR = r"C:\Users\bichu\.gemini\antigravity\brain\d696c2e0-0d1b-4c8b-8ac3-9973ae0fc698"

async def cdp_call(ws, method, params=None, msg_id=1):
    req = {"id": msg_id, "method": method, "params": params or {}}
    await ws.send(json.dumps(req))
    while True:
        resp = await ws.recv()
        data = json.loads(resp)
        if data.get("id") == msg_id:
            return data.get("result", {})

async def eval_js(ws, expr, msg_id):
    res = await cdp_call(ws, "Runtime.evaluate", {
        "expression": expr,
        "returnByValue": True,
        "awaitPromise": True
    }, msg_id=msg_id)
    return res.get("result", {}).get("value")

async def take_screenshot(ws, filename, msg_id):
    res = await cdp_call(ws, "Page.captureScreenshot", {"format": "png"}, msg_id=msg_id)
    data = res.get("data", "")
    if data:
        filepath = os.path.join(ARTIFACT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(base64.b64decode(data))
        print(f"  [Screenshot] Saved: {filepath} ({len(data)} bytes)")
        return filepath
    return None

async def run_verification():
    temp_dir = tempfile.mkdtemp()
    print("Launching Chrome in headless mode...")
    chrome_proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9226",
        "--window-size=430,932",
        "--disable-gpu",
        "--no-first-run",
        "http://127.0.0.1:8080/pages/expert.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9226/json") as resp:
                    targets = json.loads(resp.read().decode())
                    for t in targets:
                        if t.get("type") == "page" and "expert.html" in t.get("url", ""):
                            ws_url = t.get("webSocketDebuggerUrl")
                            break
                    if ws_url:
                        break
            except Exception:
                pass
            time.sleep(0.25)

        if not ws_url:
            raise RuntimeError("Failed to attach to Chrome target!")

        print(f"Connected to Chrome CDP target: {ws_url}")

        async with websockets.connect(ws_url, max_size=20*1024*1024) as ws:
            mid = 1
            await asyncio.sleep(2.0)

            # Step 1: Verify Initial Page State
            print("\n--- STEP 1: Verifying Doorstep Doctor Mode & Initial Roster ---")
            roster_info = await eval_js(ws, """
                (() => {
                    const doorstepSec = document.getElementById('doorstepSection');
                    const cards = document.querySelectorAll('#doctorCardsList .doctor-card');
                    const roster = window.DOCTOR_ROSTER || [];
                    const names = Array.from(cards).map(c => c.querySelector('.doctor-name')?.textContent);
                    return {
                        doorstepVisible: doorstepSec && getComputedStyle(doorstepSec).display !== 'none',
                        rosterLength: roster.length,
                        renderedCardsCount: cards.length,
                        doctorNames: names
                    };
                })()
            """, mid)
            mid += 1
            print(f"  Doorstep Section Visible: {roster_info.get('doorstepVisible')}")
            print(f"  Roster Doctor Count: {roster_info.get('rosterLength')}")
            print(f"  Rendered Cards Count: {roster_info.get('renderedCardsCount')}")
            print(f"  Doctor Names: {roster_info.get('doctorNames')}")
            assert roster_info.get("doorstepVisible") is True
            assert roster_info.get("renderedCardsCount") == 6

            # Step 2: Test Filter Tabs (Crop, Livestock, Soil, All)
            print("\n--- STEP 2: Testing Category Filter Pills ---")
            filter_results = await eval_js(ws, """
                (() => {
                    const results = {};
                    
                    // Filter Crop
                    const btnCrop = document.querySelector('#doctorFilterPills [data-filter="crop"]');
                    btnCrop.click();
                    const cropCards = document.querySelectorAll('#doctorCardsList .doctor-card');
                    results.cropCount = cropCards.length;

                    // Filter Livestock
                    const btnVet = document.querySelector('#doctorFilterPills [data-filter="livestock"]');
                    btnVet.click();
                    const vetCards = document.querySelectorAll('#doctorCardsList .doctor-card');
                    results.vetCount = vetCards.length;
                    results.vetNames = Array.from(vetCards).map(c => c.querySelector('.doctor-name')?.textContent);

                    // Filter Soil
                    const btnSoil = document.querySelector('#doctorFilterPills [data-filter="soil"]');
                    btnSoil.click();
                    const soilCards = document.querySelectorAll('#doctorCardsList .doctor-card');
                    results.soilCount = soilCards.length;

                    // Restore All
                    const btnAll = document.querySelector('#doctorFilterPills [data-filter="all"]');
                    btnAll.click();
                    results.allCount = document.querySelectorAll('#doctorCardsList .doctor-card').length;

                    return results;
                })()
            """, mid)
            mid += 1
            print(f"  Crop Filter Count: {filter_results.get('cropCount')}")
            print(f"  Livestock Filter Count: {filter_results.get('vetCount')} -> {filter_results.get('vetNames')}")
            print(f"  Soil Filter Count: {filter_results.get('soilCount')}")
            print(f"  All Filter Restored: {filter_results.get('allCount')}")
            assert filter_results.get("vetCount") == 2
            assert filter_results.get("allCount") == 6

            await take_screenshot(ws, "expert_doorstep_roster_verified.png", mid)
            mid += 1

            # Step 3: Verify API Key Option & Drawer are Completely Removed from UI
            print("\n--- STEP 3: Verifying API Key Option is Completely Removed ---")
            api_removal_res = await eval_js(ws, """
                (() => {
                    const btnConfig = document.getElementById('btnOpenRazorpayConfig');
                    const modalConfig = document.getElementById('modalRazorpayConfig');
                    const inputKey = document.getElementById('inputRzpKeyId');
                    
                    return {
                        btnExists: btnConfig !== null,
                        modalExists: modalConfig !== null,
                        inputKeyExists: inputKey !== null,
                        openFnExists: typeof window.openRazorpayConfigModal !== 'undefined'
                    };
                })()
            """, mid)
            mid += 1
            print(f"  API Key Button Exists: {api_removal_res.get('btnExists')} (Should be False)")
            print(f"  API Key Modal Exists: {api_removal_res.get('modalExists')} (Should be False)")
            print(f"  API Key Input Exists: {api_removal_res.get('inputKeyExists')} (Should be False)")
            print(f"  Open Config Function Exists: {api_removal_res.get('openFnExists')} (Should be False)")
            assert api_removal_res.get("btnExists") is False
            assert api_removal_res.get("modalExists") is False
            assert api_removal_res.get("inputKeyExists") is False
            assert api_removal_res.get("openFnExists") is False
            print("  ✅ Verified: API key option has been completely removed from the page!")

            # Step 4: Open Booking Modal for Dr. Sunita Verma (Livestock Vet Surgeon)
            print("\n--- STEP 4: Opening Booking Bottom Sheet & Testing Visual Cards & Photo Upload ---")
            booking_modal_res = await eval_js(ws, """
                (() => {
                    const doc = window.DOCTOR_ROSTER.find(d => d.id === 'doc_sunita_verma');
                    window.openBookDoctorModal(doc);
                    const modal = document.getElementById('modalBookDoctor');
                    
                    // Trigger GPS Detection
                    window.detectFarmerGPS();

                    // Click Visual Issue Card: animal_fever
                    const vetCard = document.querySelector('#visualIssueGrid .visual-issue-card[data-value="animal_fever"]');
                    if (vetCard) vetCard.click();

                    // Click Simulated Photo Attachment
                    const photoBox = document.getElementById('btnAttachFieldPhoto');
                    if (photoBox) photoBox.click();

                    const previewWrap = document.getElementById('photoPreviewWrap');
                    const selectEl = document.getElementById('selectIssueType');

                    return {
                        modalActive: modal.classList.contains('active'),
                        docName: document.getElementById('bookModalDocName')?.textContent,
                        docVehicle: document.getElementById('bookModalDocVehicle')?.textContent,
                        locationVal: document.getElementById('inputFarmLocation')?.value,
                        selectedIssueVal: selectEl ? selectEl.value : null,
                        vetCardActive: vetCard ? vetCard.classList.contains('active') : false,
                        photoPreviewShown: previewWrap && getComputedStyle(previewWrap).display !== 'none'
                    };
                })()
            """, mid)
            mid += 1
            print(f"  Booking Modal Active: {booking_modal_res.get('modalActive')}")
            print(f"  Doctor Name: {booking_modal_res.get('docName')}")
            print(f"  Doctor Vehicle: {booking_modal_res.get('docVehicle')}")
            print(f"  Farm Location Detected: {booking_modal_res.get('locationVal')}")
            print(f"  Visual Problem Card Active: {booking_modal_res.get('vetCardActive')}")
            print(f"  Issue Select Synced Value: {booking_modal_res.get('selectedIssueVal')}")
            print(f"  Field Photo Attachment Preview: {booking_modal_res.get('photoPreviewShown')}")
            assert "सुनीता" in booking_modal_res.get("docName")
            assert booking_modal_res.get("vetCardActive") is True
            assert booking_modal_res.get("selectedIssueVal") == "animal_fever"
            assert booking_modal_res.get("photoPreviewShown") is True

            await take_screenshot(ws, "expert_booking_bottom_sheet_verified.png", mid)
            mid += 1

            # Step 5: Confirm Doctor Booking with Razorpay Simulation
            print("\n--- STEP 5: Confirming Booking & Verifying Blinkit Celebration Popup ---")
            confirm_res = await eval_js(ws, """
                (() => {
                    // Set inputs
                    document.getElementById('inputFarmerPhone').value = '9812345678';
                    document.getElementById('inputIssueNotes').value = 'गाय को तेज बुखार व थनैला की शिकायत है';
                    
                    // Confirm Booking
                    window.confirmDoctorBooking();

                    const successModal = document.getElementById('modalBookingSuccess');
                    const trackingId = document.getElementById('successTrackingId')?.textContent;
                    const successDocName = document.getElementById('successDocName')?.textContent;
                    const successDocVehicle = document.getElementById('successDocVehicle')?.textContent;
                    const successEta = document.getElementById('successEtaVal')?.textContent;

                    return {
                        successModalActive: successModal.classList.contains('active'),
                        trackingId: trackingId,
                        successDocName: successDocName,
                        successDocVehicle: successDocVehicle,
                        successEta: successEta,
                        activeBookingInStorage: localStorage.getItem('agrosense_active_doctor_booking') !== null
                    };
                })()
            """, mid)
            mid += 1
            print(f"  Success Celebration Modal Active: {confirm_res.get('successModalActive')}")
            print(f"  Generated Tracking ID: {confirm_res.get('trackingId')}")
            print(f"  Confirmed Doctor: {confirm_res.get('successDocName')}")
            print(f"  Confirmed Vehicle: {confirm_res.get('successDocVehicle')}")
            print(f"  Confirmed ETA: {confirm_res.get('successEta')}")
            assert confirm_res.get("successModalActive") is True
            assert confirm_res.get("trackingId", "").startswith("AGRO-EXP-")

            await take_screenshot(ws, "expert_booking_success_verified.png", mid)
            mid += 1

            # Step 6: Launch Live Map Tracker & Test Camera Controls
            print("\n--- STEP 6: Launching Live Real-Time Map Tracker & Testing Camera Controls ---")
            tracker_open_res = await eval_js(ws, """
                (() => {
                    // Click Track on Map button
                    const btnTrack = document.getElementById('btnOpenLiveMapTracker');
                    btnTrack.click();

                    const mapModal = document.getElementById('modalLiveMapTracker');
                    const trackerId = document.getElementById('trackerHeaderId')?.textContent;
                    const etaVal = document.getElementById('trackerLiveEta')?.textContent;
                    const distVal = document.getElementById('trackerLiveDist')?.textContent;
                    const speedVal = document.getElementById('trackerLiveSpeed')?.textContent;
                    const step1Done = document.getElementById('step1')?.classList.contains('done');
                    const step2Active = document.getElementById('step2')?.classList.contains('active');

                    // Test floating camera action buttons
                    const btnDoc = document.getElementById('btnCenterDoctor');
                    const btnFarm = document.getElementById('btnCenterFarm');
                    const btnRoute = document.getElementById('btnFitRoute');
                    if (btnDoc) btnDoc.click();
                    if (btnFarm) btnFarm.click();
                    if (btnRoute) btnRoute.click();

                    return {
                        mapModalActive: mapModal.classList.contains('active'),
                        trackerId: trackerId,
                        etaVal: etaVal,
                        distVal: distVal,
                        speedVal: speedVal,
                        step1Done: step1Done,
                        step2Active: step2Active,
                        cameraControlsExist: btnDoc !== null && btnFarm !== null && btnRoute !== null
                    };
                })()
            """, mid)
            mid += 1
            print(f"  Live Map Modal Active: {tracker_open_res.get('mapModalActive')}")
            print(f"  Tracker Header ID: {tracker_open_res.get('trackerId')}")
            print(f"  Initial Live ETA: {tracker_open_res.get('etaVal')} mins")
            print(f"  Initial Live Distance: {tracker_open_res.get('distVal')} km")
            print(f"  Initial Live Speed: {tracker_open_res.get('speedVal')}")
            print(f"  Step 1 (Booking Confirmed): {tracker_open_res.get('step1Done')}")
            print(f"  Step 2 (Doctor En Route): {tracker_open_res.get('step2Active')}")
            print(f"  Camera Controls Exist: {tracker_open_res.get('cameraControlsExist')}")
            assert tracker_open_res.get("mapModalActive") is True
            assert tracker_open_res.get("step1Done") is True
            assert tracker_open_res.get("cameraControlsExist") is True

            # Wait for simulation to run 3.5 seconds
            print("  Waiting 3.5 seconds for real-time doctor scooter telemetry to advance...")
            await asyncio.sleep(3.5)

            telemetry_res = await eval_js(ws, """
                (() => {
                    const etaVal = document.getElementById('trackerLiveEta')?.textContent;
                    const distVal = document.getElementById('trackerLiveDist')?.textContent;
                    const speedVal = document.getElementById('trackerLiveSpeed')?.textContent;
                    const badgeText = document.getElementById('trackerStatusBadge')?.textContent;
                    const booking = window.getActiveBooking();

                    return {
                        etaVal: etaVal,
                        distVal: distVal,
                        speedVal: speedVal,
                        badgeText: badgeText,
                        progressRatio: booking ? booking.progressRatio : 0
                    };
                })()
            """, mid)
            mid += 1
            print(f"  Updated Telemetry -> ETA: {telemetry_res.get('etaVal')} mins, Distance: {telemetry_res.get('distVal')} km, Speed: {telemetry_res.get('speedVal')}")
            print(f"  Status Badge: {telemetry_res.get('badgeText')}")
            print(f"  Progress Ratio: {telemetry_res.get('progressRatio')}")

            await take_screenshot(ws, "expert_live_map_tracking_verified.png", mid)
            mid += 1

            # Step 7: Test Floating Mini Tracker Pill
            print("\n--- STEP 7: Testing Floating Mini Tracker Pill & Dismiss ---")
            pill_res = await eval_js(ws, """
                (() => {
                    // Close map tracker modal
                    window.closeLiveMapTracker();
                    const modal = document.getElementById('modalLiveMapTracker');
                    const pill = document.getElementById('floatingTrackerPill');
                    const banner = document.getElementById('activeBookingBanner');

                    return {
                        modalClosed: !modal.classList.contains('active'),
                        pillVisible: pill && pill.classList.contains('show'),
                        pillDocName: document.getElementById('miniTrackerDocName')?.textContent,
                        bannerVisible: banner && getComputedStyle(banner).display !== 'none'
                    };
                })()
            """, mid)
            mid += 1
            print(f"  Modal Closed: {pill_res.get('modalClosed')}")
            print(f"  Floating Pill Visible: {pill_res.get('pillVisible')}")
            print(f"  Pill Doctor Name: {pill_res.get('pillDocName')}")
            print(f"  Active Banner Visible: {pill_res.get('bannerVisible')}")
            assert pill_res.get("pillVisible") is True

            # Step 8: Navigate to Dashboard and verify Quick Action
            print("\n--- STEP 8: Verifying Dashboard Doorstep Quick Action ---")
            await eval_js(ws, "window.location.href = 'http://127.0.0.1:8080/pages/dashboard.html'", mid)
            mid += 1
            await asyncio.sleep(2.0)

            dash_res = await eval_js(ws, """
                (() => {
                    const qaDoc = document.getElementById('qaBookDoctor');
                    if (qaDoc) {
                        qaDoc.scrollIntoView({ behavior: 'instant', block: 'center' });
                    }
                    return {
                        qaExists: qaDoc !== null,
                        qaText: qaDoc?.innerText
                    };
                })()
            """, mid)
            mid += 1
            print(f"  Dashboard Quick Action Exists: {dash_res.get('qaExists')}")
            print(f"  Dashboard Quick Action Text: {dash_res.get('qaText')[:100]}...")
            assert dash_res.get("qaExists") is True

            await asyncio.sleep(0.5)
            await take_screenshot(ws, "dashboard_doorstep_quick_action_verified.png", mid)
            mid += 1

            print("\n🎉 ALL TESTS PASSED SUCCESSFULLY! 100% VERIFIED!")

    finally:
        try:
            chrome_proc.terminate()
            chrome_proc.wait(timeout=2)
        except Exception:
            pass

if __name__ == "__main__":
    asyncio.run(run_verification())
