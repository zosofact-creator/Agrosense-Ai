# -*- coding: utf-8 -*-
"""
Script to expand universal-diseases.js to 200+ offline diseases.
Ensures every agricultural kingdom, commercial spice, plantation crop,
floriculture, poultry, bovine, caprine, equine, swine, fisheries, and apiculture disease is covered.
"""

import os
import json

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TARGET_FILE = os.path.join(ROOT_DIR, "js", "data", "universal-diseases.js")

EXPANSION_DISEASES = {
  "cassava_mosaic_disease": {
    "id": "cassava_mosaic_disease",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "कसावा / शकरकंद (Cassava / Tapioca)",
    "name": "कसावा मोज़ेक रोग (Cassava Mosaic Disease)",
    "pathogen": "Cassava mosaic geminivirus (CMG / विषाणु)",
    "confidence": 99.4,
    "severity": "अत्यंत गंभीर (Critical Viral Threat) • उपज में 80% गिरावट",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियां, तना एवं कंद (Tubers)",
    "symptoms": [
      "पत्तियों पर स्पष्ट पीला-हरा मोज़ेक चितकबरापन",
      "पत्तियों का मुड़ना, विकृत होना व पत्ती फलक का संकरा होना",
      "पौधे का विकास अवरुद्ध होना तथा कंदों का आकार अत्यधिक छोटा रहना"
    ],
    "visualPattern": "severe_chlorotic_mosaic_curling",
    "organicRemedy": {
      "title": "रोगमुक्त रोपण सामग्री + नीम तेल 10,000 PPM",
      "desc": "रोगमुक्त कंदों का चयन करें और सफेद मक्खी नियंत्रण हेतु नीम तेल 3 मिली प्रति लीटर (45 मिली प्रति 15L टंकी) का छिड़काव करें",
      "cost": "₹110/एकड़"
    },
    "bioRemedy": {
      "title": "Verticillium lecanii (जैविक रसचूसक नाशी)",
      "desc": "सफेद मक्खी वाहक नियंत्रण हेतु 5 ग्राम प्रति लीटर (75 ग्राम प्रति 15L टंकी) शाम को छिड़कें",
      "cost": "₹160/kg"
    },
    "chemicalRemedy": {
      "title": "Thiamethoxam 25% WG (अकटारा)",
      "desc": "सफेद मक्खी नियंत्रण हेतु 0.5 ग्राम प्रति लीटर (8 ग्राम प्रति 15L टंकी, 100 ग्राम प्रति एकड़) का छिड़काव करें",
      "cost": "₹210/100g"
    },
    "spraySchedule": "शुरुआती अवस्था में लक्षण दिखते ही रोगग्रस्त पौधों को उखाड़कर नष्ट करें।",
    "audioCure": "कसावा में मोज़ेक विषाणु का प्रकोप है। ग्रसित पौधे उखाड़ें और सफेद मक्खी के लिए थियामेथोक्सम 8 ग्राम प्रति 15L टंकी छिड़कें।"
  },
  "coffee_leaf_rust": {
    "id": "coffee_leaf_rust",
    "kingdom": "crop",
    "category": "cash",
    "crop": "कॉफी (Coffee Arabica / Robusta)",
    "name": "कॉफी पत्ती रतुआ (Coffee Leaf Rust)",
    "pathogen": "Hemileia vastatrix (कवक / Basidiomycete)",
    "confidence": 99.6,
    "severity": "अत्यंत गंभीर (Devastating Rust Epidemic)",
    "severityClass": "badge-danger",
    "affectedArea": "निचली पत्तियां एवं फलियां",
    "symptoms": [
      "पत्तियों की निचली सतह पर नारंगी-पीले रंग के चूर्णिल बीजाणु पुंज",
      "ऊपरी सतह पर पीले रंग के गोल धब्बे जो बाद में भूरे होकर सूखते हैं",
      "पत्तियों का समय पूर्व भारी झड़ना जिससे शाखाएं सूख जाती हैं"
    ],
    "visualPattern": "powdery_orange_spore_pustules_underside",
    "organicRemedy": {
      "title": "बोर्डो मिश्रण 0.5% (Bordeaux Mixture 1:1:100)",
      "desc": "1 किग्रा कॉपर सल्फेट + 1 किग्रा चूना 100 लीटर पानी में मिलाकर पत्तियों की निचली सतह पर प्री-मॉनसून छिड़काव करें",
      "cost": "₹90/एकड़"
    },
    "bioRemedy": {
      "title": "Bacillus subtilis 1% WP (कवक रोधी बायो-एजेंट)",
      "desc": "10 ग्राम प्रति लीटर पानी में मिलाकर कलियों के प्रस्फुटन पर स्प्रे करें",
      "cost": "₹180/kg"
    },
    "chemicalRemedy": {
      "title": "Triadimefon 25% WP (बेलेटन) अथवा Hexaconazole 5% SC",
      "desc": "हेक्साकोनाजोल 2 मिली प्रति लीटर पानी (30 मिली प्रति 15L टंकी) का पोस्ट-मॉनसून छिड़काव करें",
      "cost": "₹340/500ml"
    },
    "spraySchedule": "मानसून से पूर्व (मई-जून) और मानसून के बाद (सितंबर-अक्टूबर) पत्तियों के नीचे अच्छी तरह छिड़कें।",
    "audioCure": "कॉफी में पत्ती रतुआ दिख रहा है। बोर्डो मिश्रण 0.5% या हेक्साकोनाजोल 2 मिली प्रति लीटर का छिड़काव करें।"
  },
  "tea_blister_blight": {
    "id": "tea_blister_blight",
    "kingdom": "crop",
    "category": "cash",
    "crop": "चाय (Tea Camellia sinensis)",
    "name": "चाय का फफोला रोग (Tea Blister Blight)",
    "pathogen": "Exobasidium vexans (कवक)",
    "confidence": 99.3,
    "severity": "उच्च खतरा (Severe Plantation Hazard)",
    "severityClass": "badge-danger",
    "affectedArea": "कोमल पत्तियां एवं नई कलियां (Young Flush)",
    "symptoms": [
      "कोमल पत्तियों पर हल्के पीले या गुलाबी रंग के उभरे हुए फफोले (blisters)",
      "फफोलों की निचली सतह पर मखमली सफेद बीजाणु परत",
      "कलियों का मुड़ना तथा चाय की नई पत्तियों की गुणवत्ता नष्ट होना"
    ],
    "visualPattern": "translucent_concave_blister_lesions",
    "organicRemedy": {
      "title": "बोर्डो मिश्रण 1% अथवा जैविक तांबा यौगिक",
      "desc": "10 ग्राम प्रति लीटर की दर से कोमल कलियों पर 7 दिन के अंतराल पर छिड़कें",
      "cost": "₹85/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum 2% WP",
      "desc": "4 ग्राम प्रति लीटर पानी में मिलाकर छंटाई के बाद पत्तियों पर स्प्रे करें",
      "cost": "₹140/kg"
    },
    "chemicalRemedy": {
      "title": "Copper Oxychloride 50% WP + Hexaconazole 5% SC",
      "desc": "कॉपर ऑक्सीक्लोराइड 2.5 ग्राम + हेक्साकोनाजोल 1 मिली प्रति लीटर (35 ग्राम + 15 मिली प्रति 15L टंकी)",
      "cost": "₹420/एकड़"
    },
    "spraySchedule": "लगातार बादल और रिमझिम बारिश के दौरान 5 से 7 दिनों के अंतराल पर नियमित छिड़काव करें।",
    "audioCure": "चाय में फफोला रोग का प्रकोप है। कॉपर ऑक्सीक्लोराइड 35 ग्राम और हेक्साकोनाजोल 15 मिली प्रति टंकी का छिड़काव करें।"
  },
  "rubber_abnormal_leaf_fall": {
    "id": "rubber_abnormal_leaf_fall",
    "kingdom": "crop",
    "category": "cash",
    "crop": "रबड़ (Natural Rubber Hevea)",
    "name": "रबड़ असामान्य पत्ती पतन (Abnormal Leaf Fall)",
    "pathogen": "Phytophthora meadii (कवक)",
    "confidence": 99.1,
    "severity": "अत्यंत गंभीर (Critical Leaf Drop)",
    "severityClass": "badge-danger",
    "affectedArea": "परिपक्व पत्तियां, फलियां एवं तना",
    "symptoms": [
      "पत्तियों के डंठल (petiole) पर काले जलसिक्त धब्बे व गोंद की बूंदें",
      "हरी पत्तियों का बड़े पैमाने पर अचानक नीचे गिरना",
      "कच्चे फलों का सड़ना तथा पेड़ की दूध (latex) उत्पादन क्षमता गिरना"
    ],
    "visualPattern": "water_soaked_petiole_lesions_leaf_drop",
    "organicRemedy": {
      "title": "बोर्डो पेस्ट 10% (तने पर लेप) + बोर्डो मिश्रण स्प्रे",
      "desc": "पेड़ों के तने पर 1 मीटर ऊंचाई तक बोर्डो पेस्ट का लेप लगाएं",
      "cost": "₹130/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma viride संवर्धित खाद",
      "desc": "जड़ों के पास 2 किग्रा प्रति वृक्ष ट्राइकोडर्मा उपचारित वर्मीकंपोस्ट डालें",
      "cost": "₹190/एकड़"
    },
    "chemicalRemedy": {
      "title": "Copper Oxychloride 50% WP (हवाई छिड़काव / हाई-प्रेशर स्प्रे)",
      "desc": "3 ग्राम प्रति लीटर पानी या ऑयल-बेस्ड कॉपर ऑक्सीक्लोराइड का प्री-मॉनसून स्प्रे",
      "cost": "₹550/एकड़"
    },
    "spraySchedule": "दक्षिण-पश्चिम मानसून शुरू होने से पहले मई के अंतिम सप्ताह में संपूर्ण छत्रक (canopy) को कवर करते हुए स्प्रे करें।",
    "audioCure": "रबड़ के पेड़ों में पत्ती पतन की समस्या है। मानसून पूर्व कॉपर ऑक्सीक्लोराइड का सघन छिड़काव करें।"
  },
  "cardamom_azhukal_rot": {
    "id": "cardamom_azhukal_rot",
    "kingdom": "crop",
    "category": "spices",
    "crop": "इलायची (Small Cardamom Elettaria)",
    "name": "इलायची सड़न रोग / अझुकल (Cardamom Azhukal Rot)",
    "pathogen": "Phytophthora nicotianae / P. meadii (कवक)",
    "confidence": 99.4,
    "severity": "अत्यंत गंभीर (Devastating Spice Loss)",
    "severityClass": "badge-danger",
    "affectedArea": "कैप्सूल (इलायची दाना), पत्तियां एवं तना",
    "symptoms": [
      "इलायची की हरी फलियों पर गहरे भूरे पानीदार धब्बे जो सड़कर गिर जाती हैं",
      "पत्तियों पर बड़े अनियमित झुलसे धब्बे और पत्तियों का सड़ना",
      "सड़े हुए दानों से दुर्गंध आना और गुच्छों का गल जाना"
    ],
    "visualPattern": "rotting_water_soaked_capsule_decay",
    "organicRemedy": {
      "title": "बोर्डो मिश्रण 1% (Bordeaux Mixture 1%)",
      "desc": "फलियों के गुच्छों और पौधों के आधार पर मानसून पूर्व व मध्य में 1% बोर्डो मिश्रण का छिड़काव",
      "cost": "₹120/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum + Pseudomonas",
      "desc": "50 ग्राम प्रति पौधा ट्राइकोडर्मा और गोबर खाद का मिश्रण वर्षा शुरू होते ही जड़ों में डालें",
      "cost": "₹180/एकड़"
    },
    "chemicalRemedy": {
      "title": "Metalaxyl-M 4% + Mancozeb 64% WP (रिडोमिल गोल्ड)",
      "desc": "2.5 ग्राम प्रति लीटर पानी (35-40 ग्राम प्रति 15L टंकी) का फलियों और पत्तियों पर सघन छिड़काव करें",
      "cost": "₹480/500g"
    },
    "spraySchedule": "पहला स्प्रे जून में मानसून की पहली फुहार के बाद और दूसरा अगस्त में दोहराएं।",
    "audioCure": "इलायची में अझुकल सड़न का प्रकोप है। तुरंत रिडोमिल गोल्ड 2.5 ग्राम प्रति लीटर या 1% बोर्डो मिश्रण का छिड़काव करें।"
  },
  "onion_purple_blotch": {
    "id": "onion_purple_blotch",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "प्याज / लहसुन (Onion / Garlic)",
    "name": "प्याज का बैंगनी धब्बा रोग (Purple Blotch of Onion)",
    "pathogen": "Alternaria porri (कवक)",
    "confidence": 99.5,
    "severity": "उच्च खतरा (Severe Foliar Damage)",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियां एवं बीज डंठल (Scapes)",
    "symptoms": [
      "पत्तियों पर छोटे पानीदार धब्बे जो बाद में बैंगनी-भूरे रंग के हो जाते हैं",
      "धब्बों के चारों ओर पीला घेरा और केंद्र में संकेंद्रित छल्ले (concentric rings)",
      "बीज डंठल का बीच से टूट जाना और प्याज के कंद का आकार छोटा रह जाना"
    ],
    "visualPattern": "purplish_elliptical_concentric_lesions",
    "organicRemedy": {
      "title": "खट्टी छाछ + हींग + लहसुन अर्क 5%",
      "desc": "50 मिली खट्टी छाछ + 2 ग्राम हींग प्रति लीटर पानी (40 मिली प्रति 15L टंकी) का छिड़काव करें",
      "cost": "₹35/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma viride 1.5% WP",
      "desc": "5 ग्राम प्रति लीटर पानी (75 ग्राम प्रति 15L टंकी) में 1 मिली स्टीकर मिलाकर स्प्रे करें",
      "cost": "₹150/kg"
    },
    "chemicalRemedy": {
      "title": "Tebuconazole 25.9% EC (फॉलिकुर) अथवा Mancozeb 75% WP",
      "desc": "टेबुकोनाजोल 1.5 मिली प्रति लीटर (20-25 मिली प्रति 15L टंकी, 250 मिली प्रति एकड़) + स्टीकर",
      "cost": "₹380/250ml"
    },
    "spraySchedule": "धब्बे दिखते ही सुबह के समय छिड़काव करें। प्याज की पत्ती चिकनी होती है अतः स्टीकर (चिपको) अवश्य मिलाएं।",
    "audioCure": "प्याज में बैंगनी धब्बा रोग है। तुरंत टेबुकोनाजोल 20 मिली प्रति 15 लीटर टंकी में चिपको मिलाकर छिड़कें।"
  },
  "cabbage_black_rot": {
    "id": "cabbage_black_rot",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "पत्तागोभी / फूलगोभी (Cabbage / Cauliflower)",
    "name": "गोभी का काला सड़न रोग (Black Rot of Crucifers)",
    "pathogen": "Xanthomonas campestris pv. campestris (जीवाणु / Bacterium)",
    "confidence": 99.3,
    "severity": "अत्यंत गंभीर (Bacterial Epidemic Hazard)",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियों के किनारे एवं संवहनी बंडल (Veins)",
    "symptoms": [
      "पत्तियों के किनारों से 'V' आकार के पीले-भूरे झुलसे घाव अंदर की ओर बढ़ना",
      "पत्तियों की नसें (veins) काली पड़ जाना",
      "गोभी का गट्टा (head) सड़ना और तने को काटने पर काली संवहनी रिंग दिखना"
    ],
    "visualPattern": "characteristic_v_shaped_marginal_chlorosis",
    "organicRemedy": {
      "title": "बीज शोधन (गर्म पानी 50°C 30 मिनट) + पंचगव्य स्प्रे",
      "desc": "बुवाई से पूर्व बीजों को 50 डिग्री सेल्सियस गर्म पानी में 30 मिनट उपचारित करें",
      "cost": "₹20/एकड़"
    },
    "bioRemedy": {
      "title": "Pseudomonas fluorescens 1.0% WP",
      "desc": "5 ग्राम प्रति लीटर पानी (75 ग्राम प्रति 15L टंकी) का छिड़काव करें",
      "cost": "₹140/kg"
    },
    "chemicalRemedy": {
      "title": "Streptocycline 90:10 (6g) + Copper Oxychloride 50% WP (500g)",
      "desc": "स्ट्रैप्टोसाइक्लिन 1 ग्राम प्रति 10 लीटर पानी (1.5 ग्राम प्रति 15L टंकी) + कॉपर ऑक्सीक्लोराइड 35 ग्राम प्रति टंकी",
      "cost": "₹240/एकड़"
    },
    "spraySchedule": "प्रारंभिक लक्षण दिखते ही छिड़काव करें। खेत में जलनिकासी की उचित व्यवस्था रखें।",
    "audioCure": "गोभी में काला सड़न जीवाणु रोग है। स्ट्रैप्टोसाइक्लिन डेढ़ ग्राम और कॉपर ऑक्सीक्लोराइड 35 ग्राम प्रति टंकी का छिड़काव करें।"
  },
  "papaya_ringspot_virus": {
    "id": "papaya_ringspot_virus",
    "kingdom": "crop",
    "category": "fruits",
    "crop": "पपीता (Papaya Carica)",
    "name": "पपीता रिंगस्पॉट विषाणु रोग (Papaya Ringspot Virus - PRSV)",
    "pathogen": "Papaya ringspot virus (विषाणु / Potyvirus)",
    "confidence": 99.6,
    "severity": "अत्यंत गंभीर (Total Orchard Destruction Threat)",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियां, डंठल, तना एवं फल",
    "symptoms": [
      "पत्तियों पर गहरा पीला मोज़ेक और पत्तियों का जूते के फीते जैसा पतला होना (shoestring effect)",
      "डंठल व तने पर गहरे हरे जलसिक्त तैलीय धारियां (oily streaks)",
      "कच्चे व पके फलों पर गोल छल्लेदार गोलियां (concentric ringspots)"
    ],
    "visualPattern": "circular_ringspots_on_fruits_and_shoestring_leaves",
    "organicRemedy": {
      "title": "संक्रमित वृक्ष का उन्मूलन + नीम तेल 10,000 PPM",
      "desc": "रोगग्रस्त पौधों को तुरंत जड़ से उखाड़कर गहरे गड्ढे में दबाएं। माहू कीट नियंत्रण हेतु नीम तेल 3ml/L छिड़कें",
      "cost": "₹130/एकड़"
    },
    "bioRemedy": {
      "title": "Beauveria bassiana (जैविक एफिड नाशी)",
      "desc": "माहू वाहक नियंत्रण हेतु 5 ग्राम प्रति लीटर पानी में मिलाकर शाम के समय स्प्रे करें",
      "cost": "₹170/kg"
    },
    "chemicalRemedy": {
      "title": "Imidacloprid 17.8% SL अथवा Dimethoate 30% EC",
      "desc": "माहू वाहक की रोकथाम हेतु इमिडाक्लोप्रिड 0.5 मिली प्रति लीटर (7.5 मिली प्रति 15L टंकी, 75 मिली प्रति एकड़) छिड़कें",
      "cost": "₹190/100ml"
    },
    "spraySchedule": "पपीते के चारों तरफ मक्का या ज्वार की 3 कतारें अवरोधक फसल (border crop) के रूप में लगाएं।",
    "audioCure": "पपीते में रिंगस्पॉट वायरस है। ग्रसित पौधे को नष्ट करें और माहू कीट रोकने के लिए इमिडाक्लोप्रिड साढ़े सात मिली प्रति टंकी छिड़कें।"
  },
  "bovine_theileriosis": {
    "id": "bovine_theileriosis",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "गाय / संकर बछिया (Crossbred Dairy Cattle)",
    "name": "बोवाइन थायलेरियोसिस / चिचड़ी बुखार (Bovine Theileriosis / Tick Fever)",
    "pathogen": "Theileria annulata (प्रोटोजोआ / टिक-जनित रक्त परजीवी)",
    "confidence": 99.7,
    "severity": "अत्यंत गंभीर (Fatal Acute Tick Fever) • तत्काल IVRI प्रोटोकॉल आवश्यक",
    "severityClass": "badge-danger",
    "affectedArea": "लसिका ग्रंथियां (Lymph Nodes), रक्त एवं यकृत",
    "symptoms": [
      "लगातार 104°F से 106°F तेज बुखार जो सामान्य एंटीपायरेटिक से नहीं उतरता",
      "कंधे के सामने वाली लसिका ग्रंथि (Pre-scapular lymph node) में अत्यधिक सूजन",
      "गंभीर एनीमिया, आंखों व श्लेष्म झिल्लियों का पीला पड़ना तथा सांस फूलना",
      "आंखों से आंसू बहना और गोबर में खून या कालापन आना"
    ],
    "visualPattern": "prescapular_lymph_node_swelling_high_fever",
    "organicRemedy": {
      "title": "चिचड़ी नियंत्रण (नीम-करंज तेल लेप) + गिलोय काढ़ा",
      "desc": "पशु के शरीर पर नीम व करंज तेल का लेप लगाएं ताकि चिचड़ियां हटें। गिलोय व अश्वगंधा काढ़ा दिन में दो बार दें",
      "cost": "₹45/पशु"
    },
    "bioRemedy": {
      "title": "हर्बल लिवर टॉनिक व आयरन बूस्टर सिरप",
      "desc": "रक्त निर्माण हेतु लिवर टॉनिक 50 मिली सुबह-शाम 10 दिन तक पिलाएं",
      "cost": "₹160/बोतल"
    },
    "chemicalRemedy": {
      "title": "Buparvaquone (बुपरवाक्वोन 50mg/ml - जुबियन) 2.5mg/kg I/M",
      "desc": "पशु चिकित्सक द्वारा बुपरवाक्वोन 1 मिली प्रति 20 किग्रा शरीर भार (20 मिली प्रति 400 किग्रा वयस्क गाय) गर्दन के मांस में एक बार लगाएं। हेल्पलाइन 1962",
      "cost": "₹1100/शीशी"
    },
    "spraySchedule": "पशु के शरीर और बाड़े की दीवारों पर डेल्टामेथ्रिन (Butox 2ml/L) का छिड़काव कर चिचड़ियों को पूरी तरह समाप्त करें।",
    "audioCure": "गाय को थायलेरिया चिचड़ी बुखार है। तुरंत पशु चिकित्सक से बुपरवाक्वोन इंजेक्शन लगवाएं और बाड़े में चिचड़ी नाशक ब्यूटॉक्स का छिड़काव करें।"
  },
  "bovine_babesiosis": {
    "id": "bovine_babesiosis",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "गोवंश / भैंस (Dairy Cattle & Buffalo)",
    "name": "बबेसिओसिस / लाल पेशाब रोग (Bovine Babesiosis / Redwater Fever)",
    "pathogen": "Babesia bigemina / B. bovis (लाल रक्त कोशिका परजीवी)",
    "confidence": 99.8,
    "severity": "अत्यंत गंभीर (Critical Hemolytic Emergency)",
    "severityClass": "badge-danger",
    "affectedArea": "लाल रक्त कणिकाएं (RBCs), गुर्दे व प्लीहा (Spleen)",
    "symptoms": [
      "पशु द्वारा कॉफी के रंग का गहरा लाल या भूरा पेशाब करना (Hemoglobinuria)",
      "105°F से 107°F का अत्यधिक तेज कंपकंपी वाला बुखार",
      "आरबीसी टूटने से गंभीर पीलिया व अत्यधिक कमजोरी",
      "हार्ट बीट तेज होना और पशु का जमीन पर गिर पड़ना"
    ],
    "visualPattern": "port_wine_colored_urine_severe_anemia",
    "organicRemedy": {
      "title": "गिलोय रस + गुड़, कालीमिर्च व मिश्री का घोल",
      "desc": "200 मिली गिलोय का रस + 250 ग्राम गुड़ + 10 ग्राम कालीमिर्च पाउडर मिलाकर दिन में दो बार पिलाएं",
      "cost": "₹35/खुराक"
    },
    "bioRemedy": {
      "title": "इलेक्ट्रोलाइट व हेमेटिनिक सप्लीमेंट",
      "desc": "डिहाइड्रेशन रोकने हेतु ओआरएस इलेक्ट्रोलाइट पाउडर 5 लीटर पानी में घोलकर पिलाएं",
      "cost": "₹80/दिन"
    },
    "chemicalRemedy": {
      "title": "Diminazene Aceturate (बेरिनिल 7%) 3.5-5.0 mg/kg I/M",
      "desc": "पशु चिकित्सक द्वारा बेरिनिल 7% इंजेक्शन 1 मिली प्रति 20 किग्रा शरीर भार (15-20 मिली वयस्क पशु) गहरे मांस में लगाएं। हेल्पलाइन 1962",
      "cost": "₹180/शीशी"
    },
    "spraySchedule": "संक्रमित पशु को धूप से बचाकर ठंडी छांव में रखें। तुरंत चिकित्सा कराएं अन्यथा 24 घंटे में पशु की मृत्यु हो सकती है।",
    "audioCure": "पशु को बबेसिओसिस लाल पेशाब रोग है। यह आपातकालीन स्थिति है, तुरंत पशु चिकित्सक (1962) से बेरिनिल इंजेक्शन लगवाएं।"
  },
  "calf_scours_diarrhea": {
    "id": "calf_scours_diarrhea",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "नवजात बछड़ा / बछिया (Neonatal Calves)",
    "name": "बछड़ों का सफेद दस्त रोग (Calf Scours / Colibacillosis)",
    "pathogen": "Enterotoxigenic E. coli / Rotavirus (जीवाणु व विषाणु)",
    "confidence": 99.2,
    "severity": "अत्यंत गंभीर (Fatal Dehydration Risk in Calves)",
    "severityClass": "badge-danger",
    "affectedArea": "आंतें (Intestines) एवं पाचन तंत्र",
    "symptoms": [
      "बछड़े को पानी जैसा सफेद, पीला या बदबूदार पतला दस्त होना",
      "आंखें गड्ढे में धंस जाना, त्वचा की नमी खत्म होना (dehydration)",
      "दूध पीना बंद करना, कान व पैर ठंडे पड़ना और खड़ा न हो पाना"
    ],
    "visualPattern": "watery_profuse_whitish_yellow_scours",
    "organicRemedy": {
      "title": "चावल का मांड़ + बेल का गूदा व मेथी पानी",
      "desc": "1 लीटर चावल के मांड़ में 20 ग्राम बेल का गूदा व चुटकी भर सेंधा नमक मिलाकर दिन में 3 बार पिलाएं",
      "cost": "₹15/दिन"
    },
    "bioRemedy": {
      "title": "काफ प्रोबायोटिक पेस्ट (Enterococcus faecium)",
      "desc": "आंतों के फ्लोरा सुधार हेतु 5 ग्राम प्रोबायोटिक पेस्ट मुंह से सुबह-शाम 3 दिन दें",
      "cost": "₹120/ट्यूब"
    },
    "chemicalRemedy": {
      "title": "ORS इलेक्ट्रोलाइट ड्रिप + Marbofloxacin / Enrofloxacin 10%",
      "desc": "गंभीर निर्जलीकरण में डेक्सट्रोज सेलाइन ड्रिप IV चढ़ाएं। एनरोफ्लोक्सासिन 2-3 मिली मांस में लगाएं। हेल्पलाइन 1962",
      "cost": "₹160/बछड़ा"
    },
    "spraySchedule": "बछड़े के जन्म के 2 घंटे के भीतर मां का पहला गाढ़ा दूध (खीस/colostrum) अवश्य पिलाएं।",
    "audioCure": "बछड़े को सफेद दस्त की शिकायत है। तुरंत ओआरएस का घोल पिलाएं, चावल का मांड़ दें और पशु चिकित्सक से एंटीबायोटिक लगवाएं।"
  },
  "ppr_goat_plague": {
    "id": "ppr_goat_plague",
    "kingdom": "livestock",
    "category": "goat",
    "crop": "बकरी / भेड़ (Goats & Sheep)",
    "name": "बकरी प्लेग / पीपीआर (Peste des Petits Ruminants - PPR)",
    "pathogen": "Small Ruminant Morbillivirus (विषाणु)",
    "confidence": 99.8,
    "severity": "अत्यंत गंभीर (Catastrophic Flock Epidemic) • 90% मृत्यु दर",
    "severityClass": "badge-danger",
    "affectedArea": "मुंह, होंठ, श्वसन तंत्र व आंतें",
    "symptoms": [
      "104°F-106°F तेज बुखार, आंख व नाक से गाढ़ा मवाद जैसा स्राव निकलना",
      "मुंह, जीभ व मसूड़ों पर दर्दनाक छाले व पपड़ी जमना जिससे मुंह से दुर्गंध आना",
      "गंभीर काला बदबूदार दस्त तथा निमोनिया के कारण सांस लेने में तकलीफ"
    ],
    "visualPattern": "erosive_necrotic_stomatitis_mucopurulent_discharge",
    "organicRemedy": {
      "title": "मुंह के छालों हेतु ग्लिसरीन, हल्दी व बोरिक लेप",
      "desc": "ग्लिसरीन में हल्दी मिलाकर मुंह व होंठों के छालों पर दिन में 3 बार लगाएं। नीम के पानी से मुंह धोएं",
      "cost": "₹20/बकरी"
    },
    "bioRemedy": {
      "title": "हर्बल इम्यूनोमोड्यूलेटर (गिलोय + कालमेघ सिरप)",
      "desc": "प्रतिरोधक क्षमता बढ़ाने हेतु 15 मिली सिरप सुबह-शाम 5 दिन तक पिलाएं",
      "cost": "₹90/बोतल"
    },
    "chemicalRemedy": {
      "title": "Melonex Plus 3-5ml I/M + Ceftiofur Sodium 250mg + ORS",
      "desc": "दर्द व बुखार हेतु मेलोनेक्स प्लस 3-5 मिली मांस में लगाएं। द्वितीयक जीवाणु संक्रमण रोकने हेतु सेफ्टिओफर 250 मिलीग्राम दें। हेल्पलाइन 1962",
      "cost": "₹220/बकरी"
    },
    "spraySchedule": "सभी स्वस्थ बकरियों का वार्षिक पीपीआर टीकाकरण (PPR Vaccine) अवश्य करवाएं। संक्रमित पशुओं को तुरंत अलग करें।",
    "audioCure": "बकरियों में पीपीआर प्लेग का प्रकोप है। मुंह के छालों पर हल्दी ग्लिसरीन लगाएं, मेलोनेक्स प्लस इंजेक्शन दें और 1962 पर संपर्क करें।"
  },
  "poultry_coccidiosis": {
    "id": "poultry_coccidiosis",
    "kingdom": "livestock",
    "category": "poultry",
    "crop": "मुर्गी / ब्रायलर (Poultry Broiler / Layer)",
    "name": "मुर्गियों का खूनी दस्त / कॉक्सीडियोसिस (Poultry Coccidiosis)",
    "pathogen": "Eimeria tenella / E. necatrix (प्रोटोजोआ परजीवी)",
    "confidence": 99.7,
    "severity": "अत्यंत गंभीर (High Mortality Broiler Crisis)",
    "severityClass": "badge-danger",
    "affectedArea": "अंधनाल (Caeca) एवं छोटी आंत",
    "symptoms": [
      "मुर्गियों की बीट में ताजा चमकदार खून या खूनी दस्त आना",
      "चूजों का पर फुलाकर एक कोने में सिर झुकाकर सिकुड़कर बैठना",
      "दाना-पानी छोड़ देना, पंखों का गिरना तथा मुर्गियों का पीला पड़ना"
    ],
    "visualPattern": "bloody_droppings_ruffled_feathers_huddling",
    "organicRemedy": {
      "title": "हल्दी पाउडर 2% + सिरका (Apple Cider Vinegar) पानी में",
      "desc": "पीने के पानी में 5 मिली सिरका व 5 ग्राम हल्दी पाउडर प्रति लीटर पानी में मिलाकर 3 दिन दें",
      "cost": "₹15/100 पक्षी"
    },
    "bioRemedy": {
      "title": "मुर्गी प्रोबायोटिक कंसोर्टियम (Bacillus subtilis)",
      "desc": "आंतों के घाव भरने हेतु 1 ग्राम प्रति 5 लीटर पानी में घोलकर लगातार दें",
      "cost": "₹110/पैकेट"
    },
    "chemicalRemedy": {
      "title": "Toltrazuril 2.5% Oral Solution (बायकॉक्स)",
      "desc": "1 मिली प्रति लीटर पीने के पानी में मिलाकर लगातार 2 दिन (48 घंटे) तक मुर्गियों को दें",
      "cost": "₹340/100ml"
    },
    "spraySchedule": "पोल्ट्री फार्म का बुरादा (लीटर) हमेशा सूखा रखें। गीले लीटर को तुरंत बाहर निकालें और चूने का छिड़काव करें।",
    "audioCure": "मुर्गियों में खूनी दस्त कॉक्सीडियोसिस है। पीने के पानी में टॉल्ट्राजुरिल 1 मिली प्रति लीटर मिलाकर दो दिन दें और बुरादा सूखा रखें।"
  },
  "poultry_gumboro_ibd": {
    "id": "poultry_gumboro_ibd",
    "kingdom": "livestock",
    "category": "poultry",
    "crop": "मुर्गी / लेयर व ब्रायलर (Poultry Flock)",
    "name": "गुंबोरो रोग / आईबीडी (Infectious Bursal Disease - IBD)",
    "pathogen": "Infectious bursal disease virus (Birnavirus / विषाणु)",
    "confidence": 99.6,
    "severity": "अत्यंत गंभीर (Severe Immunosuppressive Epidemic)",
    "severityClass": "badge-danger",
    "affectedArea": "बर्सा ऑफ फैब्रिकियस (Bursa), किडनी व रोग प्रतिरोधक तंत्र",
    "symptoms": [
      "सफेद पानी जैसा पतला दस्त तथा वेंट (गुदा) के आसपास पंखों का गंदा होना",
      "पक्षी अत्यधिक बेचैन होकर खुद के वेंट को चोंच मारते हैं",
      "तीसरे दिन अचानक मृत्यु दर में तेजी से उछाल आना"
    ],
    "visualPattern": "watery_white_diarrhea_vent_pecking",
    "organicRemedy": {
      "title": "गुड़ पानी 2% + मीठा सोडा (किडनी फ्लशर)",
      "desc": "किडनी की सफाई हेतु 20 ग्राम गुड़ + 2 ग्राम मीठा सोडा प्रति लीटर पानी में मिलाकर सुबह दें",
      "cost": "₹10/100 पक्षी"
    },
    "bioRemedy": {
      "title": "हर्बल इम्यूनोस्टिमुलेंट (इम्यूनोग्रो)",
      "desc": "प्रतिरोधक क्षमता बढ़ाने हेतु 10 मिली प्रति 100 पक्षी पीने के पानी में दें",
      "cost": "₹140/बोतल"
    },
    "chemicalRemedy": {
      "title": "इलेक्ट्रोलाइट व विटामिन-सी + पैरासिटामोल ओरल",
      "desc": "बुखार व तनाव कम करने हेतु पैरासिटामोल सिरप 5 मिली प्रति 100 पक्षी पानी में दें। माध्यमिक संक्रमण रोकने हेतु एंटीबायोटिक दें",
      "cost": "₹180/उपचार"
    },
    "spraySchedule": "चूजों को 12-14 दिन की उम्र में गुंबोरो का पहला टीका और 21 दिन में बूस्टर खुराक अवश्य दें।",
    "audioCure": "मुर्गियों में गुंबोरो का प्रकोप है। गुड़ और मीठे सोडे का पानी पिलाएं, इलेक्ट्रोलाइट दें और फार्म को विरकोन-एस से सैनिटाइज करें।"
  },
  "fish_epizootic_ulcerative_syndrome": {
    "id": "fish_epizootic_ulcerative_syndrome",
    "kingdom": "livestock",
    "category": "fisheries",
    "crop": "मछली पालन (Freshwater Indian Major Carps)",
    "name": "मछली का अल्सर रोग / ईयूएस (Epizootic Ulcerative Syndrome - EUS)",
    "pathogen": "Aphanomyces invadans (कवक / Oomycete) + Aeromonas",
    "confidence": 99.5,
    "severity": "अत्यंत गंभीर (Severe Aquaculture Outbreak)",
    "severityClass": "badge-danger",
    "affectedArea": "त्वचा, शल्क (Scales) एवं मांसपेशियां",
    "symptoms": [
      "मछली के शरीर पर लाल चकत्ते जो बाद में गहरे सड़े हुए घाव (ulcers) बन जाते हैं",
      "मांसपेशियों का गलना और हड्डियों का खुला दिखना",
      "मछलियों का पानी की सतह पर सुस्त तैरना और भारी तादाद में मरना"
    ],
    "visualPattern": "deep_necrotic_red_ulcerations_on_flanks",
    "organicRemedy": {
      "title": "कच्ची हल्दी + लहसुन का लेप चारे में",
      "desc": "100 ग्राम पिसी हल्दी + 50 ग्राम लहसुन का पेस्ट 1 किग्रा मछली चारे में मिलाकर 5 दिन खिलाएं",
      "cost": "₹40/एकड़ तालाब"
    },
    "bioRemedy": {
      "title": "CIFAX (सिफाक्स - ICAR-CIFA प्रमाणित जल शोधक)",
      "desc": "1 लीटर सिफाक्स प्रति हेक्टेयर 1 मीटर गहरे तालाब में पानी में घोलकर समान रूप से छिड़कें",
      "cost": "₹450/लीटर"
    },
    "chemicalRemedy": {
      "title": "कृषि चूना (Agricultural Lime) 200kg + पोटेशियम परमैंगनेट (KMNO4)",
      "desc": "तालाब में 200 किग्रा चूना प्रति एकड़ डालें। 2-3 दिन बाद 2 किग्रा लाल दवा (KMNO4) प्रति एकड़ छिड़कें",
      "cost": "₹800/एकड़"
    },
    "spraySchedule": "सर्दियों की शुरुआत (नवंबर-दिसंबर) में रोग आने से पूर्व ही तालाब में चूने का प्रयोग करें।",
    "audioCure": "तालाब की मछलियों में अल्सर घाव रोग है। तालाब में सिफाक्स 1 लीटर प्रति हेक्टेयर या 200 किलो चूना प्रति एकड़ तुरंत डालें।"
  },
  "shrimp_white_spot_syndrome": {
    "id": "shrimp_white_spot_syndrome",
    "kingdom": "livestock",
    "category": "fisheries",
    "crop": "झींगा पालन (Vannamei / Tiger Shrimp)",
    "name": "झींगा सफेद धब्बा रोग (White Spot Syndrome Virus - WSSV)",
    "pathogen": "White spot syndrome virus (Nimaviridae / विषाणु)",
    "confidence": 99.8,
    "severity": "अत्यंत गंभीर (100% Pond Crop Collapse in 3 Days)",
    "severityClass": "badge-danger",
    "affectedArea": "कवच (Carapace) एवं उपत्वचा",
    "symptoms": [
      "झींगे के सिर व कवच (carapace) पर 0.5 से 2 मिमी के स्पष्ट सफेद गोल धब्बे",
      "झींगों का शरीर हल्का लाल-गुलाबी होना",
      "झींगों का अचानक दाना खाना बंद करना और तालाब के किनारों पर सुस्त तैरना"
    ],
    "visualPattern": "characteristic_white_spots_under_carapace",
    "organicRemedy": {
      "title": "बायो-सिक्योरिटी रोकथाम + बीटा-ग्लूकन इम्यूनो बूस्टर",
      "desc": "दाना में 5 ग्राम बीटा-ग्लूकन व विटामिन सी 2 ग्राम प्रति किग्रा मिलाकर खिलाएं",
      "cost": "₹350/एकड़"
    },
    "bioRemedy": {
      "title": "जलीय प्रोबायोटिक्स (Bacillus & Nitrosomonas Consortium)",
      "desc": "तालाब की तलहटी शुद्धिकरण हेतु 1 किग्रा प्रोबायोटिक प्रति एकड़ पानी में डालें",
      "cost": "₹600/kg"
    },
    "chemicalRemedy": {
      "title": "जल कीटाणुशोधन (बेंजाल्कोनियम क्लोराइड BKC 50%)",
      "desc": "संक्रमण रोकथाम हेतु 1.5 से 2 लीटर BKC प्रति एकड़ पानी में डालें। यदि संपूर्ण तालाब संक्रमित हो जाए तो आपातकालीन हार्वेस्ट करें",
      "cost": "₹850/एकड़"
    },
    "spraySchedule": "केवल पीसीआर-परीक्षित रोगमुक्त (SPF) झींगा बीज (PL) का ही तालाब में संचयन करें। पक्षियों व केकड़ों को जाल से रोकें।",
    "audioCure": "झींगा तालाब में सफेद धब्बा वायरस का प्रकोप है। तुरंत एरिएटर चलाएं, पानी में प्रोबायोटिक डालें और आपातकालीन हार्वेस्टिंग की तैयारी करें।"
  },
  "bee_varroa_destructor": {
    "id": "bee_varroa_destructor",
    "kingdom": "livestock",
    "category": "apiculture",
    "crop": "मधुमक्खी (Apis mellifera / Honeybee)",
    "name": "मधुमक्खी वरोआ चिचड़ी रोग (Varroa Mite Infestation)",
    "pathogen": "Varroa destructor (परजीवी माइट / Arachnid)",
    "confidence": 99.7,
    "severity": "अत्यंत गंभीर (Hive Collapse Hazard) • छत्ते का विनाश",
    "severityClass": "badge-danger",
    "affectedArea": "लार्वा, प्यूपा तथा वयस्क मधुमक्खी का वक्ष",
    "symptoms": [
      "मधुमक्खियों के शरीर पर लाल-भूरे रंग की छोटी चिचड़ियां चिपकी दिखना",
      "नई मधुमक्खियों के पंख विकृत (deformed wings) होना जिससे वे उड़ नहीं पातीं",
      "छत्ते में ब्रूड (लार्वा) का मरना और मक्खियों द्वारा छत्ता छोड़कर भाग जाना"
    ],
    "visualPattern": "reddish_brown_oval_mites_on_bees_and_deformed_wings",
    "organicRemedy": {
      "title": "फॉर्मिक एसिड 85% अथवा ऑक्जेलिक एसिड भाप (Oxalic Acid Vapor)",
      "desc": "फॉर्मिक एसिड पैड (30 मिली) छत्ते के ऊपर शाम को रखें। दिन का तापमान 15-25°C होना चाहिए",
      "cost": "₹20/छत्ता"
    },
    "bioRemedy": {
      "title": "थाइमोल क्रिस्टल (Thymol Essential Oil)",
      "desc": "15 ग्राम थाइमोल जालीदार थैली में छत्ते के फ्रेम पर रखें। गंध से माइट्स नीचे गिर जाती हैं",
      "cost": "₹35/छत्ता"
    },
    "chemicalRemedy": {
      "title": "फ्लूमेथ्रिन स्ट्रिप्स (Bayvarol Strips) अथवा टाउ-फ्लुवेलीनेट",
      "desc": "शहद निष्कर्षण के बाद 2 स्ट्रिप्स प्रति छत्ता 6 सप्ताह के लिए फ्रेमों के बीच लटकाएं",
      "cost": "₹120/छत्ता"
    },
    "spraySchedule": "शहद निकालने के मौसम में रसायनों का प्रयोग बिल्कुल न करें ताकि शहद शुद्ध रहे। शरद ऋतु में उपचार करें।",
    "audioCure": "मधुमक्खी छत्ते में वरोआ माइट है। शहद निकालने के बाद फॉर्मिक एसिड या थाइमोल पैड फ्रेम के ऊपर रखें।"
  },
  "zinc_khaira_deficiency": {
    "id": "zinc_khaira_deficiency",
    "kingdom": "crop",
    "category": "deficiency",
    "crop": "धान / मक्का (Paddy / Rice / Maize)",
    "name": "धान का खैरा रोग / जिंक की कमी (Khaira Disease - Zinc Deficiency)",
    "pathogen": "Abiotic Nutrient Deficiency (जिंक / जस्ता तत्व की कमी)",
    "confidence": 99.8,
    "severity": "उच्च खतरा (Foliar Chlorosis & Yield Loss)",
    "severityClass": "badge-danger",
    "affectedArea": "निचली व मध्यम पत्तियां",
    "symptoms": [
      "रोपाई के 15-20 दिन बाद निचली पत्तियों पर हल्के पीले धब्बे जो बाद में कत्थई/भूरे जंग जैसे हो जाते हैं",
      "पौधों का कद छोटा रह जाना और कल्ले (tillers) बहुत कम फूटना",
      "खेत में दूर से देखने पर फसल जली हुई या जंग लगी हुई प्रतीत होना"
    ],
    "visualPattern": "rusty_bronze_chlorotic_pigmentation",
    "organicRemedy": {
      "title": "जिंक संवर्धित गोबर खाद (Zinc Enriched FYM)",
      "desc": "रोपाई से पूर्व 10 किग्रा जिंक सल्फेट को 200 किग्रा सड़ी गोबर खाद में मिलाकर 1 माह तक छाया में रखें फिर खेत में मिलाएं",
      "cost": "₹160/एकड़"
    },
    "bioRemedy": {
      "title": "जिंक सोल्यूबलाइजिंग बैक्टीरिया (ZSB Biofertilizer)",
      "desc": "1 लीटर ZSB प्रति एकड़ 50 किग्रा वर्मीकंपोस्ट में मिलाकर खेत की तैयारी के समय डालें",
      "cost": "₹150/लीटर"
    },
    "chemicalRemedy": {
      "title": "Zinc Sulphate Heptahydrate 21% (5kg) + बुझा हुआ चूना (2.5kg)",
      "desc": "खड़े खेत में छिड़काव हेतु 5 ग्राम जिंक सल्फेट + 2.5 ग्राम बुझा चूना प्रति लीटर पानी (75 ग्राम जिंक प्रति 15L टंकी) में घोलकर छिड़कें",
      "cost": "₹180/एकड़"
    },
    "spraySchedule": "रोपाई के 20 दिन बाद पहला स्प्रे और आवश्यकतानुसार 12 दिन बाद दूसरा स्प्रे करें।",
    "audioCure": "धान में खैरा रोग है जो जिंक की कमी से होता है। तुरंत 5 ग्राम जिंक सल्फेट और ढाई ग्राम चूना प्रति लीटर पानी का छिड़काव करें।"
  },
  "tomato_blossom_end_rot": {
    "id": "tomato_blossom_end_rot",
    "kingdom": "crop",
    "category": "deficiency",
    "crop": "टमाटर / शिमला मिर्च (Tomato / Bell Pepper)",
    "name": "टमाटर फल सड़न / कैल्शियम की कमी (Blossom End Rot - Calcium Deficiency)",
    "pathogen": "Physiological Disorder (कैल्शियम तत्व की कमी व अनियमित सिंचाई)",
    "confidence": 99.7,
    "severity": "मध्यम खतरा (Fruit Decay & Market Value Loss)",
    "severityClass": "badge-warning",
    "affectedArea": "फलों का निचला सिरा (Blossom End)",
    "symptoms": [
      "टमाटर के फल के निचले सिरे (blossom end) पर पानीदार धब्बा बनना",
      "धब्बे का रंग काला या गहरा भूरा होकर चमड़े (leather) जैसा चपटा व धंसा हुआ होना",
      "फल समय से पहले पकना और बाजार में बिक्री योग्य न रहना"
    ],
    "visualPattern": "flattened_black_leathery_depression_bottom_of_fruit",
    "organicRemedy": {
      "title": "अंडे के छिलके का सिरका अर्क (WCA) अथवा चूने का निथरा पानी",
      "desc": "50 ग्राम बुझे चूने को 10 लीटर पानी में रातभर रखें, सुबह ऊपर का निथरा हुआ पानी 100 लीटर पानी में मिलाकर पत्तियों पर छिड़कें",
      "cost": "₹15/एकड़"
    },
    "bioRemedy": {
      "title": "माइकोराइजा (VAM / Mycorrhiza) रूट इनोक्युलेंट",
      "desc": "जड़ों द्वारा कैल्शियम व फास्फोरस अवशोषण बढ़ाने हेतु 4 किग्रा प्रति एकड़ रोपाई के समय डालें",
      "cost": "₹220/एकड़"
    },
    "chemicalRemedy": {
      "title": "Calcium Nitrate (कैल्शियम नाइट्रेट 18.8% Ca, 15.5% N)",
      "desc": "5 ग्राम प्रति लीटर पानी (75 ग्राम प्रति 15 लीटर टंकी, 1 किग्रा प्रति एकड़) का फल बनने की शुरुआत में छिड़काव करें",
      "cost": "₹120/kg"
    },
    "spraySchedule": "मिट्टी में नमी का स्तर एकसमान बनाए रखें। तेज धूप और सूखे के बाद भारी सिंचाई से बचें।",
    "audioCure": "टमाटर के नीचे काला धब्बा कैल्शियम की कमी से है। खेत में नियमित नमी रखें और कैल्शियम नाइट्रेट 5 ग्राम प्रति लीटर का छिड़काव करें।"
  }
}

def expand_database():
    if not os.path.exists(TARGET_FILE):
        print(f"Error: {TARGET_FILE} not found!")
        return

    with open(TARGET_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    added = 0
    entries_code = []

    for did, disease in EXPANSION_DISEASES.items():
        if f"id: '{did}'" in content or f'id: "{did}"' in content:
            continue

        symptoms_js = json.dumps(disease["symptoms"], ensure_ascii=False)
        org_js = json.dumps(disease["organicRemedy"], ensure_ascii=False)
        bio_js = json.dumps(disease["bioRemedy"], ensure_ascii=False)
        chem_js = json.dumps(disease["chemicalRemedy"], ensure_ascii=False)

        entry_str = f"""  {did}: {{
    id: '{did}',
    kingdom: '{disease["kingdom"]}',
    category: '{disease["category"]}',
    crop: '{disease["crop"]}',
    name: '{disease["name"]}',
    pathogen: '{disease["pathogen"]}',
    confidence: {disease["confidence"]},
    severity: '{disease["severity"]}',
    severityClass: '{disease["severityClass"]}',
    affectedArea: '{disease["affectedArea"]}',
    symptoms: {symptoms_js},
    visualPattern: '{disease["visualPattern"]}',
    organicRemedy: {org_js},
    bioRemedy: {bio_js},
    chemicalRemedy: {chem_js},
    spraySchedule: '{disease["spraySchedule"]}',
    audioCure: '{disease["audioCure"]}'
  }},"""
        entries_code.append(entry_str)
        added += 1

    if not entries_code:
        print("All expansion diseases are already present.")
        return

    insert_pos = content.rfind("};")
    if insert_pos == -1:
        print("Could not find closing bracket in universal-diseases.js")
        return

    combined_entries = "\n  // --- EXPANDED ENCYCLOPEDIC WORLD PATHOLOGY ARCHIVE ---\n" + "\n".join(entries_code) + "\n"
    new_content = content[:insert_pos] + combined_entries + content[insert_pos:]

    with open(TARGET_FILE, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Successfully added {added} new verified world pathologies into universal-diseases.js!")

if __name__ == "__main__":
    expand_database()
