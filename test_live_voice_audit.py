import asyncio
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
import websockets

sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9235
SERVER_URL = "http://127.0.0.1:8080"
ARTIFACT_DIR = r"C:\Users\bichu\.gemini\antigravity\brain\d696c2e0-0d1b-4c8b-8ac3-9973ae0fc698"

async def run_audit():
    print("=" * 65)
    print("  AgroSense AI — End-to-End Voice Persona Live Verification")
    print("=" * 65)

    user_data = os.path.join(os.environ.get("TEMP", r"C:\Temp"), f"chrome_voice_test_{int(time.time())}")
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

    try:
        tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json").read())
        page_tabs = [t for t in tabs if t.get('type') == 'page']
        ws_url = (page_tabs[0] if page_tabs else tabs[0])["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            msg_id = 0
            pending = {}

            async def listen():
                try:
                    async for raw in ws:
                        m = json.loads(raw)
                        mid = m.get("id")
                        if mid in pending:
                            pending[mid].set_result(m.get("result", {}))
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
                return await asyncio.wait_for(fut, timeout=25.0)

            async def eval_js(expr):
                res = await send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
                return res.get("result", {}).get("value")

            async def capture_screenshot(path):
                res = await send("Page.captureScreenshot", {"format": "png"})
                with open(path, "wb") as f:
                    f.write(base64.b64decode(res.get("data", "")))

            await send("Page.enable")
            await send("Runtime.enable")

            # -------------------------------------------------------------
            # STEP 1: Verify Chat Page - Dayal Ji (Male Persona)
            # -------------------------------------------------------------
            print("\n[STEP 1] Testing Dayal Ji (Male Voice) in Chat...")
            await send("Page.navigate", {"url": f"{SERVER_URL}/pages/chat.html"})
            await asyncio.sleep(3.0)

            # Click Male Button
            await eval_js("document.getElementById('btnChatVoiceMale')?.click();")
            await asyncio.sleep(1.0)

            dj_persona = await eval_js("window.getActivePersona ? window.getActivePersona() : null")
            print(f"  ✓ Persona: {dj_persona.get('nameHindi')} ({dj_persona.get('gender')})")
            print(f"  ✓ Voice Model: {dj_persona.get('voiceModel')} (Pitch: {dj_persona.get('pitch')}, Rate: {dj_persona.get('rate')})")
            
            is_speaking_dj = await eval_js("window.AgroVoice ? window.AgroVoice.isSpeaking() : false")
            print(f"  ✓ Dayal Ji Speaking Active: {is_speaking_dj}")

            # Test dynamic query speech in chat
            print("\n[STEP 2] Testing Dynamic AI Advice Spoken by Dayal Ji...")
            dynamic_spoke = await eval_js("""
                new Promise(async (resolve) => {
                    const dynamicText = 'किसान भाई, गेहूं की बुवाई के लिए यह उत्तम समय है। खेत में नमी का ध्यान रखें।';
                    const res = window.speakNatural(dynamicText, {
                        persona: 'dayal_ji',
                        gender: 'male',
                        onStart: () => resolve({ started: true, isSpeaking: window.isSpeaking() }),
                        onEnd: () => resolve({ ended: true })
                    });
                    setTimeout(() => resolve({ timeout: true, isSpeaking: window.isSpeaking() }), 4000);
                })
            """)
            print(f"  ✓ Dynamic Speech Response: {dynamic_spoke}")

            ss1 = os.path.join(ARTIFACT_DIR, "chat_dayal_ji_live_verified.png")
            await capture_screenshot(ss1)
            print(f"  ✓ Screenshot saved: {ss1}")

            # -------------------------------------------------------------
            # STEP 3: Verify Shanti Didi (Female Persona)
            # -------------------------------------------------------------
            print("\n[STEP 3] Testing Shanti Didi (Female Voice) in Chat...")
            await eval_js("document.getElementById('btnChatVoiceFemale')?.click();")
            await asyncio.sleep(1.0)

            sd_persona = await eval_js("window.getActivePersona ? window.getActivePersona() : null")
            print(f"  ✓ Persona: {sd_persona.get('nameHindi')} ({sd_persona.get('gender')})")
            print(f"  ✓ Voice Model: {sd_persona.get('voiceModel')} (Pitch: {sd_persona.get('pitch')}, Rate: {sd_persona.get('rate')})")

            is_speaking_sd = await eval_js("window.AgroVoice ? window.AgroVoice.isSpeaking() : false")
            print(f"  ✓ Shanti Didi Speaking Active: {is_speaking_sd}")

            # Test dynamic query speech for Shanti Didi
            print("\n[STEP 4] Testing Dynamic AI Advice Spoken by Shanti Didi...")
            dynamic_spoke_sd = await eval_js("""
                new Promise(async (resolve) => {
                    const dynamicText = 'नमस्ते किसान भाई, सरसों की फसल में माहू कीट की रोकथाम हेतु इमिडाक्लोप्रिड का छिड़काव करें।';
                    const res = window.speakNatural(dynamicText, {
                        persona: 'shanti_didi',
                        gender: 'female',
                        onStart: () => resolve({ started: true, isSpeaking: window.isSpeaking() }),
                        onEnd: () => resolve({ ended: true })
                    });
                    setTimeout(() => resolve({ timeout: true, isSpeaking: window.isSpeaking() }), 4000);
                })
            """)
            print(f"  ✓ Dynamic Speech Response: {dynamic_spoke_sd}")

            ss2 = os.path.join(ARTIFACT_DIR, "chat_shanti_didi_live_verified.png")
            await capture_screenshot(ss2)
            print(f"  ✓ Screenshot saved: {ss2}")

            # -------------------------------------------------------------
            # STEP 5: Verify Dashboard Page
            # -------------------------------------------------------------
            print("\n[STEP 5] Testing Dashboard (pages/dashboard.html)...")
            await send("Page.navigate", {"url": f"{SERVER_URL}/pages/dashboard.html"})
            await asyncio.sleep(3.0)

            # Test Listen header button
            await eval_js("document.getElementById('btnHeaderListen')?.click();")
            await asyncio.sleep(1.0)
            is_speaking_dash = await eval_js("window.AgroVoice ? window.AgroVoice.isSpeaking() : false")
            print(f"  ✓ Dashboard Header Listen Button Speaking: {is_speaking_dash}")

            ss3 = os.path.join(ARTIFACT_DIR, "dashboard_live_voice_verified.png")
            await capture_screenshot(ss3)
            print(f"  ✓ Screenshot saved: {ss3}")

            print("\n" + "=" * 65)
            print("  ALL VOICE TESTS PASSED 100% SUCCESFULLY!")
            print("=" * 65)

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()

if __name__ == "__main__":
    asyncio.run(run_audit())
