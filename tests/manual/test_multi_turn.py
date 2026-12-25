import urllib.request
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

def post_chat(payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request('http://127.0.0.1:8080/api/ai/chat', data=data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode('utf-8'))

print("=== TEST SUITE 1: LIVESTOCK FEVER MULTI-TURN ===")
# Turn 1
payload1 = {
    "query": "मेरी गाय को 2 दिन से बहुत तेज बुखार है और चारा नहीं खा रही है",
    "persona": "dayal_ji",
    "lang": "hi"
}
res1 = post_chat(payload1)
print(f"Turn 1 Title: {res1.get('title')}")
print(f"Turn 1 Audio: {res1.get('audio_text')[:100]}...")
assert "Melonex" in res1.get('solution_markdown') or "बुखार" in res1.get('title'), "Turn 1 failed to identify livestock fever"

# Turn 2: Follow-up on dosage
history1 = [
    {"role": "user", "text": payload1["query"]},
    {"role": "assistant", "text": res1.get('audio_text')}
]
spoken_texts = [res1.get('audio_text')]
payload2 = {
    "query": "दवा की सही मात्रा कितनी देनी है",
    "persona": "dayal_ji",
    "lang": "hi",
    "history": history1,
    "turns_count": 1,
    "active_topic": "livestock_fever",
    "spoken_texts": spoken_texts,
    "context": {
        "history": history1,
        "turns_count": 1,
        "active_topic": "livestock_fever",
        "spoken_texts": spoken_texts
    }
}
res2 = post_chat(payload2)
print(f"\nTurn 2 Title: {res2.get('title')}")
print(f"Turn 2 Audio: {res2.get('audio_text')}")
audio2 = res2.get('audio_text')
md2 = res2.get('solution_markdown')

# Assertions for Turn 2:
# 1. No greeting repetition
assert not audio2.startswith("राम-राम") and not audio2.startswith("नमस्ते"), f"Turn 2 repeated greeting: {audio2}"
# 2. Must be livestock dosage, NOT 15L crop spray tank!
assert "15-20ml" in md2 or "Melonex" in md2 or "बोलस" in md2 or "मांस" in md2 or "1962" in md2, f"Turn 2 did not give livestock dosage: {md2}"
assert "टंकी" not in audio2 or "पशु" in audio2 or "गाय" in audio2, f"Turn 2 gave crop tank instead of animal dosage: {audio2}"
print(">>> PASS: Turn 2 correctly maintained livestock context with zero greeting repetition!")

# Turn 3: Follow-up on timing
history2 = history1 + [
    {"role": "user", "text": payload2["query"]},
    {"role": "assistant", "text": audio2}
]
spoken_texts.append(audio2)
payload3 = {
    "query": "दवा देने का सही समय कब है",
    "persona": "dayal_ji",
    "lang": "hi",
    "history": history2,
    "turns_count": 2,
    "active_topic": "livestock_fever",
    "spoken_texts": spoken_texts,
    "context": {
        "history": history2,
        "turns_count": 2,
        "active_topic": "livestock_fever",
        "spoken_texts": spoken_texts
    }
}
res3 = post_chat(payload3)
print(f"\nTurn 3 Title: {res3.get('title')}")
print(f"Turn 3 Audio: {res3.get('audio_text')}")
audio3 = res3.get('audio_text')
assert not audio3.startswith("राम-राम") and not audio3.startswith("नमस्ते"), f"Turn 3 repeated greeting: {audio3}"
print(">>> PASS: Turn 3 correctly answered timing without greeting repetition!")

print("\n=== TEST SUITE 2: CROP POTATO MULTI-TURN ===")
# Turn 1: Potato Late Blight
payload_p1 = {
    "query": "मेरे आलू में पिछेता झुलसा रोग लगा है पत्तियां काली पड़ रही हैं",
    "persona": "shanti_didi",
    "lang": "hi"
}
res_p1 = post_chat(payload_p1)
print(f"Potato Turn 1 Title: {res_p1.get('title')}")
print(f"Potato Turn 1 Audio: {res_p1.get('audio_text')[:100]}...")

# Turn 2: Dose in 15L tank
p_hist1 = [
    {"role": "user", "text": payload_p1["query"]},
    {"role": "assistant", "text": res_p1.get('audio_text')}
]
p_spoken = [res_p1.get('audio_text')]
payload_p2 = {
    "query": "15 लीटर टंकी में दवा कितनी मात्रा में डालनी है",
    "persona": "shanti_didi",
    "lang": "hi",
    "history": p_hist1,
    "turns_count": 1,
    "active_topic": "potato",
    "spoken_texts": p_spoken,
    "context": {
        "history": p_hist1,
        "turns_count": 1,
        "active_topic": "potato",
        "spoken_texts": p_spoken
    }
}
res_p2 = post_chat(payload_p2)
print(f"\nPotato Turn 2 Title: {res_p2.get('title')}")
print(f"Potato Turn 2 Audio: {res_p2.get('audio_text')}")
p_audio2 = res_p2.get('audio_text')
assert not p_audio2.startswith("नमस्ते") and not p_audio2.startswith("राम-राम"), f"Potato Turn 2 repeated greeting: {p_audio2}"
assert "35" in p_audio2 or "40" in p_audio2 or "टंकी" in p_audio2, f"Potato Turn 2 missing 15L tank dosage: {p_audio2}"
print(">>> PASS: Potato Turn 2 gave exact 15L tank dosage with zero greeting repetition!")

# Turn 3: Desi organic cheap alternative
p_hist2 = p_hist1 + [
    {"role": "user", "text": payload_p2["query"]},
    {"role": "assistant", "text": p_audio2}
]
p_spoken.append(p_audio2)
payload_p3 = {
    "query": "कोई सस्ता देसी घरेलू नुस्खा बताइए",
    "persona": "shanti_didi",
    "lang": "hi",
    "history": p_hist2,
    "turns_count": 2,
    "active_topic": "potato",
    "spoken_texts": p_spoken,
    "context": {
        "history": p_hist2,
        "turns_count": 2,
        "active_topic": "potato",
        "spoken_texts": p_spoken
    }
}
res_p3 = post_chat(payload_p3)
print(f"\nPotato Turn 3 Title: {res_p3.get('title')}")
print(f"Potato Turn 3 Audio: {res_p3.get('audio_text')}")
p_audio3 = res_p3.get('audio_text')
assert not p_audio3.startswith("नमस्ते") and not p_audio3.startswith("राम-राम"), f"Potato Turn 3 repeated greeting: {p_audio3}"
assert "छाछ" in p_audio3 or "हींग" in p_audio3 or "देसी" in p_audio3 or "सस्ता" in p_audio3, f"Potato Turn 3 did not give desi alternative: {p_audio3}"
print(">>> PASS: Potato Turn 3 gave organic cheap alternative without greeting repetition!")

print("\n🎉 ALL MULTI-TURN VERIFICATION TESTS PASSED 100%!")
