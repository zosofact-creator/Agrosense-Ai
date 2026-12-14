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

for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
    os.environ.pop(k, None)

sys.stdout.reconfigure(line_buffering=True, encoding="utf-8")

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SERVER_URL = "http://127.0.0.1:8080"
ARTIFACTS_DIR = r"C:\Users\bichu\.gemini\antigravity\brain\d696c2e0-0d1b-4c8b-8ac3-9973ae0fc698"
PORT = 9244


async def run_all():
    user_data = tempfile.mkdtemp(prefix="agro_voice_verify_")
    chrome_proc = subprocess.Popen(
        [
            CHROME_PATH,
            "--headless=new",
            f"--remote-debugging-port={PORT}",
            f"--user-data-dir={user_data}",
            "--window-size=430,920",
            "--disable-gpu",
            "--disable-extensions",
            "--autoplay-policy=no-user-gesture-required",
            "--no-sandbox",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        ws_url = None
        for _ in range(40):
            try:
                tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json").read().decode())
                page_tabs = [t for t in tabs if t.get("type") == "page"]
                if page_tabs:
                    ws_url = page_tabs[0]["webSocketDebuggerUrl"]
                    break
            except Exception:
                pass
            await asyncio.sleep(0.25)

        if not ws_url:
            raise RuntimeError("Failed to connect to headless Chrome CDP")

        async with websockets.connect(ws_url, max_size=50 * 1024 * 1024, proxy=None) as ws:
            msg_id = 0
            pending = {}
            console_errors = []
            network_errors = []
            is_simulating_offline = False

            async def listen():
                try:
                    async for raw in ws:
                        msg = json.loads(raw)
                        mid = msg.get("id")
                        if mid in pending:
                            pending[mid].set_result(msg.get("result", {}))
                            continue
                        method = msg.get("method")
                        params = msg.get("params", {})
                        if method == "Runtime.exceptionThrown":
                            exc = params.get("exceptionDetails", {})
                            console_errors.append(f"EXCEPTION: {exc.get('text')} {exc.get('exception', {}).get('description', '')}")
                        elif method == "Log.entryAdded":
                            entry = params.get("entry", {})
                            if entry.get("level") == "error":
                                txt = entry.get("text", "")
                                u = entry.get("url", "")
                                if "favicon.ico" in txt:
                                    continue
                                if is_simulating_offline and "ERR_INTERNET_DISCONNECTED" in txt:
                                    print(f"  [Expected during simulated offline]: {txt} ({u})")
                                    continue
                                console_errors.append(f"LOG_ERROR: {txt} ({u})")
                        elif method == "Network.responseReceived":
                            resp = params.get("response", {})
                            url = resp.get("url", "")
                            st = resp.get("status", 200)
                            if st >= 400 and "127.0.0.1:8080" in url and "favicon.ico" not in url:
                                network_errors.append(f"HTTP {st} -> {url}")
                except Exception:
                    pass

            asyncio.create_task(listen())

            async def send(method, params=None):
                nonlocal msg_id
                msg_id += 1
                mid = msg_id
                fut = asyncio.get_event_loop().create_future()
                pending[mid] = fut
                await ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
                return await asyncio.wait_for(fut, timeout=20.0)

            async def eval_js(expr):
                res = await send(
                    "Runtime.evaluate",
                    {"expression": expr, "returnByValue": True, "awaitPromise": True},
                )
                if "exceptionDetails" in res:
                    raise RuntimeError(f"JS Eval exception: {res['exceptionDetails']}")
                return res.get("result", {}).get("value")

            async def screenshot(filename):
                res = await send("Page.captureScreenshot", {"format": "png"})
                out_path = os.path.join(ARTIFACTS_DIR, filename)
                with open(out_path, "wb") as f:
                    f.write(base64.b64decode(res.get("data", "")))
                return out_path

            await send("Page.enable")
            await send("Runtime.enable")
            await send("Log.enable")
            await send("Network.enable")

            print("=== [1/5] Loading pages/expert.html (Default Doorstep Doctors) ===")
            await send("Page.navigate", {"url": f"{SERVER_URL}/pages/expert.html"})
            await asyncio.sleep(2.5)

            # Check splitIntoSentences numeric preservation!
            split_test = await eval_js(
                "window.AgroVoice.splitIntoSentences('🌾 15 लीटर टंकी में 35 ग्राम दवा और 19:19:19 डालें। ICAR हेल्पलाइन 1962 पर कॉल करें।')"
            )
            print("splitIntoSentences output:", split_test)
            joined_split = " ".join(split_test)
            assert "15" in joined_split and "35" in joined_split and "1962" in joined_split and "ICAR" in joined_split, (
                f"Numeric/uppercase corruption detected in splitIntoSentences: {split_test}"
            )
            print("PASS: Numbers (15, 35, 1962) & uppercase abbreviations (ICAR) 100% preserved!")

            # Click Doorstep Doctor 📞 on Dr. Sunita Verma (female vet) -> verifies in-app voice call opens cleanly!
            print("\n=== [2/5] Calling Doorstep Doctor (डॉ. सुनीता वर्मा - Female Vet) ===")
            await eval_js(
                "document.querySelector('.btn-doc-call[data-doctor-id=\"doc_sunita_verma\"]')?.click()"
            )
            await asyncio.sleep(2.4)
            call_state_sunita = await eval_js(
                """(() => ({
                    active: document.getElementById('expertCallModal')?.classList.contains('active'),
                    name: document.getElementById('callModalPersonaName')?.textContent,
                    role: document.getElementById('callModalPersonaRole')?.textContent,
                    status: document.getElementById('callStatusLabel')?.textContent,
                    transcript: document.getElementById('callTranscriptBox')?.innerText,
                    isSpeaking: window.AgroVoice.isSpeaking(),
                    isCallSpeaking: window.isCallSpeakingState(),
                    micPausedDuringSpeech: window.getCallRecognitionPausedByTTS()
                }))()"""
            )
            print("Sunita Verma Call State:", call_state_sunita)
            assert call_state_sunita["active"] is True
            assert "सुनीता वर्मा" in call_state_sunita["name"]
            assert "पशु चिकित्सा" in call_state_sunita["role"]
            assert "आपने" not in call_state_sunita["transcript"]
            assert call_state_sunita["isSpeaking"] is True
            assert call_state_sunita["micPausedDuringSpeech"] is True

            # Verify Anti-Noise & Echo Filters strictly block background noise & echo bleeds
            noise_echo_check = await eval_js(
                """(() => ({
                    rejectFiller: window.isValidHumanUtterance('आ', false, 0.2),
                    rejectLowConf: window.isValidHumanUtterance('हाँ भाई', true, 0.25),
                    rejectShortInterim: window.isValidHumanUtterance('नमस्ते', false, 0.8),
                    acceptRealSpeech: window.isValidHumanUtterance('गाय चारा नहीं खा रही', true, 0.88),
                    catchEcho: window.matchesRecentExpertEcho('आपके पशु या गाय-भैंस में क्या तकलीफ है')
                }))()"""
            )
            print("Anti-Noise & Echo Gate Check:", noise_echo_check)
            assert noise_echo_check["rejectFiller"] is False
            assert noise_echo_check["rejectLowConf"] is False
            assert noise_echo_check["rejectShortInterim"] is False
            assert noise_echo_check["acceptRealSpeech"] is True
            assert noise_echo_check["catchEcho"] is True

            # Test Speaker Mute toggle
            await eval_js("document.getElementById('btnCallToggleSpeaker')?.click()")
            await asyncio.sleep(0.3)
            muted_state = await eval_js(
                "({ muted: window.AgroVoice.isMuted(), icon: document.getElementById('callSpeakerIcon')?.textContent })"
            )
            print("Speaker Mute State:", muted_state)
            assert muted_state["muted"] is True and muted_state["icon"] == "🔇"
            await eval_js("document.getElementById('btnCallToggleSpeaker')?.click()")

            # Test Interrupt (Barge-In) & verify stopSpeaking actually stops audio!
            await eval_js("document.getElementById('btnCallInterrupt')?.click()")
            await asyncio.sleep(0.3)
            after_interrupt = await eval_js(
                "({ speaking: window.AgroVoice.isSpeaking(), callSpeaking: window.isCallSpeakingState() })"
            )
            print("After Interrupt State:", after_interrupt)
            assert after_interrupt["speaking"] is False and after_interrupt["callSpeaking"] is False

            # Simulate Farmer question in live doctor call!
            print("\n=== [3/5] Asking Live Medical Question to Dr. Sunita Verma ===")
            await eval_js("window.simulateFarmerCallQuery('गाय चारा नहीं खा रही और जुगाली बंद है')")
            await asyncio.sleep(2.2)
            call_reply = await eval_js(
                """(() => ({
                    transcript: document.getElementById('callTranscriptBox')?.innerText,
                    speaking: window.AgroVoice.isSpeaking(),
                    callSpeaking: window.isCallSpeakingState()
                }))()"""
            )
            print("Call Transcript after Farmer query:\n", call_reply["transcript"])
            assert "बतीसा" in call_reply["transcript"] or "एनोरेक्सॉन" in call_reply["transcript"]
            assert call_reply["speaking"] is True

            await screenshot("expert_doctor_call_fixed_verified.png")

            # Test End Call completely stops speech!
            await eval_js("document.getElementById('btnCallEnd')?.click()")
            await asyncio.sleep(0.4)
            after_end = await eval_js(
                "({ modalActive: document.getElementById('expertCallModal')?.classList.contains('active'), speaking: window.AgroVoice.isSpeaking(), callSpeaking: window.isCallSpeakingState() })"
            )
            print("After End Call State:", after_end)
            assert after_end["modalActive"] is False and after_end["speaking"] is False and after_end["callSpeaking"] is False

            # Switch to Online Hotline mode and test QuickCall on Dr. Alok Kumar + Dayal Ji Hotline!
            print("\n=== [4/5] Testing Online Hotline & National Panel (Dr. Alok Kumar + Dayal Ji) ===")
            await eval_js("document.getElementById('btnModeVoiceConsult')?.click()")
            await asyncio.sleep(0.5)
            await eval_js("document.querySelector('.btnQuickCall[data-expert=\"Dr. Alok Kumar\"]')?.click()")
            await asyncio.sleep(2.2)
            alok_state = await eval_js(
                """(() => ({
                    name: document.getElementById('callModalPersonaName')?.textContent,
                    transcript: document.getElementById('callTranscriptBox')?.innerText,
                    speaking: window.AgroVoice.isSpeaking()
                }))()"""
            )
            print("Dr. Alok Kumar Call State:", alok_state)
            assert "आलोक कुमार" in alok_state["name"]
            assert "आपने" not in alok_state["transcript"]
            assert alok_state["speaking"] is True
            await eval_js("document.getElementById('btnCallEnd')?.click()")
            await asyncio.sleep(0.4)

            # Mid-call dynamic language auto-switching across hi -> en -> mr -> bho -> mai -> hi
            print("\n=== [4B/5] Testing Dynamic Mid-Call Language Auto-Switching (Dayal Ji) ===")
            await eval_js("document.getElementById('btnPersonaDayal')?.click(); document.getElementById('btnLaunchExpertCall')?.click();")
            await asyncio.sleep(2.1)

            for query_txt, exp_lang, must_substr in [
                ("What should I spray for yellow rust in wheat?", "en", "Propiconazole"),
                ("माझ्या गव्हावर तांबेरा आला आहे, कोणती फवारणी करू?", "mr", "फवारणी"),
                ("हमरा आलू में पियरपन आ गइल बा, कवन दवाई छिड़कीं?", "bho", "बा"),
                ("हमर गेहूँ मे पियरका रोग लागल अछि, कतेक दवाई देब?", "mai", "अछि"),
                ("अब हिंदी में बताओ", "hi", "हिन्दी"),
            ]:
                await eval_js(f"window.simulateFarmerCallQuery({json.dumps(query_txt)})")
                await asyncio.sleep(1.6)
                turn_state = await eval_js(
                    """(() => ({
                        lang: window.getActiveCallLanguage(),
                        badge: document.getElementById('callLangText')?.textContent,
                        speaking: window.AgroVoice.isSpeaking(),
                        lastMsg: Array.from(document.querySelectorAll('#callTranscriptBox .call-msg-bubble.expert')).pop()?.innerText
                    }))()"""
                )
                print(f"  [Call Auto-Switch -> {exp_lang}] badge={turn_state['badge']} speaking={turn_state['speaking']} snippet={turn_state['lastMsg'][:90]!r}")
                assert turn_state["lang"] == exp_lang, f"Expected call lang {exp_lang}, got {turn_state}"
                assert must_substr in (turn_state["lastMsg"] or "") or must_substr.lower() in (turn_state["lastMsg"] or "").lower(), (
                    f"Expected {must_substr!r} in {turn_state['lastMsg']}"
                )
                assert turn_state["speaking"] is True
            await eval_js("document.getElementById('btnCallEnd')?.click()")
            await asyncio.sleep(0.4)

            # Test Offline Cached Studio Audio Playback (simulate network offline)
            print("\n=== [5/5] Testing OFFLINE Voice Playback on expert.html & chat.html ===")
            is_simulating_offline = True
            await send(
                "Network.emulateNetworkConditions",
                {"offline": True, "latency": 0, "downloadThroughput": 0, "uploadThroughput": 0},
            )
            await asyncio.sleep(0.5)
            await eval_js("document.getElementById('btnPersonaDayal')?.click(); document.getElementById('btnLaunchExpertCall')?.click();")
            await asyncio.sleep(2.4)
            offline_call = await eval_js(
                """(() => ({
                    active: document.getElementById('expertCallModal')?.classList.contains('active'),
                    name: document.getElementById('callModalPersonaName')?.textContent,
                    transcript: document.getElementById('callTranscriptBox')?.innerText,
                    speaking: window.AgroVoice.isSpeaking()
                }))()"""
            )
            print("Offline Dayal Ji Hotline State:", offline_call)
            assert offline_call["active"] is True and offline_call["speaking"] is True
            await eval_js("document.getElementById('btnCallEnd')?.click()")

            # Restore network and verify chat.html too
            await send(
                "Network.emulateNetworkConditions",
                {"offline": False, "latency": 0, "downloadThroughput": -1, "uploadThroughput": -1},
            )
            is_simulating_offline = False
            await send("Page.navigate", {"url": f"{SERVER_URL}/pages/chat.html"})
            await asyncio.sleep(2.2)
            await eval_js("window.setActivePersona('dayal_ji'); window.handleSend('गेहूं में कल्ले नहीं निकल रहे, क्या डालें?', false);")
            await asyncio.sleep(2.5)
            chat_state = await eval_js(
                """(() => ({
                    speaking: window.AgroVoice.isSpeaking(),
                    subtitle: document.getElementById('chatAvatarSpeechSubtitle')?.textContent,
                    lastBot: Array.from(document.querySelectorAll('#chatArea .msg.bot:not(.analysis-indicator-card)')).pop()?.innerText.slice(0, 180)
                }))()"""
            )
            print("Chat Dayal Ji State:", chat_state)
            assert chat_state["speaking"] is True
            assert "NaN" not in (chat_state["subtitle"] or "")
            await screenshot("chat_voice_fixed_verified.png")

            # Verify follow-up on chat does NOT parrot the same response
            await eval_js("window.handleSend('गेहूं में कल्ले कैसे बढ़ाएं', false);")
            await asyncio.sleep(2.2)
            chat_turns = await eval_js(
                "Array.from(document.querySelectorAll('#chatArea .msg.bot:not(.analysis-indicator-card)')).slice(-2).map(n => n.innerText.slice(0, 120))"
            )
            print("Chat Multi-Turn Anti-Repeat Check:", chat_turns)
            assert len(chat_turns) == 2 and chat_turns[0] != chat_turns[1], "Chat repeated identical response on follow-up!"

            # Verify Shanti Didi mid-chat dynamic language auto-switching across en -> mr -> bho -> hi
            print("\n=== [6/6] Testing Shanti Didi Dynamic Mid-Chat Auto-Switching ===")
            await eval_js("window.setActivePersona('shanti_didi');")
            await asyncio.sleep(0.4)
            for chat_q, c_lang, c_sub in [
                ("My potato crop has late blight, what should I spray?", "en", "Late Blight"),
                ("माझ्या बटाट्यावर करपा रोग आला आहे, उपाय सांगा", "mr", "फवारणी"),
                ("हमरा टमाटर में कीड़ा लागल बा, का छिड़कीं?", "bho", "छिड़कीं"),
                ("अब सरल हिंदी में खाद की जानकारी दो", "hi", "खाद"),
            ]:
                await eval_js(f"window.handleSend({json.dumps(chat_q)}, false);")
                await asyncio.sleep(2.1)
                cs = await eval_js(
                    """(() => ({
                        lang: window.getActiveChatLanguage(),
                        speaking: window.AgroVoice.isSpeaking(),
                        lastBot: Array.from(document.querySelectorAll('#chatArea .msg.bot:not(.analysis-indicator-card)')).pop()?.innerText || ''
                    }))()"""
                )
                print(f"  [Chat Auto-Switch Shanti Didi -> {c_lang}] lang={cs['lang']} speaking={cs['speaking']} reply={cs['lastBot'].splitlines()[-1][:80]!r}")
                assert cs["lang"] == c_lang, f"Expected chat lang {c_lang}, got {cs}"
                assert cs["speaking"] is True
                assert c_sub.lower() in (cs["lastBot"] or "").lower(), f"Expected {c_sub!r} in {cs['lastBot']}"

            print("\nConsole Errors:", console_errors)
            print("HTTP >= 400 Network Errors:", network_errors)
            assert len(console_errors) == 0, f"Unexpected console errors: {console_errors}"
            assert len(network_errors) == 0, f"Unexpected HTTP errors: {network_errors}"

            print("\nALL EXPERT DOCTOR & VOICE PIPELINE VERIFICATIONS PASSED 100%!")
    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=3)
        except Exception:
            chrome_proc.kill()


if __name__ == "__main__":
    asyncio.run(run_all())
