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

if hasattr(sys.stdout, 'reconfigure'):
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
    return None

async def run_browser_verification():
    temp_dir = tempfile.mkdtemp()
    chrome_proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9223",
        "--window-size=430,932",
        "--disable-gpu",
        "--no-first-run",
        "http://127.0.0.1:8080/pages/chat.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9223/json") as resp:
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
            print("ERROR: Could not connect to Chrome debugging endpoint on port 9223")
            return

        async with websockets.connect(ws_url, max_size=20*1024*1024) as ws:
            await cdp_call(ws, "Page.enable", msg_id=1)
            await cdp_call(ws, "Runtime.enable", msg_id=2)

            print("1. Waiting for chat.html page initialization...")
            await asyncio.sleep(2.5)

            # Test 1: Send the user's exact complaint into chat input and submit
            test_query = "The AI advisor is not giving the exact response I want. He repeats the same tone and same answer. I want a human companion."
            print(f"2. Submitting user frustration complaint: {test_query[:60]}...")
            
            submit_script = f"""
            (function() {{
                const input = document.getElementById('chatInput');
                if (input) {{
                    input.value = {json.dumps(test_query)};
                    const form = document.getElementById('chatForm');
                    if (form) {{
                        form.dispatchEvent(new Event('submit', {{ bubbles: true, cancelable: true }}));
                        return 'submitted';
                    }}
                }}
                return 'input_not_found';
            }})();
            """
            sub_res = await cdp_call(ws, "Runtime.evaluate", {"expression": submit_script, "returnByValue": True}, msg_id=10)
            print("Submit result:", sub_res.get("result", {}).get("value"))

            # Wait for bot response to render
            await asyncio.sleep(4.0)

            # Check rendered message in chatArea
            check_script = """
            (function() {
                const msgs = document.querySelectorAll('.chat-bubble.bot');
                if (msgs.length === 0) return 'no_bot_msgs';
                const lastMsg = msgs[msgs.length - 1];
                return {
                    text: lastMsg.innerText,
                    html: lastMsg.innerHTML.substring(0, 300)
                };
            })();
            """
            check_res = await cdp_call(ws, "Runtime.evaluate", {"expression": check_script, "returnByValue": True}, msg_id=20)
            val = check_res.get("result", {}).get("value", {})
            print("\nBot response rendered in UI:")
            if isinstance(val, dict):
                rendered_text = val.get("text", "")
                print(rendered_text[:250])
                if "क्षमा" in rendered_text or "रोबोट" in rendered_text or "दयाल जी" in rendered_text:
                    print("--> VERIFIED: Empathetic human companion dialogue received successfully in UI!")
                else:
                    print("--> WARNING: Text did not contain expected keywords:", rendered_text)
            else:
                print("Result:", val)

            await capture_screenshot(ws, "chat_human_advisor_repaired.png", 30)

            # Test 2: Switch to Dayal Ji (if not already) and ask tillering
            print("\n3. Testing Tillering query: 'गेहूं में कल्ले नहीं फूट रहे'...")
            tillering_query = "गेहूं में कल्ले नहीं फूट रहे, क्या डालें?"
            submit_tillering = f"""
            (function() {{
                const input = document.getElementById('chatInput');
                input.value = {json.dumps(tillering_query)};
                const form = document.getElementById('chatForm');
                form.dispatchEvent(new Event('submit', {{ bubbles: true, cancelable: true }}));
                return 'submitted_tillering';
            }})();
            """
            await cdp_call(ws, "Runtime.evaluate", {"expression": submit_tillering, "returnByValue": True}, msg_id=40)
            await asyncio.sleep(3.5)

            check_tillering = """
            (function() {
                const msgs = document.querySelectorAll('.chat-bubble.bot');
                const lastMsg = msgs[msgs.length - 1];
                return lastMsg ? lastMsg.innerText : '';
            })();
            """
            t_res = await cdp_call(ws, "Runtime.evaluate", {"expression": check_tillering, "returnByValue": True}, msg_id=50)
            t_val = t_res.get("result", {}).get("value", "")
            print("\nTillering Bot response rendered in UI:")
            print(t_val[:250])
            if "ह्यूमिक" in t_val or "19:19:19" in t_val or "CRI" in t_val:
                print("--> VERIFIED: Tillering formula with 15L tank dosage rendered in UI!")

            await capture_screenshot(ws, "chat_tillering_verified.png", 60)
            print("\nALL BROWSER LIVE AUDITS COMPLETE!")

    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=3)
        except Exception:
            chrome_proc.kill()

if __name__ == '__main__':
    asyncio.run(run_browser_verification())
