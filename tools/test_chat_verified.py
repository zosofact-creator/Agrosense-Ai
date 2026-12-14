import asyncio, subprocess, time, json, urllib.request, websockets

async def check():
    chrome = subprocess.Popen([
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        '--headless=new', '--remote-debugging-port=9232', '--disable-gpu', '--no-sandbox',
        '--user-data-dir=C:\\Users\\bichu\\AppData\\Local\\Temp\\chrome_chat_verified'
    ])
    time.sleep(2)
    try:
        tabs = json.loads(urllib.request.urlopen('http://localhost:9232/json').read())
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
            
            await ws.send(json.dumps({'id': 3, 'method': 'Page.navigate', 'params': {'url': 'http://localhost:8080/pages/chat.html'}}))
            await asyncio.sleep(2.5)
            
            # Check URL and welcome message
            eval_welcome = """
            JSON.stringify({
                url: window.location.href,
                hasWelcome: document.querySelectorAll('.msg.bot').length,
                welcomeText: document.querySelector('.msg.bot') ? document.querySelector('.msg.bot').innerText : ''
            })
            """
            await ws.send(json.dumps({'id': 4, 'method': 'Runtime.evaluate', 'params': {'expression': eval_welcome, 'returnByValue': True}}))
            await asyncio.sleep(1)
            welcome_res = json.loads(results.get(4, {}).get('result', {}).get('result', {}).get('value', '{}'))
            print("CHAT URL:", welcome_res.get("url"))
            print("WELCOME MSGS COUNT:", welcome_res.get("hasWelcome"))
            
            # Send message: आलू में झुलसा रोग लगा है
            send_expr = """
            const input = document.getElementById('chatInput');
            input.value = 'आलू में झुलसा रोग लगा है';
            document.getElementById('chatForm').dispatchEvent(new Event('submit', { cancelable: true }));
            """
            await ws.send(json.dumps({'id': 5, 'method': 'Runtime.evaluate', 'params': {'expression': send_expr, 'returnByValue': True}}))
            # Wait for bot response
            await asyncio.sleep(2.5)
            
            eval_after_send = """
            JSON.stringify({
                msgCount: document.querySelectorAll('.msg').length,
                userMsg: document.querySelector('.msg.user') ? document.querySelector('.msg.user').innerText : '',
                hasBotReply: document.querySelectorAll('.msg.bot').length >= 2,
                lastBotReplySnippet: document.querySelectorAll('.msg.bot')[document.querySelectorAll('.msg.bot').length - 1].innerText.substring(0, 80)
            })
            """
            await ws.send(json.dumps({'id': 6, 'method': 'Runtime.evaluate', 'params': {'expression': eval_after_send, 'returnByValue': True}}))
            await asyncio.sleep(1)
            after_res = json.loads(results.get(6, {}).get('result', {}).get('result', {}).get('value', '{}'))
            print("TOTAL MSGS AFTER SEND:", after_res.get("msgCount"))
            print("HAS BOT REPLY:", after_res.get("hasBotReply"))
            print("LAST BOT REPLY HAS MANCOZEB/POTATO:", "आलू" in after_res.get("lastBotReplySnippet", ""))
            
            t.cancel()
    finally:
        chrome.kill()

asyncio.run(check())
