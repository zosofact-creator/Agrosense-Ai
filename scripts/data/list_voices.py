import asyncio
import os
import json
import urllib.request
import websockets
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

async def check_voices():
    CHROME_PATH = os.environ.get('CHROME_PATH', r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    PORT = 9232
    proc = subprocess.Popen([CHROME_PATH, '--headless=new', f'--remote-debugging-port={PORT}', '--disable-gpu', '--no-sandbox'])
    await asyncio.sleep(2)
    try:
        tabs = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json').read())
        ws_url = tabs[0]['webSocketDebuggerUrl']
        async with websockets.connect(ws_url) as ws:
            await ws.send(json.dumps({'id': 1, 'method': 'Runtime.evaluate', 'params': {'expression': 'new Promise(r => { let v = speechSynthesis.getVoices(); if (v.length) r(v.map(x => ({name: x.name, lang: x.lang}))); speechSynthesis.onvoiceschanged = () => r(speechSynthesis.getVoices().map(x => ({name: x.name, lang: x.lang}))); setTimeout(() => r(speechSynthesis.getVoices().map(x => ({name: x.name, lang: x.lang}))), 1500); })', 'awaitPromise': True, 'returnByValue': True}}))
            res = json.loads(await ws.recv())
            voices = res.get('result', {}).get('result', {}).get('value', [])
            print('Total voices available:', len(voices))
            for v in voices:
                print(f"  - Name: {v.get('name')} | Lang: {v.get('lang')}")
    finally:
        proc.kill()

asyncio.run(check_voices())
