import asyncio
import json
import subprocess
import tempfile
import time
import urllib.request
import websockets

async def check_js():
    temp_dir = tempfile.mkdtemp()
    proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9227",
        "--disable-gpu",
        "http://127.0.0.1:8080/pages/disease-db.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        time.sleep(1.5)
        with urllib.request.urlopen("http://127.0.0.1:9227/json") as r:
            targets = json.loads(r.read())
            ws_url = None
            for t in targets:
                print("Target:", t.get("type"), t.get("url"))
                if t.get("type") == "page" and "disease-db.html" in t.get("url", ""):
                    ws_url = t.get("webSocketDebuggerUrl")
            if not ws_url:
                for t in targets:
                    if t.get("type") == "page":
                        ws_url = t.get("webSocketDebuggerUrl")
                        break

        async with websockets.connect(ws_url) as ws:
            await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
            await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

            res = await ws.recv()
            
            # Evaluate import of universal-diseases.js
            eval_req = {
                "id": 10,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": "import('/js/data/universal-diseases.js').then(m => Object.keys(m.UNIVERSAL_DISEASES).length).catch(e => 'IMPORT_ERROR: ' + e.message)",
                    "awaitPromise": True,
                    "returnByValue": True
                }
            }
            await ws.send(json.dumps(eval_req))
            while True:
                msg = await ws.recv()
                data = json.loads(msg)
                if data.get("id") == 10:
                    print("Import result:", data.get("result", {}).get("result", {}).get("value"))
                    break

            # Evaluate what happened on the page
            eval_page = {
                "id": 11,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": "(() => ({ cards: document.querySelectorAll('.disease-card').length, html: document.getElementById('diseaseList')?.innerHTML?.slice(0, 200), title: document.title, errorCount: window.__errors || 0 }))()",
                    "returnByValue": True
                }
            }
            await ws.send(json.dumps(eval_page))
            while True:
                msg = await ws.recv()
                data = json.loads(msg)
                if data.get("id") == 11:
                    print("Page state:", data.get("result", {}).get("result", {}).get("value"))
                    break

    except Exception as e:
        import traceback
        traceback.print_exc()
    finally:
        proc.terminate()

if __name__ == "__main__":
    asyncio.run(check_js())
