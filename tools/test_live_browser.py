import asyncio
import json
import subprocess
import time
import urllib.request
import websockets

def start_chrome():
    chrome_cmd = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "--headless=new",
        "--remote-debugging-port=9222",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=C:\\Users\\bichu\\AppData\\Local\\Temp\\chrome_test_profile"
    ]
    proc = subprocess.Popen(chrome_cmd)
    time.sleep(2)
    return proc

async def test_page(page_url):
    print(f"\n==================== Testing {page_url} ====================")
    try:
        tabs = json.loads(urllib.request.urlopen("http://localhost:9222/json").read())
        ws_url = tabs[0]["webSocketDebuggerUrl"]
    except Exception as e:
        print("Failed to get tabs:", e)
        return

    async with websockets.connect(ws_url) as ws:
        msg_id = 1
        
        async def send(method, params=None):
            nonlocal msg_id
            m_id = msg_id
            msg_id += 1
            payload = {"id": m_id, "method": method, "params": params or {}}
            await ws.send(json.dumps(payload))
            return m_id

        await send("Console.enable")
        await send("Runtime.enable")
        await send("Page.enable")

        console_logs = []
        async def listen():
            try:
                while True:
                    raw = await ws.recv()
                    data = json.loads(raw)
                    if data.get("method") == "Console.messageAdded":
                        console_logs.append(data["params"]["message"])
                    elif data.get("method") == "Runtime.consoleAPICalled":
                        args = [str(a.get("value", a.get("description", ""))) for a in data["params"]["args"]]
                        console_logs.append(f"[{data['params']['type']}] {' '.join(args)}")
                    elif data.get("method") == "Runtime.exceptionThrown":
                        details = data["params"]["exceptionDetails"]
                        text = details.get("text", "")
                        desc = details.get("exception", {}).get("description", "")
                        console_logs.append(f"[EXCEPTION] {text} {desc}")
            except:
                pass

        listener_task = asyncio.create_task(listen())

        # Navigate
        await send("Page.navigate", {"url": page_url})
        await asyncio.sleep(2)

        # Trigger interaction on page
        if "scan-crop" in page_url:
            print("Invoking captureImage()...")
            await send("Runtime.evaluate", {"expression": "window.captureImage ? window.captureImage() : 'no captureImage'"})
            await asyncio.sleep(2)
        elif "chat" in page_url:
            print("Sending chat message...")
            await send("Runtime.evaluate", {
                "expression": "document.getElementById('chatInput').value = 'धान में कीड़ा लगा है क्या करें'; document.getElementById('chatForm').dispatchEvent(new Event('submit', { cancelable: true }));"
            })
            await asyncio.sleep(3)

        print("\nConsole logs collected:")
        for log in console_logs:
            print("  LOG:", log)

        # Evaluate current state
        res = await send("Runtime.evaluate", {
            "expression": "JSON.stringify({ url: window.location.href, title: document.title, bodySnippet: document.body.innerText.replace(/\\s+/g, ' ').substring(0, 200) })",
            "returnByValue": True
        })
        await asyncio.sleep(0.5)

        listener_task.cancel()

async def main():
    chrome = start_chrome()
    try:
        await test_page("http://localhost:8080/pages/scan-crop.html")
        await test_page("http://localhost:8080/pages/chat.html")
    finally:
        chrome.kill()

if __name__ == "__main__":
    asyncio.run(main())
