import asyncio
import os
import sys
import edge_tts

sys.stdout.reconfigure(encoding='utf-8')

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO_DIR = os.path.join(ROOT_DIR, "assets", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

ITEMS = [
    # Greet & Welcome
    ("dayal_ji_greeting.mp3", "राम राम किसान भाई! मैं दयाल जी बोल रहा हूँ।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_greeting.mp3", "नमस्ते किसान भाई-बहनों! मैं शांति दीदी बोल रही हूँ।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),
    ("dayal_ji_dashboard_welcome.mp3", "राम राम किसान भाई! मैं दयाल जी बोल रहा हूँ। आज की कृषि सलाह सुनें।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_dashboard_welcome.mp3", "नमस्ते किसान भाई! मैं शांति दीदी बोल रही हूँ। आज की कृषि सलाह सुनें।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),
    ("dayal_ji_chat_welcome.mp3", "नमस्ते किसान भाई! मैं आपका लाइव AI सलाहकार दयाल जी हूँ। अपनी किसी भी फसल, रोग, खाद या मंडी भाव के बारे में बेझिझक बोलिए।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_chat_welcome.mp3", "नमस्ते किसान भाई! मैं आपकी लाइव AI सलाहकार शांति दीदी हूँ। अपनी किसी भी फसल, रोग, खाद या मंडी भाव के बारे में बेझिझक बोलिए।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),
    ("dayal_ji_scan_prompt.mp3", "राम-राम! अपनी फसल की पत्ती या पशु के लक्षण को कैमरे के सामने लाएं।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_scan_prompt.mp3", "नमस्ते! पत्ती या पशु के लक्षण को फ्रेम में रखकर नीचे फोटो बटन दबाएं।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),

    # Language Switch Welcome
    ("dayal_ji_welcome_voice.mp3", "राम राम किसान भाई, एग्रो सेंस में आपका स्वागत है।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_welcome_voice.mp3", "नमस्ते किसान भाई, एग्रो सेंस में आपका स्वागत है।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),

    # Dashboard Summaries
    ("dayal_ji_dash_summary.mp3", "राम राम किसान भाई! मैं दयाल जी बोल रहा हूँ। आज तापमान 34 डिग्री है और मौसम में नमी बनी हुई है। खेतों की नियमित निगरानी करें।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_dash_summary.mp3", "नमस्ते किसान भाई! मैं शांति दीदी बोल रही हूँ। पटना में आज का तापमान 34 डिग्री है। मौसम में 30 प्रतिशत बारिश की संभावना है। धान के ब्लास्ट रोग की चेतावनी जारी की गई है। सावधान रहें।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),

    # Daily Field Advisories
    ("dayal_ji_daily_advisory.mp3", "दयाल जी का परामर्श: हवा की गति 12 km/h और आर्द्रता सामान्य है। गेहूं में पहली सिंचाई के बाद यूरिया 25 किलो प्रति एकड़ छिड़कें। तेज धूप के समय कीटनाशक छिड़काव से बचें।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_daily_advisory.mp3", "शांति दीदी का परामर्श: हवा की गति 12 km/h और आर्द्रता सामान्य है। गेहूं में पहली सिंचाई के बाद यूरिया 25 किलो प्रति एकड़ छिड़कें। तेज धूप के समय कीटनाशक छिड़काव से बचें।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),

    # Emergency Virus Advisory
    ("dayal_ji_emergency_virus.mp3", "किसान भाई, ICAR आपातकालीन चेतावनी: बिहार राज्य के पटना जिले व 52 गांवों में सफेद मक्खी के कारण टमाटर का पर्ण कुंचन वायरस अत्यंत तेजी से फैल रहा है। 240 एकड़ फसल प्रभावित है। पत्तियां मुड़ने और पौधे बौने होने से पहले तुरंत डायफेनथियूरॉन 1 ग्राम प्रति लीटर या एसीटामिप्रीड आधा ग्राम प्रति लीटर पानी में मिलाकर स्प्रे करें। साथ में 15 से 20 पीले चिपचिपे कार्ड लगाएं और रोगग्रस्त पौधों को उखाड़कर जमीन में दबा दें।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_emergency_virus.mp3", "किसान भाई, ICAR आपातकालीन चेतावनी: बिहार राज्य के पटना जिले व 52 गांवों में सफेद मक्खी के कारण टमाटर का पर्ण कुंचन वायरस अत्यंत तेजी से फैल रहा है। 240 एकड़ फसल प्रभावित है। पत्तियां मुड़ने और पौधे बौने होने से पहले तुरंत डायफेनथियूरॉन 1 ग्राम प्रति लीटर या एसीटामिप्रीड आधा ग्राम प्रति लीटर पानी में मिलाकर स्प्रे करें। साथ में 15 से 20 पीले चिपचिपे कार्ड लगाएं और रोगग्रस्त पौधों को उखाड़कर जमीन में दबा दें।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),

    # Topic Advisories
    ("dayal_ji_wheat_advice.mp3", "गेहूं की फसल में पीलापन दिखे तो पहली सिंचाई के बाद 25 किलो यूरिया व जिंक का संतुलित छिड़काव करें।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_wheat_advice.mp3", "गेहूं की फसल में पीलापन दिखे तो पहली सिंचाई के बाद 25 किलो यूरिया व जिंक का संतुलित छिड़काव करें।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),
    ("dayal_ji_potato_advice.mp3", "आलू की फसल में पछेती झुलसा से बचाव हेतु पत्तियों पर काले धब्बे दिखते ही मैंकोज़ेब का स्प्रे अवश्य करें।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_potato_advice.mp3", "आलू की फसल में पछेती झुलसा से बचाव हेतु पत्तियों पर काले धब्बे दिखते ही मैंकोज़ेब का स्प्रे अवश्य करें।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),
    ("dayal_ji_organic_advice.mp3", "जैविक खेती हेतु देसी गाय का गोबर व गोमूत्र मिलाकर बना जीवामृत पौधों को रोगमुक्त और बलशाली बनाता है।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_organic_advice.mp3", "जैविक खेती हेतु देसी गाय का गोबर व गोमूत्र मिलाकर बना जीवामृत पौधों को रोगमुक्त और बलशाली बनाता है।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),
    ("dayal_ji_market_advice.mp3", "मंडी में अपनी फसल ले जाने से पहले सफाई व ग्रेडिंग अवश्य करें, इससे आपको 15 से 20 प्रतिशत अधिक दाम मिलेगा।", "hi-IN-MadhurNeural", "-8Hz", "-4%"),
    ("shanti_didi_market_advice.mp3", "मंडी में अपनी फसल ले जाने से पहले सफाई व ग्रेडिंग अवश्य करें, इससे आपको 15 से 20 प्रतिशत अधिक दाम मिलेगा।", "hi-IN-SwaraNeural", "+2Hz", "+1%"),
]

async def generate_all():
    print("Generating studio audio assets...")
    for filename, text, voice, pitch, rate in ITEMS:
        out_path = os.path.join(AUDIO_DIR, filename)
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await comm.save(out_path)
            sz = os.path.getsize(out_path)
            print(f"  ✓ {filename}: {sz} bytes ({voice}, {pitch}, {rate})")
        except Exception as e:
            print(f"  ✗ {filename} failed: {e}")

if __name__ == "__main__":
    asyncio.run(generate_all())
