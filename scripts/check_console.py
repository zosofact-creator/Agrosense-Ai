import asyncio
import json
import subprocess
import tempfile
import time
import urllib.request
import websockets

async def check_console():
    temp_dir = tempfile.mkdtemp()
    proc = subprocess.Popen([
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        f"--user-data-dir={temp_dir}",
        "--remote-debugging-port=9226",
        "--disable-gpu",
        "http://127.0.0.1:8080/pages/disease-db.html"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        time.sleep(1.0)
        with urllib.request.urlopen("http://127.0.0.1:9226/json") as r:
            targets = json.loads(r.read())
            ws_url = targets[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url) as ws:
            await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
            await ws.send(json.dumps({"id": 2, "method": "Page.enable"}))

            # Listen for console messages and exceptions
            for _ in range(20):
                msg = await asyncio.wait_for(ws.recv(), timeout=2.0)
                data = json.loads(msg)
                if data.get("method") == "Runtime.exceptionThrown":
                    print("EXCEPTION:", json.dumps(data, indent=2))
                elif data.get("method") == "Runtime.consoleAPICalled":
                    args = data.get("params", {}).get("args", [])
                    vals = [a.get("value") for a in args]
                    print("CONSOLE:", vals)
    except Exception as e:
        import traceback
        traceback.print_exc()
    finally:
        proc.terminate()

if __name__ == "__main__":
    asyncio.run(check_console())
