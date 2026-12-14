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

async def test():
    temp_dir = tempfile.mkdtemp()
    chrome_proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9224",
        "--window-size=430,932",
        "--disable-gpu",
        "--no-first-run",
        "http://127.0.0.1:8080/pages/disease-db.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9224/json") as resp:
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

        async with websockets.connect(ws_url) as ws:
            mid = 1
            await asyncio.sleep(1.5)

            # Test 1: input 'पीला रतुआ'
            val1 = await eval_js(ws, """
                (() => {
                    const input = document.getElementById('searchInput');
                    input.value = 'पीला रतुआ';
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                    return input.value;
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.4)
            c1 = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            t1 = await eval_js(ws, "document.querySelector('.disease-card .dc-title')?.textContent", mid); mid += 1
            print(f"Test 1 input='{val1}', count={c1}, first_title='{t1}'")

            # Test 2: input 'खुरपका'
            val2 = await eval_js(ws, """
                (() => {
                    const input = document.getElementById('searchInput');
                    input.value = 'खुरपका';
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                    return input.value;
                })()
            """, mid); mid += 1
            await asyncio.sleep(0.4)
            c2 = await eval_js(ws, "document.querySelectorAll('.disease-card').length", mid); mid += 1
            t2 = await eval_js(ws, "document.querySelector('.disease-card .dc-title')?.textContent", mid); mid += 1
            print(f"Test 2 input='{val2}', count={c2}, first_title='{t2}'")

    finally:
        chrome_proc.terminate()

asyncio.run(test())
