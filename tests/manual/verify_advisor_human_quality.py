# -*- coding: utf-8 -*-
import json
import urllib.request
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

test_queries = [
    {
        "name": "1. Emotional Frustration Complaint",
        "query": "The AI advisor is not giving the exact response I want. It should be like an expert. He is repeating the same answer.",
        "expected_cat": "emotional_repair",
        "must_contain": ["क्षमा", "रोबोट"]
    },
    {
        "name": "2. Emotional Grief / Crop Destruction",
        "query": "मेरी फसल पूरी तरह बर्बाद हो गई, सब खत्म हो गया",
        "expected_cat": "emotional_grief",
        "must_contain": ["14447", "अन्नदाता"]
    },
    {
        "name": "3. Crop Tillering (गेहूं में कल्ले)",
        "query": "गेहूं में कल्ले नहीं फूट रहे, क्या डालें?",
        "expected_cat": "crop_disease",
        "must_contain": ["ह्यूमिक एसिड", "19:19:19", "CRI"]
    },
    {
        "name": "4. Garlic Tip Burn (लहसुन की पत्तियां सूखना)",
        "query": "लहसुन की पत्तियां ऊपर से सूख रही हैं",
        "expected_cat": "crop_disease",
        "must_contain": ["थ्रिप्स", "फिप्रोनिल", "चिपको"]
    },
    {
        "name": "5. Animal Off-Feed (गाय चारा नहीं खा रही)",
        "query": "गाय चारा नहीं खा रही, जुगाली बंद है",
        "expected_cat": "livestock",
        "must_contain": ["हिमालयन बतीसा", "एनोरेक्सॉन"]
    },
    {
        "name": "6. Non-Colliding Generic Crop Query (Zero Bovine Ketosis False Positive)",
        "query": "फसल की अच्छी पैदावार कैसे लें?",
        "expected_not_contain": ["कीटोसिस", "Ketosis", "कीटोन"]
    }
]

print("=== STARTING AGROSENSE AI ADVISOR HUMAN QUALITY AUDIT ===")
all_passed = True

for t in test_queries:
    payload = json.dumps({
        "query": t["query"],
        "persona": "dayal_ji",
        "lang": "hi",
        "history": []
    }).encode('utf-8')

    req = urllib.request.Request("http://127.0.0.1:8080/api/ai/chat", data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            title = res_data.get("title", "")
            cat = res_data.get("category", "")
            md = res_data.get("solution_markdown", "")
            audio = res_data.get("audio_text", "")

            print(f"\n--- Testing: {t['name']} ---")
            print(f"Query: {t['query']}")
            print(f"Title: {title}")
            print(f"Category: {cat}")
            print(f"Audio snippet: {audio[:120]}...")

            # Validation
            if "expected_cat" in t and cat != t["expected_cat"]:
                print(f"FAILED: Expected category {t['expected_cat']}, got {cat}")
                all_passed = False
            
            for mc in t.get("must_contain", []):
                if mc not in md and mc not in audio and mc not in title:
                    print(f"FAILED: Did not contain '{mc}'")
                    all_passed = False
                else:
                    print(f"PASS: Verified '{mc}' present")

            for mnc in t.get("expected_not_contain", []):
                if mnc in md or mnc in audio or mnc in title:
                    print(f"FAILED: False positive detected, contains '{mnc}'")
                    all_passed = False
                else:
                    print(f"PASS: Verified '{mnc}' absent")

    except Exception as e:
        print(f"ERROR executing test {t['name']}: {e}")
        all_passed = False

if all_passed:
    print("\nSUCCESS: ALL ADVISOR HUMAN-QUALITY TESTS PASSED 100%!")
else:
    print("\nWARNING: Some tests failed, check logs above.")
