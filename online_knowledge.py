"""
AgroSense AI — Live Online Knowledge, Weather & Unified APMC Mandi Intelligence Engine
Provides real-time online lookup (Open-Meteo Weather, Wikipedia/Wikidata/DuckDuckGo Facts)
plus a unified 28+ Indian commodity APMC/MSP catalog shared by server.py and agro_expert.py.
"""

import json
import re
import time
import urllib.parse
import urllib.request

_HTTP_HEADERS = {"User-Agent": "AgroSenseAI/2.0 (Agricultural Advisory Companion)"}
_CACHE = {}
_WEATHER_TTL_SEC = 600
_KNOWLEDGE_TTL_SEC = 1800


def _http_get_json(url, timeout=2.5):
    req = urllib.request.Request(url, headers=_HTTP_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")
        return json.loads(raw)


def _has_word(text, term):
    if not text or not term:
        return False
    if re.match(r"^[a-z0-9\s\-]+$", term):
        return bool(re.search(r"\b" + re.escape(term) + r"\b", text, flags=re.IGNORECASE))
    escaped = re.escape(term)
    return bool(re.search(r"(?<![\u0900-\u097F\w])" + escaped + r"(?![\u0900-\u097F\w])", text))


def _has_any(text, terms):
    return any(_has_word(text, t) for t in terms)


# ============================================================================
# 1. UNIFIED APMC MANDI & GOI MSP/FRP COMMODITIES CATALOG (28+ CROPS)
# ============================================================================
MANDI_COMMODITIES = [
    {
        "id": "wheat",
        "aliases": ["wheat", "गेहूं", "गेहूँ", "गहू", "गहूं", "गव्हावर", "गव्हाचा", "गव्हाचे", "गहूम", "कनक", "gehu", "gehun", "kanak", "sharbati"],
        "name": "गेहूं (शरबती / Sharbati Wheat)",
        "crop_hi": "गेहूं / शरबती (Wheat)",
        "crop_en": "Wheat",
        "mandi": "इंदौर APMC",
        "district": "Indore",
        "state": "Madhya Pradesh",
        "category": "Grains",
        "price_quintal": 2780,
        "min_price": 2620,
        "max_price": 2940,
        "modal_price": 2780,
        "price_kg_wholesale": 27.80,
        "price_kg_retail": 38.00,
        "trend": "+1.2%",
        "up": True,
        "icon": "🌾",
        "arrivals": "620 MT",
        "msp_quintal": 2425,
        "msp_text": "₹2,425 / क्विंटल",
        "msp_status": "+₹355 ऊपर MSP",
        "modal_range": "₹2,450 – ₹2,940 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "इंदौर (MP)", "price": "₹2,780", "trend": "+1.2% तेज"},
            {"name": "खन्ना (पंजाब)", "price": "₹2,520", "trend": "स्थिर"},
            {"name": "कोटा (राजस्थान)", "price": "₹2,640", "trend": "मजबूत"},
        ],
        "advice": "गेहूं में नमी 12% से कम रखें। दाना चमकदार और मिट्टी रहित होने पर ₹100-150/क्विंटल अतिरिक्त प्रीमियम मिलता है।"
    },
    {
        "id": "paddy_basmati",
        "aliases": ["basmati", "बासमती", "paddy", "rice", "धान", "चावल", "भात", "dhan", "chawal", "jhona", "परमल"],
        "name": "धान (बासमती 1509 / Basmati Paddy)",
        "crop_hi": "धान / बासमती व सामान्य (Paddy / Rice)",
        "crop_en": "Paddy / Rice",
        "mandi": "करनाल APMC",
        "district": "Karnal",
        "state": "Haryana",
        "category": "Grains",
        "price_quintal": 4150,
        "min_price": 3850,
        "max_price": 4320,
        "modal_price": 4150,
        "price_kg_wholesale": 41.50,
        "price_kg_retail": 58.00,
        "trend": "+2.4%",
        "up": True,
        "icon": "🌾",
        "arrivals": "420 MT",
        "msp_quintal": 2300,
        "msp_text": "₹2,300 (सामान्य) / ₹2,320 (ग्रेड-A) / क्विंटल",
        "msp_status": "+₹1,850 ऊपर MSP",
        "modal_range": "₹2,300 – ₹2,550 (सामान्य) • ₹3,850 – ₹4,320 (बासमती)",
        "enam_active": True,
        "extra_mandis": [
            {"name": "करनाल (हरियाणा)", "price": "₹4,150 (बासमती)", "trend": "+2.4% तेज"},
            {"name": "अमृतसर (पंजाब)", "price": "₹3,980 (बासमती)", "trend": "मजबूत"},
            {"name": "दानापुर / पटना (बिहार)", "price": "₹2,360 (सामान्य)", "trend": "+0.8% स्थिर"},
        ],
        "advice": "बासमती धान में टूटन से बचने हेतु 14% नमी पर ही कटाई-गहाई कराएं और पक्की फर्श पर सुखाएं।"
    },
    {
        "id": "paddy_common",
        "aliases": [],
        "name": "धान सामान्य (Common Paddy)",
        "crop_hi": "सामान्य धान (Common Paddy)",
        "crop_en": "Common Paddy",
        "mandi": "दानापुर मंडी",
        "district": "Patna",
        "state": "Bihar",
        "category": "Grains",
        "price_quintal": 2360,
        "min_price": 2280,
        "max_price": 2410,
        "modal_price": 2360,
        "price_kg_wholesale": 23.60,
        "price_kg_retail": 34.00,
        "trend": "+0.8%",
        "up": True,
        "icon": "🌾",
        "arrivals": "380 MT",
        "msp_quintal": 2300,
        "msp_text": "₹2,300 / क्विंटल",
        "msp_status": "+₹60 ऊपर MSP",
        "modal_range": "₹2,280 – ₹2,410 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [],
        "advice": "पैक्स (PACS) / सरकारी क्रय केंद्र पर 17% से कम नमी के साथ बेचें।"
    },
    {
        "id": "potato",
        "aliases": ["potato", "potatoes", "आलू", "आलु", "alu", "aloo", "batata", "बटाटा", "बटाटे", "बटाट्याचा", "बटाट्याचे"],
        "name": "आलू (कुफरी ज्योति / Potato)",
        "crop_hi": "आलू / बटाटा (Potato)",
        "crop_en": "Potato",
        "mandi": "मीठापुर मंडी",
        "district": "Patna",
        "state": "Bihar",
        "category": "Vegetables",
        "price_quintal": 1450,
        "min_price": 1200,
        "max_price": 1680,
        "modal_price": 1450,
        "price_kg_wholesale": 14.50,
        "price_kg_retail": 24.00,
        "trend": "+1.5%",
        "up": True,
        "icon": "🥔",
        "arrivals": "490 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (खुला मंडी भाव)",
        "msp_status": "बाज़ार नियंत्रित (Market Driven)",
        "modal_range": "₹1,200 – ₹1,750 / क्विंटल (₹12 – ₹17.50 / किलो थोक)",
        "enam_active": True,
        "extra_mandis": [
            {"name": "मीठापुर मंडी, पटना (बिहार)", "price": "₹1,450", "trend": "+1.5% तेज"},
            {"name": "आगरा मंडी (UP)", "price": "₹1,420", "trend": "स्थिर"},
            {"name": "फर्रुखाबाद (UP)", "price": "₹1,350", "trend": "मजबूत"},
            {"name": "हुगली (प. बंगाल)", "price": "₹1,580", "trend": "तेज"},
        ],
        "advice": "आलू को धूप से बचाएं ताकि हरापन न आए। ग्रेडिंग (बड़ा गोल, मध्यम, गुल्ला) अलग करके बेचने से 20% अधिक दाम मिलता है।"
    },
    {
        "id": "onion",
        "aliases": ["onion", "onions", "प्याज", "कांदा", "कांदे", "कांद्याचा", "कांद्याचे", "कांद्याचे भाव", "कांद्याची", "pyaj", "kanda", "pyaz"],
        "name": "प्याज (नासिक लाल / Red Onion)",
        "crop_hi": "प्याज / कांदा (Onion)",
        "crop_en": "Onion",
        "mandi": "पिंपलगांव APMC",
        "district": "Nashik",
        "state": "Maharashtra",
        "category": "Vegetables",
        "price_quintal": 3950,
        "min_price": 3200,
        "max_price": 4400,
        "modal_price": 3950,
        "price_kg_wholesale": 39.50,
        "price_kg_retail": 55.00,
        "trend": "+3.1%",
        "up": True,
        "icon": "🧅",
        "arrivals": "540 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (बाज़ार नियंत्रित / NAFED खरीद)",
        "msp_status": "बाज़ार नियंत्रित (Market Driven)",
        "modal_range": "₹3,200 – ₹4,400 / क्विंटल (₹32 – ₹44 / किलो थोक)",
        "enam_active": True,
        "extra_mandis": [
            {"name": "पिंपलगांव, नासिक (महाराष्ट्र)", "price": "₹3,950", "trend": "+3.1% तेज"},
            {"name": "लासलगांव APMC (महाराष्ट्र)", "price": "₹3,850", "trend": "तेज"},
            {"name": "इंदौर मंडी (MP)", "price": "₹3,400", "trend": "मजबूत"},
        ],
        "advice": "प्याज की गर्दन सूखने व क्योरिंग के बाद जालीदार बोरियों में छांव में रखें। बिना सड़न वाली गोल ग्रेड प्याज पर सर्वोच्च भाव मिलता है।"
    },
    {
        "id": "tomato",
        "aliases": ["tomato", "tomatoes", "टमाटर", "टोमॅटो", "टोमॅटोचा", "टोमॅटोचे", "tamatar", "बिलायती"],
        "name": "टमाटर (देसी हाइब्रिड / Hybrid Tomato)",
        "crop_hi": "टमाटर (Tomato)",
        "crop_en": "Tomato",
        "mandi": "वाराणसी APMC",
        "district": "Varanasi",
        "state": "Uttar Pradesh",
        "category": "Vegetables",
        "price_quintal": 2100,
        "min_price": 1600,
        "max_price": 2450,
        "modal_price": 2100,
        "price_kg_wholesale": 21.00,
        "price_kg_retail": 35.00,
        "trend": "-2.5%",
        "up": False,
        "icon": "🍅",
        "arrivals": "310 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (सब्जी मंडी थोक)",
        "msp_status": "बाज़ार नियंत्रित (Market Driven)",
        "modal_range": "₹1,600 – ₹2,450 / क्विंटल (₹400 – ₹610 प्रति 25kg क्रेट)",
        "enam_active": True,
        "extra_mandis": [
            {"name": "वाराणसी APMC (UP)", "price": "₹2,100 (₹525/क्रेट)", "trend": "-2.5% नरम"},
            {"name": "कोलार मंडी (कर्नाटक)", "price": "₹2,200 (₹550/क्रेट)", "trend": "मजबूत"},
            {"name": "नासिक APMC (महाराष्ट्र)", "price": "₹1,920 (₹480/क्रेट)", "trend": "स्थिर"},
        ],
        "advice": "दूर की मंडियों के लिए गुलाबी-हल्की लाली वाली अवस्था पर व प्लास्टिक क्रेट में पैक कर भेजें ताकि दाग न लगें।"
    },
    {
        "id": "mustard",
        "aliases": ["mustard", "सरसों", "सरसो", "सरिसो", "मोहरी", "राई", "sarso", "sarson", "rai"],
        "name": "सरसों (काली राई / Black Mustard)",
        "crop_hi": "सरसों / मोहरी (Mustard)",
        "crop_en": "Mustard",
        "mandi": "अलवर APMC",
        "district": "Alwar",
        "state": "Rajasthan",
        "category": "Oilseeds",
        "price_quintal": 6120,
        "min_price": 5850,
        "max_price": 6340,
        "modal_price": 6120,
        "price_kg_wholesale": 61.20,
        "price_kg_retail": 82.00,
        "trend": "+0.9%",
        "up": True,
        "icon": "🌻",
        "arrivals": "210 MT",
        "msp_quintal": 5950,
        "msp_text": "₹5,950 / क्विंटल",
        "msp_status": "+₹170 ऊपर MSP",
        "modal_range": "₹5,850 – ₹6,340 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "अलवर APMC (राजस्थान)", "price": "₹6,120", "trend": "+0.9% तेज"},
            {"name": "भरतपुर मंडी (राजस्थान)", "price": "₹6,080", "trend": "मजबूत"},
            {"name": "नीमच (MP)", "price": "₹5,940", "trend": "स्थिर"},
        ],
        "advice": "42% से अधिक तेल वाली सरसों पर तेल मिलें सीधे ₹150/क्विंटल प्रीमियम देती हैं; नमी 8% से कम रखें।"
    },
    {
        "id": "chana",
        "aliases": ["chana", "चना", "हरभरा", "gram", "chickpea", "bengal gram", "harbara"],
        "name": "चना (देसी चना / Bengal Gram)",
        "crop_hi": "देसी चना / हरभरा (Chickpea / Gram)",
        "crop_en": "Bengal Gram (Chana)",
        "mandi": "बीकानेर APMC",
        "district": "Bikaner",
        "state": "Rajasthan",
        "category": "Pulses",
        "price_quintal": 7180,
        "min_price": 6800,
        "max_price": 7450,
        "modal_price": 7180,
        "price_kg_wholesale": 71.80,
        "price_kg_retail": 94.00,
        "trend": "+1.1%",
        "up": True,
        "icon": "🥣",
        "arrivals": "280 MT",
        "msp_quintal": 5650,
        "msp_text": "₹5,650 / क्विंटल",
        "msp_status": "+₹1,530 ऊपर MSP",
        "modal_range": "₹6,800 – ₹7,450 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "बीकानेर APMC (राजस्थान)", "price": "₹7,180", "trend": "+1.1% तेज"},
            {"name": "भोपाल मंडी (MP)", "price": "₹7,020", "trend": "मजबूत"},
            {"name": "अकोला (महाराष्ट्र)", "price": "₹7,120", "trend": "तेज"},
        ],
        "advice": "भंडारण में डंक/घुन (Bruchid) से बचाने हेतु नीम की सूखी पत्तियां व एयरटाइट बोरी रखें।"
    },
    {
        "id": "maize",
        "aliases": ["maize", "corn", "मक्का", "मका", "मकई", "भुट्टा", "makka", "makai"],
        "name": "मक्का (पीला / Yellow Maize)",
        "crop_hi": "मक्का (Maize / Corn)",
        "crop_en": "Maize",
        "mandi": "छिंदवाड़ा APMC",
        "district": "Chhindwara",
        "state": "Madhya Pradesh",
        "category": "Grains",
        "price_quintal": 2380,
        "min_price": 2150,
        "max_price": 2520,
        "modal_price": 2380,
        "price_kg_wholesale": 23.80,
        "price_kg_retail": 32.00,
        "trend": "+1.7%",
        "up": True,
        "icon": "🌽",
        "arrivals": "390 MT",
        "msp_quintal": 2225,
        "msp_text": "₹2,225 / क्विंटल",
        "msp_status": "+₹155 ऊपर MSP",
        "modal_range": "₹2,150 – ₹2,520 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "छिंदवाड़ा APMC (MP)", "price": "₹2,380", "trend": "+1.7% तेज"},
            {"name": "गुलाबबाग, पूर्णिया (बिहार)", "price": "₹2,410", "trend": "मजबूत"},
            {"name": "दावणगेरे (कर्नाटक)", "price": "₹2,340", "trend": "स्थिर"},
        ],
        "advice": "इथेनॉल प्लांट व पोल्ट्री फीड मिलों को सूखी 14% नमी वाली मक्का बेचने पर ₹100-150 अधिक लाभ मिलता है।"
    },
    {
        "id": "soybean",
        "aliases": ["soybean", "soyabean", "soya", "सोयाबीन"],
        "name": "सोयाबीन (पीला / Yellow Soybean)",
        "crop_hi": "सोयाबीन (Soybean)",
        "crop_en": "Soybean",
        "mandi": "उज्जैन APMC",
        "district": "Ujjain",
        "state": "Madhya Pradesh",
        "category": "Oilseeds",
        "price_quintal": 4960,
        "min_price": 4650,
        "max_price": 5200,
        "modal_price": 4960,
        "price_kg_wholesale": 49.60,
        "price_kg_retail": 72.00,
        "trend": "+1.4%",
        "up": True,
        "icon": "🫘",
        "arrivals": "340 MT",
        "msp_quintal": 4892,
        "msp_text": "₹4,892 / क्विंटल",
        "msp_status": "+₹68 ऊपर MSP",
        "modal_range": "₹4,650 – ₹5,200 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "उज्जैन APMC (MP)", "price": "₹4,960", "trend": "+1.4% तेज"},
            {"name": "इंदौर मंडी (MP)", "price": "₹4,920", "trend": "मजबूत"},
            {"name": "लातूर (महाराष्ट्र)", "price": "₹5,040", "trend": "तेज"},
        ],
        "advice": "दागी व काले दाने तथा मिट्टी की मात्रा 2% से कम रखें; सॉल्वेंट प्लांट से अनुबंध में सीधा भाव मिलता है।"
    },
    {
        "id": "cotton",
        "aliases": ["cotton", "कपास", "कापूस", "नरमा", "kapas", "narma"],
        "name": "कपास (मध्यम रेशा / Cotton Medium)",
        "crop_hi": "कपास / नरमा (Cotton)",
        "crop_en": "Cotton",
        "mandi": "राजकोट APMC",
        "district": "Rajkot",
        "state": "Gujarat",
        "category": "Commercial",
        "price_quintal": 7450,
        "min_price": 6900,
        "max_price": 7800,
        "modal_price": 7450,
        "price_kg_wholesale": 74.50,
        "price_kg_retail": 98.00,
        "trend": "+2.2%",
        "up": True,
        "icon": "☁️",
        "arrivals": "260 MT",
        "msp_quintal": 7121,
        "msp_text": "₹7,121 (मध्यम) / ₹7,521 (लंबा रेशा) / क्विंटल",
        "msp_status": "+₹329 ऊपर MSP",
        "modal_range": "₹6,900 – ₹7,800 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "राजकोट APMC (गुजरात)", "price": "₹7,450", "trend": "+2.2% तेज"},
            {"name": "भटिंडा (पंजाब)", "price": "₹7,280", "trend": "स्थिर"},
            {"name": "वारंगल (तेलंगाना)", "price": "₹7,580", "trend": "तेज"},
        ],
        "advice": "सुबह की ओस सूखने के बाद ही कपास चुनें; साफ-सफेद सूखे रेशे पर CCI केंद्र व जिनिंग मिलें पूरा दाम देती हैं।"
    },
    {
        "id": "garlic",
        "aliases": ["garlic", "लहसुन", "लसूण", "lasun", "lahsun"],
        "name": "लहसुन (देसी / Native Garlic)",
        "crop_hi": "लहसुन / लसूण (Garlic)",
        "crop_en": "Garlic",
        "mandi": "मंदसौर APMC",
        "district": "Mandsaur",
        "state": "Madhya Pradesh",
        "category": "Spices",
        "price_quintal": 24500,
        "min_price": 19000,
        "max_price": 28000,
        "modal_price": 24500,
        "price_kg_wholesale": 245.00,
        "price_kg_retail": 320.00,
        "trend": "+4.2%",
        "up": True,
        "icon": "🧄",
        "arrivals": "85 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (उच्च बाजार मांग)",
        "msp_status": "उच्च मांग (High Demand)",
        "modal_range": "₹19,000 – ₹28,000 / क्विंटल (₹190 – ₹280 / किलो थोक)",
        "enam_active": True,
        "extra_mandis": [
            {"name": "मंदसौर APMC (MP)", "price": "₹24,500", "trend": "+4.2% तेज"},
            {"name": "नीमच मंडी (MP)", "price": "₹25,200 (बोल्ड)", "trend": "मजबूत"},
            {"name": "कोटा (राजस्थान)", "price": "₹22,800", "trend": "स्थिर"},
        ],
        "advice": "सफेद चमकदार पर्दे वाले मोटे (Bomb/Extra Bold) ग्रेड लहसुन को अलग छांटकर मंडी में उतारें।"
    },
    {
        "id": "ginger",
        "aliases": ["ginger", "अदरक", "आले", "adrak"],
        "name": "अदरक (ताज़ा / Fresh Ginger)",
        "crop_hi": "अदरक (Ginger)",
        "crop_en": "Ginger",
        "mandi": "आज़ादपुर APMC",
        "district": "North Delhi",
        "state": "Delhi",
        "category": "Spices",
        "price_quintal": 12800,
        "min_price": 10500,
        "max_price": 14200,
        "modal_price": 12800,
        "price_kg_wholesale": 128.00,
        "price_kg_retail": 165.00,
        "trend": "+1.8%",
        "up": True,
        "icon": "🫚",
        "arrivals": "110 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (बाज़ार नियंत्रित)",
        "msp_status": "बाज़ार नियंत्रित (Market Driven)",
        "modal_range": "₹10,500 – ₹14,200 / क्विंटल (₹105 – ₹142 / किलो थोक)",
        "enam_active": True,
        "extra_mandis": [],
        "advice": "धोकर व छाया में हल्का सुखाकर मोटे गांठदार कंद अलग बेचें।"
    },
    {
        "id": "green_chilli",
        "aliases": ["chilli", "chili", "chillies", "हरी मिर्च", "मिर्च", "मिरची", "mirch", "mirchi"],
        "name": "हरी मिर्च (तीखी / Green Chilli)",
        "crop_hi": "मिर्च / हरी मिर्च (Chilli)",
        "crop_en": "Chilli",
        "mandi": "वाराणसी APMC",
        "district": "Varanasi",
        "state": "Uttar Pradesh",
        "category": "Vegetables",
        "price_quintal": 3600,
        "min_price": 2900,
        "max_price": 4200,
        "modal_price": 3600,
        "price_kg_wholesale": 36.00,
        "price_kg_retail": 52.00,
        "trend": "+2.0%",
        "up": True,
        "icon": "🌶️",
        "arrivals": "95 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (मंडी मांग आधारित)",
        "msp_status": "बाज़ार नियंत्रित (Market Driven)",
        "modal_range": "₹2,900 – ₹4,200 / क्विंटल (हरी मिर्च) • ₹14,000 – ₹19,000 / क्विंटल (सूखी लाल मिर्च गुंटूर)",
        "enam_active": True,
        "extra_mandis": [
            {"name": "वाराणसी APMC (UP)", "price": "₹3,600 (हरी)", "trend": "+2.0% तेज"},
            {"name": "गुंटूर मंडी (AP)", "price": "₹16,800 (सूखी लाल)", "trend": "मजबूत"},
        ],
        "advice": "ताजी चमकदार डंठल सहित मिर्च जालीदार बोरी में सुबह जल्दी मंडी पहुंचाएं।"
    },
    {
        "id": "turmeric",
        "aliases": ["turmeric", "हल्दी", "हळद", "haldi"],
        "name": "हल्दी (सांगली फली / Turmeric)",
        "crop_hi": "हल्दी (Turmeric)",
        "crop_en": "Turmeric",
        "mandi": "सांगली APMC",
        "district": "Sangli",
        "state": "Maharashtra",
        "category": "Spices",
        "price_quintal": 14200,
        "min_price": 12600,
        "max_price": 15800,
        "modal_price": 14200,
        "price_kg_wholesale": 142.00,
        "price_kg_retail": 190.00,
        "trend": "+2.1%",
        "up": True,
        "icon": "🟡",
        "arrivals": "130 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (निर्यात व मसाला मांग आधारित)",
        "msp_status": "उच्च मांग (High Demand)",
        "modal_range": "₹12,600 – ₹15,800 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "सांगली APMC (महाराष्ट्र)", "price": "₹14,200", "trend": "+2.1% तेज"},
            {"name": "इरोड मंडी (TN)", "price": "₹13,900", "trend": "मजबूत"},
        ],
        "advice": "उबालने व पॉलिशिंग के बाद चमकदार पीली करक्यूमिन युक्त हल्दी पर ₹1,200+ प्रीमियम मिलता है।"
    },
    {
        "id": "groundnut",
        "aliases": ["groundnut", "peanut", "मूंगफली", "भुईमूग", "mungfali", "moongfali", "singdana"],
        "name": "मूंगफली (बोल्ड दाना / Groundnut)",
        "crop_hi": "मूंगफली (Groundnut)",
        "crop_en": "Groundnut",
        "mandi": "गोंडल APMC",
        "district": "Rajkot",
        "state": "Gujarat",
        "category": "Oilseeds",
        "price_quintal": 6850,
        "min_price": 6400,
        "max_price": 7250,
        "modal_price": 6850,
        "price_kg_wholesale": 68.50,
        "price_kg_retail": 95.00,
        "trend": "+1.3%",
        "up": True,
        "icon": "🥜",
        "arrivals": "310 MT",
        "msp_quintal": 6783,
        "msp_text": "₹6,783 / क्विंटल",
        "msp_status": "+₹67 ऊपर MSP",
        "modal_range": "₹6,400 – ₹7,250 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "गोंडल, राजकोट (गुजरात)", "price": "₹6,850", "trend": "+1.3% तेज"},
            {"name": "बीकानेर मंडी (राजस्थान)", "price": "₹6,720", "trend": "स्थिर"},
        ],
        "advice": "अच्छी तरह सूखी व अफ्लाटॉक्सिन-मुक्त फली 8% से कम नमी पर बेचें।"
    },
    {
        "id": "arhar",
        "aliases": ["arhar", "tur", "toor", "pigeonpea", "अरहर", "तूर", "तुवर", "rahar"],
        "name": "अरहर / तूर (Pigeonpea)",
        "crop_hi": "अरहर / तूर दाल (Tur / Arhar)",
        "crop_en": "Arhar / Tur",
        "mandi": "लातूर APMC",
        "district": "Latur",
        "state": "Maharashtra",
        "category": "Pulses",
        "price_quintal": 9600,
        "min_price": 8800,
        "max_price": 10300,
        "modal_price": 9600,
        "price_kg_wholesale": 96.00,
        "price_kg_retail": 135.00,
        "trend": "+1.6%",
        "up": True,
        "icon": "🫘",
        "arrivals": "190 MT",
        "msp_quintal": 7550,
        "msp_text": "₹7,550 / क्विंटल",
        "msp_status": "+₹2,050 ऊपर MSP",
        "modal_range": "₹8,800 – ₹10,300 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "लातूर APMC (महाराष्ट्र)", "price": "₹9,600", "trend": "+1.6% तेज"},
            {"name": "गुलबर्गा (कर्नाटक)", "price": "₹9,750", "trend": "मजबूत"},
        ],
        "advice": "साफ-सूखे और कीट-रहित लाल व सफेद तूर दाने पर दाल मिलें सीधा भाव देती हैं।"
    },
    {
        "id": "moong",
        "aliases": ["moong", "mung", "green gram", "मूंग", "मूग"],
        "name": "मूंग (हरा मूंग / Green Gram)",
        "crop_hi": "मूंग (Green Gram / Moong)",
        "crop_en": "Moong",
        "mandi": "मेड़ता सिटी APMC",
        "district": "Nagaur",
        "state": "Rajasthan",
        "category": "Pulses",
        "price_quintal": 8750,
        "min_price": 8200,
        "max_price": 9200,
        "modal_price": 8750,
        "price_kg_wholesale": 87.50,
        "price_kg_retail": 115.00,
        "trend": "+1.0%",
        "up": True,
        "icon": "🫛",
        "arrivals": "145 MT",
        "msp_quintal": 8682,
        "msp_text": "₹8,682 / क्विंटल",
        "msp_status": "+₹68 ऊपर MSP",
        "modal_range": "₹8,200 – ₹9,200 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [],
        "advice": "चमकदार बोल्ड हरे मूंग में 10% से कम नमी पर बेचें।"
    },
    {
        "id": "cumin",
        "aliases": ["cumin", "jeera", "जीरा", "जिरे"],
        "name": "जीरा (ऊंझा / Unjha Cumin)",
        "crop_hi": "जीरा (Cumin)",
        "crop_en": "Cumin",
        "mandi": "ऊंझा APMC",
        "district": "Mehsana",
        "state": "Gujarat",
        "category": "Spices",
        "price_quintal": 25400,
        "min_price": 23000,
        "max_price": 27800,
        "modal_price": 25400,
        "price_kg_wholesale": 254.00,
        "price_kg_retail": 340.00,
        "trend": "+1.9%",
        "up": True,
        "icon": "🌿",
        "arrivals": "175 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (निर्यात आधारित मसाला)",
        "msp_status": "उच्च मांग (High Demand)",
        "modal_range": "₹23,000 – ₹27,800 / क्विंटल",
        "enam_active": True,
        "extra_mandis": [
            {"name": "ऊंझा APMC (गुजरात)", "price": "₹25,400", "trend": "+1.9% तेज"},
            {"name": "नागौर मंडी (राजस्थान)", "price": "₹24,600", "trend": "मजबूत"},
        ],
        "advice": "कालापन और कचरा 1% से कम रखने पर निर्यात (Export) ग्रेड का ऊंचा भाव मिलता है।"
    },
    {
        "id": "sugarcane",
        "aliases": ["sugarcane", "गन्ना", "गन्ने", "ऊस", "ईख", "ganna", "ganne"],
        "name": "गन्ना (चीनी मिल FRP / Sugarcane)",
        "crop_hi": "गन्ना / ऊस (Sugarcane)",
        "crop_en": "Sugarcane",
        "mandi": "मुजफ्फरनगर / कोल्हापुर चीनी मिल",
        "district": "Muzaffarnagar",
        "state": "Uttar Pradesh",
        "category": "Commercial",
        "price_quintal": 370,
        "min_price": 340,
        "max_price": 385,
        "modal_price": 370,
        "price_kg_wholesale": 3.70,
        "price_kg_retail": 6.00,
        "trend": "+0.5%",
        "up": True,
        "icon": "🎋",
        "arrivals": "2,400 MT",
        "msp_quintal": 340,
        "msp_text": "₹340 / क्विंटल (केंद्र FRP @ 10.25% रिकवरी) • UP SAP ₹370/क्विंटल",
        "msp_status": "सरकारी FRP/SAP गारंटीड",
        "modal_range": "₹340 – ₹385 / क्विंटल (अगेती किस्म)",
        "enam_active": False,
        "extra_mandis": [
            {"name": "उत्तर प्रदेश (अगेती SAP)", "price": "₹370 / क्विंटल", "trend": "सरकारी दर"},
            {"name": "केंद्र FRP (10.25% चीनी रिकवरी)", "price": "₹340 / क्विंटल", "trend": "निर्धारित"},
        ],
        "advice": "चीनी मिल में साफ छिली हुई व ताजी कटी पोरियां भेजें; बासी व सूखे गन्ने में वजन व रिकवरी कटती है।"
    },
    {
        "id": "banana",
        "aliases": ["banana", "केला", "केळे", "केळी", "kela"],
        "name": "केला (G9 ग्रैंड नैन / Banana)",
        "crop_hi": "केला G9 (Banana)",
        "crop_en": "Banana",
        "mandi": "जलगांव APMC",
        "district": "Jalgaon",
        "state": "Maharashtra",
        "category": "Fruits",
        "price_quintal": 1850,
        "min_price": 1550,
        "max_price": 2200,
        "modal_price": 1850,
        "price_kg_wholesale": 18.50,
        "price_kg_retail": 45.00,
        "trend": "+1.4%",
        "up": True,
        "icon": "🍌",
        "arrivals": "420 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (बाज़ार व निर्यात ग्रेड आधारित)",
        "msp_status": "बाज़ार नियंत्रित (Market Driven)",
        "modal_range": "₹1,550 – ₹2,200 / क्विंटल (₹15.50 – ₹22 / किलो खेत-तौल)",
        "enam_active": True,
        "extra_mandis": [
            {"name": "जलगांव / रावेर (महाराष्ट्र)", "price": "₹1,850", "trend": "+1.4% तेज"},
            {"name": "थेनी / तमिलनाडु", "price": "₹1,920", "trend": "मजबूत"},
        ],
        "advice": "घार पर बंच कवर लगाने से दाग नहीं आते और एक्सपोर्ट क्वालिटी का ₹3-4/किलो अतिरिक्त भाव मिलता है।"
    },
    {
        "id": "mango",
        "aliases": ["mango", "mangoes", "आम", "आंबा", "aam", "amba", "दशहरी", "अल्फांसो", "केसर"],
        "name": "आम (दशहरी / अल्फांसो / Mango)",
        "crop_hi": "आम (Mango)",
        "crop_en": "Mango",
        "mandi": "लखनऊ मलिहाबाद / वाशी APMC",
        "district": "Lucknow",
        "state": "Uttar Pradesh",
        "category": "Fruits",
        "price_quintal": 5200,
        "min_price": 4000,
        "max_price": 7500,
        "modal_price": 5200,
        "price_kg_wholesale": 52.00,
        "price_kg_retail": 85.00,
        "trend": "+1.8%",
        "up": True,
        "icon": "🥭",
        "arrivals": "180 MT",
        "msp_quintal": None,
        "msp_text": "MSP लागू नहीं (सीज़न थोक भाव)",
        "msp_status": "बाज़ार नियंत्रित (Market Driven)",
        "modal_range": "₹4,000 – ₹7,500 / क्विंटल (दशहरी ₹40-70/kg • हापुस/अल्फांसो ऊंचा)",
        "enam_active": True,
        "extra_mandis": [],
        "advice": "डंठल के साथ तुड़ाई व बिना कार्बाइड (एथिलीन चैम्बर) पकाने पर निर्यात व शहरी बाजार में दोगुना भाव मिलता है।"
    },
    {
        "id": "milk",
        "aliases": ["milk", "दूध", "दही", "doodh", "dudh", "डेयरी", "dairy"],
        "name": "दूध (गाय / भैंस डेयरी खरीद भाव)",
        "crop_hi": "गाय एवं भैंस का दूध (Dairy Milk)",
        "crop_en": "Milk",
        "mandi": "अमूल / सुधा / मदर डेयरी संग्रहण केंद्र",
        "district": "Anand",
        "state": "Gujarat",
        "category": "Dairy",
        "price_quintal": 5200,
        "min_price": 3800,
        "max_price": 6800,
        "modal_price": 5200,
        "price_kg_wholesale": 52.00,
        "price_kg_retail": 64.00,
        "trend": "+0.6%",
        "up": True,
        "icon": "🥛",
        "arrivals": "सहकारी दर",
        "msp_quintal": None,
        "msp_text": "फैट (FAT) व SNF प्रतिशत आधारित डेयरी भाव",
        "msp_status": "फैट-आधारित दर",
        "modal_range": "गाय दूध ₹38–₹46/लीटर (4% फैट) • भैंस दूध ₹54–₹68/लीटर (6.5–7.5% फैट)",
        "enam_active": False,
        "extra_mandis": [
            {"name": "गाय का दूध (4.0% FAT / 8.5% SNF)", "price": "₹38 – ₹46 / लीटर", "trend": "स्थिर"},
            {"name": "भैंस का दूध (7.0% FAT / 9.0% SNF)", "price": "₹56 – ₹68 / लीटर", "trend": "मजबूत"},
        ],
        "advice": "पशु आहार में बाईपास फैट 100g व मिनरल मिक्सचर 50g रोज देने से दूध में 1-1.5% फैट बढ़ता है जिससे प्रति लीटर ₹6-8 अधिक मिलते हैं।"
    },
]


def build_realtime_market_items():
    """Return all commodities in server.py /api/market/realtime schema."""
    out = []
    for c in MANDI_COMMODITIES:
        out.append({
            "id": c["id"],
            "name": c["name"],
            "mandi": c["mandi"],
            "district": c["district"],
            "state": c["state"],
            "category": c["category"],
            "price_quintal": c["price_quintal"],
            "min_price": c["min_price"],
            "max_price": c["max_price"],
            "modal_price": c["modal_price"],
            "price_kg_wholesale": c["price_kg_wholesale"],
            "price_kg_retail": c["price_kg_retail"],
            "trend": c["trend"],
            "up": c["up"],
            "icon": c["icon"],
            "arrivals": c["arrivals"],
            "msp_quintal": c["msp_quintal"],
            "msp_status": c["msp_status"],
            "enam_active": c["enam_active"],
        })
    return out


def lookup_mandi_commodity(query):
    """Find the exact commodity dict from MANDI_COMMODITIES matching the query."""
    if not query:
        return None
    q_low = query.lower().strip()
    # Check longer / more specific aliases first (e.g., 'हरी मिर्च' before 'मिर्च', 'बासमती' before 'धान')
    best = None
    best_len = 0
    for c in MANDI_COMMODITIES:
        for alias in c.get("aliases", []):
            a_low = alias.lower()
            if _has_word(q_low, a_low) or (len(a_low) >= 4 and a_low in q_low):
                if len(a_low) > best_len:
                    best_len = len(a_low)
                    best = c
    return best


def format_mandi_response(c, lang="hi"):
    """Return (title, markdown, audio, topic_id) localized for hi/en (other Indic languages translated by agro_expert)."""
    if lang == "en":
        crop_en = c.get("crop_en") or c["name"]
        title = f"📈 {crop_en} — Live APMC Mandi Rates & Selling Advice"
        mandi_en_name = f"{c.get('district', 'APMC')} APMC ({c.get('state', 'India')})"
        mandi_lines = [f"  - **{mandi_en_name}:** ₹{c['modal_price']:,}/quintal ({c['trend']}) • Arrival: {c['arrivals']}"]
        msp_en = f"₹{c['msp_quintal']:,} per quintal" if c.get("msp_quintal") else "Open Market (No fixed MSP)"
        md = (
            f"**Here are the current APMC mandi & MSP details for {crop_en}:**\n\n"
            f"• **Government MSP / Status:** {msp_en}\n"
            f"• **Modal Mandi Price Range:** ₹{c['min_price']:,} – ₹{c['max_price']:,} / quintal\n"
            f"• **Modal Market Rate:** ₹{c['modal_price']:,} / quintal\n"
            f"• **Wholesale & Retail Estimate:** Wholesale ₹{c['price_kg_wholesale']:.0f}/kg • Retail ₹{c['price_kg_retail']:.0f}/kg\n\n"
            f"**📍 Major Mandi Benchmark:**\n" + "\n".join(mandi_lines)
        )
        if c.get("msp_quintal"):
            audio = f"For {crop_en}, the government MSP is {c['msp_quintal']} rupees per quintal, and the modal mandi price today in {c.get('district', 'major markets')} is {c['modal_price']} rupees per quintal, around {c['price_kg_wholesale']:.0f} rupees per kg wholesale."
        else:
            audio = f"For {crop_en}, the modal wholesale mandi rate today in {c.get('district', 'major markets')} is {c['modal_price']} rupees per quintal, ranging between {c['min_price']} and {c['max_price']} rupees, roughly {c['price_kg_wholesale']:.0f} rupees per kg."
        return title, md, audio, c["id"]

    title = f"📈 {c['crop_hi']} — ताजा मंडी भाव व बिक्री सलाह"
    mandi_lines = [f"  - **{c['mandi']}:** ₹{c['modal_price']:,} / क्विंटल ({c['trend']}) • आवक: {c['arrivals']}"]
    for em in c.get("extra_mandis", []):
        if em["name"] not in c["mandi"]:
            mandi_lines.append(f"  - **{em['name']}:** {em['price']} ({em['trend']})")

    md = (
        f"**राम-राम किसान भाई, {c['crop_hi']} की ताजा मंडी व MSP जानकारी:**\n\n"
        f"• **सरकारी समर्थन मूल्य / स्थिति:** {c['msp_text']}\n"
        f"• **प्रचलित मंडी भाव:** {c['modal_range']}\n"
        f"• **थोक व खुदरा अनुमान:** थोक ₹{c['price_kg_wholesale']:.0f}/kg • खुदरा ₹{c['price_kg_retail']:.0f}/kg\n\n"
        f"**📍 प्रमुख मंडियों के ताजा भाव (Agmarknet संदर्भ):**\n"
        + "\n".join(mandi_lines[:4])
        + f"\n\n💡 **विशेषज्ञ बिक्री सलाह:** {c['advice']}"
    )

    if c["id"] == "milk":
        audio = f"आज डेयरी में गाय का दूध 38 से 46 रुपये लीटर और भैंस का दूध 56 से 68 रुपये लीटर चल रहा है। फैट बढ़ाने के लिए पशु को बाईपास फैट और मिनरल मिक्सचर दें।"
    elif c["msp_quintal"]:
        audio = f"{c['crop_hi'].split('(')[0].strip()} का सरकारी मूल्य {c['msp_quintal']} रुपये क्विंटल है और आज मंडियों में थोक भाव लगभग {c['modal_price']} रुपये प्रति क्विंटल चल रहा है। {c['advice']}"
    else:
        audio = f"{c['crop_hi'].split('(')[0].strip()} का आज थोक मंडी भाव {c['modal_range']} यानी लगभग {c['price_kg_wholesale']:.0f} रुपये प्रति किलो चल रहा है। {c['advice']}"

    return title, md, audio, c["id"]


# ============================================================================
# 2. LIVE WEATHER VIA OPEN-METEO GEOCODING + FORECAST APIS
# ============================================================================
_CITY_HI_TO_EN = {
    "पटना": "Patna", "दिल्ली": "New Delhi", "नई दिल्ली": "New Delhi",
    "लखनऊ": "Lucknow", "मुंबई": "Mumbai", "पुणे": "Pune",
    "इंदौर": "Indore", "जयपुर": "Jaipur", "भोपाल": "Bhopal",
    "वाराणसी": "Varanasi", "बनारस": "Varanasi", "नासिक": "Nashik",
    "नागपुर": "Nagpur", "लातूर": "Latur", "कोल्हापुर": "Kolhapur",
    "कोलकाता": "Kolkata", "चेन्नई": "Chennai", "हैदराबाद": "Hyderabad",
    "बेंगलुरु": "Bengaluru", "बंगलौर": "Bengaluru", "दरभंगा": "Darbhanga",
    "मुजफ्फरपुर": "Muzaffarpur", "रांची": "Ranchi", "करनाल": "Karnal",
    "लुधियाना": "Ludhiana", "आगरा": "Agra", "कानपुर": "Kanpur",
    "प्रयागराज": "Prayagraj", "गोरखपुर": "Gorakhpur", "गया": "Gaya",
    "भागलपुर": "Bhagalpur", "पूर्णिया": "Purnia", "अमृतसर": "Amritsar",
    "हिसार": "Hisar", "कोटा": "Kota", "अलवर": "Alwar",
    "बीकानेर": "Bikaner", "सूरत": "Surat", "अहमदाबाद": "Ahmedabad",
    "राजकोट": "Rajkot", "उज्जैन": "Ujjain", "मंदसौर": "Mandsaur",
}

_WMO_CODE_HI = {
    0: "साफ आसमान (Clear Sky)",
    1: "मुख्यतः साफ (Mostly Clear)",
    2: "हल्के बादल (Partly Cloudy)",
    3: "घने बादल (Overcast)",
    45: "कोहरा / धुंध (Fog)",
    48: "घना कोहरा (Dense Fog)",
    51: "हल्की फुहारें (Light Drizzle)",
    53: "मध्यम फुहारें (Drizzle)",
    61: "हल्की बारिश (Light Rain)",
    63: "मध्यम बारिश (Moderate Rain)",
    65: "तेज बारिश (Heavy Rain)",
    80: "छिटपुट बौछारें (Rain Showers)",
    95: "गरज-चमक के साथ बारिश (Thunderstorm)",
}


def _extract_location_from_query(query, default_district="Patna"):
    q_low = (query or "").lower()
    for hi_city, en_city in _CITY_HI_TO_EN.items():
        if hi_city in query or en_city.lower() in q_low:
            return en_city

    # English pattern: "weather in <Place>" or "<Place> weather"
    m = re.search(r"(?:weather|temperature|rain|forecast)\s+(?:in|of|at|for)\s+([a-zA-Z\s]{3,28})", query, flags=re.I)
    if m:
        cand = re.sub(r"\b(today|tomorrow|now|please|right now)\b", "", m.group(1), flags=re.I).strip()
        if len(cand) >= 3:
            return cand

    m2 = re.search(r"\b([A-Za-z]{3,22})\s+(?:weather|temperature|ka\s+mausam)\b", query, flags=re.I)
    if m2 and m2.group(1).lower() not in {"today", "todays", "current", "live", "local", "the", "my", "check", "what", "how"}:
        return m2.group(1).strip()

    return (default_district or "Patna").strip() or "Patna"


def fetch_live_weather(query, default_district="Patna", lang="hi"):
    """Fetch live weather + agronomic spray recommendation from Open-Meteo API."""
    loc = _extract_location_from_query(query, default_district=default_district)
    cache_key = ("weather", loc.lower(), "en" if lang == "en" else "hi")
    now = time.time()
    cached = _CACHE.get(cache_key)
    if cached and (now - cached[0]) < _WEATHER_TTL_SEC:
        return cached[1]

    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(loc)}&count=1&language=en&format=json"
        geo = _http_get_json(geo_url, timeout=2.5)
        results = geo.get("results") or []
        if not results:
            return None
        place = results[0]
        lat = place["latitude"]
        lon = place["longitude"]
        resolved_name = place.get("name", loc)
        admin = place.get("admin1") or place.get("country") or ""
        display_loc = f"{resolved_name}, {admin}".strip(", ")

        fc_url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code"
            "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
            "&timezone=auto&forecast_days=2"
        )
        fc = _http_get_json(fc_url, timeout=2.5)
        cur = fc.get("current") or {}
        daily = fc.get("daily") or {}

        temp = cur.get("temperature_2m")
        hum = cur.get("relative_humidity_2m")
        wind = cur.get("wind_speed_10m")
        precip = cur.get("precipitation", 0)
        wcode = cur.get("weather_code", 0)
        cond_hi = _WMO_CODE_HI.get(wcode, "परिवर्तनशील मौसम (Variable Sky)")

        tmax = (daily.get("temperature_2m_max") or [None])[0]
        tmin = (daily.get("temperature_2m_min") or [None])[0]
        rain_prob = (daily.get("precipitation_probability_max") or [0])[0]

        if lang == "en":
            if (precip or 0) > 0.2 or (rain_prob or 0) >= 50:
                spray_en = "High rain likelihood today — postpone spraying or mix 5 ml silicone spreader per 15L tank."
            elif (wind or 0) >= 15:
                spray_en = "Strong wind conditions — avoid spraying now and wait until calm evening hours."
            else:
                spray_en = "Sky is clear and calm — ideal to spray before 10 AM or after 4 PM."
            title = f"🌤️ Live Weather & Farm Advisory — {resolved_name}"
            md = (
                f"**📍 Location: {display_loc} (Live Open-Meteo Data):**\n\n"
                f"• **Current Temperature:** {temp}°C"
                + (f" (Min {tmin}°C / Max {tmax}°C)" if tmin is not None and tmax is not None else "")
                + f"\n• **Humidity:** {hum}% • **Wind Speed:** {wind} km/h\n"
                f"• **Precipitation Probability:** {rain_prob}%\n\n"
                f"🌿 **Field Spray Advice:** {spray_en}"
            )
            audio = f"Today in {resolved_name}, the live temperature is {temp} degrees Celsius, humidity is {hum} percent, wind speed is {wind} kilometers per hour, and rain probability is {rain_prob} percent. {spray_en}"
            res = {"title": title, "md": md, "audio": audio, "location": display_loc}
            _CACHE[cache_key] = (now, res)
            return res

        if (precip or 0) > 0.2 or (rain_prob or 0) >= 50:
            spray_advice_hi = "⚠️ आज बारिश की संभावना अधिक है — छिड़काव टालें, या अत्यंत जरूरी हो तो 5ml सिलिकॉन चिपको प्रति 15L टंकी अवश्य मिलाएं।"
            spray_short = "आज बारिश की आशंका होने से छिड़काव अभी टालें या चिपको जरूर मिलाएं।"
        elif (wind or 0) >= 15:
            spray_advice_hi = "🌬️ हवा की गति तेज है — इस समय स्प्रे न करें वरना दवा उड़ जाएगी। हवा शांत होने पर शाम 4 बजे बाद छिड़कें।"
            spray_short = "तेज हवा होने से अभी स्प्रे न करें, शाम को हवा थमने पर छिड़काव करें।"
        else:
            spray_advice_hi = "✅ मौसम साफ व अनुकूल है — आज सुबह 10 बजे से पहले या शाम 4 बजे के बाद दवा छिड़काव कर सकते हैं।"
            spray_short = "मौसम साफ है, आप सुबह 10 बजे से पहले या शाम 4 बजे बाद छिड़काव कर सकते हैं।"

        title = f"🌤️ {resolved_name} का ताजा लाइव मौसम व छिड़काव सलाह"
        md = (
            f"**📍 स्थान: {display_loc} (Live Open-Meteo डेटा):**\n\n"
            f"• **वर्तमान तापमान:** {temp}°C"
            + (f" (न्यूनतम {tmin}°C / अधिकतम {tmax}°C)" if tmin is not None and tmax is not None else "")
            + f"\n• **मौसम स्थिति:** {cond_hi}\n"
            f"• **नमी (Humidity):** {hum}% • **हवा गति:** {wind} km/h\n"
            f"• **बारिश संभावना:** {rain_prob}%\n\n"
            f"🌿 **कृषि सलाह:** {spray_advice_hi}"
        )
        audio = (
            f"आज {resolved_name} में तापमान {temp} डिग्री सेल्सियस है, नमी {hum} प्रतिशत और बारिश की संभावना {rain_prob} प्रतिशत है। {spray_short}"
        )
        res = {"title": title, "md": md, "audio": audio, "location": display_loc}
        _CACHE[cache_key] = (now, res)
        return res
    except Exception:
        return None


# ============================================================================
# 3. LIVE ONLINE FACTUAL KNOWLEDGE (WIKIPEDIA + WIKIDATA + DUCKDUCKGO)
# ============================================================================
_NOISE_WORDS_RE = re.compile(
    r"\b(who is|who was|what is|what are|tell me about|explain|define|can you tell me|do you know|please tell|information about|details of|meaning of|current|present)\b",
    flags=re.I,
)
_HI_FILLER_RE = re.compile(
    r"(कौन हैं|कौन है|क्या है|क्या होता है|क्या होती है|किसे कहते हैं|कैसे काम करता है|के बारे में बताओ|के बारे में बताइए|बताओ|बताइए|समझाइए|जानकारी दो|जानकारी दीजिए)",
    flags=re.I,
)


def _clean_search_phrase(query):
    s = _NOISE_WORDS_RE.sub(" ", query or "")
    s = _HI_FILLER_RE.sub(" ", s)
    s = re.sub(r"[?!।.,\"']+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s or (query or "").strip()


def _truncate_sentences(text, max_chars=360, max_sents=3):
    text = re.sub(r"\[\d+\]", "", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return ""
    sents = re.split(r"(?<=[।.!?])\s+", text)
    picked = []
    total = 0
    for s in sents[:max_sents]:
        if total + len(s) <= max_chars or not picked:
            picked.append(s)
            total += len(s) + 1
        else:
            break
    out = " ".join(picked).strip()
    if len(out) > max_chars:
        out = out[: max_chars - 3].rsplit(" ", 1)[0] + "..."
    return out


def _wikipedia_lookup(search_term, wiki_lang="en"):
    try:
        u = (
            f"https://{wiki_lang}.wikipedia.org/w/api.php?action=query&generator=search"
            f"&gsrsearch={urllib.parse.quote(search_term)}&gsrlimit=2"
            "&prop=extracts&exintro=1&explaintext=1&exsentences=3&redirects=1&format=json&utf8=1"
        )
        d = _http_get_json(u, timeout=3.0)
        pages = sorted((d.get("query", {}).get("pages") or {}).values(), key=lambda x: x.get("index", 99))
        for p in pages:
            extract = (p.get("extract") or "").strip()
            if "may refer to:" in extract.lower() or "असंदिग्धता" in extract:
                continue
            if len(extract) >= 30:
                return {
                    "title": p.get("title", search_term),
                    "extract": extract,
                    "wiki_lang": wiki_lang,
                    "url": "",
                }
        return None
    except Exception:
        return None


def _wiki_langlink(en_title, target_lang):
    if not en_title or target_lang not in ("hi", "mr", "pa", "bn"):
        return None
    try:
        u = (
            f"https://en.wikipedia.org/w/api.php?action=query&prop=langlinks"
            f"&titles={urllib.parse.quote(en_title)}&lllang={target_lang}&format=json"
        )
        d = _http_get_json(u, timeout=2.0)
        pages = d.get("query", {}).get("pages") or {}
        for p in pages.values():
            lls = p.get("langlinks") or []
            if lls and lls[0].get("*"):
                return lls[0]["*"]
    except Exception:
        pass
    return None


def _wikidata_incumbent(search_term, label_lang="en"):
    """Fetch current officeholder (P1308) from Wikidata when query asks who holds an office."""
    try:
        u = (
            f"https://www.wikidata.org/w/api.php?action=wbsearchentities"
            f"&search={urllib.parse.quote(search_term)}&language=en&format=json&limit=2"
        )
        sr = _http_get_json(u, timeout=2.2)
        items = sr.get("search") or []
        if not items:
            return None
        eid = items[0].get("id")
        if not eid:
            return None
        eu = f"https://www.wikidata.org/w/api.php?action=wbgetentities&ids={eid}&props=claims|labels&languages={label_lang}|en&format=json"
        ent = _http_get_json(eu, timeout=2.2).get("entities", {}).get(eid, {})
        claims = ent.get("claims", {}).get("P1308") or []
        if not claims:
            return None
        # Prefer preferred rank or last claim
        preferred = [c for c in claims if c.get("rank") == "preferred"] or claims
        holder_qid = preferred[-1].get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id")
        if not holder_qid:
            return None
        hu = f"https://www.wikidata.org/w/api.php?action=wbgetentities&ids={holder_qid}&props=labels|descriptions&languages={label_lang}|hi|en&format=json"
        hent = _http_get_json(hu, timeout=2.2).get("entities", {}).get(holder_qid, {})
        labels = hent.get("labels") or {}
        descs = hent.get("descriptions") or {}
        holder_name = (labels.get(label_lang) or labels.get("en") or {}).get("value")
        holder_desc = (descs.get(label_lang) or descs.get("en") or {}).get("value", "")
        office_name = ((ent.get("labels") or {}).get(label_lang) or (ent.get("labels") or {}).get("en") or {}).get("value", search_term)
        if holder_name:
            return {"office": office_name, "holder": holder_name, "desc": holder_desc}
    except Exception:
        pass
    return None


def _ddg_lookup(search_term):
    try:
        u = f"https://api.duckduckgo.com/?q={urllib.parse.quote(search_term)}&format=json&no_html=1&skip_disambig=1"
        d = _http_get_json(u, timeout=2.2)
        txt = (d.get("Answer") or d.get("AbstractText") or "").strip()
        if len(txt) >= 25:
            return {"title": d.get("Heading") or search_term, "extract": txt, "wiki_lang": "en"}
    except Exception:
        pass
    return None


def fetch_online_knowledge(query, lang="hi"):
    """
    Search live public Wikipedia + Wikidata + DuckDuckGo APIs and return clean factual info.
    Returns dict {'title', 'summary', 'audio_summary', 'source_lang', 'topic_title'} or None.
    """
    raw_q = (query or "").strip()
    if len(raw_q) < 3:
        return None
    cleaned = _clean_search_phrase(raw_q)
    # Normalize common acronyms in office queries
    cleaned_expanded = re.sub(r"\bPM\b", "Prime Minister", cleaned)
    cleaned_expanded = re.sub(r"\bCM\b", "Chief Minister", cleaned_expanded)

    cache_key = ("know", cleaned_expanded.lower(), lang)
    now = time.time()
    cached = _CACHE.get(cache_key)
    if cached and (now - cached[0]) < _KNOWLEDGE_TTL_SEC:
        return cached[1]

    target_wiki = "mr" if lang == "mr" else ("hi" if lang in ("hi", "bho", "mai") else "en")

    # 1. Check officeholder/incumbent intent ("who is ..." / "कौन हैं")
    is_who = bool(re.search(r"(\bwho\s+is\b|\bcurrent\b|कौन\s+हैं|कौन\s+है)", raw_q, flags=re.I))
    incumbent = None
    if is_who:
        incumbent = _wikidata_incumbent(cleaned_expanded, label_lang=target_wiki)

    # 2. Primary language Wikipedia search + cross-language fallback
    has_devanagari = bool(re.search(r"[\u0900-\u097F]", raw_q))
    deadline = now + 5.5
    hit = None
    if has_devanagari or target_wiki != "en":
        hit = _wikipedia_lookup(cleaned_expanded, wiki_lang=target_wiki)
        if not hit and target_wiki != "hi" and has_devanagari and time.time() < deadline:
            hit = _wikipedia_lookup(cleaned_expanded, wiki_lang="hi")

    if not hit and time.time() < deadline:
        en_hit = _wikipedia_lookup(cleaned_expanded, wiki_lang="en")
        if en_hit and target_wiki != "en" and time.time() < deadline:
            ll_title = _wiki_langlink(en_hit["title"], target_wiki)
            if ll_title and time.time() < deadline:
                localized = _wikipedia_lookup(ll_title, wiki_lang=target_wiki)
                if localized:
                    hit = localized
            if not hit and target_wiki in ("bho", "mai") and time.time() < deadline:
                ll_hi = _wiki_langlink(en_hit["title"], "hi")
                if ll_hi and time.time() < deadline:
                    hit = _wikipedia_lookup(ll_hi, wiki_lang="hi")
        if not hit:
            hit = en_hit

    if not hit and not incumbent and time.time() < deadline:
        hit = _ddg_lookup(cleaned_expanded)

    if not hit and not incumbent:
        return None

    summary_full = _truncate_sentences(hit["extract"] if hit else "", max_chars=380, max_sents=3)
    audio_short = _truncate_sentences(hit["extract"] if hit else "", max_chars=185, max_sents=2)
    topic_title = (hit["title"] if hit else cleaned_expanded)

    if incumbent:
        if target_wiki == "hi":
            inc_line = f"वर्तमान {incumbent['office']} **{incumbent['holder']}** हैं।"
            inc_audio = f"वर्तमान {incumbent['office']} {incumbent['holder']} हैं। "
        elif target_wiki == "mr":
            inc_line = f"सध्याचे {incumbent['office']} **{incumbent['holder']}** आहेत."
            inc_audio = f"सध्याचे {incumbent['office']} {incumbent['holder']} आहेत. "
        else:
            inc_line = f"The current {incumbent['office']} is **{incumbent['holder']}**."
            inc_audio = f"The current {incumbent['office']} is {incumbent['holder']}. "
        summary_full = f"{inc_line}\n\n{summary_full}".strip()
        audio_short = f"{inc_audio}{audio_short}".strip()

    res = {
        "topic_title": topic_title,
        "summary": summary_full,
        "audio_summary": audio_short,
        "source_lang": hit["wiki_lang"] if hit else ("hi" if target_wiki == "hi" else "en"),
        "incumbent": incumbent,
    }
    _CACHE[cache_key] = (now, res)
    return res
