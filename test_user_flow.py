import asyncio
import json
import os
import subprocess
import sys
import time
import urllib.request
import websockets

sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9225
SERVER_URL = "http://127.0.0.1:8080"

async def test():
    user_data = os.path.join(os.environ.get("TEMP", r"C:\Temp"), f"chrome_flow_{int(time.time())}")
    proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir={user_data}",
        "--disable-gpu",
        "--disable-extensions",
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
            console_errors = []

            async def listen():
                try:
                    async for raw in ws:
                        m = json.loads(raw)
                        mid = m.get("id")
                        if mid in pending:
                            pending[mid].set_result(m.get("result", {}))
                        if m.get("method") == "Runtime.consoleAPICalled":
                            args = m.get("params", {}).get("args", [])
                            t = m.get("params", {}).get("type", "")
                            txt = " ".join([str(a.get("value", "")) for a in args])
                            if t == "error":
                                console_errors.append(txt)
                                print(f"  [CONSOLE ERROR] {txt}")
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
                return await asyncio.wait_for(fut, timeout=10.0)

            async def eval_js(expr):
                res = await send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
                return res.get("result", {}).get("value")

            await send("Page.enable")
            await send("Runtime.enable")

            # 1. Test Dashboard
            print("\n>>> Testing Dashboard (pages/dashboard.html)...")
            await send("Page.navigate", {"url": f"{SERVER_URL}/pages/dashboard.html"})
            await asyncio.sleep(2)
            d_title = await eval_js("document.title")
            print(f"  Dashboard title: {d_title}")

            # 2. Test Chat Page
            print("\n>>> Testing Chat Page (pages/chat.html)...")
            await send("Page.navigate", {"url": f"{SERVER_URL}/pages/chat.html"})
            await asyncio.sleep(2)
            c_title = await eval_js("document.title")
            print(f"  Chat title: {c_title}")

            # Test typing in chat input and submitting form
            print("  [Action] Entering text in #chatInput and submitting form...")
            await eval_js("""
                document.getElementById('chatInput').value = 'धान में भूरा धब्बा रोग का इलाज';
                document.getElementById('chatForm').dispatchEvent(new Event('submit', { cancelable: true }));
            """)
            await asyncio.sleep(1.5)

            # Check if user message and bot message exist
            user_msgs = await eval_js("document.querySelectorAll('#chatArea .msg.user').length")
            bot_msgs = await eval_js("document.querySelectorAll('#chatArea .msg.bot:not(.analysis-indicator-card)').length")
            print(f"  User msgs count: {user_msgs}, Bot msgs count: {bot_msgs}")
            last_bot_txt = await eval_js("""
                (() => {
                    const bots = document.querySelectorAll('#chatArea .msg.bot:not(.analysis-indicator-card)');
                    return bots.length ? bots[bots.length - 1].innerText : 'NONE';
                })()
            """)
            print(f"  Bot response preview: {last_bot_txt[:100] if last_bot_txt else 'NONE'}...")

            # Test clicking send button directly
            print("  [Action] Clicking #btnSend with another question...")
            await eval_js("""
                document.getElementById('chatInput').value = 'गाय का दूध बढ़ाने का उपाय';
                document.getElementById('btnSend').click();
            """)
            await asyncio.sleep(1.5)
            user_msgs2 = await eval_js("document.querySelectorAll('#chatArea .msg.user').length")
            bot_msgs2 = await eval_js("document.querySelectorAll('#chatArea .msg.bot:not(.analysis-indicator-card)').length")
            print(f"  User msgs count: {user_msgs2}, Bot msgs count: {bot_msgs2}")
            last_bot_txt2 = await eval_js("""
                (() => {
                    const bots = document.querySelectorAll('#chatArea .msg.bot:not(.analysis-indicator-card)');
                    return bots.length ? bots[bots.length - 1].innerText : 'NONE';
                })()
            """)
            print(f"  Bot response 2 preview: {last_bot_txt2[:100] if last_bot_txt2 else 'NONE'}...")

            # 3. Test other pages
            for page in ['market.html', 'scan-crop.html', 'expert.html', 'disease-db.html']:
                print(f"\n>>> Navigating to pages/{page}...")
                await send("Page.navigate", {"url": f"{SERVER_URL}/pages/{page}"})
                await asyncio.sleep(1.5)
                p_title = await eval_js("document.title")
                print(f"  Title: {p_title}")

            print(f"\nTotal console errors captured: {len(console_errors)}")
    finally:
        proc.terminate()

asyncio.run(test())
