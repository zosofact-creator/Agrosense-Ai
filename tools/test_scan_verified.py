import asyncio, subprocess, time, json, urllib.request, websockets

async def check():
    chrome = subprocess.Popen([
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        '--headless=new', '--remote-debugging-port=9231', '--disable-gpu', '--no-sandbox',
        '--user-data-dir=C:\\Users\\bichu\\AppData\\Local\\Temp\\chrome_scan_verified2'
    ])
    time.sleep(2)
    try:
        tabs = json.loads(urllib.request.urlopen('http://localhost:9231/json').read())
        page_tab = [t for t in tabs if t.get('type') == 'page'][0]
        ws_url = page_tab['webSocketDebuggerUrl']
        async with websockets.connect(ws_url) as ws:
            results = {}
            async def reader():
                try:
                    while True:
                        msg = json.loads(await ws.recv())
                        if 'id' in msg:
                            results[msg['id']] = msg
                except:
                    pass
            t = asyncio.create_task(reader())
            
            await ws.send(json.dumps({'id': 1, 'method': 'Page.enable'}))
            await ws.send(json.dumps({'id': 2, 'method': 'Runtime.enable'}))
            
            await ws.send(json.dumps({'id': 3, 'method': 'Page.navigate', 'params': {'url': 'http://localhost:8080/pages/scan-crop.html'}}))
            await asyncio.sleep(2)
            
            await ws.send(json.dumps({'id': 4, 'method': 'Runtime.evaluate', 'params': {'expression': 'window.captureImage()', 'returnByValue': True}}))
            await asyncio.sleep(3.5)
            
            check_dom = """
            JSON.stringify({
                stepCapture: document.getElementById('stepCapture').style.display,
                stepProcessing: document.getElementById('stepProcessing').style.display,
                stepResult: document.getElementById('stepResult').style.display,
                title: document.getElementById('resultTitle').textContent,
                confidence: document.getElementById('confidenceScore').textContent,
                treatmentDisplay: document.getElementById('treatmentSection').style.display
            })
            """
            await ws.send(json.dumps({'id': 5, 'method': 'Runtime.evaluate', 'params': {'expression': check_dom, 'returnByValue': True}}))
            await asyncio.sleep(1)
            raw_val = results.get(5, {}).get('result', {}).get('result', {}).get('value', '')
            parsed = json.loads(raw_val)
            print("STEP CAPTURE:", parsed.get("stepCapture"))
            print("STEP PROCESSING:", parsed.get("stepProcessing"))
            print("STEP RESULT:", parsed.get("stepResult"))
            print("CONFIDENCE:", parsed.get("confidence"))
            print("TREATMENT DISPLAY:", parsed.get("treatmentDisplay"))
            print("TITLE IS RICE BLAST:", "धान का ब्लास्ट" in parsed.get("title"))
            t.cancel()
    finally:
        chrome.kill()

asyncio.run(check())
