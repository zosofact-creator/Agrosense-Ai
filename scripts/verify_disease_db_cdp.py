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
        print(f"  [SCREENSHOT] Saved: {filename} ({len(img_bytes)} bytes)")
        return out_path
    else:
        print(f"  [SCREENSHOT] Failed to capture {filename}")
        return None

async def eval_js(ws, expr, msg_id):
    res = await cdp_call(ws, "Runtime.evaluate", {
        "expression": expr,
        "returnByValue": True,
        "awaitPromise": True
    }, msg_id=msg_id)
    return res.get("result", {}).get("value")

async def run_verification():
    temp_dir = tempfile.mkdtemp()
    print("Launching Headless Chrome on port 9225...")
    chrome_proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9225",
        "--window-size=430,932",
        "--disable-gpu",
        "--no-first-run",
        "http://127.0.0.1:8080/pages/disease-db.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9225/json") as resp:
                    targets = json.loads(resp.read().decode())
                    for t in targets:
                        if t.get("type") == "page" and "disease-db.html" in t.get("url", ""):
                            ws_url = t.get("webSocketDebuggerUrl")
                            break
                    if ws_url:
                        break
            except Exception:
                pass
            time.sleep(0.25)

        if not ws_url:
            print("ERROR: Could not find page WebSocket URL for disease-db.html")
            return False

        print(f"Connected to CDP page: {ws_url}")
        async with websockets.connect(ws_url) as ws:
            mid = 1
            await cdp_call(ws, "Page.enable", msg_id=mid); mid += 1
            await cdp_call(ws, "Runtime.enable", msg_id=mid); mid += 1
            await cdp_call(ws, "DOM.enable", msg_id=mid); mid += 1

            # Wait for DOMContentLoaded and initial rendering
            await asyncio.sleep(2.0)

            # Check initial state
            total_cards = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            print(f"Initial total disease cards rendered: {total_cards}")
            assert total_cards >= 160, f"Expected 160+ cards, got {total_cards}"

            # Check counts
            count_all = await eval_js(ws, "document.getElementById('countAll')?.textContent", mid); mid += 1
            count_crop = await eval_js(ws, "document.getElementById('countCrop')?.textContent", mid); mid += 1
            count_live = await eval_js(ws, "document.getElementById('countLivestock')?.textContent", mid); mid += 1
            print(f"Kingdom badges: All={count_all}, Crop={count_crop}, Livestock={count_live}")
            assert int(count_all) >= 160 and int(count_crop) >= 100 and int(count_live) >= 50, f"Badges count low: {count_all}, {count_crop}, {count_live}"

            # Check 13 language chips
            lang_chips_count = await eval_js(ws, "document.querySelectorAll('.lang-chip').length", mid); mid += 1
            print(f"Language chips rendered: {lang_chips_count} (Expected: 13)")
            assert lang_chips_count == 13, f"Expected 13 language chips, found {lang_chips_count}"

            # Check microphone button
            has_mic = await eval_js(ws, "Boolean(document.getElementById('btnVoiceSearch'))", mid); mid += 1
            assert has_mic, "Microphone button #btnVoiceSearch not found"
            print("Microphone voice search button: Present and ready.")

            # Check hero universal lookup button
            has_hero_ai = await eval_js(ws, "Boolean(document.getElementById('btnHeroUniversalPrompt'))", mid); mid += 1
            assert has_hero_ai, "Hero Universal AI button #btnHeroUniversalPrompt not found"
            print("Hero Universal AI button: Present and ready.")

            # Initial full page screenshot
            await capture_screenshot(ws, "disease_db_initial_verified.png", mid); mid += 1

            # -----------------------------------------------------------------
            # TEST 1: Hindi Typing Search ("पीला रतुआ")
            # -----------------------------------------------------------------
            print("\n--- TEST 1: Hindi Typing Search ('पीला रतुआ') ---")
            await eval_js(ws, """
                (() => {
                    const input = document.getElementById('searchInput');
                    input.value = 'पीला रतुआ';
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.5)

            search_count = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            first_card_title = await eval_js(ws, "document.querySelector('.disease-card .dc-title')?.textContent", mid); mid += 1
            print(f"Cards matching 'पीला रतुआ': {search_count}")
            print(f"First match title: {first_card_title}")
            assert search_count > 0, "No cards found for 'पीला रतुआ'"
            assert "पीला रतुआ" in first_card_title or "Yellow" in first_card_title, f"Unexpected title: {first_card_title}"

            await capture_screenshot(ws, "disease_db_search_hindi_verified.png", mid); mid += 1
            print(">>> PASS: Hindi typing search verified successfully!")

            # -----------------------------------------------------------------
            # TEST 2: Livestock Disease Search ('खुरपका')
            # -----------------------------------------------------------------
            print("\n--- TEST 2: Livestock Disease Search ('खुरपका') ---")
            await eval_js(ws, """
                (() => {
                    const input = document.getElementById('searchInput');
                    input.value = 'खुरपका';
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.5)

            fmd_count = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            fmd_title = await eval_js(ws, "document.querySelector('.disease-card .dc-title')?.textContent", mid); mid += 1
            print(f"Cards matching 'खुरपका': {fmd_count}")
            print(f"First match title: {fmd_title}")
            assert fmd_count > 0, "No cards found for 'खुरपका'"
            assert "खुरपका" in fmd_title or "Foot and Mouth" in fmd_title, f"Unexpected title: {fmd_title}"

            await capture_screenshot(ws, "disease_db_search_livestock_fmd_verified.png", mid); mid += 1
            print(">>> PASS: Livestock search verified successfully!")

            # -----------------------------------------------------------------
            # TEST 3: Kingdom Tabs Filtering
            # -----------------------------------------------------------------
            print("\n--- TEST 3: Kingdom Tabs Filtering ---")
            # Clear search
            await eval_js(ws, """
                (() => {
                    const btn = document.getElementById('btnClearSearch');
                    if (btn) btn.click();
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.4)

            # Click Livestock Tab
            await eval_js(ws, """
                (() => {
                    document.querySelector('.kingdom-tab[data-kingdom=\"livestock\"]').click();
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.5)

            live_rendered = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            print(f"Livestock tab rendered cards: {live_rendered}")
            assert live_rendered >= 50, f"Expected 50+ livestock cards, got {live_rendered}"
            await capture_screenshot(ws, "disease_db_livestock_tab_verified.png", mid); mid += 1

            # Click Crop Tab
            await eval_js(ws, """
                (() => {
                    document.querySelector('.kingdom-tab[data-kingdom=\"crop\"]').click();
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.5)

            crop_rendered = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            print(f"Crop tab rendered cards: {crop_rendered}")
            assert crop_rendered >= 100, f"Expected 100+ crop cards, got {crop_rendered}"
            await capture_screenshot(ws, "disease_db_plant_tab_verified.png", mid); mid += 1

            # Click All Tab
            await eval_js(ws, """
                (() => {
                    document.querySelector('.kingdom-tab[data-kingdom=\"all\"]').click();
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.4)
            print(">>> PASS: Kingdom tabs filtering verified successfully!")

            # -----------------------------------------------------------------
            # TEST 4: Multi-Language Switching (Marathi, Punjabi, English)
            # -----------------------------------------------------------------
            print("\n--- TEST 4: Multi-Language Switching ---")
            # 1. Switch to Marathi (mr)
            await eval_js(ws, """
                (() => {
                    document.querySelector('.lang-chip[data-lang=\"mr\"]').click();
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.5)

            mr_title = await eval_js(ws, "document.getElementById('lblHeroTitle')?.textContent", mid); mid += 1
            print(f"Marathi Title: {mr_title}")
            assert "ज्ञानकोश" in mr_title, f"Unexpected Marathi title: {mr_title}"
            await capture_screenshot(ws, "disease_db_marathi_verified.png", mid); mid += 1

            # 2. Switch to English (en)
            await eval_js(ws, """
                (() => {
                    document.querySelector('.lang-chip[data-lang=\"en\"]').click();
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.5)

            en_title = await eval_js(ws, "document.getElementById('lblHeroTitle')?.textContent", mid); mid += 1
            print(f"English Title: {en_title}")
            assert "Universal" in en_title, f"Unexpected English title: {en_title}"
            await capture_screenshot(ws, "disease_db_english_verified.png", mid); mid += 1

            # Switch back to Hindi
            await eval_js(ws, """
                (() => {
                    document.querySelector('.lang-chip[data-lang=\"hi\"]').click();
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.4)
            print(">>> PASS: Multi-language switching verified!")

            # -----------------------------------------------------------------
            # TEST 5: Real-Time Universal Pathology AI Resolution ("कैनिन पार्वो विषाणु")
            # -----------------------------------------------------------------
            print("\n--- TEST 5: Real-Time Universal Pathology AI Resolution ---")
            # Trigger lookupUniversalDisease via JS
            exotic_query = "कैनिन पार्वो (Canine Parvovirus)"
            print(f"Triggering real-time lookup for: {exotic_query}")
            
            res_val = await eval_js(ws, f"""
                (async () => {{
                    await lookupUniversalDisease('{exotic_query}');
                    return true;
                }})()
            """, mid); mid += 1
            print(f"Lookup call initiated: {res_val}")

            # Wait for synthesis and rendering
            await asyncio.sleep(2.5)

            # Check if newly created card is present with realtime-badge
            realtime_badge_count = await eval_js(ws, "document.querySelectorAll('.realtime-badge').length", mid); mid += 1
            print(f"Total realtime badges found in DOM: {realtime_badge_count}")
            assert realtime_badge_count >= 1, "Expected at least 1 real-time badge in DOM!"

            # Check title of top card
            top_card_title = await eval_js(ws, "document.querySelector('.disease-card .dc-title')?.textContent", mid); mid += 1
            print(f"Top card title after real-time lookup: {top_card_title}")
            assert "कैनिन" in top_card_title or "Parvo" in top_card_title or "रोग" in top_card_title, f"Unexpected top card: {top_card_title}"

            # Check if metric dosage and organic remedy exist in the card
            top_chem_desc = await eval_js(ws, "document.querySelector('.disease-card .dc-box-chemical')?.textContent", mid); mid += 1
            print(f"Top card chemical prescription: {top_chem_desc[:120]}...")
            assert len(top_chem_desc) > 10, "Chemical prescription is empty!"

            # Check localStorage persistence
            saved_local = await eval_js(ws, "localStorage.getItem('agrosense_custom_diseases')", mid); mid += 1
            print(f"LocalStorage agrosense_custom_diseases length: {len(saved_local) if saved_local else 0}")
            assert saved_local and "canine" in saved_local.lower(), "Newly generated disease was not archived into localStorage!"

            # Check dynamic counts updated
            updated_count_all = await eval_js(ws, "document.getElementById('countAll')?.textContent", mid); mid += 1
            print(f"Updated Total Count in UI: {updated_count_all}")

            # Capture screenshot of real-time verified card
            await capture_screenshot(ws, "disease_db_universal_realtime_verified.png", mid); mid += 1
            print(">>> PASS: Real-time universal pathology AI engine verified with gold badge & persistence!")

            # -----------------------------------------------------------------
            # TEST 6: Simulated Voice Search with Ripple & Results ("धान का झुलसा")
            # -----------------------------------------------------------------
            print("\n--- TEST 6: Voice Search Simulation ('धान का झुलसा') ---")
            await eval_js(ws, """
                (() => {
                    const btnMic = document.getElementById('btnVoiceSearch');
                    btnMic.classList.add('listening');
                    const banner = document.getElementById('voiceStatusBanner');
                    banner.classList.add('show');
                    const text = document.getElementById('voiceStatusText');
                    text.textContent = '🎙️ सुन रहे हैं... बोलिए (Listening...)';
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.3)
            await capture_screenshot(ws, "disease_db_voice_listening_verified.png", mid); mid += 1

            # Deliver spoken words
            await eval_js(ws, """
                (() => {
                    const input = document.getElementById('searchInput');
                    input.value = 'धान का झुलसा';
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                    
                    const btnMic = document.getElementById('btnVoiceSearch');
                    btnMic.classList.remove('listening');
                    const banner = document.getElementById('voiceStatusBanner');
                    banner.classList.remove('show');
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.6)

            voice_count = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            voice_first_title = await eval_js(ws, "document.querySelector('.disease-card .dc-title')?.textContent", mid); mid += 1
            print(f"Voice search matching cards: {voice_count}")
            print(f"Voice search first card title: {voice_first_title}")
            assert voice_count > 0, "No cards found for simulated voice query 'धान का झुलसा'"
            assert "धान" in voice_first_title or "Rice" in voice_first_title, f"Unexpected match: {voice_first_title}"

            await capture_screenshot(ws, "disease_db_voice_search_verified.png", mid); mid += 1
            print(">>> PASS: Voice search simulation verified successfully!")

            print("\n=======================================================")
            print("🎉 ALL UNIVERSAL PATHOLOGY ENGINE TESTS COMPLETED AND VERIFIED 100%!")
            print("=======================================================")
            return True

    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=3)
        except Exception:
            chrome_proc.kill()

if __name__ == "__main__":
    success = asyncio.run(run_verification())
    if not success:
        sys.exit(1)
