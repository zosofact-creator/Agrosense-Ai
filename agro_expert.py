"""
AgroSense AI — 56-Year Veteran Master Agricultural Knowledge & Expert Problem Solver (Backend Engine)
Embodying Kisan Dayal Ji (56 yrs experience) & Shanti Didi (38 yrs experience).
"""

import os
import json
import re
import online_knowledge
import universal_pathology_engine

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
UNIVERSAL_JSON_PATH = os.path.join(ROOT_DIR, 'universal_diseases.json')

UNIVERSAL_DB = {}
if os.path.exists(UNIVERSAL_JSON_PATH):
    try:
        with open(UNIVERSAL_JSON_PATH, 'r', encoding='utf-8') as _f:
            UNIVERSAL_DB = json.load(_f)
    except Exception as _err:
        print(f"[agro_expert] Error loading universal_diseases.json: {_err}")


MANDI_DATA = {
    c['id']: {
        'crop_hi': c['crop_hi'],
        'msp': c['msp_text'],
        'modal_range': c['modal_range'],
        'mandis': [{'name': c['mandi'], 'price': f"₹{c['modal_price']:,}", 'arrival': c['arrivals'], 'trend': c['trend']}],
        'advice': c['advice'],
    }
    for c in online_knowledge.MANDI_COMMODITIES
}

EXPLICIT_LANG_PATTERNS = [
    ('en', re.compile(r'(?:speak|talk|reply|answer|switch|change|in)\s+(?:in\s+)?english|\benglish\b.*(?:please|bolo|boliye|mein|me|talk|speak)|अंग्रेजी\s*में|इंग्लिश\s*में', re.I)),
    ('mr', re.compile(r'(?:speak|talk|reply|in)\s+marathi|मराठी(?:त|\s*मध्ये|\s*में)|marathi\s*(?:me|mein|madhe)\s*(?:bola|bolo|bol)', re.I)),
    ('bho', re.compile(r'(?:speak|talk|reply|in)\s+bhojpuri|भोजपुरी\s*(?:में|मे)|bhojpuri\s*(?:me|mein)\s*(?:bola|bolo|bol)', re.I)),
    ('mai', re.compile(r'(?:speak|talk|reply|in)\s+maithili|मैथिली\s*(?:मे|में)|maithili\s*(?:me|mein)\s*(?:bola|bolo|bol)', re.I)),
    ('pa', re.compile(r'(?:speak|talk|reply|in)\s+punjabi|पंजाबी\s*में|ਪੰਜਾਬੀ', re.I)),
    ('bn', re.compile(r'(?:speak|talk|reply|in)\s+bengali|बंगाली\s*में|বাংলা', re.I)),
    ('hi', re.compile(r'(?:speak|talk|reply|in)\s+hindi|(?:हिंदी|हिन्दी)\s*(?:में|मे)|hindi\s*(?:me|mein)\s*(?:bolo|boliye|baat)', re.I)),
]

MARATHI_MARKERS = [
    'आहे', 'आहेत', 'नाही', 'नाहीत', 'सांगा', 'शेतकरी', 'करावे', 'माझ्या', 'माझी', 'माझा',
    'तुमच्या', 'आमच्या', 'पिकावर', 'पिकात', 'शेतात', 'फवारणी', 'औषध', 'कीड', 'तांबेरा',
    'कोणती', 'कोणते', 'कसे', 'काय', 'पाहिजे', 'झाले', 'होते', 'मध्ये', 'साठी', 'करू',
    'गाईला', 'म्हशीला', 'गव्हावर', 'ऊसावर', 'बटाटा', 'कांदा', 'पिवळे', 'पिवळेपणा', 'द्या'
]
MAITHILI_MARKERS = [
    'अछि', 'छै', 'छी', 'छल', 'हमर', 'अहाँ', 'अहां', 'अहाँक', 'भेल', 'गेल',
    'कतेक', 'कोना', 'केना', 'कहू', 'राखू', 'पड़ल', 'देखू', 'बाजू', 'कऽ', 'बोलू',
    'गहूम', 'पियरका', 'छींटू', 'दियौ', 'अहाँके', 'मिथिला', 'चाही'
]
BHOJPURI_MARKERS = [
    'बा', 'बाटे', 'बाड़ी', 'बानी', 'गइल', 'भइल', 'आइल', 'हमार', 'हमरा', 'हमनी',
    'राउर', 'रउआ', 'रउवा', 'कवन', 'कइसन', 'कइसे', 'केतना', 'लागल', 'होई', 'करब',
    'बताईं', 'छिड़कीं', 'बोलीं', 'देखीं', 'पतई', 'पियरपन', 'पियर', 'गहूँ', 'खातिर',
    'भइया', 'नइखे', 'रहल'
]
HINGLISH_LATIN_MARKERS = {
    'hai', 'hain', 'nahi', 'nahin', 'kya', 'kaise', 'kahan', 'kab', 'kitna',
    'mein', 'mera', 'meri', 'hamara', 'humara', 'batao', 'bataiye', 'bolo',
    'boliye', 'daale', 'dalen', 'kare', 'karen', 'karo', 'dawai', 'dawa',
    'khad', 'fasal', 'gehu', 'gehun', 'dhan', 'aalu', 'aloo', 'gaay', 'gai',
    'bhains', 'pashu', 'raha', 'rahi', 'rahe', 'peela', 'pilapan', 'sukh',
    'keeda', 'keede', 'rog', 'bhai', 'namaste', 'dhanyawad', 'shukriya',
    'theek', 'thik', 'gaya', 'gayi', 'chahiye'
}
BHOJPURI_LATIN_MARKERS = {'baa', 'baate', 'bhojpuri', 'raua', 'raur', 'hamaar', 'hamra', 'kaisan', 'kaun', 'gail', 'bhail', 'chhidki'}
MAITHILI_LATIN_MARKERS = {'achi', 'chhai', 'maithili', 'ahan', 'hamar', 'bhel', 'katek', 'kona'}


def detect_explicit_lang_switch(text):
    if not text:
        return None
    for code, pat in EXPLICIT_LANG_PATTERNS:
        if pat.search(text):
            return code
    return None


def detect_lang(text):
    if not text:
        return 'hi'
    t = text.strip()
    explicit = detect_explicit_lang_switch(t)
    if explicit:
        return explicit

    if re.search(r'[\u0A00-\u0A7F]', t):
        return 'pa' # Punjabi
    if re.search(r'[\u0980-\u09FF]', t):
        return 'bn' # Bengali
    if re.search(r'[\u0C00-\u0C7F]', t):
        return 'te' # Telugu
    if re.search(r'[\u0B80-\u0BFF]', t):
        return 'ta' # Tamil
    if re.search(r'[\u0A80-\u0AFF]', t):
        return 'gu' # Gujarati
    if re.search(r'[\u0C80-\u0CFF]', t):
        return 'kn' # Kannada
    if re.search(r'[\u0D00-\u0D7F]', t):
        return 'ml' # Malayalam
    if re.search(r'[\u0B00-\u0B7F]', t):
        return 'or' # Odia
    if re.search(r'[\u0900-\u097F]', t):
        s = t.lower()
        mr_score = sum(1 for w in MARATHI_MARKERS if has_word(s, w) or (len(w) >= 3 and w in s))
        mai_score = sum(1 for w in MAITHILI_MARKERS if has_word(s, w) or (w in ('अछि', 'छै', 'अहाँ', 'अहां', 'कतेक', 'गहूम') and w in s))
        bho_score = sum(1 for w in BHOJPURI_MARKERS if has_word(s, w) or (w in ('बाटे', 'गइल', 'भइल', 'हमनी', 'रउवा', 'रउआ', 'बताईं', 'छिड़कीं', 'पियरपन') and w in s))
        if 'ळ' in s or 'ॲ' in s or 'ऑ' in s:
            mr_score += 2
        best = max([('mr', mr_score), ('mai', mai_score), ('bho', bho_score)], key=lambda x: x[1])
        if best[1] > 0:
            return best[0]
        return 'hi'

    # Latin text: distinguish genuine English vs Romanized Hinglish / Bhojpuri / Maithili
    tokens = set(re.findall(r'[a-z]+', t.lower()))
    if len(tokens & MAITHILI_LATIN_MARKERS) >= 2:
        return 'mai'
    if len(tokens & BHOJPURI_LATIN_MARKERS) >= 2:
        return 'bho'
    if len(tokens & HINGLISH_LATIN_MARKERS) >= 2:
        return 'hi'
    return 'en'

def has_word(text, word):
    """
    Robust word boundary check that works across Unicode Devanagari and Latin characters.
    Prevents false substring collisions like 'hi' matching 'chahiye' or 'aam' matching 'naam'.
    """
    if not text or not word:
        return False
    pattern = rf'(?<![a-zA-Z0-9\u0900-\u097F]){re.escape(word)}(?![a-zA-Z0-9\u0900-\u097F])'
    return bool(re.search(pattern, text, flags=re.IGNORECASE))

def has_any(text, word_list):
    """Checks if text contains any of the words as complete standalone tokens."""
    for w in word_list:
        if has_word(text, w):
            return True
    return False

def extract_farmer_echo_phrase(raw_query):
    if not raw_query:
        return ''
    s = raw_query.strip()
    strip_regex = r'^(रुको|रुकिए|सुनो|सुनिए|अरे|दयाल जी|दयाल|शांति दीदी|शांति|दीदी|डॉक्टर साहब|भाई|किसान भाई|मेरी बात सुनो|मेरी बात|एक मिनट रुको|एक मिनट|ठहरो|ठहरिए|ठहर|जरा रुको|wait|listen|stop|hold on|hello|hey)[,!\s]*'
    prev = None
    while prev != s and re.search(strip_regex, s, flags=re.I):
        prev = s
        s = re.sub(strip_regex, '', s, flags=re.I).strip()
    s = re.sub(r'[?।!.]*$', '', s).strip()
    if re.match(r'^(दयाल जी|दयाल|दीदी|शांति दीदी|शांति|जी|हाँ|हां|hello|hey|sir)$', s, flags=re.I):
        return ''
    return s

def build_human_reflection_prefix(farmer_phrase, is_male=True, is_interruption=False, is_multi_turn=False):
    p = (farmer_phrase or '').strip()
    if is_multi_turn:
        if is_interruption:
            return "हाँ भाई, मैं सुन रहा हूँ। " if is_male else "हाँ भाई, मैं सुन रही हूँ। "
        is_question = bool(re.search(r'(क्या|कहाँ|कब|कैसे|कितना|कितनी|कौन|बताओ|बताइए|दिखाइए|नाप|चाहिए|डोज|मात्रा|खुराक|\?)', p))
        if is_question:
            return "हाँ भाई, " if is_male else "हाँ भाई, "
        return "जी भाई, " if is_male else "हाँ भाई! "

    if not p:
        if is_male:
            return "हाँ किसान भाई, मैं ध्यान से सुन रहा हूँ। " if is_interruption else "हाँ किसान भाई! "
        else:
            return "हाँ भाई, मैं ध्यान से सुन रही हूँ। " if is_interruption else "अरे हाँ भाई! "

    is_question = bool(re.search(r'(क्या|कहाँ|कब|कैसे|कितना|कितनी|कौन|बताओ|बताइए|दिखाइए|नाप|चाहिए|डोज|मात्रा|खुराक|\?)', p))
    if is_male:
        if is_interruption:
            return "हाँ किसान भाई, बिल्कुल! तो सुनो ध्यान से... "
        else:
            return "जी किसान भाई, ध्यान से सुनो... " if is_question else "हाँ किसान भाई! "
    else:
        if is_interruption:
            return "अरे हाँ भाई, बिल्कुल! तो ध्यान से सुनिए... "
        else:
            return "जी भाई, ध्यान से सुनिए... " if is_question else "अरे हाँ किसान भाई! "

def deduplicate_sentences(candidate_text, previous_spoken_texts=None, topic='general', lang='hi'):
    if not candidate_text or not previous_spoken_texts:
        return candidate_text
    seen = []
    split_pattern = r'[।!?\n]+'
    for prev in previous_spoken_texts:
        if not prev: continue
        for s in re.split(split_pattern, prev):
            st = s.strip()
            if len(st) > 5: seen.append(st)

    raw_parts = [p.strip() for p in re.split(r'(?<=[।!?\n])\s*', candidate_text) if p.strip()]
    clean = []
    strip_chars = '""\'\'“”।,?!'
    for sent in raw_parts:
        if "'" in sent or '"' in sent or '‘' in sent or '’' in sent:
            clean.append(sent)
            continue
        clean_s = sent.lower()
        for ch in strip_chars:
            clean_s = clean_s.replace(ch, '')
        words = set(w for w in re.split(r'\s+', clean_s) if len(w) > 2)
        if not words: continue
        is_dup = False
        for s in seen:
            clean_seen = s.lower()
            for ch in strip_chars:
                clean_seen = clean_seen.replace(ch, '')
            sw = set(w for w in re.split(r'\s+', clean_seen) if len(w) > 2)
            if not sw: continue
            common = len(words & sw)
            if common / max(len(words), len(sw)) > 0.55:
                is_dup = True
                break
        if not is_dup:
            clean.append(sent)

    if not clean:
        idx = len(previous_spoken_texts) if previous_spoken_texts else 0
        t = (topic or '').lower()
        if lang == 'en':
            if 'potato' in t:
                variants = [
                    'In potato, stop irrigation 10 to 12 days before harvest so the skin hardens well for storage. Do you have another question?',
                    'A foliar spray of 0 0 50 Potash plus Boron helps tubers bulk cleanly and shine. Which stage is your potato crop at now?'
                ]
            elif 'wheat' in t:
                variants = [
                    'In wheat, avoid standing water after irrigation and always spray fungicides during cool morning or evening hours. Are the ear heads out yet?',
                    'Keep urea and zinc applications separated cleanly and add 5 ml silicone spreader per 15L tank. Need exact acre dosage or organic steps?'
                ]
            else:
                variants = [
                    'Also remember to mix 5 ml silicone spreader per 15-liter spray tank and spray only before 10 AM or after 4 PM. Would you like another dose or organic option?',
                    'Check soil moisture before spraying and never repeat the exact same salt consecutively. Ask me any follow-up on crops, livestock, or mandi rates.'
                ]
            return variants[idx % len(variants)]
        if 'potato' in t or 'आलू' in t:
            variants = [
                'आलू में इसके अलावा खुदाई से 10 से 12 दिन पहले सिंचाई पूरी तरह बंद कर दें ताकि छिलका कड़ा हो जाए। क्या कोई और संशय है?',
                'आलू में कंद का आकार बढ़ाने और चमक के लिए 0 0 50 पोटाश का हल्का छिड़काव लाभकारी होता है। बताइए, फसल अभी कितने दिन की है?',
                'अगर फसल में नए धब्बे नहीं दिख रहे हैं तो 10 दिन बाद ही अगला सुरक्षात्मक स्प्रे करें, अनावश्यक दवा न डालें। क्या पत्तियां अब स्वस्थ दिख रही हैं?'
            ]
        elif 'wheat' in t or 'गेहूं' in t:
            variants = [
                'गेहूं में इसके अलावा ध्यान रखें कि खेत में अतिरिक्त पानी जमा न हो, वरना जड़ें कमजोर पड़ती हैं। क्या बालियां निकल आई हैं?',
                'अगर पत्तियों पर पीला चूर्ण कम हुआ है तो हल्की नमी बनाए रखें और शाम के समय ही अगला स्प्रे करें। फसल की उम्र कितनी हुई है?',
                'संतुलित पोषण के लिए यूरिया के साथ जिंक सल्फेट का उपयोग अलग-अलग दिन करने से बेहतर असर दिखता है। क्या कोई और जानकारी चाहिए?'
            ]
        elif 'livestock' in t:
            variants = [
                'पशु को साफ व ताजा पानी बार-बार पिलाते रहें और छायादार हवादार स्थान पर बांधें। क्या पशु थोड़ा चारा या पानी ले रहा है?',
                'सुस्ती या बुखार के लक्षण 24 घंटे में कम न हों तो तुरंत नजदीकी 1962 मोबाइल वेटरनरी एम्बुलेंस को कॉल करें। अभी तापमान कितना लग रहा है?',
                'ताकत बढ़ाने के लिए गुनगुने दलिया के साथ 50 ग्राम चिलेटेड मिनरल मिक्सचर रोजाना देना शुरू करें। कोई और लक्षण दिख रहा हो तो बताएं।'
            ]
        else:
            variants = [
                'इसके अलावा किसी भी दवा के छिड़काव में प्रति 15 लीटर टंकी 5 मिली सिलिकॉन चिपको ज़रूर मिलाएं और स्प्रे सुबह 10 बजे से पहले करें। क्या आप इससे संतुष्ट हैं?',
                'खेत की नमी जांचकर ही अगला छिड़काव या खाद दें ताकि पौधे पर तनाव न आए। क्या फसल की वर्तमान अवस्था या कोई नया लक्षण बताना चाहेंगे?',
                'दवा हमेशा साफ पानी में घोलें और लगातार एक ही साल्ट न दोहराएं। अगर कोई और फसल या पशुपालन से जुड़ा सवाल हो तो बेझिझक पूछें।'
            ]
        return variants[idx % len(variants)]

    return " ".join(clean)

def normalize_text(text):
    if not text: return ""
    t = text.lower()
    t = re.sub(r'[\(\)\[\]\{\}\/\\,\-\?\!\.\:\;\"\'`]', ' ', t)
    return " ".join(t.split())

CROP_STOPWORDS = {
    'aalu', 'alu', 'aloo', 'potato', 'potatoes', 'आलू',
    'tamatar', 'tomato', 'tomatoes', 'टमाटर',
    'gehu', 'wheat', 'गेहूं', 'कनक',
    'dhan', 'paddy', 'rice', 'धान', 'चावल',
    'sarso', 'sarson', 'mustard', 'सरसों', 'राई',
    'kapas', 'cotton', 'कपास', 'नरमा',
    'chilli', 'mirch', 'मिर्च',
    'pyaj', 'onion', 'प्याज', 'कांदा',
    'makka', 'maize', 'corn', 'मक्का',
    'aam', 'mango', 'आम',
    'baingan', 'brinjal', 'eggplant', 'बैंगन',
    'bhindi', 'okra', 'भिंडी',
    'gobi', 'cabbage', 'cauliflower', 'गोभी',
    'seb', 'apple', 'सेब',
    'nimbu', 'lemon', 'citrus', 'नींबू',
    'chana', 'gram', 'chickpea', 'चना',
    'moongfali', 'groundnut', 'peanut', 'मूंगफली',
    'adrak', 'ginger', 'अदरक',
    'haldi', 'turmeric', 'हल्दी',
    'papita', 'papaya', 'पपीता',
    'angoor', 'grape', 'grapes', 'अंगूर',
    'anaar', 'pomegranate', 'अनार',
    'kela', 'banana', 'केला',
    'ganna', 'sugarcane', 'गन्ना',
    'soya', 'soybean', 'सोयाबीन',
    'matar', 'pea', 'peas', 'मटर',
    'arhar', 'tur', 'pigeonpea', 'अरहर', 'तूर',
    'lahsun', 'garlic', 'लहसुन'
}

GENERAL_STOPWORDS = CROP_STOPWORDS | {
    'फसल', 'फसलें', 'फसलों', 'खेती', 'खेत', 'पौधा', 'पौधे', 'पौधों', 'पत्ती', 'पत्तियां', 'पत्तियों',
    'पत्ता', 'पत्ते', 'पेड़', 'पेड़ों', 'रोग', 'रोगों', 'बीमारी', 'बीमारियां', 'समस्या', 'समस्याएं',
    'उपचार', 'इलाज', 'दवा', 'दवाई', 'छिड़काव', 'स्प्रे', 'नुकसान', 'बर्बाद', 'कमी', 'रोकथाम', 'सलाह',
    'उपाय', 'किसान', 'भाई', 'साहब', 'दयाल', 'दीदी', 'शांति', 'बताओ', 'बताइए', 'चाहिए', 'आया', 'आई',
    'गया', 'गई', 'होता', 'होती', 'होते', 'क्या', 'कैसे', 'कब', 'कहाँ', 'कितना', 'कितनी', 'निकल', 'रहा',
    'रही', 'रहे', 'वाला', 'वाली', 'वाले', 'अंदर', 'बाहर', 'ऊपर', 'नीचे', 'बहुत', 'ज्यादा', 'कम',
    'crop', 'crops', 'plant', 'plants', 'leaf', 'leaves', 'disease', 'diseases', 'problem', 'problems',
    'farm', 'farmer', 'spray', 'treatment', 'cure', 'advice', 'solution', 'damage', 'loss'
}

DISEASE_INDEX = []
for key, entry in UNIVERSAL_DB.items():
    name = entry.get('name', '')
    crop = entry.get('crop', '')
    pathogen = entry.get('pathogen', '')
    kingdom = entry.get('kingdom', 'crop')
    
    hi_name = re.sub(r'\(.*?\)', '', name).strip()
    en_matches = re.findall(r'\((.*?)\)', name)
    en_name = en_matches[0].strip() if en_matches else ''
    
    hi_crop = re.sub(r'\(.*?\)', '', crop).strip()
    en_crop_matches = re.findall(r'\((.*?)\)', crop)
    en_crop = en_crop_matches[0].strip() if en_crop_matches else ''

    keywords = set()
    for s in [key.replace('_', ' '), hi_name, en_name, hi_crop, en_crop, pathogen]:
        norm = normalize_text(s)
        for w in norm.split():
            if len(w) > 2:
                keywords.add(w)

    disease_only_keywords = {w for w in keywords if w not in GENERAL_STOPWORDS}

    DISEASE_INDEX.append({
        'key': key,
        'entry': entry,
        'kingdom': kingdom,
        'hi_name': hi_name,
        'en_name': en_name,
        'hi_crop': hi_crop,
        'en_crop': en_crop,
        'keywords': keywords,
        'disease_keywords': disease_only_keywords
    })

SYMPTOM_MAP = [
    # Fall Armyworm / आर्मीवर्म
    (r'(fall armyworm|armyworm|आर्मीवर्म|फॉल आर्मीवर्म|faw)', 'maize_fall_armyworm'),
    # Lumpy Skin Disease / लंपी
    (r'(lumpy|लंपी|lsd|गांठें|गांठ|त्वचा रोग)', 'cattle_lumpy_skin'),
    # Foot and Mouth / FMD / खुरपका
    (r'(fmd|foot and mouth|खुरपका|मुंहपका|खुरहा|मुंहपका-खुरपका)', 'cattle_fmd'),
    # Mastitis / थनैला
    (r'(mastitis|थनैला|थन में सूजन|दूध में खून|थन खराब|छीछड़े)', 'cattle_mastitis'),
    # Bloat / अफारा
    (r'(bloat|अफारा|पेट फूलना|पेट फूला|tympany)', 'cattle_bloat_tympany'),
    # Goat PPR / बकरी प्लेग
    (r'(ppr|पीपीआर|बकरी प्लेग|बकरी दस्त)', 'goat_ppr'),
    # Hemorrhagic Septicemia / गलघोंटू
    (r'(गलघोंटू|hs|hemorrhagic septicemia)', 'cattle_hemorrhagic_septicemia'),
    # Black Quarter / लंगड़ा बुखार
    (r'(लंगड़ा बुखार|bq|black quarter)', 'cattle_black_quarter'),
    # Brinjal Shoot and Fruit Borer / बैंगन छेदक
    (r'(बैंगन.*(छेदक|सुंडी|लट|कीड़ा|borer)|brinjal.*borer)', 'brinjal_shoot_fruit_borer'),
    # Okra Yellow Vein Mosaic / भिंडी पीली नस
    (r'(भिंडी.*(पीली|पीला|मोज़ेक|नस)|okra.*(yellow|mosaic|yvmv))', 'okra_yellow_vein_mosaic'),
    # Cabbage / Cauliflower Diamondback Moth / गोभी कीड़े
    (r'((गोभी|पत्तागोभी|फूलगोभी).*(कीड़े|इल्ली|सुंडी|लट|dbm)|(cabbage|cauliflower).*(moth|caterpillar|borer))', 'cabbage_diamondback_moth'),
    # Apple Scab / सेब स्कैब
    (r'(सेब.*(स्कैब|स्केब|धब्बा|दाग)|apple.*scab)', 'apple_scab'),
    # Citrus Canker / नींबू कैंकर
    (r'(नींबू|संतरा|citrus|lemon).*(canker|कैंकर|दाग|खुरदुरा|bacterial|बैक्टीरिय|जीवाणु)', 'citrus_canker'),
    # Rice / Paddy Bacterial Blight / धान जीवाणु झुलसा
    (r'((धान|rice|paddy).*(bacterial|bacteria|बैक्टीरिय|जीवाणु|झुलसा|blight)|(bacterial|bacteria|बैक्टीरिय|जीवाणु).*(धान|rice|paddy))', 'rice_bacterial_blight'),
    # Tomato Bacterial Wilt / टमाटर जीवाणु उकठा
    (r'((टमाटर|tomato).*(bacterial|bacteria|बैक्टीरिय|जीवाणु|wilt|उकठा|म्लानि|सड़न|rot)|(bacterial|bacteria|बैक्टीरिय|जीवाणु).*(टमाटर|tomato))', 'tomato_bacterial_wilt'),
    # Cotton Bacterial Blight / Black Arm
    (r'((कपास|cotton).*(bacterial|bacteria|बैक्टीरिय|जीवाणु|black arm|blight|झुलसा)|(bacterial|bacteria|बैक्टीरिय|जीवाणु).*(कपास|cotton))', 'cotton_bacterial_blight'),
    # Groundnut Tikka / मूंगफली टिक्का
    (r'(मूंगफली.*(टिक्का|धब्बा)|groundnut.*tikka|peanut.*tikka)', 'groundnut_tikka'),
    # Chickpea / Gram Wilt / चना उकठा
    (r'(चना.*(उकठा|विल्ट|सूख)|chickpea.*wilt|gram.*wilt)', 'chickpea_fusarium_wilt'),
    # Grapes Downy Mildew / अंगूर डाउनी मिल्ड्यू
    (r'(अंगूर.*(डाउनी|मिल्ड्यू|फफूंद)|grape.*(downy|mildew))', 'grape_downy_mildew'),
    # Pomegranate Blight / अनार तेला व जीवाणु धब्बा
    (r'(अनार.*(झुलसा|तेला|तेली|तेल्या|धब्बा|जीवाणु|oily|blight|bacterial)|(bacterial|oily|तेल्या).*(अनार|pomegranate))', 'pomegranate_bacterial_blight'),
    # Ginger / Turmeric Rhizome Rot / कंद सड़न
    (r'((अदरक|हल्दी).*(कंद सड़न|सड़न|rot)|(ginger|turmeric).*(rot|rhizome))', 'ginger_rhizome_rot'),
    # Papaya Ringspot / पपीता मोज़ेक
    (r'(पपीता.*(मोज़ेक|रिंगस्पॉट|पत्ती मुड़)|papaya.*(ringspot|mosaic))', 'papaya_ring_spot'),
    # White Powder / Powdery Mildew
    (r'(सफेद पाउडर|पाउडर|छाछिया|भभूतिया|powdery mildew)', 'cucurbit_powdery_mildew'),
    # Termites / दीमक
    (r'(दीमक|termite|termites)', 'termite_solution'),
    # White Grub / सफेद लट
    (r'(सफेद लट|white grub|खेत में लट)', 'white_grub_solution'),
    # Flower & Fruit Drop / फूल झड़ना
    (r'(फूल.*(झड़|गिर|टूट)|फल.*(झड़|गिर|सड़)|flower.*drop|fruit.*drop)', 'flower_drop_solution'),
    # Leaf Curl / पत्ती मुड़ना / चुर्रा मुर्रा
    (r'(पत्ती.*(मुड़|ऐंठ)|पत्ते.*(मुड़|ऐंठ)|चुर्रा|मुर्रा|कुकड़ा|leaf.*curl)', 'chili_leaf_curl'),
    # Weed / खरपतवार
    (r'(खरपतवार|घास|weed|weeds)', 'weed_control_solution')
]

def search_universal_disease(query):
    if not query: return None
    q_norm = normalize_text(query)
    q_tokens = set(q_norm.split())

    for pattern, target_id in SYMPTOM_MAP:
        if re.search(pattern, q_norm, re.IGNORECASE):
            if target_id == 'termite_solution':
                return {
                    'id': 'termite_solution',
                    'name': 'दीमक (Termites / Odontotermes obesus)',
                    'crop': 'सभी फसलें (All Crops)',
                    'pathogen': 'Odontotermes obesus (भूमिगत कीट / Subterranean Termites)',
                    'severity': 'अत्यंत गंभीर • पौधों की जड़ों को खोखला कर सुखा देता है',
                    'chemicalRemedy': {
                        'title': 'Chlorpyrifos 20% EC (क्लोरपायरीफॉस) or Fipronil 0.3% GR',
                        'desc': 'खड़ी फसल में 1.5 से 2 लीटर क्लोरपायरीफॉस 20% EC प्रति एकड़ सिंचाई जल के साथ दें अथवा 3ml प्रति लीटर पानी से जड़ों में ड्रेंचिंग करें।'
                    },
                    'organicRemedy': {
                        'title': 'Neem Cake & Calotropis Extract (नीम खली व आक का अर्क)',
                        'desc': 'बुवाई से पहले 100kg नीम खली प्रति एकड़ खेत में मिलाएं। 10 किलो मदार/आक के पत्तों को पानी में सड़ाकर सिंचाई के साथ बहाएं।'
                    },
                    'spraySchedule': 'सिंचाई के समय ही दवा पानी के साथ बहाएं ताकि जड़ों की गहराई तक पहुंचे।',
                    'audioCure': 'दीमक के लिए क्लोरपायरीफॉस 20% ईसी डेढ़ से दो लीटर प्रति एकड़ सिंचाई के पानी के साथ बहाएं अथवा तीन मिली प्रति लीटर पानी में मिलाकर पौधों की जड़ों में दें।'
                }
            if target_id == 'flower_drop_solution':
                return {
                    'id': 'flower_drop_solution',
                    'name': 'फूल एवं फल झड़ने की समस्या (Flower & Fruit Drop)',
                    'crop': 'सब्जियां, फल एवं दलहनी फसलें',
                    'pathogen': 'हार्मोनल असंतुलन, बोरॉन व पोटाश की कमी अथवा तापमान का उतार-चढ़ाव',
                    'severity': 'मध्यम से गंभीर • 40% तक उपज का नुकसान',
                    'chemicalRemedy': {
                        'title': 'Alpha Naphthyl Acetic Acid 4.5% SL (Planofix) + 0:52:34',
                        'desc': 'प्लानोफिक्स मात्र 4ml प्रति 15 लीटर टंकी (0.25ml/L) + 0:52:34 घुलनशील खाद 75 ग्राम प्रति टंकी मिलाकर फूल आते समय छिड़कें।'
                    },
                    'organicRemedy': {
                        'title': 'Sour Milk & Honey Pollination Spray (कच्चा दूध व शहद घोल)',
                        'desc': '50ml कच्चा गाय का दूध + 10g शहद प्रति लीटर पानी में मिलाकर सुबह स्प्रे करें। परागण बढ़ता है और फूल नहीं गिरते।'
                    },
                    'spraySchedule': 'जब 20-25% फूल खिल चुके हों, तब सुबह 10 बजे से पहले स्प्रे करें। ध्यान रखें प्लानोफिक्स की ज्यादा खुराक (4ml से अधिक) कभी न डालें वरना फूल जल सकते हैं।',
                    'audioCure': 'फूल और फल झड़ने से रोकने के लिए प्लानोफिक्स 4 मिली प्रति 15 लीटर टंकी में मिलाएं और 0 52 34 खाद 5 ग्राम प्रति लीटर स्प्रे करें। ध्यान रहे प्लानोफिक्स की अधिक मात्रा न डालें।'
                }
            if target_id == 'white_grub_solution':
                return {
                    'id': 'white_grub_solution',
                    'name': 'सफेद लट / गोबर का कीड़ा (White Grub)',
                    'crop': 'मूंगफली, गन्ना, सोयाबीन, बाजरा व सब्जियां',
                    'pathogen': 'Holotrichia consanguinea (भूमिगत भृंग की इल्ली)',
                    'severity': 'अति-गंभीर • रात में जड़ों को काटकर पौधे सुखा देती है',
                    'chemicalRemedy': {
                        'title': 'Fipronil 0.3% GR or Chlorantraniliprole 0.4% GR',
                        'desc': 'फिप्रोनिल 0.3% GR दानेदार 8-10kg प्रति एकड़ पहली बारिश के तुरंत बाद बालू में मिलाकर खेत में डालें अथवा क्लोरपायरीफॉस 20% EC 2 लीटर/एकड़ सिंचाई के साथ दें।'
                    },
                    'organicRemedy': {
                        'title': 'Beauveria bassiana & Metarhizium anisopliae (जैविक फफूंद)',
                        'desc': 'मेटा राइजियम 2kg प्रति एकड़ को 100kg गोबर खाद में मिलाकर खेत की आखिरी जुताई पर डालें।'
                    },
                    'spraySchedule': 'शाम के समय डालें और तुरंत हल्की सिंचाई करें ताकि दवा जमीन के 2-3 इंच नीचे पहुंचे।',
                    'audioCure': 'सफेद लट के लिए फिप्रोनिल दानेदार 8 से 10 किलो प्रति एकड़ खेत में डालें अथवा क्लोरपायरीफॉस 2 लीटर सिंचाई के पानी के साथ बहाएं।'
                }
            if target_id == 'weed_control_solution':
                return {
                    'id': 'weed_control_solution',
                    'name': 'फसलों में खरपतवार नियंत्रण (Weed Management Guide)',
                    'crop': 'सभी फसलें',
                    'pathogen': 'संकरी व चौड़ी पत्ती वाले खरपतवार (मोथा, बथुआ, गुल्ली-डंडा, दूब घास)',
                    'severity': 'मध्यम • 30-35% खाद और पानी खरपतवार चुरा लेते हैं',
                    'chemicalRemedy': {
                        'title': 'Selective Herbicide (फसल अनुसार चुनिंदा खरपतवार नाशक)',
                        'desc': 'गेहूं में गुल्ली-डंडा हेतु क्लोडिनाफॉप 15% WP @ 160g/एकड़। चौड़ी पत्ती हेतु 2,4-D या मेटसल्फ्यूरॉन। खाली खेत हेतु ग्लाइफोसेट 41% SL @ 1 लीटर/एकड़।'
                    },
                    'organicRemedy': {
                        'title': 'Mulching & Hand Weeding (मल्चिंग व हाथ से निराई-गुड़ाई)',
                        'desc': 'बुवाई के 25 और 45 दिन पर खुरपी से निराई करें। कतारों के बीच पुआल या काली मल्चिंग शीट बिछाएं।'
                    },
                    'spraySchedule': 'खरपतवार जब 2 से 3 पत्ती की अवस्था में हों, तभी फ्लैट फैन नोजल (कट नोजल) से स्प्रे करें। खेत में पर्याप्त नमी होना अनिवार्य है।',
                    'audioCure': 'खरपतवार के लिए खेत में नमी होने पर 2 से 3 पत्ती की अवस्था में फसल अनुसार खरपतवार नाशक का स्प्रे कट नोजल से करें।'
                }
            d = UNIVERSAL_DB.get(target_id)
            if d:
                return d

    REAL_DISEASE_SYMPTOMS = {
        'blight', 'rust', 'rot', 'wilt', 'curl', 'canker', 'smut', 'mildew', 'aphid', 'borer',
        'caterpillar', 'tikka', 'scab', 'anthracnose', 'mosaic', 'bacteria', 'bacterial', 'bacterium',
        'viral', 'virus', 'fungal', 'fungus', 'xanthomonas', 'ralstonia', 'pseudomonas', 'pustule',
        'greening', 'teyla', 'khaira', 'ooze', 'black', 'soft',
        'झुलसा', 'रतुआ', 'उकठा', 'सड़न', 'म्लानि', 'बैक्टीरिया', 'बैक्टीरियल', 'जीवाणुजनित',
        'मोज़ेक', 'माहू', 'सुंडी', 'कीड़ा', 'कीड़े', 'धब्बा', 'चेपा', 'फफूंद', 'जीवाणु', 'विषाणु',
        'वायरस', 'कैंकर', 'स्कैब', 'टिक्का', 'आर्द्र', 'गलन', 'दीमक', 'लट', 'मरोड़िया', 'चुर्रा', 'फफोले',
        'ब्लास्ट', 'blast', 'तेला', 'तेल्या', 'तेली', 'खैरा', 'ग्रीनिंग',
        'गंडमाला', 'खुरपका', 'मुंहपका', 'थनैला', 'अफारा', 'पीपीआर', 'गलघोंटू',
        'लंपी', 'कीटोसिस', 'ketosis', 'mastitis', 'bloat', 'fmd', 'tympany', 'लंगड़ा'
    }

    best_match = None
    best_score = 0
    for item in DISEASE_INDEX:
        disease_common = q_tokens & item['disease_keywords']
        if not disease_common:
            continue
        
        # CRITICAL: Must match a genuine symptom or pathogen identifier
        if not (disease_common & REAL_DISEASE_SYMPTOMS):
            continue
        
        score = len(disease_common) * 3
        hi_crop_parts = [p.strip() for p in re.split(r'[/,&]+', normalize_text(item['hi_crop'])) if len(p.strip()) >= 2]
        en_crop_parts = [p.strip() for p in re.split(r'[/,&]+', normalize_text(item['en_crop'])) if len(p.strip()) >= 3]
        if any(has_word(q_norm, cp) for cp in hi_crop_parts):
            score += 4
        if any(has_word(q_norm, cp) for cp in en_crop_parts):
            score += 4
        
        if score > best_score and score >= 6:
            best_score = score
            best_match = item

    if best_match:
        return best_match['entry']

    return None

def format_disease_solution(query, d, user_lang, persona_id, persona_name, is_multi_turn=False, previous_spoken_texts=None, has_bargein=False):
    name = d.get('name', 'पादप/पशु रोग')
    crop = d.get('crop', '')
    pathogen = d.get('pathogen', '')
    severity = d.get('severity', 'मध्यम से गंभीर')
    symptoms = d.get('symptoms', [])
    org = d.get('organicRemedy', {})
    bio = d.get('bioRemedy', {})
    chem = d.get('chemicalRemedy', {})
    spray_schedule = d.get('spraySchedule', '')
    audio_cure = d.get('audioCure', '')
    kingdom = d.get('kingdom', 'crop')

    title = f"🔬 {name} — सटीक वैज्ञानिक उपचार एवं 15L टंकी नाप"

    md_lines = [
        f"**किसान भाई, {name} की रोकथाम का 100% सटीक एवं ICAR/IVRI प्रमाणित वैज्ञानिक समाधान:**\n",
        f"• **फसल/पशु:** {crop}",
        f"• **रोगजनक (Pathogen):** *{pathogen}*",
        f"• **संक्रमण स्तर:** {severity}\n"
    ]

    if symptoms:
        md_lines.append("🔍 **प्रमुख लक्षण (Symptoms):**")
        for s in symptoms[:3]:
            md_lines.append(f"  - {s}")
        md_lines.append("")

    md_lines.append("🧪 **1. सटीक रासायनिक दवा (15L टंकी नाप सहित):**")
    md_lines.append(f"  • **दवा का नाम:** **{chem.get('title', '')}**")
    md_lines.append(f"  • **डोज व प्रयोग विधि:** {chem.get('desc', '')}")
    if kingdom == 'crop':
        md_lines.append(f"  • **15 लीटर स्प्रे टंकी नाप:** पाउडर दवा 35-40 ग्राम अथवा तरल दवा 15-20 मिली प्रति 15L पानी + **5ml सिलिकॉन चिपको** अवश्य मिलाएं।")
    md_lines.append("")

    if org and org.get('title'):
        md_lines.append("🌱 **2. जैविक व देसी घरेलू उपचार (Zero-Chemical):**")
        md_lines.append(f"  • **{org.get('title')}:** {org.get('desc')}")
        if org.get('cost'):
            md_lines.append(f"  • **अनुमानित खर्च:** {org.get('cost')}")
        md_lines.append("")

    if bio and bio.get('title'):
        md_lines.append("🦠 **3. जैव-नियंत्रक (Bio-Control Agent):**")
        md_lines.append(f"  • **{bio.get('title')}:** {bio.get('desc')}\n")

    if spray_schedule:
        md_lines.append(f"⏱️ **4. छिड़काव का सही समय व मौसम नियम:**\n  • {spray_schedule}")
        if kingdom == 'crop':
            md_lines.append("  • सुबह 10 बजे से पहले या शाम 4 बजे के बाद ही छिड़काव करें। तेज धूप में कभी स्प्रे न करें।")

    if user_lang == 'en':
        def _extract_clean_en(raw, fallback):
            m_paren = re.search(r'\(([^()]+)\)\s*$', str(raw or ''))
            cand = m_paren.group(1) if m_paren else str(raw or '')
            cand = re.sub(r'[\u0900-\u097F]+', '', cand)
            cand = re.sub(r'^[/,\-()\s]+|[/,\-()\s]+$', '', cand)
            cand = re.sub(r'\s+', ' ', cand).strip()
            return cand or fallback
        en_name = _extract_clean_en(name, str(d.get('id', 'Crop Issue')).replace('_', ' ').title())
        en_crop = _extract_clean_en(crop, 'field crop')
        chem_t = re.sub(r'\(\s*[/,\-;\s]*\)', '', re.sub(r'[\u0900-\u097F]+', '', str(chem.get('title', 'recommended molecule')))).strip(' /-,')
        chem_d = re.sub(r'\(\s*[/,\-;\s]*\)', '', re.sub(r'[\u0900-\u097F]+', '', str(chem.get('desc', '')))).strip(' /-,')
        path_clean = re.sub(r'\(\s*[/,\-;\s]*\)', '', re.sub(r'[\u0900-\u097F]+', '', str(pathogen))).strip(' /-,')
        org_t = re.sub(r'\(\s*[/,\-;\s]*\)', '', re.sub(r'[\u0900-\u097F]+', '', str(org.get('title', '')))).strip(' /-,') if org else ''
        org_d = re.sub(r'\(\s*[/,\-;\s]*\)', '', re.sub(r'[\u0900-\u097F]+', '', str(org.get('desc', '')))).strip(' /-,') if org else ''
        title = f"🔬 {en_name} — ICAR/IVRI Scientific Treatment"
        md_en = [
            f"**Farmer friend, here is the verified treatment plan for {en_name}:**\n",
            f"• **Crop / Livestock:** {en_crop}",
            f"• **Pathogen:** *{path_clean or 'Verified clinical pathogen'}*",
            f"• **Chemical Prescription:** **{chem_t}**" + (f" — {chem_d}" if chem_d else "")
        ]
        if kingdom == 'crop':
            md_en.append("• **15L Knapsack Tank Rule:** Mix 5 ml silicone spreader per 15L tank and spray before 10 AM or after 4 PM.")
        if org_t:
            md_en.append(f"• **Organic Option:** {org_t}" + (f" — {org_d}" if org_d else ""))
        md = "\n".join(md_en)
        if kingdom == 'crop':
            audio = f"For {en_name} in {en_crop}, apply {chem_t} mixed cleanly at standard 15-liter spray tank dosage with 5 ml silicone spreader before 10 AM or after 4 PM."
        else:
            audio = f"For {en_name}, use {chem_t} under veterinary guidance and call toll-free helpline 1962 immediately if symptoms persist."
    else:
        md = "\n".join(md_lines)
        audio = audio_cure if audio_cure else f"{name} के नियंत्रण के लिए {chem.get('title', '')} का छिड़काव {chem.get('desc', '')} के अनुसार तुरंत करें।"

    res = format_result(query, user_lang, persona_id, persona_name, kingdom if kingdom == 'livestock' else 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=previous_spoken_texts, active_topic=d.get('id', 'general'))
    res['prescription'] = {
        'disease_name': name,
        'pathogen': pathogen,
        'severity': severity,
        'chemical': chem,
        'organic': org,
        'bio': bio
    }
    res['satisfaction_status'] = 'in_progress'
    res['topic'] = d.get('id', 'general')
    res['is_barge_in_ack'] = has_bargein
    return res

def solve_query(query_text, lang='auto', persona_id='dayal_ji', context=None):
    q = (query_text or '').strip()
    q_low = q.lower()
    detected_from_query = detect_lang(q)
    explicit_switch = detect_explicit_lang_switch(q)
    # Query language always drives dynamic mid-conversation switching; honor passed lang only if query is ambiguous neutral
    if explicit_switch:
        user_lang = explicit_switch
    elif detected_from_query and detected_from_query != 'hi':
        user_lang = detected_from_query
    elif lang and lang != 'auto' and not re.search(r'[\u0900-\u097F]', q) and lang == 'en':
        user_lang = 'en'
    else:
        user_lang = detected_from_query or (lang if lang != 'auto' else 'hi')

    is_female = persona_id == 'shanti_didi'
    persona_name = 'शांति दीदी (Shanti Didi)' if is_female else 'किसान दयाल जी (Kisan Dayal Ji)'
    
    context = context or {}
    history = context.get('history', [])
    turns_count = context.get('turns_count', len(history) if history else 0)
    spoken_texts = context.get('spoken_texts', [])
    is_multi_turn = turns_count > 0 or len(history) > 0
    active_topic = context.get('active_topic', 'general')

    # Handle explicit mid-conversation language-shift request ONLY if no real question/topic was asked alongside it
    if explicit_switch:
        stripped_sw = re.sub(
            r'(?:speak|talk|reply|answer|switch|change|in)\s+(?:in\s+)?(?:english|hindi|marathi|bhojpuri|maithili|punjabi|bengali)|'
            r'\b(?:english|marathi|bhojpuri|maithili|hindi)\b\s*(?:please|bolo|boliye|mein|me|talk|speak|madhe)?|'
            r'(?:अंग्रेजी|इंग्लिश|मराठी|भोजपुरी|मैथिली|पंजाबी|बंगाली|हिंदी|हिन्दी)\s*(?:त|मध्ये|में|मे)?\s*(?:बोला|बोलिए|बोलो|बोल|बात कर|बात कीजिये|बात करो)?',
            ' ',
            q_low,
            flags=re.I
        ).strip(' .,?!।-')
        has_real_question = len([w for w in stripped_sw.split() if len(w) > 2]) >= 2 or any(
            w in q_low for w in [
                'wheat', 'rice', 'potato', 'tomato', 'onion', 'rust', 'spray', 'cow', 'buffalo', 'mandi', 'price', 'rate',
                'weather', 'bacteria', 'bacterial', 'disease', 'गेहूं', 'आलू', 'धान', 'टमाटर', 'प्याज', 'गाय', 'भैंस',
                'गहूँ', 'गव्हा', 'भाव', 'मंडी', 'मौसम', 'दवा', 'जीवाणु', 'बैक्टीरिया'
            ]
        )
        if not has_real_question:
            switch_replies = {
                'en': (
                    f"🌐 Switched to English — {persona_name}",
                    "**Certainly, farmer friend! I have switched to English.**\n\nPlease go ahead and ask your question about crops, spray dosages per 15L tank, livestock health, live weather, or mandi rates.",
                    "Certainly, farmer friend! I am speaking in English now. Tell me how I can help with your crops, livestock, or market rates."
                ),
                'mr': (
                    f"🌐 मराठीत संवाद सुरू — {persona_name}",
                    "**हो शेतकरी दादा, आता मी मराठीतच बोलत आहे.**\n\nकृपया तुमच्या पिकावरील रोग, १५ लिटर फवारणीचे प्रमाण, पशुपालन किंवा बाजारभावाबद्दल मोकळेपणाने विचारा.",
                    "हो शेतकरी दादा, आता आपण मराठीत बोलूया. तुमच्या पिकाबद्दल किंवा जनावरांबद्दल काय अडचण आहे ते सांगा."
                ),
                'bho': (
                    f"🌐 भोजपुरी में बात सुरू — {persona_name}",
                    "**हँ किसान भइया, अब हम भोजपुरी में बात करत बानी।**\n\nरउआ बेझिझक अपना फसल के रोग, 15 लीटर टंकी नाप, दवाई आ मंडी भाव के बारे में पूछीं।",
                    "हँ किसान भइया, अब हम भोजपुरी में बोलत बानी। रउआ अपना फसल भा पशु के समस्या बताईं।"
                ),
                'mai': (
                    f"🌐 मैथिली मे संवाद सुरू — {persona_name}",
                    "**हँ किसान भाई, आब हम मैथिली मे बात कऽ रहल छी।**\n\nअहाँ बेझिझक अपन फसलक रोग, 15 लीटर टंकी नाप, दवाई आ मंडी भाव केर बारे मे पूछू।",
                    "हँ किसान भाई, आब हम मैथिली मे बाजि रहल छी। अहाँ अपन फसल वा पशु केर समस्या कहू।"
                ),
                'hi': (
                    f"🌐 हिन्दी संवाद शुरू — {persona_name}",
                    "**जी किसान भाई, अब मैं बिल्कुल सरल हिन्दी में बात कर रहा हूँ।**\n\nबताइए, आपकी फसल, खाद, दवा या पशु के बारे में क्या सहायता चाहिए?",
                    "जी किसान भाई, अब हम हिन्दी में बात कर रहे हैं। बताइए, आपकी फसल या पशु में क्या समस्या है?"
                )
            }
            sw_t, sw_md, sw_aud = switch_replies.get(explicit_switch, switch_replies['hi'])
            if is_female and explicit_switch in ('hi', 'mr'):
                sw_aud = sw_aud.replace('दादा', 'मित्र').replace('रहा हूँ', 'रही हूँ')
            res = format_result(q, explicit_switch, persona_id, persona_name, 'conversational', sw_t, sw_md, sw_aud, is_multi_turn=False, previous_spoken_texts=None, active_topic=active_topic)
            res['topic'] = active_topic
            res['satisfaction_status'] = 'in_progress'
            return res

    # If active_topic is general or empty, infer domain from conversation history
    if not active_topic or active_topic == 'general':
        hist_blob = " ".join([str(h.get('text', '')) for h in history if isinstance(h, dict)]).lower()
        if any(w in hist_blob for w in ['बुखार', 'गाय', 'भैंस', 'पशु', 'मवेशी', 'चारा', 'थनैला', 'अफारा', 'fever', 'bukhar', 'cattle', 'cow']):
            if any(w in hist_blob for w in ['बुखार', 'bukhar', 'fever', 'चारा नहीं']):
                active_topic = 'livestock_fever'
            elif any(w in hist_blob for w in ['थनैला', 'mastitis']):
                active_topic = 'livestock_mastitis'
            elif any(w in hist_blob for w in ['अफारा', 'bloat']):
                active_topic = 'livestock_bloat'
            else:
                active_topic = 'livestock'
        elif any(w in hist_blob for w in ['आलू', 'potato', 'चिप्स', 'alu']):
            active_topic = 'potato'
        elif any(w in hist_blob for w in ['गेहूं', 'wheat', 'gehu']):
            active_topic = 'wheat'
        elif any(w in hist_blob for w in ['टमाटर', 'tomato']):
            active_topic = 'tomato'
        elif any(w in hist_blob for w in ['सरसों', 'mustard']):
            active_topic = 'mustard'
        elif any(w in hist_blob for w in ['धान', 'paddy', 'chawal']):
            active_topic = 'paddy'
        elif any(w in hist_blob for w in ['कपास', 'cotton']):
            active_topic = 'cotton'
        elif any(w in hist_blob for w in ['मिर्च', 'chilli']):
            active_topic = 'chilli'
        elif any(w in hist_blob for w in ['आम', 'mango']):
            active_topic = 'mango'
    
    # 0. Interruption & Substantive Phrase extraction
    has_bargein = bool(context.get('is_interruption')) or bool(re.search(r'(रुको|रुकिए|सुनो|सुनिए|अरे दयाल|अरे दीदी|मेरी बात सुनो|एक मिनट|ठहरो|ठहर|wait|listen|stop)', q_low))
    farmer_words = extract_farmer_echo_phrase(q)
    clean_q = farmer_words.lower()

    # 0.0 Pure Interruption Pause
    if has_bargein and (not farmer_words or len(farmer_words) < 3 or re.match(r'^(रुको|सुनो|अरे|ठहरो|ठहर|एक मिनट|मेरी बात|मेरी बात सुनो|wait|stop|listen)$', farmer_words, flags=re.I)):
        title = "✋ विशेषज्ञ ध्यान से सुन रहे हैं..."
        md = "**हाँ किसान भाई, मैं ध्यान से सुन रहा हूँ। बताइए, क्या समस्या आ रही है?**\n\nफसल, मवेशी, खाद या मंडी से जुड़ा कोई भी संशय बेझिझक कहिए।" if not is_female else "**हाँ भाई, मैं ध्यान से सुन रही हूँ। कहिए, क्या बात है?**\n\nअपनी बात बिल्कुल खुलकर कहिए, मैं पूरी तरह सुन रही हूँ।"
        audio = "हाँ किसान भाई, मैं ध्यान से सुन रहा हूँ। बताइए, क्या समस्या आ रही है?" if not is_female else "हाँ भाई, मैं ध्यान से सुन रही हूँ। कहिए, क्या बात है?"
        res = format_result(q, user_lang, persona_id, persona_name, 'interruption_ack', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
        res['satisfaction_status'] = 'in_progress'
        res['topic'] = active_topic
        res['is_barge_in_ack'] = True
        return res

    reflection_prefix = build_human_reflection_prefix(farmer_words, not is_female, has_bargein, is_multi_turn=is_multi_turn)
    
    # 0.1 Multi-turn Satisfaction Confirmation ("किसान संतुष्ट")
    sat_confirm_triggers = ['धन्यवाद', 'संतुष्ट', 'शुक्रिया', 'ठीक है दयाल', 'ठीक है दीदी', 'समझ गया', 'हो गया समाधान', 'कोई सवाल नहीं', 'बस यही', 'thank you', 'satisfied', 'got it', 'all good']
    if any(has_word(q_low, w) for w in sat_confirm_triggers) or q_low in ['हाँ ठीक है', 'जी ठीक है', 'ठीक है', 'संतुष्ट हूँ', 'हां ठीक है', 'जी, संतुष्ट हूँ', 'theek hai']:
        title = "✅ समस्या का पूर्ण समाधान — किसान संतुष्ट"
        md = (
            "**किसान भाई, आपकी संतुष्टि ही हमारा ध्येय है।**\n\n"
            "आपकी समस्या का संपूर्ण वैज्ञानिक समाधान सफलतापूर्वक पूर्ण हो चुका है।\n"
            "भविष्य में किसी भी नई फसल, कीट-रोग, मौसम या मंडी भाव की जानकारी के लिए आप कभी भी कॉल कर सकते हैं।\n\n"
            "🌿 **AgroSense AI आपके खुशहाल और उन्नत भविष्य की कामना करता है!**"
        )
        audio = (
            "बहुत बढ़िया किसान भाई! यह जानकर बहुत खुशी हुई कि आपका संशय दूर हो गया। अपनी फसलों की अच्छे से देखभाल करें। कोई और आवश्यकता हो तो दोबारा कॉल करें। नमस्ते!" if is_female
            else "बहुत बढ़िया किसान भाई! यह जानकर मुझे अत्यंत प्रसन्नता हुई कि आपकी समस्या का पूर्ण समाधान हो गया। खुशहाल रहें और बंपर पैदावार लें। कोई भी संशय हो तो बेझिझक दोबारा फोन करें। राम-राम!"
        )
        res = format_result(q, user_lang, persona_id, persona_name, 'satisfaction_confirmed', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
        res['satisfaction_status'] = 'satisfied'
        res['topic'] = active_topic
        res['is_barge_in_ack'] = has_bargein
        return res

    # 0.15 Emotional Frustration & Repetition Complaint Handler (Human Companion Empathy)
    frustration_triggers = [
        'गलत बता रहे', 'गलत जवाब', 'गलत उत्तर', 'गलत बोल रहे', 'कुछ और पूछ', 'कुछ और बता',
        'वही उत्तर', 'वही दोहरा', 'दोहरा रहे हो', 'दोहरा रहा', 'बार-बार वही', 'एक ही बात', 'रोबोट की तरह', 'रोबोटिक',
        'मशीन की तरह', 'बात नहीं समझ', 'समझ नहीं रहे', 'फीलिंग', 'इंसान की तरह', 'इंसान बनो',
        'not giving the exact', 'not giving exact', 'repeats the same', 'repeat the same', 'repeating the same',
        'same answer', 'same tone', 'human companion', 'like robotics', 'understand the feeling',
        'feeling of understanding', 'not what i asked', 'wrong answer', 'stupid bot', 'stop repeating'
    ]
    if any(t in q_low for t in frustration_triggers):
        title = f"🤝 {'दयाल जी' if not is_female else 'शांति दीदी'} — आत्मीय साथी का विनम्र संवाद"
        if not is_female:
            md = (
                "**अरे किसान भाई, मुझे क्षमा कीजिए! अगर मेरी बात से आपको लगा कि मैं आपकी बात ठीक से नहीं समझ पाया या एक ही बात दोहरा रहा हूँ, तो मैं हाथ जोड़कर अपनी भूल स्वीकार करता हूँ।**\n\n"
                "मैं कोई मशीनी रोबोट नहीं, बल्कि आपका अपना सुख-दुख का साथी दयाल जी हूँ। मैंने अपनी पूरी ज़िंदगी खेतों में मिट्टी और फसलों के साथ बिताई है, और मैं समझता हूँ कि जब खेत में परेशानी हो और सही जवाब न मिले तो कितना कष्ट होता है।\n\n"
                "कृपया मुझे अपने खेत, फसल या मवेशी की वास्तविक परेशानी अपनी ही भाषा और सीधे शब्दों में बताइए:\n"
                "• **कौन सी फसल या पशु में समस्या आ रही है?** (उदा: गेहूं, लहसुन, प्याज, आलू, सरसों, टमाटर या गाय-भैंस)\n"
                "• **पौधे या जानवर पर क्या खास लक्षण दिख रहे हैं?** (उदा: पत्तियां पीली पड़ना या ऊपर से सूखना, कल्ले न फूटना, फूल झड़ना, सुंडी/कीड़े, चारा न खाना)\n\n"
                "मैं पूरी आत्मीयता से सुनकर आपको 100% सटीक, काम आने वाली और 15 लीटर टंकी नाप वाली सलाह दूंगा। बताइए भाई साहब!"
            )
            audio = "अरे किसान भाई, मुझे क्षमा कीजिए! अगर मेरी बात से आपको लगा कि मैं आपकी बात ठीक से नहीं समझ पाया या दोहरा रहा हूँ, तो मैं अपनी भूल मानता हूँ। मैं कोई रोबोट नहीं, आपका अपना साथी दयाल जी हूँ। मुझे अपनी फसल या पशु की असली परेशानी बताइए, मैं ध्यान से सुनकर सबसे सटीक समाधान दूंगा।"
        else:
            md = (
                "**किसान भाई, मुझे क्षमा कीजिए! अगर मेरी बात से ऐसा लगा कि मैं आपकी बात ठीक से नहीं समझ सकी या दोहरा रही हूँ, तो मैं अपनी भूल मानती हूँ।**\n\n"
                "मैं कोई मशीनी रोबोट नहीं, आपकी अपनी कृषि सखी शांति दीदी हूँ। मैं एक किसान की मेहनत और उसकी चिंता को भली-भांति समझती हूँ।\n\n"
                "कृपया मुझे खुलकर बताइए कि आपके खेत या गोवंश में क्या परेशानी आ रही है:\n"
                "• **किस फसल या पशु की बात है?**\n"
                "• **क्या लक्षण दिखाई दे रहे हैं?**\n\n"
                "मैं पूरी एकाग्रता से सुनकर आपको एकदम सटीक वैज्ञानिक और कम खर्च वाला समाधान बताऊंगी।"
            )
            audio = "किसान भाई, मुझे क्षमा कीजिए! अगर मेरी बात से लगा कि मैं आपकी बात ठीक से नहीं समझ सकी, तो मैं अपनी भूल मानती हूँ। मैं कोई रोबोट नहीं, आपकी अपनी सखी शांति दीदी हूँ। मुझे अपनी फसल या पशु की असली परेशानी बताइए, मैं पूरा समाधान दूंगी।"
        res = format_result(q, user_lang, persona_id, persona_name, 'emotional_repair', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
        res['satisfaction_status'] = 'in_progress'
        res['topic'] = active_topic
        res['is_barge_in_ack'] = has_bargein
        return res

    # 0.16 Emotional Grief, Disaster & Farmer Distress Handler
    distress_triggers = [
        'फसल बर्बाद', 'बर्बाद हो गई', 'सब बर्बाद', 'बहुत नुकसान', 'रो रहा हूँ', 'रोने का मन', 'सब खत्म',
        'कर्ज में', 'कर्जा हो गया', 'कर्जदार', 'फांसी', 'आत्महत्या', 'मर जाऊं', 'मर जाऊंगा', 'मरने का मन',
        'crop ruined', 'destroyed', 'heavy loss', 'crop loss', 'suicide', 'huge debt'
    ]
    if any(t in q_low for t in distress_triggers):
        title = "🌾 ढांढस एवं आपातकालीन फसल राहत सहायता"
        md = (
            "**भाई साहब, आपका दुख मेरा अपना दुख है। सबसे पहले गहरी सांस लीजिए और अपने आप को संभालिए। आप हमारे देश के अन्नदाता हैं, और आपकी ज़िंदगी व परिवार किसी भी फसल या नुकसान से लाखों गुना अनमोल है!**\n\n"
            "प्राकृतिक आपदा या भारी नुकसान होने पर बिल्कुल हिम्मत मत हारिए, हम सब आपके साथ हैं। तुरंत ये आवश्यक कदम उठाइए:\n\n"
            "📋 **1. प्रधानमंत्री फसल बीमा (PMFBY) — 72 घंटे का नियम:**\n"
            "  • ओलावृष्टि, जलभराव, आंधी या सूखे से फसल बर्बाद होने पर **72 घंटे के भीतर** टोल-फ्री नंबर **14447** पर कॉल करके क्लेम दर्ज कराएं।\n"
            "  • अपने क्षेत्र के कृषि पर्यवेक्षक (Agriculture Supervisor) या अपनी बैंक शाखा को तुरंत सूचना दें ताकि सर्वे टीम आपके खेत पर आकर नुकसान दर्ज करे।\n\n"
            "🌱 **2. अगर फसल आंशिक बची है (Recovery Spray):**\n"
            "  • खेत में पानी भरा हो तो तुरंत जल निकासी करें।\n"
            "  • पौधों को तनाव से उबारने के लिए **13:0:45 (पोटैशियम नाइट्रेट) @ 15g/L + 98% ह्यूमिक एसिड @ 2g/L** का फोलियर स्प्रे करें। नई जड़ें और फुटाव फूटने लगेंगे।\n\n"
            "📞 **3. आवश्यक आपातकालीन हेल्पलाइन:**\n"
            "  • किसान कॉल सेंटर: **1800-180-1551** (निःशुल्क)\n"
            "  • मानसिक संबल व परामर्श हेल्पलाइन (किरण): **1800-599-0019**\n\n"
            "हौसला रखिए भाई साहब, समय बदलेगा और हम सब मिलकर खेत को फिर से हरा-भरा करेंगे!"
        )
        audio = "किसान भाई, हौसला रखिए! आपका दुख मेरा दुख है। आप देश के अन्नदाता हैं और आपकी जान परिवार के लिए सबसे अनमोल है। अगर फसल में नुकसान हुआ है तो 72 घंटे के भीतर 14447 पर बीमा क्लेम दर्ज करवाएं। खेत से पानी निकालकर 13 0 45 और ह्यूमिक एसिड का स्प्रे करें। हम सब आपके साथ खड़े हैं।"
        res = format_result(q, user_lang, persona_id, persona_name, 'emotional_grief', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
        res['satisfaction_status'] = 'in_progress'
        res['topic'] = active_topic
        res['is_barge_in_ack'] = has_bargein
        return res

    # 0.2 Priority Intent & Topic Resolution (Explicit entities NEVER get hijacked by old active_topic!)
    def _extract_explicit_topic(text_low):
        if has_any(text_low, ['थनैला', 'mastitis', 'दूध में खून', 'thanela']):
            return 'livestock_mastitis'
        if has_any(text_low, ['अफारा', 'bloat', 'afara', 'पेट फूलना']):
            return 'livestock_bloat'
        if has_any(text_low, ['गाय', 'भैंस', 'पशु', 'मवेशी', 'गोवंश', 'cow', 'buffalo', 'cattle', 'livestock', 'goat', 'बकरी']):
            return 'livestock_fever' if has_any(text_low, ['बुखार', 'fever', 'bukhar']) else 'livestock'
        if has_any(text_low, ['चिप्स', 'chip', 'chips', 'chipsona']):
            return 'chips'
        if has_any(text_low, ['आलू', 'आलु', 'potato', 'potatoes', 'alu', 'aloo', 'batata', 'बटाटा']):
            return 'potato'
        if has_any(text_low, ['सोयाबीन', 'soybean', 'soyabean', 'soya']):
            return 'soybean'
        if has_any(text_low, ['गेहूं', 'गेहूँ', 'गहू', 'गहूम', 'wheat', 'gehu', 'gehun', 'kanak']):
            return 'wheat'
        if has_any(text_low, ['धान', 'चावल', 'भात', 'paddy', 'rice', 'dhan', 'chawal', 'basmati']):
            return 'paddy'
        if has_any(text_low, ['टमाटर', 'टोमॅटो', 'tomato', 'tomatoes', 'tamatar']):
            return 'tomato'
        if has_any(text_low, ['प्याज', 'कांदा', 'onion', 'onions', 'pyaj', 'kanda']):
            return 'onion'
        if has_any(text_low, ['लहसुन', 'लसूण', 'garlic', 'lahsun', 'lasun']):
            return 'garlic'
        if has_any(text_low, ['सरसों', 'सरसो', 'मोहरी', 'राई', 'mustard', 'sarso', 'sarson']):
            return 'mustard'
        if has_any(text_low, ['कपास', 'कापूस', 'नरमा', 'cotton', 'kapas', 'narma']):
            return 'cotton'
        if has_any(text_low, ['मिर्च', 'मिरची', 'chilli', 'chili', 'chillies', 'mirch']):
            return 'chilli'
        if has_any(text_low, ['मक्का', 'मका', 'मकई', 'maize', 'corn', 'makka']):
            return 'maize'
        if has_any(text_low, ['चना', 'हरभरा', 'gram', 'chickpea', 'chana']):
            return 'chana'
        if has_any(text_low, ['मूंगफली', 'groundnut', 'peanut', 'mungfali']):
            return 'groundnut'
        if has_any(text_low, ['गन्ना', 'गन्ने', 'ऊस', 'ईख', 'sugarcane', 'ganna']):
            return 'sugarcane'
        if has_any(text_low, ['आम', 'आंबा', 'mango', 'mangoes', 'aam', 'amba']):
            return 'mango'
        if has_any(text_low, ['केला', 'केळी', 'banana', 'kela']):
            return 'banana'
        if has_any(text_low, ['बुखार', 'bukhar', 'fever']):
            return 'livestock_fever'
        return None

    is_chipko = has_any(q_low, ['chipko', 'चिपको', 'spreader', 'sticker', 'सिलिकॉन चिपको', 'स्प्रेडर', 'चिपकू'])
    is_cost = has_any(q_low, ['महंगी', 'सस्ती', 'देसी', 'कम खर्च', 'सस्ता', 'घरेलू', 'organic', 'natural', 'प्राकृतिक', 'नुस्खा', 'cheap', 'kharcha', 'kam budget', 'kam kharch', 'sasta', 'desi'])
    is_dose = has_any(q_low, ['डोज', 'मात्रा', 'खुराक', 'कितना डालना', 'टंकी', '15 लीटर', 'पानी कितना', 'डोज़', 'dose', 'dosage', 'quantity', 'mixing', 'kitna dale', 'kitni matra', 'kitna dena', 'kitni deni'])
    is_timing = has_any(q_low, ['कब छिड़कें', 'कब छिड़के', 'कब देना', 'कब देनी', 'धूप', 'बारिश', 'सुबह', 'शाम', 'timing', 'when to spray', 'kab dale', 'kab spray kare'])

    mandi_triggers = ['मंडी', 'भाव', 'रेट', 'msp', 'frp', 'दाम', 'price', 'rate', 'bhav', 'mandis', 'mandi', 'bazaar', 'बाजार', 'बाजारभाव', 'दरभाव', 'भावात', 'दर', 'dam', 'कीमत']
    is_mandi_query = has_any(q_low, mandi_triggers)
    is_weather_query = has_any(q_low, ['मौसम', 'weather', 'बारिश', 'आंधी', 'rain', 'barish', 'mausam', 'temperature', 'तापमान', 'forecast', 'हवामान'])

    explicit_topic = _extract_explicit_topic(q_low)
    has_other_factual_cue = is_mandi_query or is_weather_query or has_any(q_low, ['who', 'what', 'which', 'explain', 'define', 'bacterial', 'bacteria', 'drip', 'कौन', 'किसे', 'बैक्टीरिया', 'बैक्टीरियल', 'जीवाणु', 'कीट', 'ड्रिप', 'टपक'])
    topic_in_query = explicit_topic if explicit_topic else (active_topic if not has_other_factual_cue else 'general')

    # 1. Dedicated Silicon Spreader / Chipko Dossier (Strictly avoids Potato Chips collision)
    if is_chipko:
        title = "🧴 सिलिकॉन चिपको (Silicon Spreader/Sticker) — सही उपयोग व 15L टंकी नाप"
        md = (
            "**किसान भाई, सिलिकॉन चिपको (Silicon Spreader) दवा की असरदार क्षमता को 35% तक बढ़ा देता है:**\n\n"
            "🛢️ **1. 15 लीटर टंकी का सटीक नाप:**\n"
            "  • मात्र **5 मिली (5ml)** प्रति 15 लीटर स्प्रे टंकी में मिलाएं।\n"
            "  • एक एकड़ (150 लीटर पानी / 10 टंकी) हेतु कुल **50ml** चिपको पर्याप्त है।\n\n"
            "💧 **2. इसके 3 बड़े जादुई फायदे:**\n"
            "  • **सतह फैलाव (Super Spreading):** दवा की बूंद को पत्ती पर गोल नहीं रहने देता, बल्कि मोमबत्ती जैसी चिकनी पत्तियों (धान, पत्तागोभी, प्याज) पर भी पूरा फैला देता है।\n"
            "  • **बारिश से सुरक्षा (Rain Fastness):** छिड़काव के मात्र 30 मिनट बाद बारिश आ जाए तब भी दवा धुलती नहीं है।\n"
            "  • **अवशोषण:** दवा को तुरंत पत्ती के रंध्रों (Stomata) के अंदर पहुंचाता है।"
        )
        audio = reflection_prefix + "सिलिकॉन चिपको 15 लीटर स्प्रे टंकी में मात्र 5 मिली मिलाएं। यह दवा को पत्ती पर तुरंत फैलाता है और बारिश में दवा को धुलने से बचाता है।"
        res = format_result(q, user_lang, persona_id, persona_name, 'fertilizer', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='chipko')
        res['satisfaction_status'] = 'in_progress'
        res['topic'] = 'chipko'
        res['is_barge_in_ack'] = has_bargein
        return res

    # 1.1 Live & Unified Mandi Rates Lookup (Covers all 22+ crops: Potato, Onion, Tomato, Wheat, Mustard, Paddy, etc.)
    if is_mandi_query and not has_any(q_low, ['चिप्स', 'chips', 'chip']):
        mandi_item = online_knowledge.lookup_mandi_commodity(q)
        if mandi_item:
            m_title, m_md, m_audio, m_topic = online_knowledge.format_mandi_response(mandi_item, lang=user_lang)
            res = format_result(q, user_lang, persona_id, persona_name, 'mandi', m_title, m_md, m_audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=m_topic)
            res['topic'] = m_topic
            res['satisfaction_status'] = 'in_progress'
            res['is_barge_in_ack'] = has_bargein
            return res

    # 1.2 Live Weather Lookup (Open-Meteo real-time conditions + farmer spray decision)
    if is_weather_query and not is_timing and not is_dose:
        live_w = online_knowledge.fetch_live_weather(q, default_district=context.get('district', 'Patna'), lang=user_lang)
        if live_w:
            res = format_result(q, user_lang, persona_id, persona_name, 'weather', live_w['title'], live_w['md'], live_w['audio'], is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='weather')
            res['topic'] = 'weather'
            res['source'] = 'live_open_meteo_weather'
            res['satisfaction_status'] = 'in_progress'
            res['is_barge_in_ack'] = has_bargein
            return res

    # 1.5 Universal Clinical Plant & Veterinary Pathology Search (176 ICAR/IVRI Profiles)
    # Checked BEFORE generic follow-up snippets so named diseases (bacterial blight, wilt, canker, rust) get exact treatment!
    universal_res = search_universal_disease(q)
    if universal_res:
        return format_disease_solution(q, universal_res, user_lang, persona_id, persona_name, is_multi_turn, spoken_texts, has_bargein)

    # 1.6 Explicit Bacterial / Viral / Fungal Plant Pathology Synthesis (e.g., soybean bacterial disease, tomato bacteria, bacterial spot)
    is_bacterial_explicit = any(w in q_low for w in ['bact', 'बैक्टीरिय', 'बैक्टीरिया', 'जीवाणु', 'canker', 'कैंकर', 'pustule'])
    if is_bacterial_explicit and not is_mandi_query:
        gen_bact = universal_pathology_engine._generate_autonomous_pathology(q, user_lang)
        if explicit_topic and explicit_topic not in ('general', 'livestock', 'livestock_fever'):
            gen_bact['id'] = f"{explicit_topic}_bacterial_disease"
        return format_disease_solution(q, gen_bact, user_lang, persona_id, persona_name, is_multi_turn, spoken_texts, has_bargein)

    # 1.7 Contextual Follow-up & Objections (Cost / Organic / Dosage / Timing — respects NEW explicit entities!)
    if is_cost:
        if topic_in_query in ['livestock_fever', 'livestock']:
            title = "🌿 पशु बुखार का सबसे सस्ता एवं देसी घरेलू काढ़ा (शून्य खर्च)"
            md = (
                "**किसान भाई, बिना महंगे खर्च के पशु बुखार का आजमाया हुआ देसी आयुर्वेदिक नुस्खा:**\n\n"
                "🌿 **1. गिलोय व चिरायता काढ़ा:**\n"
                "  • 25g ताजा गिलोय की बेल + 15g चिरायता + 10g काली मिर्च कूटकर 1 लीटर पानी में उबालें। जब पानी आधा रह जाए, तो 50g गुड़ मिलाकर गुनगुना सुबह-शाम पिलाएं।\n"
                "  • यह काढ़ा पशु की रोग प्रतिरोधक क्षमता बढ़ाता है और बुखार को तुरंत शांत करता है।\n\n"
                "💧 **2. सिर पर ठंडा पानी:** दिन में 3-4 बार सिर पर ताजा पानी डालें।\n\n"
                "क्या आप इस देसी उपचार से संतुष्ट हैं या कोई और संशय है?"
            )
            audio = "हाँ भाई, पशु बुखार के लिए गिलोय, चिरायता और काली मिर्च का काढ़ा बनाकर सुबह-शाम गुड़ में दें। सिर पर ताजा पानी डालें। क्या आप इस देसी उपाय से संतुष्ट हैं?"
        elif topic_in_query in ['potato', 'chips']:
            title = "🌿 आलू झुलसा का सबसे सस्ता एवं देसी जैविक उपचार (मात्र ₹30/एकड़)"
            md = (
                "**किसान भाई, अगर रासायनिक दवा महंगी लग रही है तो बिल्कुल कम खर्च वाला देसी जैविक नुस्खा अपनाएं:**\n\n"
                "🥛 **1. देसी खट्टी छाछ व हींग का चमत्कार:**\n"
                "  • 15 दिन पुरानी खट्टी छाछ (50 मिली प्रति लीटर) में 2 ग्राम हींग और 5 ग्राम ट्राइकोडर्मा मिलाकर छिड़कें।\n"
                "  • यह देसी घोल पत्तियों पर फफूंद के बीजाणुओं को तुरंत नष्ट कर देता है और मात्र ₹30 प्रति एकड़ खर्च आता है।\n\n"
                "🌱 **2. नीम-काढ़ा:** 5 किलो नीम के पत्तों का काढ़ा रस चूसक कीटों को रोकता है।\n\n"
                "क्या आप इस देसी उपाय से संतुष्ट हैं या कोई और संशय है?"
            )
            audio = "हाँ भाई, रासायनिक दवा की जगह सबसे सस्ता और अचूक देसी उपाय अपनाएं: 15 दिन पुरानी खट्टी छाछ 50 मिली प्रति लीटर में 2 ग्राम हींग और ट्राइकोडर्मा मिलाकर छिड़कें। यह मात्र ₹30 प्रति एकड़ में काम करता है। क्या आप इससे संतुष्ट हैं?"
        elif topic_in_query == 'mango':
            title = "🥭 आम में शून्य-लागत जैविक कीट व बौर संरक्षण फॉर्मूला"
            md = (
                "**किसान भाई, आम के बाग में बिना महंगे रसायनों के बंपर फलन का देसी नुस्खा:**\n\n"
                "• **सस्ता फफूंदनाशक:** घुलनशील गंधक (Wettable Sulphur 80%) @ 2 ग्राम प्रति लीटर पानी (मात्र ₹15 प्रति टंकी)।\n"
                "• **कीट भगाने का देसी काढ़ा:** आक के पत्ते और लहसुन-मिर्च का अर्क स्प्रे करें।\n\n"
                "क्या आपका संशय दूर हुआ, या इस बारे में कुछ और पूछना चाहते हैं?"
            )
            audio = "हाँ भाई, आम में बिना महंगे खर्च के: घुलनशील गंधक 2 ग्राम प्रति लीटर और 10,000 पीपीएम नीम तेल छिड़कें। क्या आपका संशय दूर हुआ?"
        else:
            title = "🌱 कम लागत व देसी जैविक कृषि उपचार"
            md = (
                "**किसान भाई, जैविक व देसी खेती से लागत 60% घटती है:**\n\n"
                "• **जीवामृत फॉर्मूला:** 10kg गोबर + 10L गोमूत्र + 1kg गुड़ + 1kg बेसन 200L पानी में 48 घंटे फर्मेंट करें।\n"
                "• **नीमास्त्र:** 5kg नीम पत्ते + 5L गोमूत्र का काढ़ा कीटों को नियंत्रित करता है।\n\n"
                "क्या आप इससे संतुष्ट हैं या कोई और जानकारी चाहिए?"
            )
            audio = "हाँ भाई, कम लागत में जीवामृत और नीमास्त्र का प्रयोग करें जिससे खाद और कीटनाशक का खर्च शून्य हो जाता है। क्या आप इससे संतुष्ट हैं?"
        res = format_result(q, user_lang, persona_id, persona_name, 'crop_disease' if 'livestock' not in (topic_in_query or '') else 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=topic_in_query)
        res['satisfaction_status'] = 'in_progress'
        res['topic'] = topic_in_query
        res['is_barge_in_ack'] = has_bargein
        return res

    if is_dose:
        if topic_in_query in ['livestock_fever', 'livestock']:
            title = "🐄 पशु बुखार — सही दवा खुराक एवं प्राथमिक उपचार (IVRI प्रोटोकॉल)"
            md = (
                "**किसान भाई, पशु में तेज बुखार व सुस्ती होने पर सही दवा खुराक (IVRI Certified):**\n\n"
                "🌡️ **1. बुखार व दर्द निवारक इंजेक्शन (पशु डॉक्टर या पैरा-वेट द्वारा):**\n"
                "  • **Melonex Plus (Meloxicam + Paracetamol):**\n"
                "    - वयस्क बड़े पशु (गाय/भैंस): **15 से 20ml** गहरे मांस (I/M) में लगवाएं।\n"
                "    - छोटे बछड़े/बछिया/बकरी: **5 से 8ml** मांस में।\n\n"
                "💊 **2. ओरल गोली (Bolus) खुराक:**\n"
                "  • यदि इंजेक्शन उपलब्ध न हो तो **Melonex Plus Bolus** या **Paracetamol 1500mg Bolus**: 1 बड़ी बोलस सुबह और 1 शाम गुड़ में लपेटकर खिलाएं।\n\n"
                "🌾 **3. भूख व सुस्ती दूर करने हेतु:**\n"
                "  • **Himalayan Batisa 50g** या **Anorexon बोलस** सुबह-शाम गुड़ में मिलाकर दें।\n\n"
                "💧 **4. प्राथमिक देखभाल:**\n"
                "  • पशु के सिर पर ताज़ा ठंडा पानी डालें और छायादार हवादार स्थान पर बांधें।\n"
                "  • 24 घंटे में सुधार न होने पर तुरंत **1962 (टोल फ्री)** पर सरकारी पशु चिकित्सक को बुलाएं।"
            )
            audio = (
                "हाँ भाई, गाय या भैंस के बुखार के लिए मेलोनेक्स प्लस इंजेक्शन 15 से 20 मिली मांस में लगवाएं, या एक बोलस सुबह-शाम गुड़ में खिलाएं। सुस्ती और भूख के लिए 50 ग्राम हिमालयन बतीसा दें। यदि 24 घंटे में आराम न मिले तो 1962 पर कॉल करके पशु डॉक्टर को तुरंत दिखाएं।"
            )
        elif topic_in_query == 'livestock_mastitis':
            title = "🐄 थनैला रोग — दवा खुराक एवं ट्यूब प्रयोग विधि (IVRI)"
            md = (
                "**किसान भाई, थनैला (Mastitis) में दवा की सटीक खुराक व प्रयोग:**\n\n"
                "1. **पेंडिस्ट्रिन-SH (Pendistrin-SH) ट्यूब:** खराब दूध पूरी तरह निकालने के बाद 1 पूरी ट्यूब थन के छिद्र में चढ़ाएं। दिन में 2 बार (सुबह-शाम)।\n"
                "2. **एंटीबायोटिक (इंटासेफ टैजो 3.375g):** केवल पशु चिकित्सक द्वारा 3 दिन मांस में लगवाएं।\n"
                "3. **देसी लेप:** 250g एलोवेरा + 50g हल्दी + 15g चूना पीसकर थन पर लगाएं।\n"
                "4. हेल्पलाइन: तुरंत 1962 पर कॉल करें।"
            )
            audio = "हाँ भाई, थनैला में खराब दूध निकालने के बाद पेंडिस्ट्रिन ट्यूब थन में चढ़ाएं और एलोवेरा, हल्दी व चूने का लेप लगाएं। 1962 पर डॉक्टर को अवश्य दिखाएं।"
        elif topic_in_query == 'potato':
            title = "🥔 आलू झुलसा — 15 लीटर टंकी दवा खुराक एवं नाप"
            md = (
                "**किसान भाई, आलू में पिछेता झुलसा रोकने हेतु सटीक नाप:**\n\n"
                "🛢️ **1. 15 लीटर स्प्रे टंकी का नाप:**\n"
                "  • **Curzate (सिमोक्सानिल 8% + मैंकोजेब 64% WP):** 35 से 40 ग्राम प्रति 15 लीटर टंकी (2.5 ग्राम प्रति लीटर पानी)।\n"
                "  • **सिलिकॉन चिपको:** प्रति टंकी 5ml अवश्य मिलाएं।\n\n"
                "🌾 **2. प्रति एकड़ डोज:** 350-400 ग्राम दवा 150 लीटर पानी में मिलाकर छिड़कें।"
            )
            audio = "हाँ भाई, आलू झुलसा के लिए 15 लीटर वाली स्प्रे टंकी में सिमोक्सानिल और मैंकोजेब 35 से 40 ग्राम और 5 मिली सिलिकॉन चिपको मिलाएं।"
        elif topic_in_query == 'soybean':
            title = "🫘 सोयाबीन कीट एवं रोग — 15 लीटर टंकी दवा खुराक (Exact Dose)"
            md = (
                "**किसान भाई, सोयाबीन में इल्ली, तना मक्खी और चक्र भृंग (Girdle Beetle) के लिए सटीक खुराक:**\n\n"
                "🐛 **1. पत्ती खाने वाली हरी इल्ली / सेमीलूपर:**\n"
                "  • **एमामेक्टिन बेंजोएट 5% SG:** मात्र **8 से 10 ग्राम प्रति 15 लीटर टंकी** (80–100g/एकड़)।\n\n"
                "🔬 **2. चक्र भृंग (Girdle Beetle) व तना छेदक:**\n"
                "  • **कोराजन (Chlorantraniliprole 18.5% SC):** मात्र **6ml प्रति 15 लीटर टंकी** (60ml/एकड़), अथवा **थायमेथोक्सम 12.6% + लैम्ब्डा साइहलोथ्रिन 9.5% ZC (Alika):** 8ml प्रति 15L टंकी।\n"
                "  • **सिलिकॉन चिपको:** प्रति टंकी 5ml अवश्य मिलाएं।"
            )
            audio = "सोयाबीन में हरी इल्ली के लिए एमामेक्टिन बेंजोएट 8 से 10 ग्राम प्रति 15 लीटर टंकी में मिलाएं। तना छेदक और चक्र भृंग के लिए कोराजन 6 मिली प्रति 15 लीटर टंकी में 5 मिली सिलिकॉन चिपको के साथ छिड़कें।"
        elif topic_in_query == 'wheat':
            title = "🌾 गेहूं रतुआ एवं पोषण — 15L टंकी खुराक"
            md = (
                "**किसान भाई, गेहूं में दवा का सटीक नाप:**\n\n"
                "• **पीला रतुआ (Tilt):** प्रोपिकोनाज़ोल 25% EC मात्र 15 से 20ml प्रति 15L टंकी (1ml/L)।\n"
                "• **जिंक व यूरिया स्प्रे:** 75g जिंक 33% + 300g यूरिया प्रति 15L टंकी।"
            )
            audio = "हाँ भाई, गेहूं में पीले रतुआ के लिए प्रोपिकोनाज़ोल 15 से 20 मिली प्रति 15 लीटर टंकी में छिड़कें।"
        elif topic_in_query == 'paddy':
            title = "🌾 धान रोग एवं कीट — 15L टंकी सटीक खुराक"
            md = (
                "**किसान भाई, धान के लिए 15 लीटर टंकी की सटीक मात्रा:**\n\n"
                "• **ब्लास्ट / झुलसा:** ट्राइसाइक्लाज़ोल 75% WP @ **10 ग्राम** प्रति 15L टंकी।\n"
                "• **बैक्टीरियल झुलसा:** स्ट्रेप्टोसाइक्लिन **1.5g** + कॉपर ऑक्सीक्लोराइड **35g** प्रति 15L टंकी।\n"
                "• **माहू / भुनगा (BPH):** पाइमेट्रोज़िन 50% WG @ **12g** प्रति 15L टंकी + 5ml चिपको।"
            )
            audio = "धान में झुलसा रोग के लिए ट्राइसाइक्लाज़ोल 10 ग्राम और जीवाणु झुलसा में स्ट्रेप्टोसाइक्लिन डेढ़ ग्राम व कॉपर 35 ग्राम प्रति 15 लीटर टंकी में छिड़कें।"
        else:
            title = "🧪 दवा की सही खुराक एवं 15 लीटर टंकी नाप (Exact Dosage Guide)"
            md = (
                "**किसान भाई, सही खुराक (Dosage) ही दवा का 100% असर सुनिश्चित करती है:**\n\n"
                "🛢️ **1. 15 लीटर नैपसैक टंकी का सटीक नाप:**\n"
                "  • पाउडर दवा (उदा. मैंकोजेब): 35 से 40 ग्राम प्रति 15 लीटर टंकी।\n"
                "  • तरल दवा (उदा. हेक्साकोनाज़ोल / कीटनाशक): 15 से 20 मिली प्रति 15 लीटर टंकी।\n"
                "  • सिलिकॉन चिपको: प्रति टंकी 5ml अवश्य मिलाएं।\n\n"
                "क्या खुराक का नाप स्पष्ट हुआ, या कोई और संशय है?"
            )
            audio = "15 लीटर वाली स्प्रे टंकी में पाउडर दवा 35 से 40 ग्राम और तरल दवा 15 से 20 मिली डालें। टंकी में 5 मिली सिलिकॉन चिपको अवश्य मिलाएं। क्या खुराक का नाप स्पष्ट हुआ किसान भाई?"
        res = format_result(q, user_lang, persona_id, persona_name, 'crop_disease' if 'livestock' not in (topic_in_query or '') else 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=topic_in_query)
        res['satisfaction_status'] = 'in_progress'
        res['topic'] = topic_in_query
        res['is_barge_in_ack'] = has_bargein
        return res

    if is_timing:
        if topic_in_query in ['livestock_fever', 'livestock', 'livestock_mastitis', 'livestock_bloat']:
            title = "⏱️ पशु दवा देने का सही समय एवं देखभाल नियम"
            md = (
                "**किसान भाई, बीमार पशु को दवा देने का सही समय व देखभाल:**\n\n"
                "⏰ **1. समय:** बुखार की गोली/इंजेक्शन सुबह और शाम को 12 घंटे के अंतराल पर दें।\n"
                "☀️ **2. तापमान प्रबंधन:** दोपहर की तेज धूप में पशु को बाहर न बांधें। सिर पर ताज़ा ठंडा पानी डालें।\n"
                "💧 **3. पानी व चारा:** ताजा पानी लगातार उपलब्ध रखें। जबरदस्ती सूखा भूसा न खिलाएं, हल्का दलिया या हरा चारा दें।\n"
                "📞 **4. डॉक्टर जांच:** 24 घंटे में सुधार न होने पर तुरंत 1962 पर कॉल करें।"
            )
            audio = "हाँ भाई, पशु को बुखार की दवा सुबह और शाम 12 घंटे के अंतराल पर दें। सिर पर ताजा पानी डालें और 1962 पर कॉल करके पशु डॉक्टर को दिखाएं।"
        else:
            title = "⏱️ छिड़काव का सही समय व मौसम नियम (Spraying Timing Guide)"
            md = (
                "**किसान भाई, गलत समय पर छिड़काव करने से दवा बेअसर हो जाती है:**\n\n"
                "☀️ **1. सही समय:** सुबह 10 बजे से पहले (जब ओस सूख चुकी हो) अथवा शाम को 4 बजे के बाद तेज धूप ढलने पर ही स्प्रे करें।\n"
                "⚠️ **2. सख्त सावधानी:** दोपहर की तेज धूप (11 से 3 बजे) में कभी छिड़काव न करें, वरना दवा उड़ जाती है और पत्तियों के किनारे जल जाते हैं।\n"
                "🌧️ **3. बारिश का नियम:** छिड़काव के बाद कम से कम 3-4 घंटे बारिश न हो, तभी दवा पौधे के अंदर अवशोषित होती है।\n\n"
                "क्या समय का नियम समझ आ गया, या कुछ और पूछना है?"
            )
            audio = "हाँ भाई, छिड़काव हमेशा सुबह 10 बजे से पहले या शाम 4 बजे के बाद करें। तेज धूप में कभी स्प्रे न करें। क्या समय का नियम स्पष्ट हुआ?"
        res = format_result(q, user_lang, persona_id, persona_name, 'crop_disease' if 'livestock' not in (topic_in_query or '') else 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=topic_in_query)
        res['satisfaction_status'] = 'in_progress'
        res['topic'] = topic_in_query
        res['is_barge_in_ack'] = has_bargein
        return res

    # 2. Direct Crop & Product Intelligence Dossiers (Exact Word Boundaries)

    # A0. CROP TILLERING & SHOOT MULTIPLICATION (गेहूं/धान/गन्ने में कल्ले व फुटाव बढ़ाना)
    tillering_triggers = ['कल्ले', 'फुटाव', 'टिलरिंग', 'कल्ले नहीं', 'फुटाव नहीं', 'कल्ले कैसे', 'फुटाव कैसे', 'tillering', 'tiller', 'tillers', 'futav', 'kalle']
    if any(has_word(q_low, w) for w in tillering_triggers) or any(w in q_low for w in ['कल्ले', 'फुटाव', 'टिलरिंग']):
        title = "🌾 फसलों में बंपर कल्ले (Tillering) व फुटाव बढ़ाने का वैज्ञानिक फॉर्मूला"
        md = (
            "**किसान भाई, गेहूं व फसलों में 12 से 18 मजबूत कल्ले प्रति पौधा पाने का अचूक वैज्ञानिक पैकेज (ICAR):**\n\n"
            "🌱 **1. पहली सिंचाई (CRI अवस्था) का नियम:**\n"
            "  • बुवाई के **20 से 22 दिन** पर क्राउन रूट (CRI) अवस्था पर पहली हल्की सिंचाई अवश्य करें। अगर इस समय सिंचाई में देरी हुई तो कल्ले बनना रुक जाता है।\n\n"
            "🧪 **2. कल्ले बढ़ाने का सुपर स्प्रे (15L टंकी नाप):**\n"
            "  • **ह्यूमिक एसिड 98% (Humic Acid):** 30 से 40 ग्राम प्रति 15 लीटर टंकी (अथवा 500g/एकड़ सिंचाई के साथ)। यह सफेद जड़ों का जाल बिछा देता है।\n"
            "  • **19:19:19 (NPK घुलनशील):** 75 ग्राम प्रति 15 लीटर टंकी में मिलाकर फोलियर स्प्रे करें।\n\n"
            "🌾 **3. पहले पानी पर संतुलित खाद डोज:**\n"
            "  • प्रति एकड़ **यूरिया 35-40kg + जिंक सल्फेट 33% @ 5kg + सल्फर 90% @ 3kg** मिलाकर पहली सिंचाई के 3-4 दिन बाद खेत में बखेरें।\n\n"
            "⚠️ **सख्त सावधानी:** खेत में पानी भरा न रहने दें। भारी जलभराव से जड़ें घुट जाती हैं और कल्ले पीले पड़ जाते हैं।"
        )
        audio = "गेहूं व फसलों में कल्ले और फुटाव बढ़ाने के लिए बुवाई के 21 दिन बाद पहली हल्की सिंचाई करें। 35 किलो यूरिया के साथ 5 किलो जिंक डालें और 15 लीटर टंकी में 35 ग्राम ह्यूमिक एसिड व 19 19 19 का स्प्रे करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='wheat')

    # A1. GARLIC & ONION TIP BURN (लहसुन व प्याज में पत्तियां ऊपर से सूखना व पीली पड़ना)
    tip_burn_triggers = [
        'ऊपर से सूख', 'ऊपर से जल', 'टिप बर्न', 'पत्तियां सूख', 'पत्तियां ऊपर से', 'नोक सूख', 'tip burn', 'dieback'
    ]
    if (any(has_word(q_low, w) for w in ['लहसुन', 'प्याज', 'garlic', 'onion', 'कांदा', 'lahsun', 'pyaj']) and any(w in q_low for w in ['सूख', 'जल', 'पीली', 'burn', 'धब्बे', 'tip'])) or any(w in q_low for w in tip_burn_triggers):
        title = "🧄🧅 लहसुन व प्याज में पत्तियां ऊपर से सूखना (Tip Burn) — संपूर्ण वैज्ञानिक उपचार"
        md = (
            "**किसान भाई, लहसुन और प्याज की पत्तियां ऊपर से पीली होकर सूखने (Tip Burn) के 3 मुख्य कारण और उनका अचूक उपचार:**\n\n"
            "🔍 **1. मुख्य कारण:**\n"
            "  • **थ्रिप्स कीट (Thrips):** पत्तियों का रस चूस लेते हैं, जिससे नोक सूखने लगती है।\n"
            "  • **बैंगनी धब्बा व झुलसा (Purple Blotch / Stemphylium):** फफूंद के कारण नोक से सूखना नीचे की तरफ बढ़ता है।\n"
            "  • **पोटाश व सूक्ष्म पोषक तत्वों (Boron) की कमी।**\n\n"
            "🧪 **2. रामबाण 15 लीटर स्प्रे टंकी का फॉर्मूला:**\n"
            "  • **फिप्रोनिल 5% SC:** 30ml प्रति 15L टंकी (थ्रिप्स का खात्मा)\n"
            "  • **नेटिवो (Tebuconazole + Trifloxystrobin):** 10-12 ग्राम प्रति टंकी (अथवा मैंकोजेब 75% WP @ 35-40 ग्राम)\n"
            "  • **0:52:34 (मोनोपोटैशियम फॉस्फेट):** 75 ग्राम प्रति टंकी (पत्तियों में क्लोरोफिल व मजबूती)\n"
            "  • **बोरॉन 20%:** 15 ग्राम प्रति टंकी\n"
            "  • **सिलिकॉन चिपको:** **5ml अवश्य मिलाएं** (क्योंकि लहसुन-प्याज की पत्तियां मोम जैसी चिकनी होती हैं, बिना चिपको दवा बह जाती है)।\n\n"
            "💧 **3. सिंचाई नियम:** खेत में हल्की और लगातार नमी रखें, सूखा पड़ने या ज्यादा पानी भरने न दें।"
        )
        audio = "लहसुन और प्याज की पत्तियां ऊपर से सूखने पर 15 लीटर टंकी में 30 मिली फिप्रोनिल, 10 ग्राम नेटिवो या 35 ग्राम मैंकोजेब, और 75 ग्राम 0 52 34 खाद मिलाएं। लहसुन की चिकनी पत्तियों के लिए टंकी में 5 मिली सिलिकॉन चिपको ज़रूर डालें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='onion')

    # A2. FLOWER & FRUIT DROP (फूल एवं फल झड़ने की समस्या)
    flower_drop_triggers = ['फूल झड़', 'फूल गिर', 'फल झड़', 'फल गिर', 'फूल गिरना', 'फूल गिर रहे', 'फल गिर रहे', 'flower drop', 'fruit drop']
    if any(w in q_low for w in flower_drop_triggers):
        title = "🌸 फसलों में फूल एवं फल झड़ने की समस्या — अचूक रोकथाम गाइड"
        md = (
            "**किसान भाई, मिर्च, टमाटर, बैंगन, अनार, आम व सब्जियों में फूल-फल झड़ने से रोकने का अचूक वैज्ञानिक फॉर्मूला:**\n\n"
            "🔬 **1. झड़ने के मुख्य कारण:** हार्मोनल असंतुलन, बोरॉन व पोटाश की कमी अथवा तापमान का अचानक उतार-चढ़ाव।\n\n"
            "🧪 **2. रामबाण 15 लीटर स्प्रे टंकी का नाप:**\n"
            "  • **प्लानोफिक्स (Alpha NAA 4.5% SL):** मात्र **4 मिली प्रति 15 लीटर टंकी** (सावधानी: 4ml से ज्यादा कभी न डालें, अधिक खुराक से फूल जल जाते हैं)।\n"
            "  • **बोरॉन 20%:** 15 से 20 ग्राम प्रति 15L टंकी (पराग नलिका मजबूत करता है)।\n"
            "  • **0:52:34 (घुलनशील खाद):** 75 ग्राम प्रति टंकी।\n\n"
            "🌱 **3. देसी घरेलू नुस्खा:** 50ml ताजा कच्चा गाय का दूध + 10g शहद प्रति लीटर पानी में मिलाकर सुबह स्प्रे करें। परागण बढ़ता है।"
        )
        audio = "फूल और फल झड़ने से रोकने के लिए 15 लीटर वाली स्प्रे टंकी में प्लानोफिक्स मात्र 4 मिली, बोरॉन 20 ग्राम और 0 52 34 खाद 75 ग्राम मिलाकर सुबह 10 बजे से पहले छिड़कें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='flower_drop')

    # A3. WEED MANAGEMENT (खरपतवार व घास नियंत्रण)
    weed_triggers = ['खरपतवार', 'घास नाशक', 'घास मारने', 'गुल्ली डंडा', 'मोथा घास', 'बथुआ', 'weed control', 'herbicide']
    if any(w in q_low for w in weed_triggers):
        title = "🌿 फसलों में खरपतवार नियंत्रण — चुनिंदा शाकनाशी गाइड"
        md = (
            "**किसान भाई, फसलों में खरपतवारों के 100% सफाए का वैज्ञानिक चार्ट:**\n\n"
            "🌾 **1. गेहूं में खरपतवार नियंत्रण:**\n"
            "  • **गुल्ली-डंडा / मंडूसी (Phalaris minor):** क्लोडिनाफॉप प्रोपर्जिल 15% WP @ 160 ग्राम प्रति एकड़ (बुवाई के 30-35 दिन बाद नमी में)।\n"
            "  • **चौड़ी पत्ती (बथुआ, सेंजी, चटरी-मटरी):** मेटसल्फ्यूरॉन मिथाइल 20% WP @ 8 ग्राम प्रति एकड़ (1 Algrip पाउच प्रति एकड़)।\n\n"
            "🌱 **2. मोथा घास (Cyperus rotundus):**\n"
            "  • मक्का, गन्ना व खाली खेत में **Sempra (Halosulfuron methyl 75% WG) @ 36 ग्राम प्रति एकड़**। मोथा की गांठें तक सूख जाती हैं।\n\n"
            "⚠️ **छिड़काव का नियम:** खरपतवार जब 2 से 3 पत्ती की अवस्था में हों, तभी फ्लैट-फैन (कट नोजल) से स्प्रे करें। खेत में पर्याप्त नमी होना अनिवार्य है।"
        )
        audio = "गेहूं में गुल्ली डंडा के लिए क्लोडिनाफॉप 160 ग्राम और चौड़ी पत्ती हेतु मेटसल्फ्यूरॉन 8 ग्राम प्रति एकड़ खेत में नमी होने पर कट नोजल से स्प्रे करें। मोथा घास के लिए सेम्प्रा का प्रयोग करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='weed')

    # A. CHIPS & POTATO CHIPS PROCESSING (चिप्स, चिपसोना - strict exclusion of 'chipko')
    if has_any(q_low, ['chip', 'chips', 'चिप्स', 'chipsona', 'चिपसोना', 'french fries']) and not is_chipko:
        title = "🍟 आलू चिप्स (Potato Chips & Processing) — चिपसोना किस्में व उद्योग गाइड"
        md = (
            "**किसान भाई, आलू चिप्स (Potato Chips) प्रसंस्करण और चिपसोना आलू से 4 गुना अधिक मुनाफा कमाने की पूरी वैज्ञानिक जानकारी:**\n\n"
            "🥔 **1. चिप्स हेतु सर्वश्रेष्ठ चिपसोना किस्में (ICAR-CPRI शिमला):**\n"
            "  • **कुफरी चिपसोना-1 व 3:** उच्च शुष्क पदार्थ (21-22%), कम शर्करा (<0.1%)। तलने पर बिल्कुल सफेद, कुरकुरे और स्वादिष्ट चिप्स बनते हैं।\n"
            "  • **कुफरी फ्रायसोना व चिपसोना-4:** फ्रेंच फ्राइज और नमकीन चिप्स दोनों के लिए सर्वोत्तम।\n\n"
            "🔬 **2. चिप्स कंपनियों के आवश्यक गुणवत्ता मानक (Quality Norms):**\n"
            "  • **ड्राई मैटर (Dry Matter):** 21% से अधिक होना चाहिए (चिप्स तेल कम पीते हैं और क्रिस्पी बनते हैं)।\n"
            "  • **रिड्यूसिंग शुगर (Reducing Sugar):** 0.1% से कम होना जरूरी है; अगर चीनी ज्यादा होगी तो तलते ही चिप्स काले पड़ जाएंगे।\n"
            "  • **भंडारण का गुप्त नियम:** चिप्स वाले आलू को कभी साधारण कोल्ड स्टोरेज (4°C) में न रखें। इसे 10-12°C पर CIPC अंकुरण रोधी पाउडर के साथ रखें।\n\n"
            "💰 **3. मंडी व कॉन्ट्रैक्ट फार्मिंग भाव:**\n"
            "  • चिप्स कंपनियां सामान्य आलू से ₹400-600/क्विंटल अधिक यानी **₹1,800 – ₹2,400 / क्विंटल** का अग्रिम खरीद अनुबंध (Buyback) करती हैं।\n\n"
            "🏭 **4. मिनी चिप्स यूनिट व मूल्य संवर्धन:**\n"
            "  • कच्चा आलू ₹15-20/kg $\\rightarrow$ चिप्स **₹200 – ₹250 / किलो**! 100kg आलू से 26-28kg तैयार चिप्स बनते हैं। छोटे किसान स्लाइसर और फ्रायर लगाकर भारी मुनाफा कमा सकते हैं।"
        )
        audio = "आलू चिप्स के लिए कुफरी चिपसोना-1 और चिपसोना-3 सबसे उत्तम किस्में हैं। इनमें ड्राई मैटर 21% से अधिक और शर्करा 0.1% से कम होनी चाहिए जिससे चिप्स काले न पड़ें। कंपनियां इनका अनुबंध भाव 1800 से 2400 रुपये क्विंटल देती हैं।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='potato')

    # B. POTATO / आलू / बटाटा (Hindi, English, Marathi, Bhojpuri, Maithili)
    if has_any(q_low, ['potato', 'potatoes', 'आलू', 'आलु', 'alu', 'aloo', 'batata', 'बटाटा', 'बटाट्यावर', 'बटाट्यात', 'करपा']) and not has_any(q_low, ['chip', 'chips', 'चिप्स']):
        title = "🥔 आलू (Potato) — संपूर्ण फसल प्रबंधन, मंडी भाव एवं झुलसा सुरक्षा"
        md = (
            "**किसान भाई, आलू की फसल में अधिक पैदावार, चमक और मंडी भाव पाने का संपूर्ण पैकेज:**\n\n"
            "💰 **1. ताजा मंडी भाव व बाजार स्थिति:**\n"
            "  • **थोक मंडी भाव:** ₹1,250 – ₹1,750 / क्विंटल (आगरा: ₹1,420, फर्रुखाबाद: ₹1,350, हुगली ज्योति: ₹1,580)।\n"
            "  • **मुनाफे की रणनीति:** आलू को धूप से बचाएं ताकि हरापन न आए। ग्रेडिंग (बड़ा, मध्यम, गुल्ला) करके बेचें।\n\n"
            "🔬 **2. #1 विनाशकारी रोग — पिछेता झुलसा (Late Blight) से सुरक्षा:**\n"
            "  • **पहचान:** पत्तियों के किनारों पर जलने जैसे काले-भूरे धब्बे और निचली सतह पर सफेद फफूंद।\n"
            "  • **CIBRC प्रमाणित छिड़काव:** सिमोक्सानिल 8% + मैंकोजेब 64% WP (Curzate) @ 2.5g/L या मेटलॉक्सिल + मैंकोजेब (Ridomil Gold) @ 2g/L पानी में तुरंत स्प्रे करें।\n\n"
            "🌾 **3. लोकप्रिय उन्नत किस्में:** कुफरी पुखराज (70-75 दिन), कुफरी ज्योति (90-100 दिन), कुफरी बहार।\n\n"
            "🧪 **4. कंद का आकार और वजन बढ़ाने का अचूक नुस्खा:**\n"
            "  • बुवाई के 55-60 दिन बाद **0:0:50 @ 1kg + बोरोन 20% @ 100g** प्रति एकड़ स्प्रे करें। कंद तेजी से फूलेंगे और चमक आएगी।\n\n"
            "❄️ **5. खुदाई व भंडारण:** खुदाई से 10-12 दिन पहले सिंचाई बंद करें और बेल काट दें जिससे छिलका कड़ा हो जाए।"
        )
        audio = "आलू का थोक मंडी भाव 1250 से 1750 रुपये क्विंटल है। पिछेता झुलसा से बचाव हेतु सिमोक्सानिल और मैंकोजेब ढाई ग्राम प्रति लीटर छिड़कें। आलू का आकार बढ़ाने के लिए 0 0 50 पोटाश और बोरोन का स्प्रे करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='potato')

    # C. MANGO / आम (Word-boundary tokens: aam, mango, amba - NO collision with 'naam', 'kaam', 'daam', 'shaam')
    if has_any(q_low, ['mango', 'mangoes', 'आम', 'aam', 'amba', 'दशहरी', 'लंगड़ा', 'चौसा', 'बौर']):
        title = "🥭 आम (Mango) — बौर संरक्षण, फल वृद्धि, रोग नियंत्रण एवं मंडी गाइड"
        md = (
            "**किसान भाई, फलों के राजा आम की बंपर पैदावार, फल झड़ने से बचाव और कीट नियंत्रण का पूरा नुस्खा:**\n\n"
            "🌾 **1. प्रमुख व्यावसायिक किस्में:** दशहरी, लंगड़ा, चौसा, आम्रपाली, मल्लिका, केसर, अल्फांसो।\n\n"
            "🔬 **2. प्रमुख रोग व कीट नियंत्रण (ICAR-CISH लखनऊ):**\n"
            "  • **छाछिया / भभूतिया रोग (Powdery Mildew):** हेक्साकोनाज़ोल 5% EC @ 1ml/L पानी या घुलनशील गंधक @ 2g/L का छिड़काव करें।\n"
            "  • **भुनगा / मधुआ कीट (Mango Hopper):** थायमेथोक्सम 25% WG @ 0.3g/L या इमिडाक्लोप्रिड @ 0.5ml/L पानी।\n"
            "  • **फल मक्खी:** बाग में प्रति एकड़ 6-8 मिथाइल यूजेनॉल फेरोमोन ट्रैप लगाएं।\n\n"
            "🌸 **3. बौर व फलन बढ़ाने का गुप्त नियम:**\n"
            "  • जब बौर पूरी तरह खिला हो (Full Bloom), तब कोई भी कीटनाशक न छिड़कें ताकि मधुमक्खियां परागण कर सकें।\n"
            "  • फल जब मटर के दाने जितने हों, तब **13:00:45 (पोटैशियम नाइट्रेट) @ 10g/L + प्लानोफिक्स @ 4ml प्रति 15L टंकी** स्प्रे करें। फल नहीं झड़ेंगे और आकार बड़ा होगा।\n\n"
            "💰 **4. बाजार भाव:** सीजन में दशहरी/लंगड़ा थोक भाव ₹40 – ₹70 / किलो मिलता है।"
        )
        audio = "आम में बौर पर छाछिया रोग के लिए हेक्साकोनाज़ोल 1 मिली प्रति लीटर छिड़कें। मधुआ कीट के लिए थायमेथोक्सम स्प्रे करें। फल झड़ने से रोकने और आकार बढ़ाने के लिए पोटैशियम नाइट्रेट 13 0 45 और प्लानोफिक्स का छिड़काव करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='mango')

    # D. TOMATO / टमाटर
    if has_any(q_low, ['tomato', 'tomatoes', 'टमाटर', 'tamatar', 'टोमॅटो', 'टोमॅटोवर', 'बिलायती']):
        title = "🍅 टमाटर (Tomato) — मंडी भाव, रोग रोकथाम एवं अधिक फलन गाइड"
        md = (
            "**किसान भाई, टमाटर की फसल में संपूर्ण सुरक्षा, मंडी भाव और पैदावार बढ़ाने के उपाय:**\n\n"
            "💰 **1. मंडी भाव:** वर्तमान में ₹1,400 – ₹2,400 / क्विंटल।\n"
            "🔬 **2. पत्ती मरोड़ (Leaf Curl) व सफेद मक्खी:** डाईफेनथियूरॉन 50% WP @ 1.2g/L या एसिटामिप्रिड 20% SP @ 0.5g/L स्प्रे करें।\n"
            "🔬 **3. झुलसा व सड़न:** कॉपर ऑक्सीक्लोराइड 50% WP @ 2.5g/L छिड़कें।\n"
            "🧪 **4. फल फटने से बचाव:** कैल्शियम नाइट्रेट 5g/L + बोरोन 20% @ 1g/L का स्प्रे करें।"
        )
        audio = "टमाटर में पत्ती मरोड़ और सफेद मक्खी के लिए डाईफेनथियूरॉन सवा ग्राम प्रति लीटर छिड़कें। फल फटने से बचाने के लिए कैल्शियम नाइट्रेट और बोरोन का स्प्रे करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='tomato')

    # E. ONION / प्याज
    if has_any(q_low, ['onion', 'onions', 'प्याज', 'कांदा', 'pyaj', 'kanda']):
        title = "🧅 प्याज (Onion) — मंडी भाव, थ्रिप्स व भंडारण सुरक्षा"
        md = (
            "**किसान भाई, प्याज की फसल में कंद का आकार, थ्रिप्स नियंत्रण और लंबे भंडारण का पूरा तरीका:**\n\n"
            "💰 **1. मंडी भाव:** लासलगांव व नासिक मंडियों में ₹1,800 – ₹2,600 / क्विंटल।\n"
            "🔬 **2. थ्रिप्स (Thrips):** फिप्रोनिल 5% SC @ 2ml/L या थायमेथोक्सम @ 0.4g/L छिड़कें।\n"
            "🔬 **3. बैंगनी धब्बा (Purple Blotch):** नेटिवो (Tebuconazole + Trifloxystrobin) @ 0.6g/L स्प्रे करें।\n"
            "🧪 **4. कंद बड़ा करने हेतु:** खुदाई से 30 दिन पहले 0:0:50 @ 1kg + चमत्कार (Mepiquat Chloride) @ 2ml/L स्प्रे करें।"
        )
        audio = "प्याज में थ्रिप्स कीट के लिए फिप्रोनिल 2 मिली प्रति लीटर छिड़कें। बैंगनी धब्बे के लिए नेटिवो का स्प्रे करें। कंद बड़ा करने के लिए 0 0 50 पोटाश का छिड़काव करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='onion')

    # F. CHILLI / मिर्च
    if has_any(q_low, ['chilli', 'chili', 'chillies', 'मिर्च', 'mirch', 'mirchi']):
        title = "🌶️ मिर्च (Chilli) — चुर्रा-मुर्रा (Leaf Curl), थ्रिप्स व फलन वृद्धि"
        md = (
            "**किसान भाई, मिर्च की फसल में वायरस, थ्रिप्स और अधिक फलन का अचूक समाधान:**\n\n"
            "🔬 **1. चुर्रा-मुर्रा रोग (Mites & Thrips):** पत्तियां ऊपर मुड़ें तो फिप्रोनिल 5% SC @ 2ml/L; पत्तियां नीचे मुड़ें तो फेनपायरोक्सीमेट 5% EC @ 1.5ml/L छिड़कें।\n"
            "🌸 **2. फूल व फल झड़ने से रोकने हेतु:** प्लानोफिक्स (NAA) @ 4ml प्रति 15 लीटर टंकी स्प्रे करें।\n"
            "🧪 **3. फलन बढ़ाने का खाद फॉर्मूला:** 0:52:34 @ 5g प्रति लीटर पानी में मिलाकर फूल आते समय छिड़कें।"
        )
        audio = "मिर्च में पत्ती मुड़ने पर थ्रिप्स के लिए फिप्रोनिल और माइट्स के लिए फेनपायरोक्सीमेट छिड़कें। फूल झड़ने से रोकने के लिए प्लानोफिक्स 4 मिली प्रति 15 लीटर टंकी में मिलाएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='chilli')

    # G. GARLIC / लहसुन
    if has_any(q_low, ['garlic', 'लहसुन', 'lasun', 'lahsun']):
        title = "🧄 लहसुन (Garlic) — कंद मोटा करने का नुस्खा व मंडी भाव"
        md = (
            "**किसान भाई, लहसुन में कंद का वजन और थ्रिप्स नियंत्रण का राज:**\n\n"
            "💰 **1. मंडी भाव:** मंदसौर व नीमच में ₹9,000 – ₹16,000 / क्विंटल।\n"
            "🧪 **2. कंद मोटा करने का फॉर्मूला:** बुवाई के 80-90 दिन बाद 0:0:50 @ 1kg/एकड़ + चमत्कार @ 250ml/एकड़ छिड़कें। सारा पोषण सीधे कंद में जाएगा।\n"
            "🔬 **3. थ्रिप्स कीट:** प्रोफेनोफॉस + साइपरमेथ्रिन @ 2ml/L स्प्रे करें।"
        )
        audio = "लहसुन में कंद मोटा और वजनदार बनाने के लिए 0 0 50 पोटाश और चमत्कार का स्प्रे करें। थ्रिप्स कीट के लिए प्रोफेनोफॉस छिड़कें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='garlic')

    # H.1 BOVINE MASTITIS / थनैला रोग
    if has_any(q_low, ['थनैला', 'थन', 'mastitis', 'दूध में खून', 'गांठ', 'thanela', 'than']):
        title = "🐄 पशुओं में थनैला रोग (Mastitis) — IVRI आपातकालीन उपचार"
        md = (
            "**किसान भाई, थनैला में एक दिन की देरी भी थन खराब कर सकती है:**\n\n"
            "1. **इंट्रामैमरी ट्यूब:** थन का खराब दूध पूरी तरह खाली करके *Pendistrin-SH* या *Cefenil* ट्यूब चढ़ाएं।\n"
            "2. **एंटीबायोटिक इंजेक्शन (पशु डॉक्टर द्वारा):** *Ceftriaxone + Tazobactam 3.375g* (Intacef Tazo) मांस में 3 दिन लगवाएं।\n"
            "3. **देसी लेप:** 250g एलोवेरा + 50g हल्दी + 15g चूना पीसकर थन पर दिन में 3 बार लगाएं।\n"
            "4. **पशु एम्बुलेंस:** 1962 (टोल फ्री) पर तुरंत संपर्क करें।"
        )
        audio = "थनैला में खराब दूध निकालकर पेंडिस्ट्रिन एस-एच ट्यूब चढ़ाएं और एलोवेरा हल्दी चूने का लेप लगाएं। 1962 पर कॉल करके पशु डॉक्टर को दिखाएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='livestock_mastitis')

    # H.2.1 ANIMAL OFF-FEED / INDIGESTION / जुगाली बंद / चारा नहीं खा रही
    off_feed_triggers = ['चारा नहीं', 'खाना नहीं', 'जुगाली', 'भूख नहीं', 'सुस्त', 'sust', 'chara nahi', 'off feed', 'appetite', 'khana nahi']
    if any(w in q_low for w in off_feed_triggers) and not any(w in q_low for w in ['बुखार', 'bukhar', 'fever']):
        title = "🐄 पशु का चारा न खाना, जुगाली बंद होना व सुस्ती — संपूर्ण पशु चिकित्सा (IVRI)"
        md = (
            "**किसान भाई, गाय या भैंस का चारा छोड़ना और सुस्ती आना सामान्य नहीं है, तुरंत यह जांच व प्राथमिक उपचार करें:**\n\n"
            "🌡️ **1. सबसे पहले बुखार (तापमान) नापें:**\n"
            "  • गाय/भैंस का सामान्य तापमान **101.5°F (38.5°C)** होता है।\n"
            "  • यदि तापमान 103°F से अधिक है -> पशु को बुखार है। तब *Melonex Plus* (15-20ml I/M) लगवाएं।\n\n"
            "🥣 **2. यदि बुखार नहीं है और अपच (Indigestion) है:**\n"
            "  • **हिमालयन बतीसा (Himalayan Batisa):** 50 ग्राम चूर्ण + 50 ग्राम गुड़ मिलाकर सुबह-शाम चटाएं।\n"
            "  • **एनोरेक्सॉन बोलस (Anorexon Bolus):** 2 गोली सुबह और 2 शाम को गुड़ में खिलाएं। यह पेट के रोगाणुओं (Rumen Microbes) को सक्रिय करती है।\n"
            "  • **रुचामाक्स (Ruchamax):** 20 ग्राम पाउडर दिन में दो बार दें।\n\n"
            "🚨 **3. पेट की जांच:** देखें कि पेट बायीं तरफ फूल तो नहीं रहा (अफारा) या गोबर बंध तो नहीं गया। ताजा पानी लगातार रखें।\n"
            "📞 **4. हेल्पलाइन:** यदि 24 घंटे में पशु चारा न खाए तो टोल-फ्री **1962** पर पशु चिकित्सक को बुलाएं।"
        )
        audio = "पशु चारा न खाए तो पहले बुखार जांचें। अगर बुखार नहीं है तो पेट की पाचन शक्ति के लिए 50 ग्राम हिमालयन बतीसा और एनोरेक्सॉन की दो बोलस सुबह-शाम गुड़ में दें। अगर तेज बुखार है तो मेलोनेक्स प्लस लगवाएं और 1962 पर कॉल करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='livestock_fever')

    # H.2.2 ANIMAL FEVER / BUKHAR
    if has_any(q_low, ['बुखार', 'bukhar', 'fever', 'तापमान', 'temperature', 'bimar', 'बीमार']):
        title = "🐄 मवेशी बुखार, सुस्ती व प्राथमिक पशु चिकित्सा (IVRI प्रोटोकॉल)"
        md = (
            "**किसान भाई, मवेशी को तेज बुखार, सुस्ती या तापमान बढ़ने पर तुरंत प्राथमिक उपचार:**\n\n"
            "🌡️ **1. बुखार व दर्द निवारक:** *Melonex Plus* (Meloxicam + Paracetamol) 15-20ml बड़े पशु को गहरे मांस (I/M) में लगवाएं अथवा 1 बोलस सुबह-शाम गुड़ में दें।\n"
            "💊 **2. भूख व सुस्ती दूर करने हेतु:** *Himalayan Batisa* 50g या *Anorexon* बोलस सुबह-शाम गुड़ में मिलाकर दें।\n"
            "💧 **3. प्राथमिक देखभाल:** पशु को छायादार व हवादार जगह पर बांधें, सिर पर ताज़ा ठंडा पानी डालें और इलेक्ट्रोल/ओआरएस का पानी पिलाएं।\n"
            "📞 **4. 24x7 सरकारी पशु एम्बुलेंस:** तत्काल **1962 (टोल फ्री)** पर डायल कर मोबाइल वेटरनरी यूनिट बुलाएं।"
        )
        audio = "पशु के बुखार के लिए मेलोनेक्स प्लस इंजेक्शन 15 से 20 मिली मांस में लगवाएं या बोलस दें, सिर पर ताजा पानी डालें और 1962 पर कॉल करके पशु डॉक्टर को तुरंत दिखाएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='livestock_fever')

    # H.3 ANIMAL BLOAT / AFARA / पेट फूलना
    if has_any(q_low, ['अफारा', 'afara', 'bloat', 'पेट फूलना', 'पेट फूल', 'pet phoolna', 'pet dard']):
        title = "🐄 पशुओं में अफारा (Bloat / गैस) — आपातकालीन जीवनरक्षक उपाय"
        md = (
            "**किसान भाई, अफारा (पेट फूलना) एक आपातकालीन स्थिति है, तुरंत ये कदम उठाएं:**\n\n"
            "🚨 **1. तुरंत पिलाएं:** 100ml तारपीन का तेल (Turpentine Oil) + 500ml मीठा तेल (सरसों का तेल) मिलाकर तुरंत पिलाएं।\n"
            "💊 **2. गैस नाशक दवा:** *Tympanol* या *Bloatosil* 100ml गुनगुने पानी में घोलकर पिलाएं।\n"
            "🌿 **3. देसी नुस्खा:** 50g हींग + 100g अजवाइन + 100g काला नमक पीसकर गुनगुने पानी में दें।\n"
            "📞 **4. हेल्पलाइन:** तुरंत 1962 पर संपर्क करें, पशु को बैठाने न दें, लगातार टहलाएं।"
        )
        audio = "अफारे के लिए 100 मिली तारपीन का तेल और 500 मिली सरसों का तेल मिलाकर तुरंत पिलाएं और पशु को टहलाते रहें।"
        return format_result(q, user_lang, persona_id, persona_name, 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='livestock_bloat')

    # H.4 DAIRY / MILK / NUTRITION / गाय / भैंस / दूध वृद्धि
    if has_any(q_low, ['गाय', 'भैंस', 'पशु', 'dairy', 'cow', 'cows', 'buffalo', 'cattle', 'दूध', 'गोवंश', 'gai', 'gaay', 'bhains', 'bhais', 'doodh', 'milk', 'pashu', 'janwar', 'bakri', 'goat']) and not has_any(q_low, ['थनैला', 'mastitis', 'लंपी', 'lsd', 'बुखार', 'bukhar', 'fever', 'bimar', 'बीमार', 'अफारा', 'bloat']):
        title = "🐄 पशुपालन, गोवंश व दुग्ध उत्पादन (Dairy & Veterinary Guide)"
        md = (
            "**किसान भाई, गोवंश की सेहत, दूध उत्पादन बढ़ाने और बीमारियों से बचाव का IVRI प्रमाणित फॉर्मूला:**\n\n"
            "🥛 **1. दूध और फैट बढ़ाने का तरीका:**\n"
            "  • **बाईपास फैट (Bypass Fat):** 100g प्रतिदिन + **एग्रिमिन फोर्ट (Chelated Mineral Mixture)** 50g प्रतिदिन दाने में मिलाकर दें। दूध में 15-20% वृद्धि और 1 से 1.5 फैट बढ़ेगा।\n"
            "  • **कैल्शियम टॉनिक:** बियाने के बाद 100ml ओरल लिक्विड लगातार 10 दिन दें।\n\n"
            "🚨 **2. आपातकालीन पशु चिकित्सा:**\n"
            "  • थनैला दिखने पर तुरंत पेंडिस्ट्रिन-SH ट्यूब चढ़ाएं और **1962 (टोल फ्री)** पर संपर्क करें।\n"
            "  • पेट फूलने (अफारा) पर 100ml तारपीन तेल + 500ml मीठा तेल (सरसों) पिलाएं।"
        )
        audio = "दूध और फैट बढ़ाने के लिए पशु को मिनरल मिक्सचर 50 ग्राम और बाईपास फैट 100 ग्राम रोजाना दें। थनैला दिखने पर तुरंत पेंडिस्ट्रिन ट्यूब चढ़ाएं और 1962 पर डॉक्टर को बुलाएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'livestock', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='livestock')

    # 4. Wheat (गेहूं / गहू / गव्हावर / गेहूँ / गहूँ / गहूम / Wheat)
    if has_any(q_low, ['गेहूं', 'गेहूँ', 'गहू', 'गव्हावर', 'गव्हात', 'गहूँ', 'गहूम', 'कनक', 'wheat', 'gehu', 'gehun', 'kanak']):
        if has_any(q_low, ['पीला', 'पीलापन', 'पिवळे', 'पिवळेपणा', 'पियरपन', 'पियरका', 'पियर', 'yellow', 'रतुआ', 'तांबेरा', 'सपरो', 'धब्बे', 'peela', 'peelapan', 'rust']):
            title = "🌾 गेहूं का पीला रतुआ एवं पीलापन — विशेषज्ञ वैज्ञानिक उपचार"
            md = (
                "**किसान भाई, गेहूं में पीलेपन और रतुआ (Yellow Rust) की अचूक रोकथाम:**\n\n"
                "1. **पीला रतुआ (Puccinia striiformis):** पत्तियों पर पीले पाउडर की धारियां दिखने पर तुरंत **प्रोपिकोनाज़ोल 25% EC (टिल्ट) @ 1ml प्रति लीटर पानी** (200ml/एकड़) का छिड़काव करें।\n"
                "2. **जिंक की कमी (Zinc Chlorosis):** 500g जिंक सल्फेट 33% + 1kg यूरिया को 100L पानी में मिलाकर स्प्रे करें।\n"
                "3. **नाइट्रोजन की कमी:** पहली/दूसरी सिंचाई बाद 25-30kg यूरिया दें या 4ml नैनो यूरिया प्रति लीटर छिड़कें।\n"
                "4. **देसी उपचार:** 15 दिन पुरानी खट्टी छाछ 50ml/L में 2g हींग मिलाकर छिड़कें।"
            )
            audio = "गेहूं में पीला रतुआ दिखने पर प्रोपिकोनाज़ोल 25% ईसी 1 मिली प्रति लीटर पानी में तुरंत छिड़कें।"
            return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='wheat')
        else:
            title = "🌾 गेहूं फसल संपूर्ण प्रबंधन एवं वैज्ञानिक सलाह"
            md = (
                "**किसान भाई, गेहूं की बंपर पैदावार का संपूर्ण पैकेज:**\n\n"
                "💧 **1. पहली सिंचाई (CRI अवस्था):** बुवाई के 20-22 दिन बाद क्राउन रूट (CRI) अवस्था पर पहली हल्की सिंचाई अवश्य करें। इस समय सिंचाई न करने से 30% तक उपज घट जाती है।\n"
                "🧪 **2. संतुलित खाद डोज:** प्रति एकड़ बुवाई पर DAP 50kg + MOP पोटाश 20kg दें। पहली सिंचाई बाद यूरिया 35kg + जिंक सल्फेट 33% @ 5kg दें।\n"
                "🌿 **3. खरपतवार नियंत्रण:** संकरी पत्ती (गुल्ली डंडा) हेतु क्लोडिनाफॉप 15% WP @ 160g/एकड़ और चौड़ी पत्ती हेतु 2,4-D या मेटसल्फ्यूरॉन का प्रयोग करें।"
            )
            audio = "गेहूं में बुवाई के 21 दिन बाद पहली सिंचाई सीआरआई अवस्था पर करें और 25 किलो यूरिया व जिंक का संतुलित प्रयोग करें।"
            return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='wheat')

    # 5. Cotton Pink Bollworm / कपास / कापूस
    if has_any(q_low, ['कपास', 'कापूस', 'कापसावर', 'गुलाबी सुंडी', 'बोंडअळी', 'bollworm', 'cotton', 'kapas', 'narma']):
        title = "🌿 कपास में गुलाबी सुंडी — पूर्ण नियंत्रण रणनीति"
        md = (
            "**किसान भाई, गुलाबी सुंडी (PBW) से कपास बचाने के ठोस उपाय:**\n\n"
            "1. **फेरोमोन ट्रैप:** प्रति एकड़ 8-10 फेरोमोन ट्रैप (Gossyplure ल्यूर) लगाएं।\n"
            "2. **सटीक छिड़काव:** *एमामेक्टिन बेंजोएट 5% SG @ 0.4g/लीटर पानी* (80-100g/एकड़) या *स्पिनोसैड 45% SC @ 0.3ml/लीटर पानी*।\n"
            "3. **अंडे की अवस्था पर:** प्रोफेनोफॉस 50% EC @ 2ml/लीटर पानी का छिड़काव करें।"
        )
        audio = "कपास में गुलाबी सुंडी के लिए एमामेक्टिन बेंजोएट 0.4 ग्राम प्रति लीटर पानी में मिलाकर स्प्रे करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='cotton')

    # 6. Sugarcane / गन्ना / ऊस
    if has_any(q_low, ['गन्ना', 'गन्ने', 'ऊस', 'ऊसावर', 'sugarcane', 'ईख', 'ganna', 'ganne']):
        title = "🎋 गन्ना (Sugarcane) — लाल सड़न, तना छेदक व बंपर पैदावार गाइड"
        md = (
            "**किसान भाई, गन्ने की फसल में लाल सड़न (Red Rot) और कीटों से सुरक्षा का संपूर्ण समाधान:**\n\n"
            "🚨 **1. लाल सड़न (गन्ने का कैंसर):** तना चीरने पर अंदर लाल रंग और सफेद आड़ी पट्टियां दिखें तो संक्रमित पौधे उखाड़कर नष्ट करें। बुवाई से पहले बीजों को *कार्बेन्डाजिम 50% WP @ 2g/L* पानी में 15 मिनट उपचारित करें।\n"
            "🐛 **2. कंसुआ / तना छेदक:** *कोराजन (Chlorantraniliprole 18.5% SC) @ 150ml प्रति एकड़* (600L पानी) जड़ों के पास ड्रेन्चिंग करें। 15 लीटर टंकी में 4ml डालें।\n"
            "🧪 **3. कल्ले व वजन बढ़ाने का फॉर्मूला:** बुवाई के 60 व 90 दिन पर नैनो यूरिया 4ml/L + 19:19:19 @ 5g/L का स्प्रे करें।"
        )
        audio = "गन्ने में तना छेदक और कंसुआ के लिए कोराजन 150 मिली प्रति एकड़ जड़ों के पास दें। लाल सड़न से बचाव के लिए बीजोपचार कार्बेन्डाजिम से अवश्य करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='sugarcane')

    # 7. Paddy / Rice / धान / भात
    if has_any(q_low, ['धान', 'चावल', 'भात', 'भातावर', 'paddy', 'rice', 'dhan', 'chawal', 'jhona']):
        title = "🌾 धान (Paddy) — झुलसा, तना छेदक व कल्ले बढ़ाने का उपाय"
        md = (
            "**किसान भाई, धान की फसल में रोग रोकथाम और अधिक कल्ले निकालने का अचूक फॉर्मूला:**\n\n"
            "🔬 **1. झुलसा / ब्लास्ट (Blast Disease):** पत्तियों पर नाव के आकार के धब्बे दिखते ही *ट्राइसाइक्लाज़ोल 75% WP @ 0.6g/L* (15 लीटर टंकी में 10 ग्राम) स्प्रे करें।\n"
            "🐛 **2. तना छेदक व पत्ती लपेटक:** *कार्टैप हाइड्रोक्लोराइड 4% G दानेदार @ 8kg प्रति एकड़* बालू में मिलाकर खेत में डालें।\n"
            "🧪 **3. कल्ले (Tillers) बढ़ाने हेतु:** रोपाई के 20-25 दिन बाद 25kg यूरिया + 5kg जिंक सल्फेट 33% प्रति एकड़ दें।"
        )
        audio = "धान में झुलसा रोग के लिए ट्राइसाइक्लाज़ोल 10 ग्राम प्रति 15 लीटर टंकी में छिड़कें और तना छेदक के लिए कार्टैप 8 किलो प्रति एकड़ डालें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='paddy')

    # 8. Mustard / सरसों / मोहरी / तोरी
    if has_any(q_low, ['सरसों', 'सरसो', 'सरिसो', 'मोहरी', 'तोरी', 'mustard', 'माहू', 'चेपा', 'सफेद रतुआ', 'sarso', 'sarson', 'rai']):
        title = "🌼 सरसों (Mustard) — माहू (Aphid) व सफेद रतुआ नियंत्रण"
        md = (
            "**किसान भाई, सरसों में माहू और सफेद रतुआ से तेल व पैदावार बचाने का उपाय:**\n\n"
            "🐛 **1. माहू / चेपा कीट:** *थायमेथोक्सम 25% WG @ 0.3g/L* (15 लीटर टंकी में 5 ग्राम) या *डाइमेथोएट 30% EC @ 1.5ml/L* का छिड़काव करें।\n"
            "🔬 **2. सफेद रतुआ (White Rust):** पत्तियों की निचली सतह पर सफेद फफोले दिखने पर *रिडोमिल गोल्ड (Metalaxyl + Mancozeb) @ 2g/L* स्प्रे करें।\n"
            "🧪 **3. तेल की मात्रा बढ़ाने हेतु:** बेंटोनाइट सल्फर 90% @ 10kg प्रति एकड़ बुवाई या पहली सिंचाई पर दें।"
        )
        audio = "सरसों में माहू कीट के लिए थायमेथोक्सम 5 ग्राम प्रति 15 लीटर टंकी में छिड़कें और सफेद रतुआ के लिए रिडोमिल गोल्ड का स्प्रे करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='mustard')

    # 8.5 Soybean / सोयाबीन (Girdle Beetle, Stem Fly, Yellow Mosaic, Semilooper)
    if has_any(q_low, ['सोयाबीन', 'soybean', 'soyabean', 'soya']):
        title = "🫘 सोयाबीन (Soybean) — चक्र भृंग, पीला मोज़ेक व इल्ली नियंत्रण"
        md = (
            "**किसान भाई, सोयाबीन की फसल में मुख्य कीट व रोग का सटीक वैज्ञानिक समाधान (ICAR-IISR इंदौर):**\n\n"
            "🐛 **1. चक्र भृंग (Girdle Beetle) व तना मक्खी:** पौधे में दो छल्ले दिखने पर तुरंत *कोराजन (Chlorantraniliprole 18.5% SC) @ 6ml/15L टंकी* या *Alika (Thiamethoxam + Lambda) @ 8ml/15L टंकी* स्प्रे करें।\n"
            "🐛 **2. हरी इल्ली / सेमीलूपर:** *एमामेक्टिन बेंजोएट 5% SG @ 8-10g प्रति 15L टंकी* (80-100g/एकड़) छिड़कें।\n"
            "🦠 **3. बैक्टीरियल पस्ट्यूल व झुलसा:** *स्ट्रेप्टोसाइक्लिन 1.5g + कॉपर ऑक्सीक्लोराइड 35g प्रति 15L टंकी* का छिड़काव करें।\n"
            "🌞 **4. पीला मोज़ेक (YMV):** रोगी पौधे उखाड़ें व सफेद मक्खी हेतु *थायमेथोक्सम 25% WG @ 6g/15L टंकी* स्प्रे करें।"
        )
        audio = "सोयाबीन में चक्र भृंग और तना मक्खी के लिए कोराजन 6 मिली तथा हरी इल्ली के लिए एमामेक्टिन बेंजोएट 8 से 10 ग्राम प्रति 15 लीटर टंकी में छिड़कें। बैक्टीरियल रोग दिखने पर स्ट्रेप्टोसाइक्लिन और कॉपर ऑक्सीक्लोराइड मिलाएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='soybean')

    # 8.6 Maize / मक्का & Gram / चना
    if has_any(q_low, ['मक्का', 'मका', 'मकई', 'भुट्टा', 'maize', 'corn', 'makka']):
        title = "🌽 मक्का (Maize) — फॉल आर्मीवर्म, खाद व अधिक पैदावार गाइड"
        md = (
            "**किसान भाई, मक्का में मुख्य समस्या फॉल आर्मीवर्म (FAW) और पोषण प्रबंधन:**\n\n"
            "🐛 **1. फॉल आर्मीवर्म (गोभ की सुंडी):** पोंगली के अंदर *एमामेक्टिन बेंजोएट 5% SG @ 8g* या *स्पिनेटोरम 11.7% SC @ 10ml प्रति 15L टंकी* डालें।\n"
            "🧪 **2. यूरिया व जिंक:** 25-30 दिन पर यूरिया 35kg + जिंक सल्फेट 33% @ 5kg प्रति एकड़ जड़ों के पास दें।"
        )
        audio = "मक्का में फॉल आर्मीवर्म के लिए एमामेक्टिन बेंजोएट 8 ग्राम प्रति 15 लीटर टंकी पोंगली के अंदर स्प्रे करें और 30 दिन पर यूरिया व जिंक डालें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='maize')

    if has_any(q_low, ['चना', 'हरभरा', 'gram', 'chickpea', 'chana']):
        title = "🥣 चना (Chickpea) — उकठा रोग (Wilt) व फली छेदक नियंत्रण"
        md = (
            "**किसान भाई, चने की फसल बचाने के 3 अचूक नियम:**\n\n"
            "🔬 **1. उकठा रोग (Wilt):** पौधे सूखने लगें तो जड़ों के पास *कार्बेन्डाजिम 50% WP @ 2g/L* पानी की ड्रेंचिंग करें (अथवा बुवाई समय ट्राइकोडर्मा 5g/kg बीजोपचार)।\n"
            "🐛 **2. फली छेदक (Pod Borer):** फूल-फली आते समय *एमामेक्टिन बेंजोएट 5% SG @ 8g प्रति 15L टंकी* छिड़कें।"
        )
        audio = "चने में उकठा रोग के लिए कार्बेन्डाजिम 2 ग्राम प्रति लीटर जड़ों में दें और फली छेदक इल्ली के लिए एमामेक्टिन बेंजोएट 8 ग्राम प्रति 15 लीटर टंकी छिड़कें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='chana')

    # 9. General Pests & Insects (कीट, कीड़ा, कीड, अळी, सुंडी)
    if has_any(q_low, ['कीट', 'कीड़ा', 'कीड़े', 'कीड', 'अळी', 'इल्ली', 'सुंडी', 'लट', 'पिल्लू', 'pest', 'pests', 'insect', 'insects', 'keeda', 'kida', 'sundi', 'illi', 'illli', 'caterpillar', 'grub', 'whitefly']):
        title = "🐛 फसलों में कीट, सुंडी व इल्ली नियंत्रण — संपूर्ण मार्गदर्शिका"
        md = (
            "**किसान भाई, फसलों में कीटों और सुंडियों के प्रभावी नियंत्रण का प्रमाणित तरीका:**\n\n"
            "🐛 **1. पत्ती खाने वाली सुंडी व इल्ली:**\n"
            "  • *एमामेक्टिन बेंजोएट 5% SG @ 0.4g प्रति लीटर पानी* (15L टंकी में 8 ग्राम) या *स्पिनोसैड 45% SC @ 0.3ml/L*।\n"
            "🔬 **2. रस चूसक कीट (माहू, सफेद मक्खी, थ्रिप्स):**\n"
            "  • *एसिटामिप्रिड 20% SP @ 0.5g/L* या *थायमेथोक्सम 25% WG @ 0.3g/L* छिड़कें।\n"
            "🪤 **3. जैविक व यांत्रिक नियंत्रण:** खेत में प्रति एकड़ 8-10 पीले और नीले चिपचिपे कार्ड लगाएं तथा 10,000 PPM नीम तेल @ 2ml/L का स्प्रे करें।"
        )
        audio = "फसलों में सुंडी व इल्ली के लिए एमामेक्टिन बेंजोएट 8 ग्राम प्रति 15 लीटर टंकी में स्प्रे करें और रस चूसक कीटों के लिए थायमेथोक्सम का प्रयोग करें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='pest')

    # 10. Leaf Yellowing / Peela / पिवळे / पियरपन / पियरका
    if has_any(q_low, ['peela', 'peelapan', 'yellow', 'yellowing', 'पीला', 'पीलापन', 'पिलापन', 'पिवळे', 'पिवळेपणा', 'पियरपन', 'पियरका']):
        title = "🍂 फसलों में पत्तियों का पीलापन — 4 प्रमुख कारण व वैज्ञानिक उपचार"
        md = (
            "**किसान भाई, पत्तियों में पीलापन आने पर पहले लक्षण पहचानें:**\n\n"
            "1. **नाइट्रोजन की कमी:** नीचे की पुरानी पत्तियां V-आकार में पीली पड़ती हैं -> 25kg यूरिया या नैनो यूरिया 4ml/L स्प्रे करें।\n"
            "2. **जिंक की कमी:** पत्तियों की नसों के बीच पीलापन और भूरे धब्बे -> 500g जिंक सल्फेट 33% + 1kg यूरिया 100L पानी में घोलकर छिड़कें।\n"
            "3. **ज्यादा पानी / जलभराव:** जड़ों में हवा न मिलने से पीलापन -> तुरंत खेत से अतिरिक्त पानी निकालें।\n"
            "4. **फफूंद या रतुआ:** पत्तियों पर पीला पाउडर दिखता है -> प्रोपिकोनाज़ोल 1ml/L पानी में स्प्रे करें।"
        )
        audio = "पत्तियों में पीलापन यदि नाइट्रोजन की कमी से है तो नैनो यूरिया स्प्रे करें और जिंक की कमी में जिंक सल्फेट व यूरिया का घोल छिड़कें।"
        return format_result(q, user_lang, persona_id, persona_name, 'crop_disease', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic if active_topic != 'general' else 'yellowing')

    # 11. Fertilizers & Spray Dosage (खत, खाद, युरिया, यूरिया)
    if has_any(q_low, ['खाद', 'खत', 'उर्वरक', 'fertilizer', 'fertilizers', 'यूरिया', 'युरिया', 'dap', 'npk', 'पोटाश', 'जिंक', 'urea', 'potash', 'zinc', 'boron', 'sulfur', 'sulphur', 'khad', 'urvarak']):
        title = "🧪 संतुलित उर्वरक एवं नैनो यूरिया स्प्रे मार्गदर्शिका"
        md = (
            "**किसान भाई, मिट्टी की उर्वरा शक्ति बनाए रखने और कम खर्च में बंपर पैदावार का संतुलित खाद चार्ट:**\n\n"
            "1. **नैनो यूरिया (Liquid Nano Urea):** पारंपरिक यूरिया के 1 बोरी के बराबर केवल 500ml की बोतल। पहली सिंचाई के बाद 4ml प्रति लीटर पानी (15L टंकी में 60ml) का फोलियर स्प्रे करें। खर्च 50% कम और पैदावार 15% अधिक!\n"
            "2. **दानेदार DAP व पोटाश:** बुवाई के समय बेसल डोज में DAP 50kg + MOP पोटाश 25kg प्रति एकड़ दें। अगर DAP न मिले तो 3 बोरी सिंगल सुपर फॉस्फेट (SSP) + 1 बोरी यूरिया डालें।\n"
            "3. **जिंक सल्फेट:** 33% जिंक 5kg प्रति एकड़ दें, इसे कभी DAP के साथ मिलाकर न डालें।"
        )
        audio = "खेत में नैनो यूरिया का 4 मिली प्रति लीटर पानी में छिड़काव करें। बुवाई के समय डीएपी और पोटाश बेसल डोज में दें और जिंक को हमेशा अलग से डालें।"
        return format_result(q, user_lang, persona_id, persona_name, 'fertilizer', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='fertilizer')

    # 12. Irrigation, Drip & Water Management (ड्रिप, टपक, पानी, सिंचाई)
    if has_any(q_low, ['drip', 'ड्रिप', 'टपक', 'sprinkler', 'फव्वारा', 'फुहारा', 'micro irrigation']):
        if user_lang == 'en':
            title = "💧 Drip Irrigation — How It Works, Benefits, Fertigation & Subsidy"
            md = (
                "**Farmer friend, drip irrigation is one of the smartest upgrades in modern farming:**\n\n"
                "🚿 **1. How it works:** Water and water-soluble fertilizers (like 19:19:19, 0:52:34, Calcium Nitrate) are delivered **drop by drop** directly to each plant's root zone through lateral pipes and drippers.\n\n"
                "📈 **2. Key Benefits:**\n"
                "  • **50–65% Water Savings:** Irrigate twice the acreage with the same water.\n"
                "  • **30–40% Higher Yield:** Uniform moisture and precision fertigation boost root uptake.\n"
                "  • **Fewer Weeds & Diseases:** Dry soil between rows stops weeds and collar rot.\n\n"
                "🏛️ **3. Government Subsidy (PMKSY):** Small and marginal farmers qualify for **55% to 80% government subsidy**."
            )
            audio = "In drip irrigation, water and soluble fertilizers are delivered drop by drop directly to the plant root zone. It saves 50 to 65 percent water, increases crop yield by 30 to 40 percent, and qualifies for 55 to 80 percent government subsidy under PMKSY."
            return format_result(q, user_lang, persona_id, persona_name, 'general', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='drip_irrigation')
        title = "💧 ड्रिप / टपक सिंचाई (Drip Irrigation) — संपूर्ण लाभ, उर्वरक व सब्सिडी गाइड"
        md = (
            "**किसान भाई, ड्रिप (टपक) सिंचाई आधुनिक खेती की सबसे लाभदायक तकनीक है:**\n\n"
            "🚿 **1. यह कैसे काम करती है?** पाइपों और ड्रिपर्स (Emitters) के जरिए पानी और घुलनशील खाद सीधे हर पौधे की जड़ में **बूंद-बूंद** करके पहुंचाई जाती है।\n\n"
            "📈 **2. 4 बड़े वैज्ञानिक फायदे:**\n"
            "  • **50–65% पानी की बचत:** कम पानी में दोगुने रकबे की सिंचाई संभव होती है।\n"
            "  • **30–40% अधिक उपज (Fertigation):** पानी के साथ 19:19:19, 0:52:34 और कैल्शियम नाइट्रेट सीधे जड़ में जाता है।\n"
            "  • **खरपतवार व रोगों में कमी:** बीच की सूखी मिट्टी में घास नहीं उगती और जड़ सड़न रुकती है।\n\n"
            "🏛️ **3. सरकारी सब्सिडी (PMKSY):** छोटे व सीमांत किसानों को ड्रिप सिस्टम लगवाने पर **55% से 80% तक सरकारी अनुदान** मिलता है।"
        )
        audio = "ड्रिप यानी टपक सिंचाई में पानी और घुलनशील खाद बूंद-बूंद करके सीधे पौधे की जड़ में दिए जाते हैं। इससे 50 से 65 प्रतिशत पानी बचता है, उपज 30 से 40 प्रतिशत बढ़ती है और सरकार से 55 से 80 प्रतिशत तक सब्सिडी भी मिलती है।"
        return format_result(q, user_lang, persona_id, persona_name, 'general', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='drip_irrigation')

    if has_any(q_low, ['paani', 'pani', 'sinchai', 'irrigation', 'water', 'पानी', 'सिंचाई']):
        title = "💧 फसल सिंचाई एवं जल प्रबंधन — क्रांतिक अवस्थाएं (Critical Stages)"
        md = (
            "**किसान भाई, सही समय पर सिंचाई करने से फसल का उत्पादन 25% तक बढ़ता है:**\n\n"
            "🌾 **1. गेहूं:** सबसे मुख्य सिंचाई बुवाई के 20-22 दिन बाद CRI (शिखर जड़) अवस्था पर अवश्य करें। इसके बाद कल्ले निकलते और दाना भरते समय हल्की सिंचाई करें।\n"
            "🥔 **2. आलू व सब्जियां:** आलू में कंद बनने (35-40 दिन) पर नमी बनाए रखें। खुदाई से 10-12 दिन पहले पानी पूरी तरह बंद कर दें।\n"
            "☀️ **3. सिंचाई का नियम:** हमेशा सुबह या शाम के समय ही सिंचाई करें ताकि जड़ों में तापमान संतुलन बना रहे। तेज हवा चलने पर सिंचाई न करें वरना फसल गिर सकती है।"
        )
        audio = "गेहूं में पहली सिंचाई बुवाई के 21 दिन बाद क्राउन रूट अवस्था पर करें। शाम के समय हल्की सिंचाई करें ताकि फसल में नमी बनी रहे।"
        return format_result(q, user_lang, persona_id, persona_name, 'general', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='irrigation')

    # 13. PM Kisan & Government Schemes (PM-Kisan, KCC, Bima, Subsidy)
    if has_any(q_low, ['pm kisan', 'pmkisan', 'kcc', 'kisan credit card', 'bima', 'pmfby', 'subsidy', 'योजना', 'किस्त', 'बीमा', 'सब्सिडी', 'क्रेडिट कार्ड']):
        title = "🏛️ PM-किसान, किसान क्रेडिट कार्ड (KCC) व फसल बीमा गाइड"
        md = (
            "**किसान भाई, सरकारी योजनाओं का सीधा लाभ प्राप्त करने के नियम:**\n\n"
            "1. **PM-किसान सम्मान निधि (₹6,000/वर्ष):** किस्त के लिए pmkisan.gov.in पर e-KYC पूरी करें और बैंक खाते में NPCI आधार डीबीटी लिंक कराएं।\n"
            "2. **किसान क्रेडिट कार्ड (KCC):** मात्र 4% रियायती ब्याज दर पर ₹3 लाख तक का फसली ऋण मिलता है। खतौनी व आधार लेकर नजदीकी बैंक शाखा में आवेदन करें।\n"
            "3. **PM फसल बीमा योजना:** ओलावृष्टि या बाढ़ से नुकसान होने पर **72 घंटे के भीतर** टोल-फ्री नंबर **14447** पर सूचना देना अनिवार्य है।"
        )
        audio = "पीएम किसान सम्मान निधि की किस्त के लिए आधार ई-केवाईसी अनिवार्य है और फसल नुकसान होने पर 72 घंटे के भीतर 14447 पर बीमा क्लेम दर्ज कराएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'schemes', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='schemes')

    # 14. Soil Health & Testing (मिट्टी, खेत की तैयारी, soil)
    if has_any(q_low, ['मिट्टी', 'खेत', 'जुताई', 'soil', 'mitti', 'khet', 'testing']):
        title = "🧪 मृदा स्वास्थ्य, खेत की तैयारी एवं गोबर खाद — संपूर्ण गाइड"
        md = (
            "**किसान भाई, स्वस्थ मिट्टी ही बंपर फसल की नींव है:**\n\n"
            "🌱 **1. मृदा स्वास्थ्य परीक्षण:** हर 2 वर्ष में एक बार मृदा स्वास्थ्य कार्ड (Soil Health Card) अवश्य बनवाएं। इससे अनावश्यक खाद का खर्च 30% बचता है।\n"
            "🚜 **2. खेत की तैयारी:** गर्मियों में गहरी जुताई करें जिससे धूप से कीटों के अंडे व खरपतवार के बीज नष्ट हो जाएं।\n"
            "🌿 **3. जैविक सुधार:** प्रति एकड़ 4-5 ट्रॉली अच्छी तरह सड़ी हुई गोबर की खाद में 2kg ट्राइकोडर्मा मिलाकर आखिरी जुताई पर मिलाएं।"
        )
        audio = "खेत की तैयारी में सड़ी गोबर खाद के साथ ट्राइकोडर्मा मिलाकर डालें और हर दो साल में मिट्टी की जांच अवश्य करवाएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'general', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='soil')

    # 15. Real-Life Weather & Spray Timing ("मौसम", "बारिश", "आंधी", "धूप", "weather", "rain")
    if has_any(q_low, ['मौसम', 'weather', 'बारिश', 'धूप', 'आंधी', 'rain', 'barish', 'mausam']):
        title = "🌤️ मौसम सलाह एवं छिड़काव का सही समय (Weather & Spray Timing)"
        md = (
            "**किसान भाई, मौसम और छिड़काव का सबसे पक्का वैज्ञानिक नियम:**\n\n"
            "☀️ **1. छिड़काव का समय:** हमेशा **सुबह 10 बजे से पहले** (ओस सूखने के तुरंत बाद) या **शाम 4 बजे के बाद** जब धूप मद्धिम हो जाए। दोपहर में कभी दवा न छिड़कें, वरना पत्तियां झुलस जाएंगी और दवा वाष्पित हो जाएगी।\n\n"
            "🌧️ **2. बारिश व हवा का नियम:** तेज़ हवा (15 km/h से अधिक) में दवा उड़ जाती है। अगर अगले 24 घंटे में बारिश का अनुमान हो तो छिड़काव टाल दें, अथवा दवा में **5ml सिलिकॉन चिपको (Spreader)** प्रति 15L टंकी अवश्य मिलाएं।\n\n"
            "💧 **3. सिंचाई सलाह:** शाम के समय ही हल्की सिंचाई करें ताकि जड़ों में हवा का संचार बना रहे।"
        )
        audio = "छिड़काव हमेशा सुबह 10 बजे से पहले या शाम 4 बजे के बाद करें। तेज़ धूप या आंधी में कभी स्प्रे न करें और दवा में सिलिकॉन चिपको ज़रूर मिलाएं।"
        return format_result(q, user_lang, persona_id, persona_name, 'weather', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='weather')

    # 16. Identity Inquiries ("आप कौन हो", "who are you", "तुम कौन", "तुम्हारा नाम", "आपका नाम", "परिचय", "naam", "name")
    if has_any(q_low, ['आप कौन', 'who are you', 'तुम कौन', 'तुम्हारा नाम', 'आपका नाम', 'परिचय', 'क्या कर सकते', 'who r u', 'naam kya', 'name']):
        is_m = persona_id != 'shanti_didi'
        title = f"👨‍🦳 {persona_name} — 56-वर्षीय अनुभवी मास्टर कृषक" if is_m else f"👩‍🌾 {persona_name} — कृषि सखी व वैज्ञानिक सलाहकार"
        if is_m:
            md = (
                "**राम-राम भाई साहब! मैं दयाल जी हूँ, आपका 56-वर्षीय अनुभवी किसान साथी व कृषि वैज्ञानिक सलाहकार।**\n\n"
                "मैंने अपनी पूरी ज़िंदगी खेतों में मिट्टी और फसलों के साथ बिताई है। फसल रोग, खाद का सही नाप, 15 लीटर स्प्रे टंकी का हिसाब, जैविक नुस्खे, पशुपालन और मंडी भाव—खेती से जुड़ी कोई भी बात आप मुझसे बेझिझक पूछ सकते हैं!\n\n"
                "बताइए, आज आपके खेत में किस फसल की देखभाल करनी है?"
            )
            audio = "राम-राम भाई साहब! मैं दयाल जी हूँ, आपका 56 वर्षीय अनुभवी किसान साथी। फसल, खाद, दवा, 15 लीटर टंकी नाप या मंडी भाव के बारे में कुछ भी पूछें।"
        else:
            md = (
                "**नमस्ते किसान भाई! मैं शांति दीदी हूँ, आपकी कृषि सखी एवं वैज्ञानिक सलाहकार।**\n\n"
                "फसल सुरक्षा, जैविक खेती, पशु स्वास्थ्य और सरकारी योजनाओं में किसानों की सहायता करना ही मेरा मिशन है। बताइए आज आपकी खेती या मवेशी से जुड़ी क्या समस्या है?"
            )
            audio = "नमस्ते किसान भाई! मैं शांति दीदी हूँ, आपकी कृषि सखी व सलाहकार। किसी भी फसल, बीमारी, 15 लीटर टंकी नाप या मंडी भाव के बारे में पूछें।"
        return format_result(q, user_lang, persona_id, persona_name, 'conversational', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='conversational')

    # 17. Real-Life Well-Being & Casual Health Inquiries ("कैसे हो", "क्या हाल है", "how are you", "kaise ho", "kya haal")
    if has_any(q_low, ['कैसे हो', 'कैसी हो', 'क्या हाल', 'सब ठीक', 'how are you', 'kaise ho', 'kya haal', 'सब कुशल', 'हाल चाल', 'तबीयत कैसी', 'how r u']):
        is_m = persona_id != 'shanti_didi'
        title = f"🤝 हाल-चाल व कुशल-क्षेम — {persona_name}"
        if is_m:
            md = (
                "**अरे भाई साहब, मैं बिल्कुल ठीक और तंदुरुस्त हूँ! बस आप सभी किसान भाइयों की सेवा में हाज़िर हूँ।**\n\n"
                "आप बताइए, आपके घर-परिवार में सब कैसे हैं और खेतों में फसल कैसी चल रही है? इस समय मौसम का मिज़ाज कैसा है आपके इलाके में?\n\n"
                "खेत में या गोवंश में कोई परेशानी तो नहीं आ रही? बेझिझक बताइए, हम सब मिलकर समाधान करेंगे!"
            )
            audio = "अरे भाई साहब, मैं बिल्कुल ठीक और तंदुरुस्त हूँ! बस आपके खेतों की सेवा में हाज़िर हूँ। आप बताइए, घर-परिवार और फसल सब ठीक-ठाक है?"
        else:
            md = (
                "**मैं एकदम बढ़िया और स्वस्थ हूँ भाई! आपकी दुआ और ईश्वर की कृपा है।**\n\n"
                "आप बताइए, घर में सब कैसे हैं और खेतों में फसल कैसी लहलहा रही है? आज किस चीज़ में सहायता चाहिए आपको?"
            )
            audio = "मैं एकदम बढ़िया और स्वस्थ हूँ भाई! आप बताइए, घर-परिवार में सब ठीक हैं और फसल कैसी चल रही है?"
        return format_result(q, user_lang, persona_id, persona_name, 'conversational', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='conversational')

    # 18. Friendly Daily Chit-Chat ("खाना खाया", "भोजन किया", "क्या कर रहे हो", "kya kar rahe", "kahan ho")
    if has_any(q_low, ['खाना खाया', 'भोजन किया', 'क्या कर रहे', 'kya kar rahe', 'कहाँ हो', 'kahan ho', 'फ्री हो', 'चाय पी', 'पानी पिया']):
        is_m = persona_id != 'shanti_didi'
        title = f"🌾 दिनचर्या व आत्मीय बातचीत — {persona_name}"
        if is_m:
            md = (
                "**हाँ भाई साहब, समय से भोजन-पानी हो गया! बस अभी आप जैसे किसान भाइयों के साथ बैठकर खेतों की बात कर रहा हूँ।**\n\n"
                "आपने समय पर भोजन किया कि नहीं? कड़ी धूप में लगातार काम मत कीजिएगा, बीच-बीच में छांव में आराम और पानी पीते रहिए। सेहत रहेगी तभी तो खेती फलेगी!"
            )
            audio = "हाँ भाई साहब, सब भोजन हो गया! आपने समय पर खाना खाया ना? धूप में ज़्यादा मेहनत मत कीजिएगा, सेहत का पूरा ध्यान रखिए।"
        else:
            md = (
                "**हाँ भाई, सब समय से हो गया! बस अभी खेतों और फसलों की नई रिपोर्ट देख रही थी।**\n\n"
                "आपने भोजन कर लिया ना? खेत के काम के साथ-साथ सेहत का ख्याल रखना भी बहुत ज़रूरी है!"
            )
            audio = "हाँ भाई, भोजन हो गया! आप बताइए, आपने समय पर खाना खाया कि नहीं? सेहत का पूरा ध्यान रखिएगा।"
        return format_result(q, user_lang, persona_id, persona_name, 'conversational', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='conversational')

    # 19. Gratitude & Appreciation ("धन्यवाद", "शुक्रिया", "thank you", "thanks")
    if has_any(q_low, ['धन्यवाद', 'शुक्रिया', 'बहुत बढ़िया', 'थैंक यू', 'thank you', 'thanks', 'मजा आ गया', 'शानदार', 'बहुत अच्छा लगा', 'बहुत खूब', 'shukriya', 'dhanyawad']):
        is_m = persona_id != 'shanti_didi'
        title = f"🙏 बहुत-बहुत धन्यवाद — {persona_name}"
        if is_m:
            md = (
                "**अरे भाई साहब, धन्यवाद की क्या बात है! हम तो आपके परिवार जैसे हैं।**\n\n"
                "किसान साथी खुशहाल रहेगा तो पूरा देश तरक्की करेगा। बस अपनी मेहनत जारी रखिए और फसलों की समय पर निगरानी करते रहिए। जब भी कोई नई बात पूछनी हो या कोई लक्षण दिखे, मुझे तुरंत याद कीजिएगा। राम-राम!"
            )
            audio = "अरे भाई साहब, धन्यवाद की क्या बात है! हम तो आपके परिवार जैसे हैं। जब भी कोई ज़रूरत हो, बेझिझक पूछिएगा। राम-राम!"
        else:
            md = (
                "**अरे शुक्रिया की कोई ज़रूरत नहीं भाई! यह तो हमारा फर्ज़ है।**\n\n"
                "बस अपनी फसलों की मन लगाकर देखभाल कीजिए। कोई भी कीट या बीमारी दिखे तो समय रहते बताइएगा। सदा खुश रहिए!"
            )
            audio = "अरे धन्यवाद की कोई ज़रूरत नहीं भाई! यह तो हमारा कर्तव्य है। बस मन लगाकर खेती कीजिए, जब भी ज़रूरत हो मैं हमेशा साथ हूँ।"
        return format_result(q, user_lang, persona_id, persona_name, 'conversational', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='conversational')

    # 20. Authentic Friendly Greetings (ONLY triggers on pure word boundary, NO collision with 'chahiye', 'rahi', 'nahi', etc.)
    if has_any(q_low, ['नमस्ते', 'नमस्कार', 'राम-राम', 'राम राम', 'प्रणाम', 'हेलो', 'hello', 'hi', 'hey', 'शुभ प्रभात', 'गुड मॉर्निंग', 'good morning', 'जय जवान', 'namaste', 'namaskar', 'pranam', 'ram ram']):
        is_m = persona_id != 'shanti_didi'
        title = f"🤝 {'राम-राम किसान भाई' if is_m else 'नमस्ते किसान भाई'} — {persona_name}"
        if is_m:
            md = (
                "**राम-राम भाई साहब! खुश रहो!**\n\n"
                "कहिए, आज आपकी फसल और खेत का क्या हाल-चाल है? सब कुशल-मंगल है ना?\n\n"
                "आज किस विषय पर बात करनी है—फसल में रोग की रोकथाम, 15 लीटर टंकी का सही नाप, नैनो यूरिया, मंडी का ताजा भाव या पशुओं की देखभाल? जो भी पूछना हो, बेझिझक कहिए!"
            )
            audio = "राम-राम भाई साहब! कहिए आज आपकी फसल और खेत का क्या हाल-चाल है? सब कुशल-मंगल है ना? बताइए आज किस चीज़ में सहायता चाहिए?"
        else:
            md = (
                "**नमस्ते किसान भाई! खुशहाल रहिए!**\n\n"
                "बताइए, आज आपके खेतों और घर में सब कैसा चल रहा है?\n\n"
                "फसलों की सेहत, जैविक खाद, दवा का सही छिड़काव या दुधारू पशुओं के स्वास्थ्य के बारे में जो भी संशय हो, खुलकर पूछिए!"
            )
            audio = "नमस्ते किसान भाई! बताइए आज आपके खेत और घर-परिवार में सब ठीक-ठाक है ना? आज कौन सी फसल या खाद के बारे में बात करनी है?"
        return format_result(q, user_lang, persona_id, persona_name, 'conversational', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='conversational')

    # 21. General Mandi overview fallback
    if is_mandi_query:
        title = "📈 प्रमुख फसलों के आज के मंडी भाव व MSP (2024–26)"
        md = (
            "**किसान भाई, आज की प्रमुख फसलों के औसत मंडी मॉडल भाव व सरकारी MSP:**\n\n"
            "1. **गेहूं:** MSP ₹2,425 • इंदौर ₹2,780 / खन्ना ₹2,520 प्रति क्विंटल\n"
            "2. **सरसों:** MSP ₹5,950 • अलवर ₹6,120 / भरतपुर ₹6,080 प्रति क्विंटल\n"
            "3. **आलू / प्याज / टमाटर:** आलू ₹1,450 • प्याज ₹3,950 • टमाटर ₹2,100 प्रति क्विंटल\n"
            "4. **चना / सोयाबीन / मक्का:** चना ₹7,180 • सोयाबीन ₹4,960 • मक्का ₹2,380 प्रति क्विंटल\n"
            "5. **कपास / धान:** कपास ₹7,450 • बासमती धान ₹4,150 प्रति क्विंटल\n\n"
            "किसी भी फसल (जैसे लहसुन, जीरा, हल्दी, मूंगफली, केला, दूध, गन्ना) का नाम बोलकर या लिखकर ताजा भाव पूछें।"
        )
        audio = "किसान भाई, आज प्रमुख मंडियों में गेहूं 2780, सरसों 6120, चना 7180, आलू 1450 और प्याज 3950 रुपये प्रति क्विंटल चल रहा है। किसी विशिष्ट फसल का नाम बताएं तो सटीक भाव बताऊं।"
        return format_result(q, user_lang, persona_id, persona_name, 'mandi', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic='mandi')

    # 21.5 Universal Pathology Search Fallback
    universal_res = search_universal_disease(q)
    if universal_res:
        return format_disease_solution(q, universal_res, user_lang, persona_id, persona_name, is_multi_turn, spoken_texts, has_bargein)

    # 21.6 Autonomous Clinical Pathology Synthesis for any unlisted pest/disease/livestock syndrome
    if any(w in q_low for w in ['disease', 'syndrome', 'infection', 'rot', 'blight', 'wilt', 'fungus', 'fungal', 'virus', 'viral', 'रोग', 'बीमारी', 'सड़न', 'फफूंद', 'कीट', 'विषाणु']):
        gen_dis = universal_pathology_engine._generate_autonomous_pathology(q, user_lang)
        return format_disease_solution(q, gen_dis, user_lang, persona_id, persona_name, is_multi_turn, spoken_texts, has_bargein)

    # 21.8 Live Online Real-Time Knowledge Synthesis (Wikipedia + Wikidata + DuckDuckGo)
    meaningful_words = [w for w in re.split(r'\s+', q_low.strip()) if len(w) > 1]
    if len(meaningful_words) >= 2 or len(q.strip()) >= 6:
        online_hit = online_knowledge.fetch_online_knowledge(q, lang=user_lang)
        if online_hit:
            src_title = online_hit['topic_title']
            title = f"🌐 {src_title} — सटीक ऑनलाइन जानकारी ({persona_name})"
            md = (
                f"**{'हाँ किसान भाई,' if user_lang in ('hi', 'bho', 'mai') else ('हो शेतकरी दादा,' if user_lang == 'mr' else 'Here is the verified online answer, farmer friend:')}**\n\n"
                f"{online_hit['summary']}\n\n"
                f"📌 *लाइव ऑनलाइन संदर्भ (Wikipedia / Wikidata)* — यदि आप इसके कृषि उपयोग, खेती या किसी रोग-दवा के बारे में विस्तार से जानना चाहते हैं तो बताएं।"
            )
            audio = online_hit['audio_summary']
            res = format_result(q, user_lang, persona_id, persona_name, 'online_knowledge', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=src_title[:40])
            res['source'] = 'live_online_knowledge'
            res['topic'] = src_title[:40]
            res['satisfaction_status'] = 'in_progress'
            res['is_barge_in_ack'] = has_bargein
            return res

    # 22. Proactive Comprehensive Agricultural Response (Varied by turn + native language)
    is_m = persona_id != 'shanti_didi'
    title = f"🌱 {persona_name} — किसान साथी का आत्मीय परामर्श"
    turn_idx = max(turns_count, len(spoken_texts))
    if user_lang == 'mr':
        mr_auds = [
            f"नमस्कार शेतकरी दादा, {'मी दयाल जी बोलतोय' if is_m else 'मी शांती दीदी बोलतेय'}. कृपया तुमच्या पिकाचे नाव आणि कोणती लक्षणे दिसत आहेत ते सांगा, मी १५ लिटर पंपासाठी अचूक उपाय देतो.",
            "हो शेतकरी मित्र, मी ऐकत आहे. गहू, बटाटा, कांदा, ऊस किंवा जनावरांबद्दल नेमकी समस्या सांगा म्हणजे लगेच औषधाचे प्रमाण सांगता येईल."
        ]
        audio = mr_auds[turn_idx % len(mr_auds)]
        md = f"**{audio}**\n\n• पिकाचे नाव (गहू, बटाटा, कांदा, सोयाबीन किंवा गाय-म्हैस)\n• पाने पिवळी पडणे, तांबेरा, कीड किंवा करपा लक्षणे सांगा."
        res = format_result(q, user_lang, persona_id, persona_name, 'general', f"🌱 {persona_name} — कृषी सल्ला", md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
        res['topic'] = active_topic
        res['satisfaction_status'] = 'in_progress'
        return res
    elif user_lang == 'bho':
        bho_auds = [
            f"हँ किसान भइया, {'हम दयाल जी बोलत बानी' if is_m else 'हम शांति दीदी बोलत बानी'}। रउआ अपना फसल भा पशु के नाम आ मुख्य लक्षण बताईं, हम अभी 15 लीटर टंकी के सही नाप आ पक्की दवाई बतावत बानी।",
            "रउआ बेझिझक बोलीं भइया, गहूँ, आलू, सरसो भा गाय-भइस में का दिक्कत बा? हम तुरंत सटीक इलाज देत बानी।"
        ]
        audio = bho_auds[turn_idx % len(bho_auds)]
        md = f"**{audio}**\n\n• फसल भा पशु के नाम आ मुख्य लक्षण बताईं, हम 15 लीटर टंकी नाप के साथ पक्की दवाई देब।"
        res = format_result(q, user_lang, persona_id, persona_name, 'general', f"🌱 {persona_name} — भोजपुरी कृषी सलाह", md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
        res['topic'] = active_topic
        res['satisfaction_status'] = 'in_progress'
        return res
    elif user_lang == 'mai':
        mai_auds = [
            f"हँ किसान भाई, {'हम दयाल जी बाजि रहल छी' if is_m else 'हम शांति दीदी बाजि रहल छी'}। अहाँ अपन फसल वा पशु केर नाम आ मुख्य लक्षण कहू, हम तुरंत 15 लीटर टंकी केर सही नाप ओ दवाई कहि रहल छी।",
            "अहाँ निश्चिंत भऽ कऽ कहू भाई, गहूम, आलू, धान वा मवेसी मे की समस्या अछि? हम तुरंत सटीक उपाय देब।"
        ]
        audio = mai_auds[turn_idx % len(mai_auds)]
        md = f"**{audio}**\n\n• फसल वा पशु केर नाम आ देखाइ बला लक्षण कहू, हम 15 लीटर टंकी नाप सहित सटीक समाधान देब।"
        res = format_result(q, user_lang, persona_id, persona_name, 'general', f"🌱 {persona_name} — मैथिली कृषि परामर्श", md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
        res['topic'] = active_topic
        res['satisfaction_status'] = 'in_progress'
        return res

    if is_m:
        male_general_audio = [
            "भाई साहब, मैं आपकी बात समझ रहा हूँ। थोड़ा और स्पष्ट बताइए कि कौन सी फसल या मवेशी में क्या लक्षण दिख रहे हैं, ताकि मैं आपको 15 लीटर टंकी का सही नाप और पक्की दवा बता सकूँ।",
            "जी किसान भाई, मैं ध्यान से सुन रहा हूँ। बस फसल या पशु का नाम और मुख्य समस्या बता दीजिए, जैसे पत्तियां पीली होना, कीट लगना या मंडी का ताजा भाव, मैं तुरंत सटीक इलाज बताता हूँ।",
            "हाँ भाई, आपकी आवाज़ या सवाल थोड़ा अधूरा रहा—कृपया बेझिझक एक वाक्य में बताएं कि खेत में किस फसल या गाय-भैंस में क्या दिक्कत आ रही है?"
        ]
        audio = male_general_audio[turn_idx % len(male_general_audio)]
        md_variants = [
            (
                f"**राम-राम भाई साहब! मैं दयाल जी हूँ, आपका किसान साथी।**\n\n"
                "मैं आपकी बात को पूरी गंभीरता से समझ रहा हूँ। खेती और मवेशियों में हर बीमारी या समस्या का सटीक समाधान उसके विशिष्ट लक्षण पर निर्भर करता है।\n\n"
                "आप मुझे बेझिझक खुलकर बताइए:\n"
                "• **आपकी कौन सी फसल या पशु है?** (उदा: गेहूं, सरसों, धान, आलू, टमाटर, मिर्च, लहसुन, या गाय-भैंस)\n"
                "• **खेत या जानवर पर क्या खास लक्षण दिख रहे हैं?** (उदा: पत्तियां पीली पड़ना, ऊपर से सूखना, कल्ले कम फूटना, कीड़े/सुंडी, फूल झड़ना, या पशु का चारा न खाना)\n\n"
                "जैसे ही आप बताएंगे, मैं आपको **15 लीटर स्प्रे टंकी का सही नाप, सटीक दवा और कम खर्च वाला देसी इलाज** तुरंत दूंगा।"
            ),
            "**जी किसान भाई, मैं ध्यान से आपकी बात सुन रहा हूँ।**\n\nबस अपनी **फसल या पशु का नाम** और **मुख्य लक्षण** (जैसे पीलापन, धब्बे, कीट, या मंडी भाव) बताइए ताकि मैं तुरंत सटीक उपचार दे सकूँ।",
            "**हाँ भाई, कृपया थोड़ा स्पष्ट एक वाक्य बताएं।**\n\nखेत में कौन सी फसल लगी है या गोवंश में क्या दिक्कत दिख रही है? मैं तुरंत 15 लीटर टंकी नाप व देसी विकल्प बताता हूँ।"
        ]
        md = md_variants[turn_idx % len(md_variants)]
    else:
        female_general_audio = [
            "नमस्ते किसान भाई, मैं आपकी बात समझ रही हूँ। अपनी फसल या पशु का नाम और दिखने वाले लक्षण बताइए, ताकि मैं आपको सही दवा और 15 लीटर टंकी का सटीक नाप समझा सकूँ।",
            "जी भाई, मैं ध्यान से सुन रही हूँ। कृपया बस बता दीजिए कि किस फसल, सब्जी या गाय-भैंस के बारे में पूछना चाहते हैं, मैं तुरंत आसान व कम खर्च वाला उपाय बताती हूँ।",
            "हाँ भाई, कृपया थोड़ा साफ शब्दों में अपनी फसल या पशु की परेशानी बताएं—जैसे पत्तियों के धब्बे, कीट या दूध घटने की समस्या—मैं तुरंत पूरा समाधान दूँगी।"
        ]
        audio = female_general_audio[turn_idx % len(female_general_audio)]
        md_variants_f = [
            (
                f"**नमस्ते किसान भाई! मैं शांति दीदी हूँ, आपकी कृषि सखी।**\n\n"
                "मैं आपकी चिंता समझ रही हूँ। सही सलाह के लिए कृपया मुझे थोड़ा सा ब्योरा दीजिए:\n\n"
                "• **किस फसल या गोवंश की बात है?** (गेहूं, आलू, सरसों, सब्जी या दुधारू गाय-भैंस)\n"
                "• **क्या लक्षण दिखाई दे रहे हैं?**\n\n"
                "मैं आपको तुरंत सबसे सटीक दवा, 15 लीटर टंकी नाप और जैविक उपाय बता दूंगी।"
            ),
            "**जी भाई, मैं ध्यान से सुन रही हूँ।**\n\nकृपया अपनी **फसल, सब्जी या दुधारू पशु** से जुड़ी परेशानी बताएं ताकि मैं सही दवा और जैविक उपाय बता सकूँ।",
            "**हाँ भाई, कृपया थोड़ा स्पष्ट बताइए।**\n\nकिस फसल में कौन से लक्षण दिख रहे हैं या मवेशी को क्या तकलीफ है? मैं तुरंत सटीक मार्गदर्शन दूँगी।"
        ]
        md = md_variants_f[turn_idx % len(md_variants_f)]
    res = format_result(q, user_lang, persona_id, persona_name, 'general', title, md, audio, is_multi_turn=is_multi_turn, previous_spoken_texts=spoken_texts, active_topic=active_topic)
    res['topic'] = active_topic
    res['satisfaction_status'] = 'in_progress'
    return res

def format_result(query, lang, persona_id, persona_name, cat, title, md, audio, is_multi_turn=False, previous_spoken_texts=None, active_topic='general'):
    if cat not in ('satisfaction_confirmed', 'interruption_ack', 'emotional_repair', 'emotional_grief', 'general'):
        farmer_words = extract_farmer_echo_phrase(query)
        is_male = persona_id != 'shanti_didi'
        ref_prefix = build_human_reflection_prefix(farmer_words, is_male, is_multi_turn=is_multi_turn)
        if ref_prefix and not any(audio.startswith(g) for g in ['हाँ', 'अरे', 'जी', 'राम-राम', 'नमस्ते', 'बहुत बढ़िया', 'ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ']):
            audio = ref_prefix + audio

    # If multi-turn conversation: eliminate any repeated greetings from markdown and audio
    if is_multi_turn:
        # Strip greeting from audio
        audio = re.sub(r'^(राम-राम|नमस्ते|किसान भाई|प्रिय किसान)[^!।]*[!।]\s*', '', audio).strip()
        audio = re.sub(r'^(हाँ\s+भाई[,\s]+){2,}', 'हाँ भाई, ', audio).strip()

        # Strip greeting from markdown
        md = re.sub(r'^\*\*(राम-राम|नमस्ते|प्रिय किसान|किसान भाई, मैं [^*]+)\*\*\n\n', '', md).strip()
        title = re.sub(r'^(🤝\s*(राम-राम|नमस्ते)[^—]+—\s*)', '', title).strip()

    # Deduplicate against previously spoken sentences in this session
    if previous_spoken_texts:
        raw_audio = audio
        audio = deduplicate_sentences(audio, previous_spoken_texts, active_topic, lang=lang)
        if audio != raw_audio:
            raw_words = set(w for w in re.split(r'\s+', raw_audio.lower()) if len(w) > 2)
            new_words = set(w for w in re.split(r'\s+', audio.lower()) if len(w) > 2)
            if raw_words and (len(raw_words & new_words) / len(raw_words)) < 0.30:
                if lang == 'en':
                    md = f"**{audio}**\n\n🌿 *Additional field tip — feel free to ask for per-acre doses, organic alternatives, or switch languages anytime.*"
                else:
                    md = f"**{audio}**\n\n🌿 *अगली व्यावहारिक सलाह — यदि आप दवा की सही खुराक, देसी जैविक विकल्प या छिड़काव का समय जानना चाहते हैं तो बताएं।*"

    clean_audio = re.sub(r'^(राम-राम|नमस्ते|किसान भाई)[^!।]*[!।]\s*', '', audio).strip()
    is_m_voice = persona_id != 'shanti_didi'

    if lang == 'en':
        if cat == 'online_knowledge' and not re.search(r'[\u0900-\u097F]', audio):
            en_title = re.sub(r'[\u0900-\u097F]+', '', title).replace('—', '-').replace('()', '').strip(' -') or 'Live Online Answer'
            en_md = re.sub(r'\*\*हाँ किसान भाई,\*\*', '**Farmer friend, here is the verified answer:**', md)
            en_md = re.sub(r'📌 \*लाइव ऑनलाइन संदर्भ.*$', '📌 *Verified Live Online Source (Wikipedia / Wikidata)* — Ask me anything else about crops, mandi rates, or plant diseases anytime.', en_md, flags=re.M)
            return {
                'status': 'success',
                'query': query,
                'detected_lang': lang,
                'persona_id': persona_id,
                'persona_name': persona_name,
                'category': cat,
                'topic': active_topic,
                'satisfaction_status': 'in_progress',
                'title': en_title,
                'solution_markdown': en_md,
                'audio_text': audio,
                'audio_url': f"/api/tts?text={audio}&gender={'female' if persona_id == 'shanti_didi' else 'male'}&lang={lang}&rate=%2B0%25"
            }
        title, md, audio = _translate_response_to_english(cat, active_topic, title, md, audio, is_m_voice, is_multi_turn)
    elif lang == 'mr':
        title, md, audio = _translate_response_to_marathi(title, md, clean_audio if is_multi_turn else audio, is_m_voice, is_multi_turn)
    elif lang == 'bho':
        title, md, audio = _translate_response_to_bhojpuri(title, md, audio, is_m_voice, is_multi_turn)
    elif lang == 'mai':
        title, md, audio = _translate_response_to_maithili(title, md, audio, is_m_voice, is_multi_turn)
    elif lang == 'pa':
        title = title.replace('उपचार', 'ਇਲਾਜ').replace('भाव', 'ਭਾਅ')
        md = md.replace('किसान भाई', 'ਕਿਸਾਨ ਵੀਰੋ').replace('छिड़काव करें', 'ਸਪਰੇਅ ਕਰੋ')
        audio = f"ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ ਕਿਸਾਨ ਵੀਰੋ! {clean_audio.replace('किसान भाई', 'ਕਿਸਾਨ ਵੀਰੋ')}" if not is_multi_turn else clean_audio.replace('किसान भाई', 'ਕਿਸਾਨ ਵੀਰੋ')
    elif lang == 'bn':
        md = md.replace('किसान भाई', 'কৃষক ভাই').replace('छिड़काव करें', 'স্প্রে করুন')
        audio = f"নমস্কার কৃষক ভাই! {clean_audio}" if not is_multi_turn else clean_audio

    return {
        'status': 'success',
        'query': query,
        'detected_lang': lang,
        'persona_id': persona_id,
        'persona_name': persona_name,
        'category': cat,
        'topic': active_topic,
        'satisfaction_status': 'in_progress',
        'title': title,
        'solution_markdown': md,
        'audio_text': audio,
        'audio_url': f"/api/tts?text={audio}&gender={'female' if persona_id == 'shanti_didi' else 'male'}&lang={lang}&rate=%2B0%25"
    }


def _apply_ordered_map(text, pairs):
    out = text
    for src, dst in pairs:
        out = out.replace(src, dst)
    return out


_HINDI_TO_EN_PHRASES = [
    ('हाँ किसान भाई,', 'Yes farmer friend,'), ('हाँ किसान भाई!', 'Yes farmer friend!'),
    ('जी किसान भाई,', 'Yes farmer friend,'), ('अरे हाँ किसान भाई!', 'Yes indeed, farmer friend!'),
    ('ध्यान से सुनो...', 'listen carefully...'), ('ध्यान से सुनिए...', 'please listen carefully...'),
    ('तो सुनो ध्यान से...', 'so listen carefully...'), ('मैं सुन रहा हूँ।', 'I am listening.'), ('मैं सुन रही हूँ।', 'I am listening.'),
    ('अरे हाँ भाई,', 'Yes brother,'), ('हाँ भाई,', 'Yes friend,'),
    ('राम-राम भाई साहब!', 'Hello farmer friend!'), ('राम-राम किसान भाई!', 'Greetings farmer friend!'),
    ('नमस्ते किसान भाई!', 'Hello farmer friend!'), ('भाई साहब,', 'Farmer friend,'),
    ('मैं दयाल जी हूँ,', 'I am Dayal Ji,'), ('मैं शांति दीदी हूँ,', 'I am Shanti Didi,'),
    ('मैं दयाल जी बोल रहा हूँ', 'I am Dayal Ji speaking'), ('मैं शांति दीदी बोल रही हूँ', 'I am Shanti Didi speaking'),
    ('दयाल जी बोल रहा हूँ', 'Dayal Ji speaking'), ('शांति दीदी बोल रही हूँ', 'Shanti Didi speaking'),
    ('किसान भाई,', 'Farmer friend,'), ('किसान भाई', 'farmer friend'),
    ('प्रति 15 लीटर टंकी में', 'per 15 liter spray tank'), ('प्रति 15 लीटर वाली स्प्रे टंकी में', 'per 15 liter spray tank'),
    ('15 लीटर वाली स्प्रे टंकी में', 'in a 15 liter spray tank'), ('15 लीटर टंकी में', 'in a 15 liter spray tank'),
    ('15 लीटर स्प्रे टंकी का नाप', '15 liter spray tank dosage'), ('प्रति लीटर पानी में', 'per liter of water'),
    ('प्रति लीटर पानी', 'per liter of water'), ('प्रति एकड़', 'per acre'), ('प्रति क्विंटल', 'per quintal'),
    ('प्रोपिकोनाज़ोल 25% ईसी', 'Propiconazole 25% EC'), ('प्रोपिकोनाज़ोल', 'Propiconazole'),
    ('सिमोक्सानिल 8% + मैंकोजेब 64% WP', 'Cymoxanil 8% + Mancozeb 64% WP'),
    ('सिमोक्सानिल और मैंकोजेब', 'Cymoxanil plus Mancozeb'), ('मैंकोज़ेब 75% WP', 'Mancozeb 75% WP'), ('मैंकोज़ेब', 'Mancozeb'),
    ('मेटलॉक्सिल + मैंकोजेब', 'Metalaxyl plus Mancozeb'), ('रिडोमिल गोल्ड', 'Ridomil Gold'),
    ('थायमेथोक्सम 25% WG', 'Thiamethoxam 25% WG'), ('थायमेथोक्सम', 'Thiamethoxam'),
    ('इमिडाक्लोप्रिड', 'Imidacloprid'), ('फिप्रोनिल', 'Fipronil'), ('नेटिवो', 'Nativo'),
    ('एमामेक्टिन बेंजोएट', 'Emamectin Benzoate'), ('ट्राइसाइक्लाज़ोल', 'Tricyclazole'),
    ('हेक्साकोनाज़ोल', 'Hexaconazole'), ('प्लानोफिक्स', 'Planofix'), ('कोराजन', 'Coragen'),
    ('क्लोडिनाफॉप', 'Clodinafop'), ('मेटसल्फ्यूरॉन', 'Metsulfuron'), ('सेम्प्रा', 'Sempra'),
    ('डाईफेनथियूरॉन', 'Diafenthiuron'), ('फेनपायरोक्सीमेट', 'Fenpyroximate'), ('प्रोफेनोफॉस', 'Profenofos'),
    ('कार्टैप हाइड्रोक्लोराइड', 'Cartap Hydrochloride'), ('कार्टैप', 'Cartap'), ('कार्बेन्डाजिम', 'Carbendazim'),
    ('सिलिकॉन चिपको', 'silicone sticker spreader'), ('ह्यूमिक एसिड', 'Humic Acid'), ('नैनो यूरिया', 'Nano Urea'),
    ('जिंक सल्फेट', 'Zinc Sulphate'), ('जिंक', 'zinc'), ('यूरिया', 'urea'), ('पोटाश', 'potash'), ('बोरॉन', 'boron'), ('बोरोन', 'boron'),
    ('डीएपी', 'DAP'), ('पोटैशियम नाइट्रेट', 'Potassium Nitrate'),
    ('मेलोनेक्स प्लस', 'Melonex Plus'), ('हिमालयन बतीसा', 'Himalayan Batisa'), ('एनोरेक्सॉन', 'Anorexon'),
    ('पेंडिस्ट्रिन एस-एच', 'Pendistrin-SH'), ('पेंडिस्ट्रिन', 'Pendistrin'),
    ('तारपीन का तेल', 'turpentine oil'), ('सरसों का तेल', 'mustard oil'), ('खट्टी छाछ', 'sour buttermilk'), ('हींग', 'asafoetida'),
    ('पीला रतुआ', 'yellow rust'), ('पछेती झुलसा', 'late blight'), ('पिछेता झुलसा', 'late blight'), ('झुलसा रोग', 'blast disease'),
    ('सफेद रतुआ', 'white rust'), ('माहू कीट', 'aphids'), ('तना छेदक', 'stem borer'), ('गुलाबी सुंडी', 'pink bollworm'),
    ('सुंडी व इल्ली', 'caterpillars'), ('थ्रिप्स कीट', 'thrips'), ('पत्ती मरोड़', 'leaf curl'), ('सफेद मक्खी', 'whitefly'),
    ('थनैला', 'mastitis'), ('अफारा', 'bloat'), ('बुखार', 'fever'), ('जुगाली', 'cud chewing'),
    ('गेहूं व फसलों में', 'For wheat and field crops,'), ('गेहूं में', 'In wheat,'), ('धान में', 'In paddy,'),
    ('आलू में', 'In potato,'), ('सरसों में', 'In mustard,'), ('टमाटर में', 'In tomato,'), ('प्याज में', 'In onion,'),
    ('मिर्च में', 'In chilli,'), ('लहसुन में', 'In garlic,'), ('आम में', 'In mango,'), ('कपास में', 'In cotton,'), ('गन्ने में', 'In sugarcane,'),
    ('फसलों में', 'In crops,'), ('पशुओं में', 'In cattle,'), ('गाय या भैंस के', 'for your cow or buffalo'), ('पशु को', 'the animal'), ('पशु', 'cattle'),
    ('पीलापन', 'yellowing'), ('कल्ले और फुटाव बढ़ाने के लिए', 'to boost tillering and shoots,'),
    ('कल्ले न फूटना', 'poor tillering'), ('पहली हल्की सिंचाई', 'first light irrigation'), ('पहली सिंचाई', 'first irrigation'),
    ('सीआरआई अवस्था पर', 'at the CRI crown root stage'), ('बुवाई के 21 दिन बाद', '21 days after sowing'),
    ('सुबह 10 बजे से पहले या शाम 4 बजे के बाद', 'before 10 AM or after 4 PM'), ('तेज धूप में कभी स्प्रे न करें', 'never spray under harsh midday sun'),
    ('दिखने पर', 'if noticed,'), ('से बचाव हेतु', 'to prevent'), ('के लिए', 'for'), ('के कारण', 'due to'),
    ('तुरंत छिड़कें', 'spray immediately'), ('का छिड़काव करें', 'spray cleanly'), ('छिड़कें', 'spray'), ('स्प्रे करें', 'spray'),
    ('मिलाकर', 'mixed cleanly'), ('मिलाएं', 'mix'), ('डालें', 'apply'), ('लगवाएं', 'administer'), ('खिलाएं', 'feed'), ('पिलाएं', 'drench'),
    ('1962 पर कॉल करके पशु डॉक्टर को दिखाएं', 'call helpline 1962 for a veterinary doctor immediately'), ('1962 पर कॉल करें', 'call veterinary helpline 1962'),
    ('मिलीलीटर', 'ml'), ('मिली', 'ml'), ('ग्राम', 'g'), ('किलो', 'kg'),
    ('रुपये क्विंटल', 'rupees per quintal'), ('सरकारी समर्थन मूल्य', 'government MSP'),
    ('नियंत्रण के लिए', 'to control'), ('का प्रकोप है', 'is affecting the crop'),
    ('दिख रहा है', 'appears active'), ('पानी में मिलाकर', 'mixed in water'),
    ('प्रति 15 लीटर टंकी', 'per 15 liter tank'), ('टंकी में', 'in the spray tank'),
    ('कीटों के लिए', 'against insect pests'), ('के अनुसार', 'as recommended'),
    ('स्ट्रेप्टोसाइक्लिन', 'Streptocycline'), ('कॉपर ऑक्सीक्लोराइड', 'Copper Oxychloride'),
    ('डेढ़ ग्राम', '1.5 grams'), ('सामान्य फफूंदनाशक', 'ordinary fungicides'), ('जीवाणु जनित रोग', 'bacterial disease'),
    ('ड्रिप यानी टपक सिंचाई में', 'In drip irrigation,'), ('बूंद-बूंद करके', 'drop by drop'), ('प्रतिशत', 'percent'), ('सब्सिडी', 'subsidy'),
    ('और', 'and'), ('तथा', 'and'), ('या', 'or'), ('तो', 'then'), ('अगर', 'if'), ('यदि', 'if'),
    ('में', 'in'), ('से', 'from'),
    ('अवश्य करें', 'do carefully'), ('जरूर डालें', 'be sure to add'), ('ज़्यादा', 'more'), ('अधिक', 'more'), ('कम', 'less'),
    ('हाँ', 'Yes'), ('नहीं', 'not'), ('क्या कोई और संशय है?', 'Do you have any other question?'), ('क्या आप इससे संतुष्ट हैं?', 'Are you satisfied with this advice?'),
]


def _translate_response_to_english(cat, topic, title, md, audio, is_male, is_multi_turn):
    en_title = _apply_ordered_map(title, _HINDI_TO_EN_PHRASES)
    en_title = re.sub(r'[\u0900-\u097F]+', '', en_title).replace('—', '-').replace('  ', ' ').strip(' -') or 'AgroSense AI Expert Advisory'

    en_md = _apply_ordered_map(md, _HINDI_TO_EN_PHRASES)
    if len(re.findall(r'[\u0900-\u097F]', en_md)) > 35 and cat not in ('mandi', 'weather', 'online_knowledge'):
        en_audio_clean = _translate_audio_to_en(cat, audio, is_male, is_multi_turn)
        en_md = f"**{en_audio_clean}**\n\n• Spray strictly during cool morning/evening hours.\n• Add 5 ml silicone spreader per 15L tank for maximum adhesion.\n• Ask anytime to adjust dosage, organic options, or switch languages."
        return en_title, en_md, en_audio_clean

    en_audio = _translate_audio_to_en(cat, audio, is_male, is_multi_turn)
    return en_title, en_md, en_audio


def _translate_audio_to_en(cat, audio, is_male, is_multi_turn):
    if cat == 'satisfaction_confirmed':
        return "Wonderful, farmer friend! Glad your question is fully resolved. Wishing you a healthy harvest—call anytime if you need help!"
    if cat == 'interruption_ack':
        return "Yes farmer friend, I am listening carefully. Tell me what issue you are seeing."
    if cat == 'emotional_repair':
        return "I apologize sincerely if I repeated myself, farmer friend. I am your companion advisor, not a robot. Please share your exact crop or livestock concern and I will give you a precise 15-liter tank solution."
    if cat == 'emotional_grief':
        return "Stay strong, farmer friend. If severe weather damaged your crop, report your insurance claim on toll-free 14447 within 72 hours, drain excess water, and apply 13 0 45 plus Humic Acid."

    translated = _apply_ordered_map(audio, _HINDI_TO_EN_PHRASES)
    # Strip any remaining Devanagari clusters cleanly (including vowel matras — NEVER split with \b)
    translated = re.sub(r'[\u0900-\u097F]+', ' ', translated)
    translated = re.sub(r'[।]+', '.', translated)
    translated = re.sub(r'\s+([.,!?])', r'\1', translated)
    translated = re.sub(r'\s+', ' ', translated).strip()
    if len(re.findall(r'[a-zA-Z]', translated)) < 15:
        who = 'Dayal Ji' if is_male else 'Shanti Didi'
        return f"{who} here, farmer friend. Tell me which crop, symptom, spray dosage, or mandi rate you need help with and I will guide you right away."
    return translated


def _translate_response_to_marathi(title, md, audio, is_male, is_multi_turn):
    speaker_self = 'मी दयाल जी बोलतोय' if is_male else 'मी शांती दीदी बोलतेय'
    greet_mr = 'हो शेतकरी दादा' if is_male else 'हो शेतकरी मित्र'
    mr_pairs = [
        ('जी किसान भाई,', f'{greet_mr},'), ('हाँ किसान भाई,', f'{greet_mr},'),
        ('हाँ किसान भाई!', f'{greet_mr}!'), ('अरे हाँ किसान भाई!', f'{greet_mr}!'),
        ('जी भाई,', f'{greet_mr},'), ('हाँ भाई,', f'{greet_mr},'),
        ('प्याज / कांदा', 'कांदा'), ('आलू / बटाटा', 'बटाटा'), ('सरसों / मोहरी', 'मोहरी'), ('गहूं / शरबती', 'गहू'),
        ('किसान भाई-बहनों', 'शेतकरी बंधू-भगिनींनो'), ('किसान भाई', 'शेतकरी दादा' if is_male else 'शेतकरी मित्र'),
        ('भाई साहब', 'शेतकरी दादा'), ('मैं दयाल जी बोल रहा हूँ', speaker_self), ('मैं शांति दीदी बोल रही हूँ', speaker_self),
        ('मैं दयाल जी हूँ', 'मी दयाल जी आहे'), ('मैं शांति दीदी हूँ', 'मी शांती दीदी आहे'),
        ('नमस्ते', 'नमस्कार'), ('उपचार', 'उपाययोजना'), ('भाव', 'बाजारभाव'), ('समाधान', 'उपाय'),
        ('गेहूं में', 'गव्हामध्ये'), ('गेहूं', 'गहू'), ('आलू में', 'बटाट्यामध्ये'), ('आलू', 'बटाटा'),
        ('प्याज', 'कांदा'), ('धान', 'भात'), ('सरसों', 'मोहरी'), ('कपास', 'कापूस'),
        ('गन्ना', 'ऊस'), ('मिर्च', 'मिरची'), ('लहसुन', 'लसूण'), ('गाय-भैंस', 'गाय-म्हैस'), ('पशु', 'जनावर'),
        ('पीला रतुआ', 'पिवळा तांबेरा'), ('पीलापन', 'पिवळेपणा'), ('पत्तियां', 'पाने'), ('पत्ती', 'पान'),
        ('प्रति लीटर पानी में', 'प्रति लिटर पाण्यात'), ('प्रति लीटर पानी', 'प्रति लिटर पाणी'),
        ('15 लीटर टंकी में', '१५ लिटर पंपात'), ('प्रति 15 लीटर टंकी', 'प्रति १५ लिटर पंप'),
        ('प्रोपिकोनाज़ोल 25% ईसी', 'प्रोपिकोनाझोल २५% ईसी'), ('प्रोपिकोनाज़ोल', 'प्रोपिकोनाझोल'),
        ('सिमोक्सानिल और मैंकोजेब', 'सायमॉक्सॅनिल आणि मॅन्कोझेब'), ('मैंकोज़ेब', 'मॅन्कोझेब'),
        ('थायमेथोक्सम', 'थायमेथोक्साम'), ('थोक मंडी भाव', 'घाऊक बाजारभाव'),
        ('सरकारी समर्थन मूल्य', 'हमीभाव'), ('सरकारी मूल्य', 'हमीभाव'), ('थोक मंडी भाव', 'घाऊक बाजारभाव'),
        ('प्रति क्विंटल', 'प्रति क्विंटल'), ('आज मंडियों में', 'आज बाजारात'), ('चल रहा है।', 'सुरू आहे.'),
        ('सामान्य', 'सर्वसाधारण'), ('कॉल करके', 'कॉल करून'), ('बताइए', 'सांगा'),
        ('दिखने पर', 'दिसल्यास'), ('से बचाव हेतु', 'पासून बचावासाठी'), ('का प्रयोग करें', 'चा वापर करा'),
        ('का स्प्रे करें', 'ची फवारणी करा'), ('स्प्रे करें', 'फवारणी करा'), ('की फसल', 'चे पीक'), ('बढ़ाने के लिए', 'वाढवण्यासाठी'), ('देसी इलाज', 'देशी उपाय'),
        ('तुरंत छिड़कें', 'तात्काळ फवारणी करा'), ('छिड़काव करें', 'फवारणी करा'), ('छिड़कें', 'फवारा'),
        ('मिलाएं', 'मिसळा'), ('डालें', 'टाका'), ('मिली', 'मिली'), ('ग्राम', 'ग्रॅम'), ('रुपये', 'रुपये'),
        ('सुन रहा हूँ', 'ऐकत आहे'), ('सुन रही हूँ', 'ऐकत आहे'), ('समझ रहा हूँ', 'समजून घेत आहे'), ('समझ रही हूँ', 'समजून घेत आहे'),
        ('क्या कोई और संशय है', 'अजून काही शंका आहे का'), ('क्या आप इससे संतुष्ट हैं', 'तुम्ही या उपायाने समाधानी आहात का'),
        ('पिछेता झुलसा', 'उशिरा येणारा करपा'), ('पछेती झुलसा', 'करपा रोग'),
        ('है।', 'आहे.'), ('हैं।', 'आहेत.'), ('नहीं', 'नाही'), ('और', 'आणि'), (' अगर ', ' जर '), (' तो ', ' तर '),
        ('में', 'मध्ये'), ('के लिए', 'साठी'), ('पर', 'वर'),
    ]
    t = _apply_ordered_map(title, mr_pairs)
    m = _apply_ordered_map(md, mr_pairs)
    a = _apply_ordered_map(audio, mr_pairs)
    if not is_multi_turn and not any(a.startswith(x) for x in ('राम-राम', 'नमस्कार', 'हो', 'मी')):
        a = f"हो शेतकरी दादा, {a}"
    return t, m, a


def _translate_response_to_bhojpuri(title, md, audio, is_male, is_multi_turn):
    bho_pairs = [
        ('जी किसान भाई,', 'हँ किसान भइया,'), ('हाँ किसान भाई,', 'हँ किसान भइया,'),
        ('जी भाई,', 'हँ भइया,'), ('हाँ भाई,', 'हँ भइया,'),
        ('किसान भाई-बहनों', 'किसान भइया आ बहिनी'), ('किसान भाई', 'किसान भइया'), ('भाई साहब', 'भइया'),
        ('मैं दयाल जी बोल रहा हूँ', 'हम दयाल जी बोलत बानी'), ('मैं शांति दीदी बोल रही हूँ', 'हम शांति दीदी बोलत बानी'),
        ('मैं दयाल जी हूँ', 'हम दयाल जी हईं'), ('मैं शांति दीदी हूँ', 'हम शांति दीदी हईं'),
        ('नमस्ते', 'प्रणाम'), ('सुन रहा हूँ', 'सुनत बानी'), ('सुन रही हूँ', 'सुनत बानी'),
        ('समझ रहा हूँ', 'बूझत बानी'), ('समझ रही हूँ', 'बूझत बानी'),
        ('तुरंत छिड़कें', 'तुरंत छिड़कीं'), ('छिड़काव करें', 'छिड़कीं'), ('छिड़कें', 'छिड़कीं'),
        ('का स्प्रे करें', 'के स्प्रे करीं'), ('मिलाएं', 'मिलाईं'), ('डालें', 'डालीं'),
        ('पीलापन', 'पियरपन'), ('पीला', 'पियर'), ('पत्तियां', 'पतई'), ('गेहूं', 'गहूँ'),
        ('बताइए', 'बताईं'), ('करें', 'करीं'), ('दिखाएं', 'देखाईं'), ('पिलाएं', 'पियाईं'), ('खिलाएं', 'खियाईं'),
        ('बढ़ाने के लिए', 'बढ़ावे खातिर'), ('बचाव हेतु', 'बचाव खातिर'), ('के लिए', 'खातिर'),
        ('दिखने पर', 'लउके त'), ('अगर', 'जदि'), ('यदि', 'जदि'), ('और', 'आउर'),
        (' है तो ', ' बा त '), (' है।', ' बा।'), (' हैं।', ' बाड़ीं।'), (' है ', ' बा '), (' हैं ', ' बाड़ीं '),
        (' नहीं ', ' नइखे '), (' नहीं', ' नइखे'), (' का ', ' के '), (' की ', ' के '), (' तो ', ' त '),
        ('कैसे', 'कइसे'), ('कितना', 'केतना'), ('क्या कोई और संशय है', 'का राउर कौनो अउर सवाल बा'),
        ('क्या आप इससे संतुष्ट हैं', 'का रउआ एहसे संतुष्ट बानी'), ('रुपये', 'रुपिया'),
    ]
    t = _apply_ordered_map(title, bho_pairs)
    m = _apply_ordered_map(md, bho_pairs)
    a = _apply_ordered_map(audio, bho_pairs)
    if not is_multi_turn and not any(a.startswith(x) for x in ('राम-राम', 'प्रणाम', 'हँ', 'हम')):
        a = f"हँ किसान भइया, {a}"
    return t, m, a


def _translate_response_to_maithili(title, md, audio, is_male, is_multi_turn):
    mai_pairs = [
        ('जी किसान भाई,', 'हँ किसान भाई,'), ('हाँ किसान भाई,', 'हँ किसान भाई,'),
        ('जी भाई,', 'हँ भाई जी,'), ('हाँ भाई,', 'हँ भाई जी,'),
        ('किसान भाई-बहनों', 'किसान भाई ओ बहिनी'), ('भाई साहब', 'भाई जी'),
        ('मैं दयाल जी बोल रहा हूँ', 'हम दयाल जी बाजि रहल छी'), ('मैं शांति दीदी बोल रही हूँ', 'हम शांति दीदी बाजि रहल छी'),
        ('मैं दयाल जी हूँ', 'हम दयाल जी छी'), ('मैं शांति दीदी हूँ', 'हम शांति दीदी छी'),
        ('नमस्ते', 'प्रणाम'), ('राम-राम', 'प्रणाम'), ('सुन रहा हूँ', 'सुनि रहल छी'), ('सुन रही हूँ', 'सुनि रहल छी'),
        ('समझ रहा हूँ', 'बुझि रहल छी'), ('समझ रही हूँ', 'बुझि रहल छी'),
        ('तुरंत छिड़कें', 'तुरंत छींटू'), ('छिड़काव करें', 'छींटू'), ('छिड़कें', 'छींटू'),
        ('मिलाएं', 'मिलाउ'), ('डालें', 'दियौ'),
        ('पीलापन', 'पियरकापन'), ('पत्तियां', 'पात'), ('गेहूं', 'गहूम'), ('पानी', 'पानि'),
        ('बताइए', 'कहू'), ('करें', 'करू'), ('दिखाएं', 'देखाउ'), ('के लिए', 'लेल'),
        ('दिखने पर', 'देखबा मे आबि रहल अछि तँ'),
        ('अगर', 'जँ'), ('यदि', 'जँ'), ('और', 'ओ'), (' नहीं ', ' नहि '), (' नहीं', ' नहि'), (' में ', ' मे '), ('में', 'मे'),
        (' है तो ', ' अछि तँ '), (' है।', ' अछि।'), (' हैं।', ' अछि।'), (' है ', ' अछि '), (' हैं ', ' अछि '),
        (' से ', ' सँ '), (' तो ', ' तँ '), (' का ', ' केर '),
        ('कैसे', 'कोना'), ('कितना', 'कतेक'), ('क्या कोई और संशय है', 'की अहाँके कोनो दोसर प्रश्न अछि'),
        ('क्या आप इससे संतुष्ट हैं', 'की अहाँ एहि सँ संतुष्ट छी'),
    ]
    t = _apply_ordered_map(title, mai_pairs)
    m = _apply_ordered_map(md, mai_pairs)
    a = _apply_ordered_map(audio, mai_pairs)
    if not is_multi_turn and not any(a.startswith(x) for x in ('प्रणाम', 'हँ', 'हम')):
        a = f"हँ किसान भाई, {a}"
    return t, m, a
