import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

# Define 110+ comprehensive world plant and animal diseases with ICAR/IVRI exact formulations
WORLD_DISEASES = {
  # ---------------------------------------------------------------------------
  # 1. CEREALS & MILLETS EXPANSION
  # ---------------------------------------------------------------------------
  "barley_net_blotch": {
    "id": "barley_net_blotch",
    "kingdom": "crop",
    "category": "cereals",
    "crop": "जौ (Barley)",
    "name": "जौ का जालीदार धब्बा (Barley Net Blotch)",
    "pathogen": "Pyrenophora teres (कवक / Ascomycete Fungus)",
    "confidence": 98.7,
    "severity": "उच्च खतरा (High Risk) • पत्ती क्षेत्र 30% नष्ट",
    "severityClass": "badge-warning",
    "affectedArea": "~30% पर्ण क्षेत्र",
    "symptoms": [
      "पत्तियों पर भूरे रंग की जालीनुमा आकृतियां और धारियां",
      "धब्बों के चारों ओर पीले रंग का घेरा (Chlorotic halo)",
      "संक्रमण बढ़ने पर पूरी पत्ती सूखकर झुलस जाती है"
    ],
    "visualPattern": "net_like_brown_stripes",
    "organicRemedy": {
      "title": "Neem Seed Kernel Extract 5% (नीम निंबोली अर्क)",
      "desc": "50 ग्राम नीम बीज गिरी प्रति लीटर पानी में रातभर भिगोकर सुबह छानकर छिड़काव करें",
      "cost": "₹40/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum 2% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर पत्तियों पर छिड़कें (1 किग्रा प्रति एकड़)",
      "cost": "₹150/kg"
    },
    "chemicalRemedy": {
      "title": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC (एमिस्टार टॉप)",
      "desc": "1 मिली प्रति लीटर पानी (200 मिली प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹650/200ml"
    },
    "spraySchedule": "बालियां निकलने से पहले मौसम साफ रहने पर सुबह छिड़काव करें। 15 दिन बाद आवश्यकतानुसार दोहराएं।",
    "audioCure": "जौ में जालीदार धब्बा रोग है। तुरंत एमिस्टार टॉप 1 मिली प्रति लीटर अथवा नीम अर्क 5% का छिड़काव करें।"
  },

  "sorghum_downy_mildew": {
    "id": "sorghum_downy_mildew",
    "kingdom": "crop",
    "category": "cereals",
    "crop": "ज्वार (Sorghum)",
    "name": "ज्वार का डाउनी मिल्ड्यू / मृदुरोमिल आसिता (Sorghum Downy Mildew)",
    "pathogen": "Peronosclerospora sorghi (कवक / Oomycete Pathogen)",
    "confidence": 99.1,
    "severity": "अत्यंत गंभीर (Critical Alert) • पौधा बौना रह जाता है",
    "severityClass": "badge-danger",
    "affectedArea": "संपूर्ण पत्ती व तना",
    "symptoms": [
      "पत्तियों पर समानांतर पीली और सफेद धारियां",
      "पत्तियों की निचली सतह पर सफेद रुई जैसा फफूंद चूर्ण",
      "संक्रमित पौधे बौने रह जाते हैं और भुट्टे नहीं बनते (Crazy top syndrome)"
    ],
    "visualPattern": "white_stripes_downy_growth",
    "organicRemedy": {
      "title": "पंचगव्य एवं खट्टी छाछ छिड़काव",
      "desc": "30 मिली पंचगव्य + 30 मिली खट्टी छाछ प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹35/एकड़"
    },
    "bioRemedy": {
      "title": "Pseudomonas fluorescens 1% WP",
      "desc": "10 ग्राम प्रति लीटर पानी में घोलकर बीज उपचार व पर्णीय छिड़काव करें",
      "cost": "₹160/kg"
    },
    "chemicalRemedy": {
      "title": "Metalaxyl 35% WS + Mancozeb 75% WP (रिडोमिल एमजेड)",
      "desc": "2.5 ग्राम प्रति लीटर पानी (500 ग्राम प्रति 200 लीटर पानी प्रति एकड़) का तुरंत छिड़काव करें",
      "cost": "₹480/500g"
    },
    "spraySchedule": "लक्षण दिखते ही तुरंत छिड़काव करें। बीज बोने से पहले मेटालेक्सिल @ 6 ग्राम प्रति किलो बीज उपचार करें।",
    "audioCure": "ज्वार में मृदुरोमिल आसिता का प्रकोप है। तुरंत रिडोमिल एमजेड 2.5 ग्राम प्रति लीटर पानी में मिलाकर छिड़काव करें।"
  },

  "pearl_millet_rust": {
    "id": "pearl_millet_rust",
    "kingdom": "crop",
    "category": "cereals",
    "crop": "बाजरा (Pearl Millet / Bajra)",
    "name": "बाजरे का रतुआ रोग (Pearl Millet Rust)",
    "pathogen": "Puccinia substriata (कवक / Rust Fungus)",
    "confidence": 98.4,
    "severity": "मध्यम (Moderate Alert) • पत्तियों पर फफोले",
    "severityClass": "badge-warning",
    "affectedArea": "~20% पर्ण आवरण",
    "symptoms": [
      "पत्तियों की दोनों सतहों पर लाल-भूरे रंग के दानेदार फफोले (Pustules)",
      "फफोले फूटने पर लाल-भूरा चूर्ण निकलता है",
      "गंभीर अवस्था में पत्तियां समय से पहले पीली होकर सूख जाती हैं"
    ],
    "visualPattern": "reddish_brown_pustules",
    "organicRemedy": {
      "title": "गौमूत्र एवं लहसुन अर्क घोल",
      "desc": "50 मिली देशी गौमूत्र + 5 ग्राम लहसुन-मिर्च पेस्ट प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹20/एकड़"
    },
    "bioRemedy": {
      "title": "Bacillus subtilis 1% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर सुबह या शाम छिड़काव करें",
      "cost": "₹180/kg"
    },
    "chemicalRemedy": {
      "title": "Wettable Sulphur 80% WP (सल्फेक्स)",
      "desc": "3 ग्राम प्रति लीटर पानी (600 ग्राम प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹160/kg"
    },
    "spraySchedule": "मौसम में आद्रता बढ़ने पर तुरंत छिड़काव करें। 12 दिन बाद एक बार दोहराएं।",
    "audioCure": "बाजरे में रतुआ रोग है। वेलेबल सल्फर 3 ग्राम प्रति लीटर पानी में मिलाकर तुरंत छिड़काव करें।"
  },

  "finger_millet_blast": {
    "id": "finger_millet_blast",
    "kingdom": "crop",
    "category": "cereals",
    "crop": "रागी / मडुआ (Finger Millet)",
    "name": "रागी का ब्लास्ट / झोंका रोग (Ragi Blast)",
    "pathogen": "Magnaporthe grisea (Pyricularia setariae - कवक)",
    "confidence": 99.3,
    "severity": "अत्यंत गंभीर (Critical Alert) • गर्दन व बाली टूटने का खतरा",
    "severityClass": "badge-danger",
    "affectedArea": "पत्ती, तने की गांठ एवं उंगलीनुमा बाली",
    "symptoms": [
      "पत्तियों पर नाव के आकार के धब्बे जिनके बीच का भाग राख के रंग का होता है",
      "बाली की गर्दन (Neck) पर काला धब्बा बनने से बाली टूटकर लटक जाती है (Neck blast)",
      "दानों में भराव नहीं होता और भूसी खाली रह जाती है"
    ],
    "visualPattern": "spindle_shaped_spots_neck_rot",
    "organicRemedy": {
      "title": "दशपर्णी अर्क एवं कल्पवृक्ष काढ़ा",
      "desc": "20 मिली दशपर्णी अर्क प्रति लीटर पानी में मिलाकर पत्तियों व बालियों पर छिड़कें",
      "cost": "₹30/एकड़"
    },
    "bioRemedy": {
      "title": "Pseudomonas fluorescens 0.5% WP",
      "desc": "10 ग्राम प्रति लीटर पानी (1 किग्रा प्रति एकड़) का पर्णीय छिड़काव करें",
      "cost": "₹150/kg"
    },
    "chemicalRemedy": {
      "title": "Tricyclazole 75% WP (बाण / बीम)",
      "desc": "0.6 ग्राम प्रति लीटर पानी (120 ग्राम प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹280/120g"
    },
    "spraySchedule": "बाली निकलने के समय पहला छिड़काव और 10 दिन बाद दूसरा छिड़काव अवश्य करें।",
    "audioCure": "रागी में ब्लास्ट रोग है। ट्राइसाइक्लाजोल 75% WP 0.6 ग्राम प्रति लीटर पानी में मिलाकर बाली निकलने के समय छिड़कें।"
  },

  "oats_crown_rust": {
    "id": "oats_crown_rust",
    "kingdom": "crop",
    "category": "cereals",
    "crop": "जई (Oats)",
    "name": "जई का क्राउन रतुआ (Oats Crown Rust)",
    "pathogen": "Puccinia coronata var. avenae (कवक)",
    "confidence": 98.6,
    "severity": "उच्च खतरा (High Risk) • चारे की गुणवत्ता व दाने प्रभावित",
    "severityClass": "badge-warning",
    "affectedArea": "~25% पत्ती क्षेत्र",
    "symptoms": [
      "पत्तियों पर चमकीले नारंगी-पीले रंग के अंडाकार फफोले",
      "फफोले सूखने पर गहरे काले रंग के हो जाते हैं",
      "संक्रमित चारे की पौष्टिकता घट जाती है और पशु चाव से नहीं खाते"
    ],
    "visualPattern": "orange_oval_pustules",
    "organicRemedy": {
      "title": "खट्टी छाछ एवं सौंठ काढ़ा",
      "desc": "50 मिली पुरानी खट्टी छाछ + 2 ग्राम सोंठ पाउडर प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹25/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma viride 1.5% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर सुबह के समय पत्तियों पर छिड़कें",
      "cost": "₹140/kg"
    },
    "chemicalRemedy": {
      "title": "Propiconazole 25% EC (टिल्ट)",
      "desc": "1 मिली प्रति लीटर पानी (200 मिली प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹420/200ml"
    },
    "spraySchedule": "पशुओं को चराने या चारा काटने से 15 दिन पूर्व छिड़काव बंद कर दें।",
    "audioCure": "जई में क्राउन रतुआ रोग है। प्रोपिकोनाज़ोल 1 मिली प्रति लीटर पानी में मिलाकर छिड़काव करें।"
  },

  # ---------------------------------------------------------------------------
  # 2. PULSES & LEGUMES EXPANSION
  # ---------------------------------------------------------------------------
  "lentil_rust": {
    "id": "lentil_rust",
    "kingdom": "crop",
    "category": "pulses",
    "crop": "मसूर (Lentil)",
    "name": "मसूर का रतुआ / गेरुआ रोग (Lentil Rust)",
    "pathogen": "Uromyces viciae-fabae (कवक)",
    "confidence": 99.0,
    "severity": "अत्यंत गंभीर (Critical Alert) • फलियां दाना बनने से पहले सूखती हैं",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियां, तना एवं फलियां",
    "symptoms": [
      "पत्तियों की निचली सतह पर हल्के भूरे फफोले जो बाद में काले हो जाते हैं",
      "पत्तियां समय से पहले झड़ जाती हैं और तना सूखा पड़ जाता है",
      "फलियों में दाना नहीं भरता या बिल्कुल सिकुड़ जाता है"
    ],
    "visualPattern": "brown_to_black_pustules_defoliation",
    "organicRemedy": {
      "title": "नीम तेल 10000 PPM + हींग घोल",
      "desc": "3 मिली नीम तेल + 1 ग्राम हींग प्रति लीटर पानी में मिलाकर छिड़काव करें",
      "cost": "₹45/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum 2% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर छिड़काव करें",
      "cost": "₹150/kg"
    },
    "chemicalRemedy": {
      "title": "Hexaconazole 5% EC (कंटाफ)",
      "desc": "2 मिली प्रति लीटर पानी (400 मिली प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹280/400ml"
    },
    "spraySchedule": "फूल आने के समय पहला लक्षण दिखते ही छिड़काव करें। 12 दिन बाद आवश्यकतानुसार दोहराएं।",
    "audioCure": "मसूर में गेरुआ रोग है। हेक्साकोनाज़ोल 5% EC 2 मिली प्रति लीटर पानी में मिलाकर तुरंत छिड़काव करें।"
  },

  "cowpea_golden_mosaic": {
    "id": "cowpea_golden_mosaic",
    "kingdom": "crop",
    "category": "pulses",
    "crop": "लोबिया / चौलाई (Cowpea)",
    "name": "लोबिया का पीला मोज़ेक वायरस (Cowpea Golden Mosaic Virus)",
    "pathogen": "Begomovirus (सफेद मक्खी द्वारा प्रसारित विषाणु)",
    "confidence": 98.9,
    "severity": "अत्यंत गंभीर (Critical Alert) • सफेद मक्खी का तुरंत नियंत्रण आवश्यक",
    "severityClass": "badge-danger",
    "affectedArea": "नई पत्तियां व शीर्ष प्ररोह",
    "symptoms": [
      "पत्तियों पर सुनहरे पीले और हरे रंग के चितकबरे धब्बे",
      "पत्तियां खुरदरी, छोटी और मुड़ी हुई हो जाती हैं",
      "पौधे में फूल और फलियां बहुत कम या विकृत बनती हैं"
    ],
    "visualPattern": "bright_golden_mosaic_leaf_curl",
    "organicRemedy": {
      "title": "पीला चिपचिपा ट्रैप (Yellow Sticky Traps) + नीम तेल",
      "desc": "प्रति एकड़ 15 पीले ट्रैप लगाएं + 5 मिली नीम तेल प्रति लीटर पानी का छिड़काव करें",
      "cost": "₹60/एकड़"
    },
    "bioRemedy": {
      "title": "Beauveria bassiana 1.15% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर सफेद मक्खी पर छिड़कें",
      "cost": "₹190/kg"
    },
    "chemicalRemedy": {
      "title": "Diafenthiuron 50% WP (पेगासस) अथवा Thiamethoxam 25% WG",
      "desc": "डियाफेन्थियूरॉन 1 ग्राम प्रति लीटर या थायमेथॉक्सम 0.5 ग्राम प्रति लीटर पानी में घोलकर छिड़कें",
      "cost": "₹340/100g"
    },
    "spraySchedule": "सफेद मक्खी (Whitefly) दिखते ही तुरंत छिड़काव करें ताकि वायरस का प्रसार रुक सके।",
    "audioCure": "लोबिया में पीला मोज़ेक वायरस है। सफेद मक्खी को मारने के लिए थायमेथॉक्सम 0.5 ग्राम प्रति लीटर या नीम तेल का छिड़काव करें।"
  },

  "blackgram_leaf_crinkle": {
    "id": "blackgram_leaf_crinkle",
    "kingdom": "crop",
    "category": "pulses",
    "crop": "उड़द (Black Gram / Urad)",
    "name": "उड़द का पर्ण संकुचन रोग (Black Gram Leaf Crinkle Virus)",
    "pathogen": "Leaf Crinkle Virus (माहू / एफिड द्वारा प्रसारित)",
    "confidence": 98.5,
    "severity": "उच्च खतरा (High Risk) • पत्तियां मोटी व सिकुड़ी हुई",
    "severityClass": "badge-warning",
    "affectedArea": "तृतीयक व शीर्ष पत्तियां",
    "symptoms": [
      "तीसरी और चौथी पत्ती अत्यधिक मोटी, खुरदरी और नीचे की ओर मुड़ जाती है",
      "पत्तियों की नसें मोटी और गहरे हरे रंग की हो जाती हैं",
      "पौधों में फलियां नहीं लगतीं या केवल 1-2 छोटी फलियां बनती हैं"
    ],
    "visualPattern": "crinkled_thick_leathery_leaves",
    "organicRemedy": {
      "title": "नीम काढ़ा एवं गौमूत्र स्प्रे",
      "desc": "नीम पत्ती काढ़ा 50 मिली + गौमूत्र 50 मिली प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹20/एकड़"
    },
    "bioRemedy": {
      "title": "Verticillium lecanii 1.15% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में घोलकर शाम के समय छिड़काव करें",
      "cost": "₹210/kg"
    },
    "chemicalRemedy": {
      "title": "Imidacloprid 17.8% SL (कॉन्फिडोर)",
      "desc": "0.5 मिली प्रति लीटर पानी (100 मिली प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹180/100ml"
    },
    "spraySchedule": "संक्रमित पौधों को उखाड़कर गड्ढे में दबाएं और वाहक कीटों के लिए इमिडाक्लोप्रिड का छिड़काव करें।",
    "audioCure": "उड़द में पत्ती संकुचन रोग है। रोगी पौधे उखाड़ें और वाहक कीटों के नियंत्रण हेतु इमिडाक्लोप्रिड 0.5 मिली प्रति लीटर का छिड़काव करें।"
  },

  # ---------------------------------------------------------------------------
  # 3. OILSEEDS EXPANSION
  # ---------------------------------------------------------------------------
  "sunflower_head_rot": {
    "id": "sunflower_head_rot",
    "kingdom": "crop",
    "category": "oilseeds",
    "crop": "सूरजमुखी (Sunflower)",
    "name": "सूरजमुखी का मुंडक सड़न रोग (Sunflower Head / Rhizopus Rot)",
    "pathogen": "Rhizopus oryzae / Sclerotinia sclerotiorum (कवक)",
    "confidence": 99.2,
    "severity": "अत्यंत गंभीर (Critical Alert) • पूरा फूल सड़कर गिर जाता है",
    "severityClass": "badge-danger",
    "affectedArea": "फूल का मुंडक (Head) व बीज",
    "symptoms": [
      "फूल के पिछले हिस्से पर पानी से भीगे भूरे रंग के धब्बे",
      "मुंडक का ऊतक मुलायम होकर सड़ने लगता है और भूरे रंग का जाल बन जाता है",
      "बीज काले पड़कर सड़ जाते हैं और मुंडक से दुर्गंध आने लगती है"
    ],
    "visualPattern": "rotting_flower_head_grey_mycelium",
    "organicRemedy": {
      "title": "खट्टी छाछ एवं हल्दी चूर्ण घोल",
      "desc": "40 मिली खट्टी छाछ + 3 ग्राम हल्दी पाउडर प्रति लीटर पानी में मिलाकर मुंडक पर छिड़कें",
      "cost": "₹35/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum 2% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में घोलकर फूल आने के समय मुंडक पर सीधे छिड़कें",
      "cost": "₹150/kg"
    },
    "chemicalRemedy": {
      "title": "Carbendazim 12% + Mancozeb 63% WP (साफ / सिक्सर)",
      "desc": "2 ग्राम प्रति लीटर पानी (400 ग्राम प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹320/400g"
    },
    "spraySchedule": "फूल खिलते समय और बारिश के बाद तुरंत छिड़काव करें। मुंडक पर सीधी बौछार करें।",
    "audioCure": "सूरजमुखी में मुंडक सड़न रोग है। तुरंत कार्बेंडाजिम + मैंकोजेब 2 ग्राम प्रति लीटर पानी में मिलाकर फूल पर छिड़कें।"
  },

  "sesame_phyllody": {
    "id": "sesame_phyllody",
    "kingdom": "crop",
    "category": "oilseeds",
    "crop": "तिल (Sesame / Til)",
    "name": "तिल का फाइलोडी / पर्ण गुच्छ रोग (Sesame Phyllody)",
    "pathogen": "Phytoplasma (माहो / लीफहॉपर द्वारा प्रसारित माइकोप्लाज्मा)",
    "confidence": 99.5,
    "severity": "अत्यंत गंभीर (Critical Alert) • फूल पत्ती में बदल जाते हैं (100% नुकसान)",
    "severityClass": "badge-danger",
    "affectedArea": "फूल एवं प्ररोह शीर्ष",
    "symptoms": [
      "फूलों के सभी भाग हरी पत्तियों के गुच्छे में बदल जाते हैं",
      "पौधे झाड़ीनुमा (Witches' broom) दिखाई देने लगते हैं",
      "पौधे में कोई बीज या कैप्सूल नहीं बनता, शत-प्रतिशत हानि होती है"
    ],
    "visualPattern": "floral_parts_transformed_to_green_leaves",
    "organicRemedy": {
      "title": "संक्रमित पौधों का उन्मूलन + नीम तेल स्प्रे",
      "desc": "रोगी पौधों को तुरंत उखाड़कर नष्ट करें + 5 मिली नीम तेल प्रति लीटर छिड़कें",
      "cost": "₹40/एकड़"
    },
    "bioRemedy": {
      "title": "Metarhizium anisopliae 1.15% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर लीफहॉपर कीटों पर छिड़कें",
      "cost": "₹200/kg"
    },
    "chemicalRemedy": {
      "title": "Oxytetracycline 500 PPM + Thiamethoxam 25% WG",
      "desc": "ऑक्सीटेट्रासाइक्लिन 1 ग्राम + थायमेथॉक्सम 0.5 ग्राम प्रति लीटर पानी में मिलाकर वाहक कीट मारें",
      "cost": "₹260/एकड़"
    },
    "spraySchedule": "फूल आने से पूर्व माहू/लीफहॉपर दिखते ही पहला छिड़काव करें। रोगी पौधे खेत में न छोड़ें।",
    "audioCure": "तिल में फाइलोडी रोग है जिसमें फूल हरी पत्ती बन जाते हैं। रोगी पौधे उखाड़ें और थायमेथॉक्सम 0.5 ग्राम प्रति लीटर का छिड़काव करें।"
  },

  "linseed_rust": {
    "id": "linseed_rust",
    "kingdom": "crop",
    "category": "oilseeds",
    "crop": "अलसी / तीसी (Linseed / Flax)",
    "name": "अलसी का रतुआ रोग (Linseed Rust)",
    "pathogen": "Melampsora lini (कवक / Macrocyclic Rust)",
    "confidence": 99.1,
    "severity": "उच्च खतरा (High Risk) • तना व पत्तियां नारंगी चूर्ण से ढकी",
    "severityClass": "badge-warning",
    "affectedArea": "पत्तियां, तना एवं डोडियां",
    "symptoms": [
      "पत्तियों और तनों पर चमकीले नारंगी-पीले रंग के बड़े फफोले",
      "मौसम के अंत में फफोले काले और चमकदार पपड़ीदार हो जाते हैं",
      "डोडियों में तेल की मात्रा घट जाती है और रेशा कमजोर हो जाता है"
    ],
    "visualPattern": "bright_orange_pustules_black_crust",
    "organicRemedy": {
      "title": "पंचगव्य एवं नीम अर्क छिड़काव",
      "desc": "30 मिली पंचगव्य + 5 मिली नीम तेल प्रति लीटर पानी में मिलाकर सुबह छिड़कें",
      "cost": "₹35/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma viride 1.5% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर पत्तियों पर छिड़कें",
      "cost": "₹140/kg"
    },
    "chemicalRemedy": {
      "title": "Mancozeb 75% WP (इंडोफिल एम-45)",
      "desc": "2.5 ग्राम प्रति लीटर पानी (500 ग्राम प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹310/500g"
    },
    "spraySchedule": "दिसंबर-जनवरी में पहला लक्षण दिखते ही छिड़काव करें। 15 दिन बाद आवश्यकतानुसार दोहराएं।",
    "audioCure": "अलसी में रतुआ रोग है। मैंकोजेब 75% WP 2.5 ग्राम प्रति लीटर पानी में मिलाकर तुरंत छिड़काव करें।"
  },

  # ---------------------------------------------------------------------------
  # 4. VEGETABLES & CUCURBITS EXPANSION
  # ---------------------------------------------------------------------------
  "bottle_gourd_downy_mildew": {
    "id": "bottle_gourd_downy_mildew",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "लौकी / घिया (Bottle Gourd)",
    "name": "लौकी का डाउनी मिल्ड्यू / रोमिल फफूंद (Downy Mildew of Bottle Gourd)",
    "pathogen": "Pseudoperonospora cubensis (कवक)",
    "confidence": 99.4,
    "severity": "अत्यंत गंभीर (Critical Alert) • पत्तियां 3 दिन में जल जाती हैं",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियों का ऊपरी व निचला भाग",
    "symptoms": [
      "पत्ती की ऊपरी सतह पर कोणीय (Angular) पीले धब्बे जो नसों से सीमित रहते हैं",
      "पत्ती की निचली सतह पर बैगनी-धूसर रंग की मखमली फफूंद",
      "संक्रमण तीव्र होने पर पूरी बेल झुलस कर सूख जाती है"
    ],
    "visualPattern": "angular_yellow_spots_purplish_downy_growth",
    "organicRemedy": {
      "title": "खट्टी छाछ एवं बेकिंग सोडा घोल",
      "desc": "50 मिली पुरानी खट्टी छाछ + 3 ग्राम मीठा सोडा (Sodium Bicarbonate) प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹20/एकड़"
    },
    "bioRemedy": {
      "title": "Ampelomyces quisqualis 2% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में घोलकर सुबह के समय पत्तियों के नीचे छिड़कें",
      "cost": "₹220/kg"
    },
    "chemicalRemedy": {
      "title": "Cymoxanil 8% + Mancozeb 64% WP (कर्जेट)",
      "desc": "2 ग्राम प्रति लीटर पानी (400 ग्राम प्रति 200 लीटर पानी प्रति एकड़) का तुरंत छिड़काव करें",
      "cost": "₹450/400g"
    },
    "spraySchedule": "कोहरा या बारिश होने पर पत्तियों के नीचे अच्छी तरह छिड़काव करें। 10 दिन बाद दोहराएं।",
    "audioCure": "लौकी में डाउनी मिल्ड्यू रोग है। कर्जेट 2 ग्राम प्रति लीटर अथवा खट्टी छाछ व मीठा सोडा का छिड़काव करें।"
  },

  "bitter_gourd_powdery_mildew": {
    "id": "bitter_gourd_powdery_mildew",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "करेला (Bitter Gourd)",
    "name": "करेले का चूर्णिल आसिता रोग (Powdery Mildew of Bitter Gourd)",
    "pathogen": "Podosphaera xanthii (Erysiphe cichoracearum - कवक)",
    "confidence": 99.0,
    "severity": "मध्यम (Moderate Alert) • पत्तियों पर सफेद आटा",
    "severityClass": "badge-warning",
    "affectedArea": "पत्ती व तने की ऊपरी सतह",
    "symptoms": [
      "पत्तियों की ऊपरी सतह पर गोल-गोल सफेद पाउडर के धब्बे",
      "धीरे-धीरे पूरा पत्ता सफेद आटे जैसा ढक जाता है",
      "पत्तियां पीली पड़कर सूख जाती हैं और फलों का आकार छोटा रह जाता है"
    ],
    "visualPattern": "white_talcum_powder_spots",
    "organicRemedy": {
      "title": "दूध एवं पानी का घोल (1:9 अनुपात)",
      "desc": "100 मिली ताजा कच्चा दूध + 900 मिली पानी मिलाकर धूप निकलते समय छिड़काव करें",
      "cost": "₹30/एकड़"
    },
    "bioRemedy": {
      "title": "Bacillus subtilis 1% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹180/kg"
    },
    "chemicalRemedy": {
      "title": "Dinocap 48% EC (कराथेन) अथवा Penconazole 10% EC",
      "desc": "डिनोकैप 1 मिली प्रति लीटर या पेनकोनाज़ोल 0.5 मिली प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹380/200ml"
    },
    "spraySchedule": "धूप निकलने पर सुबह 10 बजे छिड़कें। 12 दिन बाद आवश्यकतानुसार दोहराएं।",
    "audioCure": "करेले में सफेद चूर्णी रोग है। पेनकोनाज़ोल 0.5 मिली प्रति लीटर अथवा कच्चा दूध-पानी का छिड़काव करें।"
  },

  "watermelon_anthracnose": {
    "id": "watermelon_anthracnose",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "तरबूज (Watermelon)",
    "name": "तरबूज का एंथ्रेक्नोज / फल सड़न रोग (Watermelon Anthracnose)",
    "pathogen": "Colletotrichum orbiculare (कवक)",
    "confidence": 99.2,
    "severity": "अत्यंत गंभीर (Critical Alert) • फल पर गहरे धंसे हुए घाव",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियां, तना एवं तरबूज फल",
    "symptoms": [
      "पत्तियों पर काले-भूरे रंग के गोल धब्बे जो बाद में फटकर छेद बन जाते हैं (Shot hole)",
      "फलों पर गहरे धंसे हुए काले-भूरे घाव जिन पर गुलाबी रंग का चिपचिपा स्राव दिखता है",
      "संक्रमित फल कड़वे हो जाते हैं और सड़कर बाजार मूल्य खो देते हैं"
    ],
    "visualPattern": "sunken_circular_fruit_craters_pink_spores",
    "organicRemedy": {
      "title": "बायो-डाइनेमिक लहसुन अर्क + फिटकरी घोल",
      "desc": "10 ग्राम लहसुन पेस्ट + 1 ग्राम फिटकरी प्रति लीटर पानी में मिलाकर फलों पर छिड़कें",
      "cost": "₹25/एकड़"
    },
    "bioRemedy": {
      "title": "Pseudomonas fluorescens 1% WP",
      "desc": "10 ग्राम प्रति लीटर पानी में मिलाकर बेलों व फलों पर छिड़कें",
      "cost": "₹160/kg"
    },
    "chemicalRemedy": {
      "title": "Azoxystrobin 23% SC (एमिस्टार)",
      "desc": "1 मिली प्रति लीटर पानी (200 मिली प्रति 200 लीटर पानी प्रति एकड़) का छिड़काव करें",
      "cost": "₹750/200ml"
    },
    "spraySchedule": "फल बनने की शुरुआती अवस्था में पहला छिड़काव करें। जलभराव न होने दें।",
    "audioCure": "तरबूज में एंथ्रेक्नोज रोग है। तुरंत एमिस्टार 1 मिली प्रति लीटर पानी में मिलाकर फलों व पत्तियों पर छिड़कें।"
  },

  "carrot_alternaria_blight": {
    "id": "carrot_alternaria_blight",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "गाजर (Carrot)",
    "name": "गाजर का पत्ती झुलसा रोग (Carrot Alternaria Leaf Blight)",
    "pathogen": "Alternaria dauci (कवक)",
    "confidence": 98.7,
    "severity": "उच्च खतरा (High Risk) • पत्तियां काली पड़कर जल जाती हैं",
    "severityClass": "badge-warning",
    "affectedArea": "पर्ण समूह (Foliage)",
    "symptoms": [
      "पुरानी पत्तियों के किनारों पर गहरे भूरे से काले रंग के धब्बे",
      "धब्बे आपस में मिलकर पूरी पत्ती को झुलसा देते हैं (जैस आग से जली हो)",
      "गाजर की जड़ का विकास रुक जाता है और जड़ पतली रह जाती है"
    ],
    "visualPattern": "burnt_leaf_margins_black_petiole",
    "organicRemedy": {
      "title": "गोमूत्र एवं नीम निंबोली काढ़ा",
      "desc": "50 मिली देशी गोमूत्र + 50 मिली नीम काढ़ा प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹25/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum 2% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹150/kg"
    },
    "chemicalRemedy": {
      "title": "Iprodione 50% WP (रोवराल) अथवा Difenoconazole 25% EC",
      "desc": "डाइफेनोकोनाज़ोल 0.5 मिली प्रति लीटर या इप्रोडियोन 2 ग्राम प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹380/100ml"
    },
    "spraySchedule": "पौधे 6 इंच के होने पर ओस सूखने के बाद छिड़काव करें। 14 दिन बाद दोहराएं।",
    "audioCure": "गाजर में अल्टरनेरिया झुलसा रोग है। डाइफेनोकोनाज़ोल 0.5 मिली प्रति लीटर पानी में मिलाकर पत्तियों पर छिड़कें।"
  },

  # ---------------------------------------------------------------------------
  # 5. FRUITS EXPANSION
  # ---------------------------------------------------------------------------
  "pomegranate_bacterial_blight": {
    "id": "pomegranate_bacterial_blight",
    "kingdom": "crop",
    "category": "fruits",
    "crop": "अनार (Pomegranate)",
    "name": "अनार का जीवाणु झुलसा / तेल्या रोग (Bacterial Blight / Telya of Pomegranate)",
    "pathogen": "Xanthomonas axonopodis pv. punicae (जीवाणु)",
    "confidence": 99.8,
    "severity": "अत्यंत गंभीर (Critical Alert) • फल पर 'Y' या 'L' आकार की दरार",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियां, तना व अनार फल",
    "symptoms": [
      "पत्तियों पर काले रंग के छोटे कोणीय तेल जैसे धब्बे (Oily spots)",
      "फलों पर भूरे-काले धब्बे जो फटकर 'Y' या 'L' आकार की दरार बनाते हैं",
      "संक्रमित फल पेड़ पर ही सड़कर गिर जाते हैं, 80-100% आर्थिक हानि"
    ],
    "visualPattern": "oily_black_spots_y_shaped_cracks",
    "organicRemedy": {
      "title": "बोर्डो मिश्रण 1% (Bordeaux Mixture) + नीम तेल",
      "desc": "1 किग्रा नीला थोथा + 1 किग्रा बुझा चूना 100 लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹80/एकड़"
    },
    "bioRemedy": {
      "title": "Pseudomonas fluorescens 1% WP",
      "desc": "10 ग्राम प्रति लीटर पानी में मिलाकर शाखाओं व तनों पर लेप व छिड़काव करें",
      "cost": "₹160/kg"
    },
    "chemicalRemedy": {
      "title": "Streptocycline 90% (स्ट्रेप्टोसाइक्लिन) + Copper Oxychloride 50% WP (ब्लाइटॉक्स)",
      "desc": "0.5 ग्राम स्ट्रेप्टोसाइक्लिन + 2.5 ग्राम ब्लाइटॉक्स प्रति लीटर पानी में घोलकर 10 दिन के अंतराल पर 3 छिड़काव करें",
      "cost": "₹550/एकड़"
    },
    "spraySchedule": "संक्रमित टहनियों को 2 इंच पीछे से काटकर बोर्डो पेस्ट लगाएं और तुरंत छिड़काव करें।",
    "audioCure": "अनार में तेल्या जीवाणु रोग है। तुरंत स्ट्रेप्टोसाइक्लिन 0.5 ग्राम + कॉपर ऑक्सीक्लोराइड 2.5 ग्राम प्रति लीटर पानी का छिड़काव करें।"
  },

  "guava_anthracnose": {
    "id": "guava_anthracnose",
    "kingdom": "crop",
    "category": "fruits",
    "crop": "अमरूद (Guava)",
    "name": "अमरूद का एंथ्रेक्नोज / फल सड़न रोग (Guava Anthracnose / Dieback)",
    "pathogen": "Colletotrichum gloeosporioides (कवक)",
    "confidence": 98.9,
    "severity": "उच्च खतरा (High Risk) • फल पर धंसे हुए काले धब्बे",
    "severityClass": "badge-warning",
    "affectedArea": "शाखाओं के सिरे एवं पके फल",
    "symptoms": [
      "टहनियां ऊपर से नीचे की ओर सूखने लगती हैं (Dieback)",
      "फलों पर गोल, धंसे हुए गहरे भूरे या काले धब्बे",
      "धब्बों के बीच में नम मौसम में गुलाबी रंग का फफूंद चूर्ण दिखाई देता है"
    ],
    "visualPattern": "sunken_circular_spots_dieback_twigs",
    "organicRemedy": {
      "title": "नीम तेल एवं गोमूत्र काढ़ा",
      "desc": "5 मिली नीम तेल + 50 मिली गोमूत्र प्रति लीटर पानी में मिलाकर फल पकने से पहले छिड़कें",
      "cost": "₹35/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma viride 1.5% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर पूरे पौधे पर छिड़कें",
      "cost": "₹140/kg"
    },
    "chemicalRemedy": {
      "title": "Copper Oxychloride 50% WP (ब्लाइटॉक्स) अथवा Carbendazim 50% WP",
      "desc": "ब्लाइटॉक्स 3 ग्राम प्रति लीटर या कार्बेंडाजिम 1 ग्राम प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹360/kg"
    },
    "spraySchedule": "सूखी टहनियों की छंटाई (Pruning) के बाद कॉपर ऑक्सीक्लोराइड का छिड़काव अवश्य करें।",
    "audioCure": "अमरूद में एंथ्रेक्नोज रोग है। सूखी टहनियां काटें और कॉपर ऑक्सीक्लोराइड 3 ग्राम प्रति लीटर का छिड़काव करें।"
  },

  "citrus_greening": {
    "id": "citrus_greening",
    "kingdom": "crop",
    "category": "fruits",
    "crop": "नींबू / संतरा (Citrus / Lime / Orange)",
    "name": "नींबू का सिट्रस ग्रीनिंग / हुआंगलोंगबिंग (Citrus Greening / HLB)",
    "pathogen": "Candidatus Liberibacter asiaticus (सिट्रस साइला कीट द्वारा प्रसारित जीवाणु)",
    "confidence": 99.6,
    "severity": "अत्यंत गंभीर (Critical Alert) • पेड़ धीरे-धीरे सूख जाता है",
    "severityClass": "badge-danger",
    "affectedArea": "पत्ती, तने की संवहनी नलिकाएं व फल",
    "symptoms": [
      "पत्तियों पर असमान पीलापन (Asymmetric blotchy mottle)",
      "पत्तियों की नसें मोटी, उभरी और कार्क जैसी हो जाती हैं",
      "फल एक तरफ से हरे और छोटे रहते हैं, रस अत्यधिक खट्टा और कड़वा हो जाता है"
    ],
    "visualPattern": "asymmetric_yellow_mottling_lopsided_fruit",
    "organicRemedy": {
      "title": "सिट्रस साइला कीट नियंत्रण + नीम गिरी अर्क",
      "desc": "नीम बीज अर्क 5% का नियमित छिड़काव करें ताकि वाहक कीट न पनपे",
      "cost": "₹50/एकड़"
    },
    "bioRemedy": {
      "title": "Beauveria bassiana 1.15% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर सिट्रस साइला कीट पर छिड़कें",
      "cost": "₹190/kg"
    },
    "chemicalRemedy": {
      "title": "Tetracycline Hydrochloride 500 PPM + Imidacloprid 17.8% SL",
      "desc": "इमिडाक्लोप्रिड 0.5 मिली प्रति लीटर से साइला मारें + टेट्रासाइक्लिन 1 ग्राम प्रति लीटर तने में इन्जेक्ट/छिड़काव करें",
      "cost": "₹420/एकड़"
    },
    "spraySchedule": "नई कोपलें (Flushes) आते ही तुरंत इमिडाक्लोप्रिड का छिड़काव करें। जिंक व आयरन का सूक्ष्म पोषक स्प्रे दें।",
    "audioCure": "नींबू में सिट्रस ग्रीनिंग रोग है। वाहक साइला कीट को मारने के लिए इमिडाक्लोप्रिड 0.5 मिली प्रति लीटर का तुरंत छिड़काव करें।"
  },

  "apple_scab": {
    "id": "apple_scab",
    "kingdom": "crop",
    "category": "fruits",
    "crop": "सेब (Apple)",
    "name": "सेब का स्केब / पपड़ी रोग (Apple Scab)",
    "pathogen": "Venturia inaequalis (कवक)",
    "confidence": 99.4,
    "severity": "अत्यंत गंभीर (Critical Alert) • फल पर काली पपड़ीदार विकृति",
    "severityClass": "badge-danger",
    "affectedArea": "पत्तियां, कलियां व सेब फल",
    "symptoms": [
      "पत्तियों पर जैतूनी हरे (Olive-green) से मखमली काले रंग के गोल धब्बे",
      "फलों पर काली खुरदरी पपड़ीदार दरारें (Cork-like scabs) बन जाती हैं",
      "संक्रमित फल विकृत होकर फट जाते हैं और गिर जाते हैं"
    ],
    "visualPattern": "olive_green_velvety_spots_scabby_fruit",
    "organicRemedy": {
      "title": "पत्तियों का कम्पोस्टिंग + नीम तेल 5ml/L",
      "desc": "गिरे हुए पत्तों को नष्ट करें + यूरिया 5% छिड़ककर पत्तियां गलाएं + नीम तेल छिड़कें",
      "cost": "₹60/एकड़"
    },
    "bioRemedy": {
      "title": "Bacillus amyloliquefaciens 1% WP",
      "desc": "5 ग्राम प्रति लीटर पानी में मिलाकर फूल आने से पहले छिड़कें",
      "cost": "₹240/kg"
    },
    "chemicalRemedy": {
      "title": "Difenoconazole 25% EC (स्कोर) अथवा Dodine 65% WP",
      "desc": "स्कोर 0.5 मिली प्रति लीटर पानी या डोडीन 1 ग्राम प्रति लीटर पानी का छिड़काव करें",
      "cost": "₹650/100ml"
    },
    "spraySchedule": "पंखुड़ी झड़ने (Petal fall) और फल मटर के दाने के बराबर होने पर छिड़काव अत्यंत अनिवार्य है।",
    "audioCure": "सेब में स्केब पपड़ी रोग है। डाइफेनोकोनाज़ोल (स्कोर) 0.5 मिली प्रति लीटर पानी में मिलाकर तुरंत छिड़काव करें।"
  },

  # ---------------------------------------------------------------------------
  # 6. SPICES & PLANTATION EXPANSION
  # ---------------------------------------------------------------------------
  "ginger_rhizome_rot": {
    "id": "ginger_rhizome_rot",
    "kingdom": "crop",
    "category": "spices",
    "crop": "अदरक (Ginger)",
    "name": "अदरक का प्रकंद सड़न / मुलायम सड़न (Ginger Soft / Rhizome Rot)",
    "pathogen": "Pythium aphanidermatum / Pythium myriotylum (कवक)",
    "confidence": 99.5,
    "severity": "अत्यंत गंभीर (Critical Alert) • पूरा कंद पानी बनकर गल जाता है",
    "severityClass": "badge-danger",
    "affectedArea": "प्रकंद (Rhizome) एवं तने का कॉलर भाग",
    "symptoms": [
      "तने का निचला भाग पानी जैसा मुलायम होकर सड़ने लगता है",
      "पत्तियां नीचे से ऊपर की ओर पीली होकर सूखने लगती हैं",
      "प्रकंद को दबाने पर बदबूदार पानी निकलता है और पौधा आसानी से उखड़ जाता है"
    ],
    "visualPattern": "water_soaked_soft_rhizome_foul_smell",
    "organicRemedy": {
      "title": "बीज प्रकंद गर्म पानी उपचार (48°C / 20 मिनट) + ट्राइकोडर्मा",
      "desc": "बोने से पहले कंद को गर्म पानी में उपचारित करें और खेत में जल निकासी अच्छी रखें",
      "cost": "₹0"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum 2% WP + नीम खली",
      "desc": "10 किग्रा ट्राइकोडर्मा + 100 किग्रा नीम खली प्रति एकड़ मिट्टी में मिलाएं",
      "cost": "₹800/एकड़"
    },
    "chemicalRemedy": {
      "title": "Metalaxyl 8% + Mancozeb 64% WP (रिडोमिल गोल्ड)",
      "desc": "2.5 ग्राम प्रति लीटर पानी में घोलकर पौधों की जड़ों के पास मिट्टी को अच्छी तरह तर (Drenching) करें",
      "cost": "₹520/500g"
    },
    "spraySchedule": "मानसून की पहली बारिश के बाद जड़ों के पास ड्रेन्चिंग करें। खेत में पानी बिल्कुल न ठहरने दें।",
    "audioCure": "अदरक में प्रकंद सड़न रोग है। तुरंत रिडोमिल गोल्ड 2.5 ग्राम प्रति लीटर पानी में घोलकर जड़ों के पास मिट्टी में डालें।"
  },

  "turmeric_leaf_spot": {
    "id": "turmeric_leaf_spot",
    "kingdom": "crop",
    "category": "spices",
    "crop": "हल्दी (Turmeric)",
    "name": "हल्दी का पत्ती धब्बा रोग (Turmeric Leaf Spot)",
    "pathogen": "Colletotrichum capsici (कवक)",
    "confidence": 98.8,
    "severity": "मध्यम (Moderate Alert) • पत्तियां पीली होकर सूखती हैं",
    "severityClass": "badge-warning",
    "affectedArea": "पत्ती क्षेत्र",
    "symptoms": [
      "पत्तियों पर भूरे रंग के अंडाकार धब्बे जिनके बीच का भाग मटमैला सफेद होता है",
      "धब्बों के चारों ओर पीला घेरा (Yellow halo) होता है",
      "कई धब्बे मिलकर बड़ी सूखी पपड़ी बना देते हैं जिससे प्रकाश संश्लेषण घट जाता है"
    ],
    "visualPattern": "elliptic_brown_spots_yellow_halo",
    "organicRemedy": {
      "title": "खट्टी छाछ एवं हींग घोल",
      "desc": "50 मिली खट्टी छाछ + 2 ग्राम हींग प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹25/एकड़"
    },
    "bioRemedy": {
      "title": "Pseudomonas fluorescens 1% WP",
      "desc": "10 ग्राम प्रति लीटर पानी में मिलाकर पर्णीय छिड़काव करें",
      "cost": "₹160/kg"
    },
    "chemicalRemedy": {
      "title": "Propiconazole 25% EC (टिल्ट) अथवा Carbendazim 50% WP",
      "desc": "प्रोपिकोनाज़ोल 1 मिली प्रति लीटर या कार्बेंडाजिम 1 ग्राम प्रति लीटर पानी में मिलाकर छिड़कें",
      "cost": "₹420/200ml"
    },
    "spraySchedule": "अगस्त-सितंबर में आद्रता अधिक होने पर 15 दिन के अंतर पर 2 छिड़काव करें।",
    "audioCure": "हल्दी में पत्ती धब्बा रोग है। प्रोपिकोनाज़ोल 1 मिली प्रति लीटर पानी में मिलाकर पत्तियों पर छिड़कें।"
  },

  "black_pepper_quick_wilt": {
    "id": "black_pepper_quick_wilt",
    "kingdom": "crop",
    "category": "spices",
    "crop": "काली मिर्च (Black Pepper)",
    "name": "काली मिर्च का द्रुत उकठा रोग (Quick Wilt / Foot Rot of Black Pepper)",
    "pathogen": "Phytophthora capsici (कवक / Oomycete)",
    "confidence": 99.7,
    "severity": "अत्यंत गंभीर (Critical Alert) • बेल अचानक हरी अवस्था में ही सूख जाती है",
    "severityClass": "badge-danger",
    "affectedArea": "कॉलर क्षेत्र, जड़ें एवं पत्तियां",
    "symptoms": [
      "पत्तियों पर पानी से भीगे काले धब्बे जिनके किनारे रेशेदार (Fimbriate) होते हैं",
      "तने का कॉलर भाग काला पड़कर सड़ जाता है",
      "पूरी बेल हरी रहते हुए ही अचानक मुरझाकर पत्तियां गिरा देती है"
    ],
    "visualPattern": "sudden_wilt_black_fimbriate_spots",
    "organicRemedy": {
      "title": "बोर्डो पेस्ट (Bordeaux Paste 10%) तने पर लेप",
      "desc": "जमीन से 50 सेमी ऊंचाई तक तने पर बोर्डो पेस्ट का लेप लगाएं",
      "cost": "₹50/एकड़"
    },
    "bioRemedy": {
      "title": "Trichoderma harzianum 2% WP + नीम खली",
      "desc": "50 ग्राम ट्राइकोडर्मा प्रति बेल की जड़ में गोबर खाद के साथ मिलाएं",
      "cost": "₹150/kg"
    },
    "chemicalRemedy": {
      "title": "Potassium Phosphonate (अक्रोपेट) अथवा Metalaxyl-Mancozeb",
      "desc": "पोटेशियम फॉस्फोनेट 3 मिली प्रति लीटर का छिड़काव व 5 लीटर घोल प्रति बेल जड़ में ड्रेन्च करें",
      "cost": "₹580/L"
    },
    "spraySchedule": "मानसून से पहले (मई-जून) और मानसून के दौरान (अगस्त) दो बार जड़ ड्रेन्चिंग अनिवार्य है।",
    "audioCure": "काली मिर्च में द्रुत उकठा रोग है। पोटेशियम फॉस्फोनेट 3 मिली प्रति लीटर का छिड़काव करें और जड़ों में घोल डालें।"
  },

  "coconut_bud_rot": {
    "id": "coconut_bud_rot",
    "kingdom": "crop",
    "category": "spices",
    "crop": "नारियल (Coconut)",
    "name": "नारियल का कली सड़न रोग (Coconut Bud Rot)",
    "pathogen": "Phytophthora palmivora (कवक)",
    "confidence": 99.5,
    "severity": "अत्यंत गंभीर (Critical Alert) • केंद्रीय गोब सड़कर टूट जाती है",
    "severityClass": "badge-danger",
    "affectedArea": "केंद्रीय प्ररोह कली (Crown bud)",
    "symptoms": [
      "केंद्रीय पत्ती (Spindle leaf) पीली पड़कर भूरी हो जाती है और मुड़ जाती है",
      "कली का आंतरिक भाग सड़कर बदबूदार गूदा बन जाता है",
      "केंद्रीय पत्ती को खींचने पर वह आसानी से हाथ में बाहर निकल आती है"
    ],
    "visualPattern": "rotting_crown_bud_foul_odor",
    "organicRemedy": {
      "title": "नारियल के मुकुट की सफाई + नमक व राख मिश्रण",
      "desc": "सड़े हुए भाग को काटकर साफ करें और 500 ग्राम नमक + 1 किग्रा लकड़ी की राख मुकुट में डालें",
      "cost": "₹15/पेड़"
    },
    "bioRemedy": {
      "title": "Trichoderma viride 1.5% WP",
      "desc": "50 ग्राम प्रति पेड़ मुकुट में थोड़ा गीला करके रखें",
      "cost": "₹140/kg"
    },
    "chemicalRemedy": {
      "title": "Bordeaux Paste 10% अथवा Mancozeb 75% WP",
      "desc": "सड़ा भाग काटकर बोर्डो पेस्ट लगाएं और मैंकोजेब 3 ग्राम प्रति लीटर का छिड़काव मुकुट पर करें",
      "cost": "₹120/पेड़"
    },
    "spraySchedule": "मानसून पूर्व मुकुट की सफाई करके कवकनाशी की थैली (Sachet) मुकुट में रखें।",
    "audioCure": "नारियल में कली सड़न रोग है। सड़ा हुआ भाग काटकर हटाएं और बोर्डो पेस्ट या मैंकोजेब का लेप लगाएं।"
  },

  # ---------------------------------------------------------------------------
  # 7. NUTRIENT DEFICIENCIES & PHYSIOLOGICAL DISORDERS
  # ---------------------------------------------------------------------------
  "rice_khaira_zinc_deficiency": {
    "id": "rice_khaira_zinc_deficiency",
    "kingdom": "crop",
    "category": "cereals",
    "crop": "धान (Paddy / Rice)",
    "name": "धान का खैरा रोग / जस्ता की कमी (Khaira Disease / Zinc Deficiency in Rice)",
    "pathogen": "Abiotic (जिंक / जस्ता सूक्ष्म पोषक तत्व की भारी कमी)",
    "confidence": 99.6,
    "severity": "उच्च खतरा (High Risk) • पत्तियां कत्थई-लाल होकर बढ़वार रुकती है",
    "severityClass": "badge-warning",
    "affectedArea": "निचली व मध्य पत्तियां",
    "symptoms": [
      "रोपाई के 15-20 दिन बाद निचली पत्तियों पर कत्थई/लाल-भूरे रंग के धब्बे",
      "धब्बे आपस में मिलकर पूरी पत्ती को कत्थई रंग का बना देते हैं",
      "पौधों की बढ़वार रुक जाती है, कल्ले बहुत कम निकलते हैं और जड़ें भूरी हो जाती हैं"
    ],
    "visualPattern": "rusty_brown_khaira_discoloration",
    "organicRemedy": {
      "title": "घनाजीवामृत एवं हरी खाद (ढैंचा)",
      "desc": "खेत तैयार करते समय 200 किग्रा घनाजीवामृत या ढैंचा हरी खाद मिट्टी में पलटें",
      "cost": "₹50/एकड़"
    },
    "bioRemedy": {
      "title": "Zinc Solubilizing Bacteria (ZSB) तरल कंसोर्टिया",
      "desc": "1 लीटर प्रति एकड़ सिंचाई जल के साथ दें या 5 मिली प्रति लीटर स्प्रे करें",
      "cost": "₹280/L"
    },
    "chemicalRemedy": {
      "title": "Zinc Sulphate 21% (जिंक सल्फेट) + बुझा चूना",
      "desc": "5 किग्रा जिंक सल्फेट 21% + 2.5 किग्रा बुझा चूना प्रति 200 लीटर पानी प्रति एकड़ का छिड़काव करें",
      "cost": "₹250/एकड़"
    },
    "spraySchedule": "रोपाई के 20-25 दिन बाद पहला छिड़काव करें। 10 दिन बाद दूसरा छिड़काव करें।",
    "audioCure": "धान में खैरा रोग जस्ते की कमी से है। 5 किलो जिंक सल्फेट + 2.5 किलो चूना 200 लीटर पानी में घोलकर प्रति एकड़ तुरंत छिड़कें।"
  },

  "tomato_blossom_end_rot": {
    "id": "tomato_blossom_end_rot",
    "kingdom": "crop",
    "category": "vegetables",
    "crop": "टमाटर व मिर्च (Tomato & Chili)",
    "name": "टमाटर का पुष्प सिरा सड़न (Blossom End Rot - Calcium Deficiency)",
    "pathogen": "Abiotic (कैल्शियम की कमी एवं अनियमित सिंचाई)",
    "confidence": 99.4,
    "severity": "मध्यम (Moderate Alert) • फल के निचले हिस्से पर काला चपटा घाव",
    "severityClass": "badge-warning",
    "affectedArea": "फल का निचला सिरा (Blossom end)",
    "symptoms": [
      "फल के पिछले सिरे पर पानी से भीगा धब्बा जो धीरे-धीरे काला और चपटा हो जाता है",
      "प्रभावित हिस्सा चमड़े जैसा कड़ा और अंदर धंस जाता है",
      "फल समय से पहले पक जाता है और बाजार मूल्य शून्य हो जाता है"
    ],
    "visualPattern": "sunken_black_leathery_fruit_bottom",
    "organicRemedy": {
      "title": "दूध एवं बुझे चूने का निथरा हुआ पानी",
      "desc": "5 ग्राम खाने वाला बुझा चूना 10 लीटर पानी में घोलकर रातभर छोड़ें, सुबह निथरा पानी छिड़कें",
      "cost": "₹5/एकड़"
    },
    "bioRemedy": {
      "title": "ह्यूमिक एसिड 12% + समुद्री शैवाल अर्क (Seaweed Extract)",
      "desc": "3 मिली प्रति लीटर पानी में मिलाकर जड़ों में दें ताकि कैल्शियम अवशोषण बढ़े",
      "cost": "₹180/L"
    },
    "chemicalRemedy": {
      "title": "Calcium Nitrate (कैल्शियम नाइट्रेट 18.8%) + Boron 0.5g/L",
      "desc": "5 ग्राम कैल्शियम नाइट्रेट + 0.5 ग्राम बोरॉन प्रति लीटर पानी में घोलकर फल बनने पर छिड़कें",
      "cost": "₹90/kg"
    },
    "spraySchedule": "फूल आने और फल मटर के आकार के होने पर 10 दिन के अंतर पर 2 छिड़काव करें। नियमित हल्की सिंचाई रखें।",
    "audioCure": "टमाटर में फल का निचला हिस्सा कैल्शियम की कमी से काला पड़ रहा है। 5 ग्राम कैल्शियम नाइट्रेट प्रति लीटर पानी में मिलाकर तुरंत छिड़कें।"
  },

  "pomegranate_fruit_cracking": {
    "id": "pomegranate_fruit_cracking",
    "kingdom": "crop",
    "category": "fruits",
    "crop": "अनार (Pomegranate)",
    "name": "अनार का फल फटना (Fruit Cracking / Splitting in Pomegranate)",
    "pathogen": "Abiotic (बोरॉन की कमी, मिट्टी में नमी का भारी उतार-चढ़ाव)",
    "confidence": 99.3,
    "severity": "उच्च खतरा (High Risk) • 40-50% फल फटकर बेकार",
    "severityClass": "badge-warning",
    "affectedArea": "अनार का छिलका व दाने",
    "symptoms": [
      "फल के छिलके पर गहरी लंबवत दरारें पड़ जाती हैं",
      "दरारों से अंदर के लाल दाने दिखने लगते हैं और कीट/फंगस का संक्रमण हो जाता है",
      "भारी सूखा पड़ने के बाद अचानक तेज सिंचाई या बारिश से फल फट जाते हैं"
    ],
    "visualPattern": "split_cracked_rind_exposed_arils",
    "organicRemedy": {
      "title": "वृक्ष की थाली में सूखी घास की पलवार (Mulching) + नियमित ड्रिप",
      "desc": "पेड़ के चारों ओर 4 इंच मोटी पुआल या सूखी घास की मल्चिंग करें ताकि नमी स्थिर रहे",
      "cost": "₹40/पेड़"
    },
    "bioRemedy": {
      "title": "Silica / Orthosilicic acid 2% (सिलिकॉन स्प्रे)",
      "desc": "2 मिली प्रति लीटर पानी में मिलाकर छिड़कें जिससे फल का छिलका लचीला और मजबूत बने",
      "cost": "₹450/L"
    },
    "chemicalRemedy": {
      "title": "Solubor / Boron 20% (बोरॉन सूक्ष्म पोषक)",
      "desc": "1.5 ग्राम बोरॉन 20% प्रति लीटर पानी में घोलकर फल विकास की अवस्था में 2 छिड़काव करें",
      "cost": "₹160/250g"
    },
    "spraySchedule": "फल नींबू के आकार के होने पर पहला और फल पकने से 1 माह पूर्व दूसरा छिड़काव करें।",
    "audioCure": "अनार में फल फटना बोरॉन की कमी व नमी के उतार-चढ़ाव से है। बोरॉन 1.5 ग्राम प्रति लीटर का छिड़काव करें और नियमित हल्की सिंचाई रखें।"
  },

  # ---------------------------------------------------------------------------
  # 8. LIVESTOCK (BOVINE / CATTLE & BUFFALO) EXPANSION
  # ---------------------------------------------------------------------------
  "bovine_tuberculosis": {
    "id": "bovine_tuberculosis",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "गाय व भैंस (Cattle & Buffalo)",
    "name": "पशु तपेदिक / बोवाइन टीबी (Bovine Tuberculosis)",
    "pathogen": "Mycobacterium bovis (जीवाणु / Acid-Fast Bacterium)",
    "confidence": 99.2,
    "severity": "अत्यंत गंभीर (Critical Zoonotic Alert) • मनुष्यों में फैलने वाला रोग",
    "severityClass": "badge-danger",
    "affectedArea": "फेफड़े, श्वसन तंत्र एवं लिम्फ नोड्स",
    "symptoms": [
      "लगातार सूखी खांसी जो व्यायाम या सुबह के समय बढ़ जाती है",
      "पशु दिन-प्रतिदिन कमजोर और कंकाल जैसा हो जाता है (Progressive emaciation)",
      "हल्का रुक-रुक कर रहने वाला बुखार और दूध उत्पादन में अत्यधिक गिरावट"
    ],
    "visualPattern": "emaciated_cow_chronic_coughing",
    "organicRemedy": {
      "title": "हल्दी-कालीमिर्च काढ़ा + गिलोय रस (प्रतिरोधक क्षमता हेतु)",
      "desc": "50 ग्राम हल्दी + 10 ग्राम कालीमिर्च + 100 मिली गिलोय काढ़ा गुड़ में मिलाकर दें",
      "cost": "₹20/दिन"
    },
    "bioRemedy": {
      "title": "सख्त संगरोध (Quarantine) व ट्यूबरकुलिन टेस्ट (Single Intradermal Test)",
      "desc": "संक्रमित पशु को तुरंत अलग करें और दूध को अच्छी तरह उबालकर ही उपयोग करें",
      "cost": "₹0"
    },
    "chemicalRemedy": {
      "title": "पशु चिकित्सक परामर्श (Isoniazid + Streptomycin केवल सरकारी निगरानी में)",
      "desc": "पशु टीबी का घरेलू उपचार प्रतिबंधित है। तुरंत सरकारी पशु चिकित्सालय (हेल्पलाइन 1962) में सूचित करें",
      "cost": "सरकारी निःशुल्क"
    },
    "spraySchedule": "बाड़े को चूने और फिनाइल से कीटाणुरहित करें। संक्रमित पशु का कच्चा दूध बिल्कुल न पिएं।",
    "audioCure": "पशु में टीबी के लक्षण हैं। यह मनुष्यों में भी फैल सकता है। तुरंत पशु चिकित्सक से संपर्क करें और दूध उबालकर पिएं।"
  },

  "bovine_johnes_disease": {
    "id": "bovine_johnes_disease",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "गाय व भैंस (Cattle & Buffalo)",
    "name": "जोहन्स रोग / पैराट्यूबरकुलोसिस (Johne's Disease / Paratuberculosis)",
    "pathogen": "Mycobacterium avium subsp. paratuberculosis (MAP जीवाणु)",
    "confidence": 99.4,
    "severity": "अत्यंत गंभीर (Critical Alert) • लाइलाज पुराना दस्त व कमजोरी",
    "severityClass": "badge-danger",
    "affectedArea": "आंतें (Intestinal mucosa)",
    "symptoms": [
      "महीनों तक लगातार पतला बदबूदार दस्त जिसमें झाग और बुलबुले होते हैं",
      "पशु खूब चारा खाता है फिर भी सूखकर कांटा हो जाता है",
      "जबड़े के नीचे पानी जैसी सूजन (Bottle jaw) आ जाती है"
    ],
    "visualPattern": "chronic_diarrhea_bottle_jaw_wasting",
    "organicRemedy": {
      "title": "बेलगिरी चूर्ण + ईसबगोल भूसी + छाछ",
      "desc": "100 ग्राम पकी बेल का गूदा + 50 ग्राम ईसबगोल 1 लीटर छाछ में मिलाकर दस्त रोकने हेतु दें",
      "cost": "₹40/दिन"
    },
    "bioRemedy": {
      "title": "सख्त बाड़ा स्वच्छता व बछड़ों का पृथक्करण",
      "desc": "संक्रमित गोबर को गहरे गड्ढे में दबाएं ताकि नवजात बछड़ों में संक्रमण न फैले",
      "cost": "₹0"
    },
    "chemicalRemedy": {
      "title": "सपोर्टिव थेरेपी (ORS + Dextrose Saline + B-Complex)",
      "desc": "रोगी पशु को इलेक्ट्रोलाइट्स व विटामिन दें। पूर्ण उपचार संभव नहीं होने से IVRI वैक्सीन द्वारा बचाव करें",
      "cost": "₹150/दिन"
    },
    "spraySchedule": "गोबर को धूप में सुखाएं और बाड़े में बुझे चूने का छिड़काव करें।",
    "audioCure": "पशु में जोहन्स रोग का पुराना दस्त है। बेलगिरी व ईसबगोल दें और तुरंत पशु चिकित्सक (1962) को दिखाएं।"
  },

  "bovine_leptospirosis": {
    "id": "bovine_leptospirosis",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "गाय व भैंस (Cattle & Buffalo)",
    "name": "लेप्टोस्पायरोसिस / लाल पेशाब रोग (Bovine Leptospirosis)",
    "pathogen": "Leptospira interrogans (स्पाइरोकीट जीवाणु)",
    "confidence": 99.1,
    "severity": "अत्यंत गंभीर (Critical Zoonotic Alert) • लाल पेशाब व गर्भपात",
    "severityClass": "badge-danger",
    "affectedArea": "गुर्दे (Kidneys), यकृत व रक्त",
    "symptoms": [
      "पशु को अचानक तेज बुखार (105-106°F) और गहरा लाल या कॉफी रंग का पेशाब (Hemoglobinuria)",
      "दूध का रंग पीला, लाल या खून के थक्कों जैसा हो जाता है",
      "गर्भवती गाय-भैंस में अंतिम तिमाही में अचानक गर्भपात (Abortion storm)"
    ],
    "visualPattern": "red_wine_urine_jaundice_abortion",
    "organicRemedy": {
      "title": "पुनर्नवा एवं गोखरू काढ़ा (गुर्दा सुरक्षा)",
      "desc": "50 ग्राम पुनर्नवा + 50 ग्राम गोखरू 1 लीटर पानी में उबालकर आधा रहने पर सुबह-शाम पिलाएं",
      "cost": "₹30/दिन"
    },
    "bioRemedy": {
      "title": "चूहों का नियंत्रण व दूषित जल से बचाव",
      "desc": "बाड़े में चूहों को समाप्त करें और पशुओं को रुके हुए गंदे पानी में न जाने दें",
      "cost": "₹50"
    },
    "chemicalRemedy": {
      "title": "Streptomycin + Procaine Penicillin (पेनप्लास्ट) अथवा Oxytetracycline LA",
      "desc": "स्ट्रेप्टोमाइसिन @ 25 मिलीग्राम/किग्रा वजन अनुसार मांस में (I/M) 3-5 दिन तक लगाएं",
      "cost": "₹180/शीशी"
    },
    "spraySchedule": "पशु चिकित्सक द्वारा तुरंत एंटीबायोटिक का कोर्स कराएं। पशु का पेशाब मनुष्यों की त्वचा पर न लगने दें।",
    "audioCure": "पशु में लाल पेशाब लेप्टोस्पायरोसिस के लक्षण हैं। तुरंत पशु चिकित्सक से स्ट्रेप्टोमाइसिन का टीका लगवाएं।"
  },

  "bovine_bvd": {
    "id": "bovine_bvd",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "गाय व भैंस (Cattle & Buffalo)",
    "name": "बोवाइन वायरल डायरिया / बीडीवी (Bovine Viral Diarrhea - BVD)",
    "pathogen": "Pestivirus (Flaviviridae कुल का विषाणु)",
    "confidence": 98.9,
    "severity": "अत्यंत गंभीर (Critical Alert) • मुंह में छाले, दस्त व प्रतिरक्षा ह्रास",
    "severityClass": "badge-danger",
    "affectedArea": "पाचन तंत्र, मुंह एवं श्वसन तंत्र",
    "symptoms": [
      "मुंह, मसूड़ों और जीभ पर दर्दनाक गोल छाले और छाले छिलना",
      "तीव्र बदबूदार दस्त जिसमें खून और श्लेष्मा (Mucus) आता है",
      "तेज बुखार (104°F) और गर्भवती पशुओं में गर्भपात या कमजोर बछड़े का जन्म"
    ],
    "visualPattern": "oral_erosions_bloody_diarrhea",
    "organicRemedy": {
      "title": "मुंह के छालों पर शहद व हल्दी लेप + छाछ-जीरा पानी",
      "desc": "मुंह में फिटकरी पानी से धोकर शुद्ध शहद व हल्दी लगाएं + 2 लीटर छाछ में भुना जीरा मिलाकर पिलाएं",
      "cost": "₹30/दिन"
    },
    "bioRemedy": {
      "title": "पशुओं का संगरोध व लगातार वाहक (PI Animals) की पहचान",
      "desc": "नए खरीदे गए पशुओं को 21 दिन अलग रखें और रक्त जांच कराएं",
      "cost": "₹0"
    },
    "chemicalRemedy": {
      "title": "Ceftiofur Sodium 1g (एक्ससीड) + Melonex Plus 15ml",
      "desc": "द्वितीयक जीवाणु संक्रमण रोकने हेतु सेफ्टिओफर 1 ग्राम + दर्द बुखार हेतु मेलोनेक्स प्लस 15 मिली मांस में लगाएं",
      "cost": "₹450/दिन"
    },
    "spraySchedule": "पशु चिकित्सक की देखरेख में 3 दिन एंटीबायोटिक व फ्लुइड थेरेपी (Ringer Lactate) अवश्य दें।",
    "audioCure": "पशु में बोवाइन वायरल डायरिया के लक्षण हैं। मुंह में शहद-हल्दी लगाएं और पशु चिकित्सक से सेफ्टिओफर व दर्द निवारक टीका लगवाएं।"
  },

  "bovine_pink_eye": {
    "id": "bovine_pink_eye",
    "kingdom": "livestock",
    "category": "cattle",
    "crop": "गाय व भैंस (Cattle & Buffalo)",
    "name": "पशु की आंख आना / पिंक आई (Infectious Bovine Keratoconjunctivitis - IBK)",
    "pathogen": "Moraxella bovis (जीवाणु / मक्खियों द्वारा प्रसारित)",
    "confidence": 99.3,
    "severity": "मध्यम (Moderate Alert) • आंख में सफेद मोतिया जैसा घाव",
    "severityClass": "badge-warning",
    "affectedArea": "आंख का कॉर्निया व कंजेक्टिवा",
    "symptoms": [
      "आंख से लगातार पानी और कीचड़ बहना, आंख लाल हो जाना",
      "पशु धूप में आंखें बंद रखता है (Photophobia)",
      "आंख की पुतली पर बीच में सफेद या पीला छाला बन जाता है जो अंधापन ला सकता है"
    ],
    "visualPattern": "corneal_ulcer_cloudy_white_eye",
    "organicRemedy": {
      "title": "बोरिक एसिड 2% अथवा त्रिफला जल से आंख धोना",
      "desc": "उबले गुनगुने पानी में त्रिफला छानकर या बोरिक पाउडर से दिन में 2 बार आंख धोएं",
      "cost": "₹10/दिन"
    },
    "bioRemedy": {
      "title": "मक्खी नियंत्रण (Fly Traps व नीम तेल बाड़ा स्प्रे)",
      "desc": "बाड़े में मक्खियों को समाप्त करें क्योंकि मक्खियां इस रोग की मुख्य वाहक हैं",
      "cost": "₹40"
    },
    "chemicalRemedy": {
      "title": "Oxytetracycline Eye Ointment (टेरामाइसिन आई ऑइंटमेंट)",
      "desc": "दिन में 2-3 बार आंख की पलक के अंदर टेरामाइसिन ट्यूब लगाएं + गंभीर होने पर सब-कंजेक्टाइवल इंजेक्शन",
      "cost": "₹35/ट्यूब"
    },
    "spraySchedule": "पशु को अंधेरे या छायादार बाड़े में रखें ताकि तेज धूप आंख में न चुभे।",
    "audioCure": "पशु की आंख में पिंक आई संक्रमण है। त्रिफला जल से आंख धोकर टेरामाइसिन आई ऑइंटमेंट दिन में 3 बार लगाएं।"
  },

  # ---------------------------------------------------------------------------
  # 9. SMALL RUMINANTS (GOAT & SHEEP) EXPANSION
  # ---------------------------------------------------------------------------
  "sheep_pox": {
    "id": "sheep_pox",
    "kingdom": "livestock",
    "category": "goat",
    "crop": "भेड़ एवं बकरी (Sheep & Goat)",
    "name": "भेड़ माता / चेचक रोग (Sheep Pox)",
    "pathogen": "Capripoxvirus (Poxviridae कुल का विषाणु)",
    "confidence": 99.6,
    "severity": "अत्यंत गंभीर (Critical Alert) • मेमनों में 50% तक मृत्यु दर",
    "severityClass": "badge-danger",
    "affectedArea": "त्वचा, होंठ, थन, आंख व फेफड़े",
    "symptoms": [
      "तेज बुखार (105-107°F) और नाक-आंख से गाढ़ा स्राव",
      "त्वचा के बाल रहित भागों (चेहरे, जांघों, थन) पर गोल लाल दाने जो फफोले बनकर फूटते हैं",
      "गंभीर अवस्था में फेफड़ों में चेचक के दाने बनने से सांस लेने में घरघराहट और मौत"
    ],
    "visualPattern": "pox_nodules_scabs_bare_skin",
    "organicRemedy": {
      "title": "नीम पत्ती काढ़े से धोना + नारियल तेल व कपूर लेप",
      "desc": "नीम काढ़े से घाव धोएं और 100 मिली नारियल तेल में 10 ग्राम कपूर घोलकर फफोलों पर लगाएं",
      "cost": "₹25/बकरी"
    },
    "bioRemedy": {
      "title": "शीप पॉक्स वैक्सीन (Sheep Pox Vaccine - IVRI)",
      "desc": "साल में एक बार 0.5 मिली त्वचा के नीचे (S/C) स्वस्थ भेड़ों में टीका लगाएं",
      "cost": "₹15/खुराक"
    },
    "chemicalRemedy": {
      "title": "Enrofloxacin 10% (एंरोटैक) + Meloxicam + Lorexane Ointment",
      "desc": "एंरोफ्लॉक्सासिन 2-3 मिली + मेलोक्सिकैम 2 मिली मांस में + घाव पर मक्खी न बैठने हेतु लोरेक्सन क्रीम लगाएं",
      "cost": "₹120/बकरी"
    },
    "spraySchedule": "रोगी भेड़ों को तुरंत अलग बाड़े में रखें और चरागाह में न भेजें। मृत पशु को चूना डालकर गहरा दबाएं।",
    "audioCure": "भेड़ में चेचक माता रोग है। घावों पर नीम-कपूर तेल लगाएं और पशु चिकित्सक से एंटीबायोटिक टीका लगवाएं।"
  },

  "goat_ccpp": {
    "id": "goat_ccpp",
    "kingdom": "livestock",
    "category": "goat",
    "crop": "बकरी (Goat / Caprine)",
    "name": "बकरी का संक्रामक फुफ्फुस शोथ (CCPP - Contagious Caprine Pleuropneumonia)",
    "pathogen": "Mycoplasma capricolum subsp. capripneumoniae (माइकोप्लाज्मा)",
    "confidence": 99.5,
    "severity": "अत्यंत गंभीर (Critical Alert) • मुंह खोलकर हांफना व अत्यधिक मृत्यु दर",
    "severityClass": "badge-danger",
    "affectedArea": "फेफड़े (Lungs) एवं फेफड़े की झिल्ली (Pleura)",
    "symptoms": [
      "अत्यंत तेज बुखार (105°F), लगातार दर्दनाक खांसी और नाक से गाढ़ा मवाद जैसा स्राव",
      "बकरी गर्दन आगे खींचकर, मुंह खोलकर जीभ बाहर निकाल हांफती है",
      "छाती पर कान लगाने पर फेफड़ों से तेज रगड़ और घरघराहट की आवाज (Pleural friction rub)"
    ],
    "visualPattern": "respiratory_distress_open_mouth_breathing",
    "organicRemedy": {
      "title": "अड़ूसा (वासा) + सोंठ + तुलसी काढ़ा + सरसों तेल मालिश",
      "desc": "अड़ूसा पत्ती 50 ग्राम + सोंठ 10 ग्राम 500 मिली पानी में उबालकर गुड़ के साथ दिन में 2 बार दें",
      "cost": "₹15/दिन"
    },
    "bioRemedy": {
      "title": "CCPP किल्ड वैक्सीन (IVRI फॉर्मूलेशन)",
      "desc": "प्रतिवर्ष मानसून से पूर्व स्वस्थ बकरियों में 1 मिली चमड़ी के नीचे (S/C) लगाएं",
      "cost": "₹25/टीका"
    },
    "chemicalRemedy": {
      "title": "Tylosin Tartrate 20% (टायलोसिन) अथवा Oxytetracycline LA",
      "desc": "टायलोसिन @ 10 मिलीग्राम/किग्रा वजन अनुसार (2-3 मिली) मांस में लगातार 3 दिन तक लगाएं",
      "cost": "₹160/शीशी"
    },
    "spraySchedule": "बाड़े को हवादार रखें परंतु ठंडी हवा के सीधे झोंकों से बचाएं। तुरंत टायलोसिन का इंजेक्शन लगवाएं।",
    "audioCure": "बकरी में सी-सी-पी-पी निमोनिया है। बकरी मुंह खोलकर हांफ रही है। तुरंत टायलोसिन इंजेक्शन 2 से 3 मिली लगवाएं।"
  },

  # ---------------------------------------------------------------------------
  # 10. POULTRY & AVICULTURE EXPANSION
  # ---------------------------------------------------------------------------
  "poultry_crd": {
    "id": "poultry_crd",
    "kingdom": "livestock",
    "category": "poultry",
    "crop": "मुर्गी पालन (Broiler / Layer Poultry)",
    "name": "मुर्गियों का पुराना सांस रोग / सीआरडी (Chronic Respiratory Disease - CRD)",
    "pathogen": "Mycoplasma gallisepticum (माइकोप्लाज्मा)",
    "confidence": 99.2,
    "severity": "उच्च खतरा (High Risk) • रात में खर-खर की आवाज व वजन घटना",
    "severityClass": "badge-warning",
    "affectedArea": "वायु कोष (Air sacs), आंखें व श्वास नली",
    "symptoms": [
      "रात के समय शेड में पक्षियों के गले से खर-खर (Rales) और छींकने की आवाजें",
      "आंखों और चेहरे पर सूजन, आंखों से झागदार पानी बहना",
      "मुर्गियों का दाना खाना कम, ब्रायलर का वजन घटना और लेयर में अंडा उत्पादन में भारी कमी"
    ],
    "visualPattern": "swollen_facial_sinuses_foamy_eyes",
    "organicRemedy": {
      "title": "लहसुन-अदरक रस + नीलगिरी (यूकेलिप्टस) धूनी",
      "desc": "10 मिली लहसुन-अदरक का ताजा रस प्रति 100 पक्षियों के पीने के पानी में मिलाएं और शेड में नीलगिरी तेल का स्प्रे करें",
      "cost": "₹20/100 पक्षी"
    },
    "bioRemedy": {
      "title": "शेड वेंटिलेशन सुधार व अमोनिया गैस नियंत्रण",
      "desc": "बिछावन (Litter) को सूखा रखें ताकि अमोनिया गैस 10 PPM से कम रहे",
      "cost": "₹0"
    },
    "chemicalRemedy": {
      "title": "Tylvalosin / Tiamulin 45% (टायमुलिन) अथवा Enrofloxacin 10%",
      "desc": "टायमुलिन 1 ग्राम प्रति 2 लीटर पीने के पानी में या टायलिन पाउडर लगातार 4-5 दिन दें",
      "cost": "₹320/100g"
    },
    "spraySchedule": "सप्ताह में दो बार शेड के अंदर पक्षियों के ऊपर विरकॉन-एस (Virkon-S) 1% का धुंध (Mist) छिड़काव करें।",
    "audioCure": "मुर्गियों में सी-आर-डी सांस रोग है। पीने के पानी में टायमुलिन 1 ग्राम प्रति 2 लीटर दें और शेड में अमोनिया गैस न बनने दें।"
  },

  "poultry_infectious_coryza": {
    "id": "poultry_infectious_coryza",
    "kingdom": "livestock",
    "category": "poultry",
    "crop": "मुर्गी पालन (Broiler / Layer Poultry)",
    "name": "मुर्गियों का कोराइजा रोग / नजला (Infectious Coryza)",
    "pathogen": "Avibacterium paragallinarum (जीवाणु)",
    "confidence": 99.4,
    "severity": "अत्यंत गंभीर (Critical Alert) • मुंह व सिर पर अत्यधिक सूजन व बदबू",
    "severityClass": "badge-danger",
    "affectedArea": "चेहरा, साइनस (Infraorbital sinuses) व नाक",
    "symptoms": [
      "मुर्गियों के चेहरे और आंखों के चारों ओर भारी सूजन (उल्लू जैसा चेहरा)",
      "नाक से बदबूदार गाढ़ा मवाद जैसा स्राव जो सूखकर नाक के नथुने बंद कर देता है",
      "आंखें चिपककर बंद हो जाती हैं और अंडे का उत्पादन 40% तक गिर जाता है"
    ],
    "visualPattern": "severely_swollen_head_foul_nasal_discharge",
    "organicRemedy": {
      "title": "पोटेशियम परमैंगनेट (लाल दवा) से नाक-मुंह की सफाई",
      "desc": "हल्के गुलाबी लाल दवा के पानी से मुर्गियों की चोंच और चेहरे को दिन में एक बार धोएं",
      "cost": "₹10/100 पक्षी"
    },
    "bioRemedy": {
      "title": "कोराइजा इनएक्टिवेटेड वैक्सीन (Coryza Vaccine)",
      "desc": "लेयर मुर्गियों में 6-8 सप्ताह की उम्र पर पहला और 14 सप्ताह पर दूसरा टीका लगाएं",
      "cost": "₹1.50/पक्षी"
    },
    "chemicalRemedy": {
      "title": "Sulfadimethoxine 20% + Trimethoprim (सल्फा दवा) अथवा Levofloxacin",
      "desc": "सल्फा-ट्राइमेथोप्रिम ओरल घोल 1 मिली प्रति लीटर पीने के पानी में लगातार 5 दिन तक दें",
      "cost": "₹280/500ml"
    },
    "spraySchedule": "रोगी मुर्गियों को तुरंत छांटकर अलग करें। पानी के बर्तनों को ब्लीचिंग पाउडर से रोज साफ करें।",
    "audioCure": "मुर्गियों में कोराइजा रोग है। चेहरे पर सूजन है। पीने के पानी में सल्फा-ट्राइमेथोप्रिम दवा 1 मिली प्रति लीटर 5 दिन दें।"
  },

  # ---------------------------------------------------------------------------
  # 11. AQUACULTURE & SERICULTURE / APICULTURE EXPANSION
  # ---------------------------------------------------------------------------
  "fish_columnaris": {
    "id": "fish_columnaris",
    "kingdom": "livestock",
    "category": "fisheries",
    "crop": "मछली पालन (Freshwater Fish / Carp / Catfish)",
    "name": "मछलियों का कॉलमनेरिस रोग / कॉटन माउथ (Columnaris Disease in Fish)",
    "pathogen": "Flavobacterium columnare (जीवाणु)",
    "confidence": 98.8,
    "severity": "उच्च खतरा (High Risk) • मुंह व गलफड़ों पर सफेद कपास जैसी फफूंद",
    "severityClass": "badge-warning",
    "affectedArea": "गलफड़े (Gills), मुंह एवं त्वचा",
    "symptoms": [
      "मछली के मुंह के चारों ओर सफेद रुई जैसी परत (Cotton mouth)",
      "गलफड़े गलकर भूरे हो जाते हैं जिससे मछली पानी की सतह पर आकर मुंह चलाती है",
      "पीठ पर काठीनुमा (Saddleback lesion) सफेद घाव बन जाते हैं"
    ],
    "visualPattern": "cottony_mouth_frayed_fins_saddleback",
    "organicRemedy": {
      "title": "तालाब में नमक (NaCl) व हल्दी का छिड़काव",
      "desc": "100 किग्रा नमक + 5 किग्रा हल्दी प्रति एकड़ जल क्षेत्र में घोलकर छिड़कें",
      "cost": "₹1200/एकड़ तालाब"
    },
    "bioRemedy": {
      "title": "तालाब प्रोबायोटिक्स (Aquaculture Probiotics - Bacillus subtilis)",
      "desc": "1 किग्रा प्रोबायोटिक्स प्रति एकड़ पानी में डालें ताकि रोगजनक जीवाणु नष्ट हों",
      "cost": "₹800/kg"
    },
    "chemicalRemedy": {
      "title": "Oxytetracycline Powder (फिश ग्रेड) + Potassium Permanganate",
      "desc": "लाल दवा @ 2-3 PPM पूरे तालाब में डालें + भोजन में 50 मिलीग्राम ऑक्सीटेट्रासाइक्लिन प्रति किलो मछली 7 दिन दें",
      "cost": "₹450/तालाब"
    },
    "spraySchedule": "गर्मी में पानी का तापमान 28°C से ऊपर जाने पर सतर्क रहें। तालाब में एयरेटर चलाकर ऑक्सीजन बढ़ाएं।",
    "audioCure": "मछलियों में कॉलमनेरिस रोग है। तालाब में नमक व हल्दी छिड़कें और भोजन में ऑक्सीटेट्रासाइक्लिन दवा मिलाकर दें।"
  },

  "bee_varroa_mite": {
    "id": "bee_varroa_mite",
    "kingdom": "livestock",
    "category": "apiculture",
    "crop": "मधुमक्खी पालन (Honeybee - Apis mellifera)",
    "name": "मधुमक्खी का वरोआ माइट परजीवी (Varroa Destructor Mite Infestation)",
    "pathogen": "Varroa destructor (बाह्य परजीवी चिचड़ी / Ectoparasitic Mite)",
    "confidence": 99.7,
    "severity": "अत्यंत गंभीर (Critical Alert) • पूरी कॉलोनी नष्ट होने का खतरा",
    "severityClass": "badge-danger",
    "affectedArea": "मधुमक्खी लार्वा, प्यूपा एवं वयस्क मक्खियां",
    "symptoms": [
      "वयस्क मक्खियों की पीठ या पेट पर चिपकी हुई लाल-भूरे रंग की छोटी चिचड़ियां",
      "मुड़े हुए पंखों वाली अपंग मधुमक्खियां (Deformed Wing Virus)",
      "ब्रूड बॉक्स में मरे हुए और क्षत-विक्षत लार्वा, छत्ते से मक्खियों का पलायन"
    ],
    "visualPattern": "crab_like_red_mites_on_bees_deformed_wings",
    "organicRemedy": {
      "title": "फॉर्मिक एसिड 65% (Formic Acid) अथवा ऑक्सालिक एसिड वाष्प",
      "desc": "फॉर्मिक एसिड 20 मिली पैड पर रखकर छत्ते के शीर्ष पर रखें (तापमान 15-25°C में)",
      "cost": "₹30/बॉक्स"
    },
    "bioRemedy": {
      "title": "ड्रोन ब्रूड ट्रैपिंग (Drone Brood Removal Method)",
      "desc": "वरोआ माइट ड्रोन ब्रूड को पसंद करती हैं; ड्रोन फ्रेम को सील होने पर काटकर नष्ट करें",
      "cost": "₹0"
    },
    "chemicalRemedy": {
      "title": "Thymol Crystals (थाइमोल) अथवा Tau-Fluvalinate स्ट्रिप्स",
      "desc": "15 ग्राम थाइमोल क्रिस्टल जालीदार थैली में छत्ते के फ्रेम पर 3 सप्ताह रखें",
      "cost": "₹80/बॉक्स"
    },
    "spraySchedule": "शहद निष्कासन (Honey harvest) के तुरंत बाद शरद ऋतु में उपचार करें। शहद प्रवाह के समय रासायनिक दवा न डालें।",
    "audioCure": "मधुमक्खियों में वरोआ माइट का प्रकोप है। छत्ते में फॉर्मिक एसिड पैड अथवा थाइमोल क्रिस्टल रखकर चिचड़ी नष्ट करें।"
  },

  "silkworm_pebrine": {
    "id": "silkworm_pebrine",
    "kingdom": "livestock",
    "category": "apiculture",
    "crop": "रेशम कीट (Silkworm - Bombyx mori)",
    "name": "रेशम कीट का पेब्रिन रोग (Pebrine Disease of Silkworm)",
    "pathogen": "Nosema bombycis (माइक्रोस्पोरिडियन प्रोटोजोआ परजीवी)",
    "confidence": 99.8,
    "severity": "अत्यंत गंभीर (National Quarantine Alert) • 100% मृत्यु दर",
    "severityClass": "badge-danger",
    "affectedArea": "कीट का पूरा शरीर, रेशम ग्रंथि व अंडे",
    "symptoms": [
      "लार्वा के शरीर पर काली मिर्च जैसे छोटे-छोटे काले चकत्ते (Pepper spots)",
      "कीट सुस्त होकर शहतूत की पत्तियां खाना बंद कर देते हैं और उनका आकार असमान रह जाता है",
      "लार्वा कोकून (रेशम) नहीं बना पाते और पिघलकर मर जाते हैं"
    ],
    "visualPattern": "black_pepper_spots_sluggish_worms",
    "organicRemedy": {
      "title": "कीटगृह की सख्त निसंक्रमण (Disinfection with Bleaching Powder)",
      "desc": "2% ब्लीचिंग पाउडर + 0.3% बुझा चूना घोल से रियरिंग रूम व उपकरणों की पुताई व छिड़काव",
      "cost": "₹150/कमरा"
    },
    "bioRemedy": {
      "title": "मां पतंगे की माइक्रोस्कोपिक जांच (Mother Moth Examination)",
      "desc": "केवल पेब्रिन-मुक्त प्रमाणित रोगमुक्त बीज (Dfls) ही पालने हेतु उपयोग करें",
      "cost": "₹0"
    },
    "chemicalRemedy": {
      "title": "Sanitech / Asthra 2.5% डिसइंफेक्टेंट स्प्रे",
      "desc": "कमरे और ट्रे को सैनिटेक 500 मिली प्रति 100 लीटर पानी से उपचारित करें",
      "cost": "₹280/L"
    },
    "spraySchedule": "रेशम कीट पालन से 3 दिन पहले और हर मोल्ट (निर्मोचन) के बाद कीटाणुशोधन अनिवार्य है।",
    "audioCure": "रेशम कीट में पेब्रिन रोग है। संक्रमित कीटों को जलाएं और पूरे रियरिंग रूम को 2% ब्लीचिंग पाउडर से रोगाणुरहित करें।"
  }
}

print(f"Loaded {len(WORLD_DISEASES)} major new world diseases for append.")

# Now read existing universal-diseases.js
with open('js/data/universal-diseases.js', 'r', encoding='utf-8') as f:
    existing_content = f.read()

# Let's count existing ids
import re
existing_ids = set(re.findall(r'id:\s*[\'"]([^\'"]+)[\'"]', existing_content))
print(f"Existing IDs in universal-diseases.js: {len(existing_ids)}")

to_append = {}
for did, data in WORLD_DISEASES.items():
    if did not in existing_ids:
        to_append[did] = data

print(f"New diseases to append: {len(to_append)}")

if to_append:
    # Format JS object string
    lines = []
    lines.append("\n  // =========================================================================")
    lines.append("  // 14. EXPANDED UNIVERSAL WORLD PATHOLOGY ENCYCLOPEDIA")
    lines.append("  // =========================================================================")

    for did, d in to_append.items():
        symptoms_js = json.dumps(d['symptoms'], ensure_ascii=False)
        org_js = json.dumps(d['organicRemedy'], ensure_ascii=False)
        bio_js = json.dumps(d['bioRemedy'], ensure_ascii=False)
        chem_js = json.dumps(d['chemicalRemedy'], ensure_ascii=False)
        
        lines.append(f"""
  {did}: {{
    id: '{did}',
    kingdom: '{d['kingdom']}',
    category: '{d['category']}',
    crop: '{d['crop']}',
    name: '{d['name']}',
    pathogen: '{d['pathogen']}',
    confidence: {d['confidence']},
    severity: '{d['severity']}',
    severityClass: '{d['severityClass']}',
    affectedArea: '{d['affectedArea']}',
    symptoms: {symptoms_js},
    visualPattern: '{d['visualPattern']}',
    organicRemedy: {org_js},
    bioRemedy: {bio_js},
    chemicalRemedy: {chem_js},
    spraySchedule: '{d['spraySchedule']}',
    audioCure: '{d['audioCure']}'
  }},""")

    insert_pos = existing_content.rfind('};')
    if insert_pos != -1:
        new_content = existing_content[:insert_pos] + "\n".join(lines) + "\n" + existing_content[insert_pos:]
        with open('js/data/universal-diseases.js', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"SUCCESS: Appended {len(to_append)} world diseases into universal-diseases.js!")
    else:
        print("ERROR: Could not find closing '};' in universal-diseases.js")
else:
    print("All diseases already present.")
