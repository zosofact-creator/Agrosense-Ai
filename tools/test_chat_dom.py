import asyncio, subprocess, time, json, urllib.request, websockets

async def check():
    chrome = subprocess.Popen([
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        '--headless=new', '--remote-debugging-port=9229', '--disable-gpu', '--no-sandbox',
        '--user-data-dir=C:\\Users\\bichu\\AppData\\Local\\Temp\\chrome_chat_test'
    ])
    time.sleep(2)
    try:
        tabs = json.loads(urllib.request.urlopen('http://localhost:9229/json').read())
        page_tab = [t for t in tabs if t.get('type') == 'page'][0]
        ws_url = page_tab['webSocketDebuggerUrl']
        async with websockets.connect(ws_url) as ws:
            results = {}
            events = []
            async def reader():
                try:
                    while True:
                        msg = json.loads(await ws.recv())
                        if 'id' in msg:
                            results[msg['id']] = msg
                        else:
                            events.append(msg)
                except:
                    pass
            t = asyncio.create_task(reader())
            
            await ws.send(json.dumps({'id': 1, 'method': 'Page.enable'}))
            await ws.send(json.dumps({'id': 2, 'method': 'Runtime.enable'}))
            
            await ws.send(json.dumps({'id': 3, 'method': 'Page.navigate', 'params': {'url': 'http://localhost:8080/'}}))
            await asyncio.sleep(1)
            seed_script = """
            localStorage.setItem('agro_profile_mirror', JSON.stringify({
                id: 'me', name: 'रमेश कुमार', phone: '9876543210', state: 'Bihar', district: 'Patna', village: 'Danapur',
                crops: 'धान, गेहूं, आलू', lang: 'hi', hasPin: false
            }));
            localStorage.setItem('agro_user_name', 'रमेश कुमार');
            localStorage.setItem('agro_lang', 'hi');
            """
            await ws.send(json.dumps({'id': 4, 'method': 'Runtime.evaluate', 'params': {'expression': seed_script}}))
            await asyncio.sleep(1)
            
            await ws.send(json.dumps({'id': 5, 'method': 'Page.navigate', 'params': {'url': 'http://localhost:8080/pages/chat.html'}}))
            await asyncio.sleep(3)
            
            await ws.send(json.dumps({'id': 6, 'method': 'Runtime.evaluate', 'params': {'expression': "document.getElementById('chatArea').innerHTML", 'returnByValue': True}}))
            await asyncio.sleep(1)
            print('Initial Chat Area HTML len:', len(str(results.get(6))))
            
            send_expr = """
            const input = document.getElementById('chatInput');
            input.value = 'गेहूं में पीलापन है';
            const form = document.getElementById('chatForm');
            form.dispatchEvent(new Event('submit', { cancelable: true }));
            """
            await ws.send(json.dumps({'id': 7, 'method': 'Runtime.evaluate', 'params': {'expression': send_expr, 'returnByValue': True}}))
            await asyncio.sleep(3)
            
            await ws.send(json.dumps({'id': 8, 'method': 'Runtime.evaluate', 'params': {'expression': "document.getElementById('chatArea').innerText", 'returnByValue': True}}))
            await asyncio.sleep(1)
            print('Chat Area Text after send:\n', results.get(8, {}).get('result', {}).get('result', {}).get('value', ''))
            
            for ev in events:
                if ev.get('method') in ('Runtime.exceptionThrown', 'Console.messageAdded', 'Runtime.consoleAPICalled'):
                    print('EVENT:', ev)
            t.cancel()
    finally:
        chrome.kill()

asyncio.run(check())
