import sys

sys.stdout.reconfigure(encoding='utf-8')

new_diseases_code = '''
  // =========================================================================
  // 17. GLOBAL EXTENDED PLANT & ANIMAL PATHOLOGY MATRIX (विश्वस्तरीय अतिरिक्त रोग)
  // =========================================================================
  cattle_anthrax: {
    id: 'cattle_anthrax',
    kingdom: 'livestock',
    category: 'cattle',
    crop: 'गाय व भैंस (Cattle & Buffalo)',
    name: 'एंथ्रेक्स / गिल्टी रोग / प्लीहा ज्वर (Bovine Anthrax)',
    pathogen: 'Bacillus anthracis (बीजाणु-युक्त घातक जीवाणु)',
    confidence: 99.8,
    severity: 'अत्यंत घातक व आपातकालीन (Zoonotic Alert - शव चीरफाड़ न करें)',
    severityClass: 'badge-danger',
    affectedArea: 'संपूर्ण शरीर व प्लीहा (Spleen)',
    symptoms: [
      'अचानक बिना पूर्व लक्षण 106-108°F तेज बुखार व कुछ घंटों में मृत्यु',
      'प्राकृतिक छिद्रों (नाक, मुंह, गुदा) से बिना थक्के वाला गाढ़ा काला कोलतार जैसा खून रिसना',
      'शव में अकड़न (Rigor mortis) न होना व पेट का तुरंत अत्यधिक फूल जाना'
    ],
    visualPattern: 'anthrax_tarry_blood',
    organicRemedy: {
      title: 'सख्त क्वारंटाइन व चूना विसंक्रमण',
      desc: 'शव को 6 फीट गहरे गड्ढे में 50kg बिना बुझे चूने के साथ दफनाएं। त्वचा या शव को कभी न काटें।',
      cost: '₹200'
    },
    bioRemedy: {
      title: 'एंथ्रेक्स स्पोर वैक्सीन (Anthrax Spore Vaccine - IVRI)',
      desc: 'स्थानिक क्षेत्रों में मानसून पूर्व 1ml चमड़ी में प्रतिवर्ष नियमित टीकाकरण',
      cost: 'निःशुल्क (सरकारी)'
    },
    chemicalRemedy: {
      title: 'Procaine Penicillin + Oxytetracycline (प्रारंभिक अवस्था में)',
      desc: 'Penicillin 20,000 IU/kg मांस में + Oxytetracycline 10mg/kg नस में केवल पशु चिकित्सक द्वारा',
      cost: '₹450/डोज़'
    },
    spraySchedule: 'तुरंत पशुपालन विभाग को सूचित करें और पूरे बाड़े में 5% फॉर्मेलिन का छिड़काव करें।',
    audioCure: 'मवेशी में एंथ्रेक्स की आशंका है। प्राकृतिक छिद्रों से काला खून आ रहा है। शव को कभी न चीरें, गड्ढे में चूना डालकर दफनाएं और तुरंत 1962 पर सरकारी पशु डॉक्टर को बुलाएं।'
  },

  cattle_brucellosis: {
    id: 'cattle_brucellosis',
    kingdom: 'livestock',
    category: 'cattle',
    crop: 'गाय व भैंस (Cattle & Buffalo)',
    name: 'ब्रुसेलोसिस / संक्रामक गर्भपात (Bovine Brucellosis / Bang\\'s Disease)',
    pathogen: 'Brucella abortus (जीवाणु / Zoonotic Pathogen)',
    confidence: 99.5,
    severity: 'गंभीर संक्रामक • इंसानों में माल्टा बुखार (Undulant Fever) का कारण',
    severityClass: 'badge-danger',
    affectedArea: 'गर्भाशय, जेर (Placenta) व जननांग',
    symptoms: [
      'गर्भावस्था के अंतिम त्रैमासिक (6-8 माह) में अचानक मृत बछड़े का गर्भपात',
      'जेर (Placenta) का न गिरना और गर्भाशय से भूरा-धूसर बदबूदार स्राव आना',
      'नर सांडों में वृषण शोथ (Orchitis) और दोनों में बांझपन'
    ],
    visualPattern: 'brucellosis_abortion',
    organicRemedy: {
      title: 'स्वच्छता व गर्भपात अपशिष्ट निपटान',
      desc: 'गिरे हुए भ्रूण व जेर को ग्लव्स पहनकर चूने में दबाएं, कच्चा दूध कभी न पिएं',
      cost: '₹50'
    },
    bioRemedy: {
      title: 'Brucella abortus Cotton Strain 19 / RB51 टीका',
      desc: '4 से 8 माह की बछियों में जीवन में केवल एक बार अनिवार्य टीकाकरण (NADCP योजना)',
      cost: 'निःशुल्क'
    },
    chemicalRemedy: {
      title: 'Oxytetracycline 200mg/ml (LA) + Streptomycin',
      desc: 'लगातार 5 दिन पशु चिकित्सक द्वारा + गर्भाशय में लिक्विड यूटेरिन इन्फ्यूजन',
      cost: '₹520'
    },
    spraySchedule: 'दूध को हमेशा उबालकर ही प्रयोग करें। संक्रमित पशु को तुरंत अलग बाड़े में रखें।',
    audioCure: 'पशु में ब्रुसेलोसिस से गर्भपात का संदेह है। गिरे हुए भ्रूण को हाथ न लगाएं, दस्ताने पहनकर चूने में दबाएं और कच्चा दूध न पिएं।'
  },

  cattle_ketosis: {
    id: 'cattle_ketosis',
    kingdom: 'livestock',
    category: 'cattle',
    crop: 'गाय व भैंस (Cattle & Buffalo)',
    name: 'कीटोसिस / एसिटोनेमिया (Bovine Ketosis / Acetonemia)',
    pathogen: 'उपापचयी विकार (Negative Energy Balance - ऊर्जा की भारी कमी)',
    confidence: 99.1,
    severity: 'मध्यम से गंभीर • दूध उत्पादन में 40-60% की भारी गिरावट',
    severityClass: 'badge-amber',
    affectedArea: 'यकृत (Liver), रूमेन व रक्त',
    symptoms: [
      'ब्याने के 2 से 6 सप्ताह बाद अचानक दूध उत्पादन में भारी गिरावट',
      'सांस, मूत्र और दूध से मीठी नेल पॉलिश / पके सेब जैसी एसिटोन गंध आना',
      'पशु दाना छोड़ देता है लेकिन सूखा भूसा या गंदी चीजें खाने लगता है'
    ],
    visualPattern: 'ketosis_wasting',
    organicRemedy: {
      title: 'गुड़ व मीठा सोडा ऊर्जा घोल',
      desc: '500g पुराना गुड़ + 100g मीठा सोडा 1 लीटर गुनगुने पानी में दिन में 2 बार पिलाएं',
      cost: '₹60/दिन'
    },
    bioRemedy: {
      title: 'रूमेन प्रोबायोटिक व यीस्ट कल्चर',
      desc: 'Saccharomyces cerevisiae युक्त बोलस (उदा: Biosacc) 2 बोलस सुबह-शाम',
      cost: '₹45/दिन'
    },
    chemicalRemedy: {
      title: 'Dextrose 20%/40% ड्रिप नस में + Propylene Glycol',
      desc: 'डेक्सट्रोज 500ml नस (I/V) में + प्रोपलीन ग्लाइकोल 200ml दिन में 2 बार 4 दिन',
      cost: '₹350'
    },
    spraySchedule: 'उच्च दुधारू पशुओं को ब्याने से पहले और बाद में बाईपास फैट और संतुलित दाना दें।',
    audioCure: 'गाय में कीटोसिस है, सांस से मीठी गंध आ रही है और दूध घट गया है। तुरंत गुड़ और मीठा सोडा दें और डॉक्टर से डेक्सट्रोज ड्रिप लगवाएं।'
  },

  cattle_rabies: {
    id: 'cattle_rabies',
    kingdom: 'livestock',
    category: 'cattle',
    crop: 'गाय व भैंस (Cattle & Buffalo)',
    name: 'मवेशी रेबीज / अलर्क रोग (Bovine Rabies / Mad Cow Symptom)',
    pathogen: 'Rabies Lyssavirus (पागल कुत्ते/सियार के काटने से)',
    confidence: 99.9,
    severity: '100% प्राणघातक व संक्रामक (लायसावायरस - अत्यंत सावधान)',
    severityClass: 'badge-danger',
    affectedArea: 'केंद्रीय तंत्रिका तंत्र व मस्तिष्क',
    symptoms: [
      'मुंह से लगातार अत्यधिक झागदार लार गिरना और पानी निगलने में असमर्थता',
      'असामान्य रंभाना (Altered bellowing - आवाज गूंजती हुई बदल जाना)',
      'लगातार लात मारना, दीवार या खूंटे से सिर रगड़ना व पिछले पैरों का लकवा'
    ],
    visualPattern: 'rabies_salivation',
    organicRemedy: {
      title: 'सख्त पृथक्करण (आइसोलेशन)',
      desc: 'संक्रमित पशु के मुंह या लार को बिना ग्लव्स न छुएं, घाव को 15 मिनट कपड़े धोने के साबुन से धोएं',
      cost: '₹10'
    },
    bioRemedy: {
      title: 'एंटी-रेबीज वैक्सीन (Post-Exposure Prophylaxis)',
      desc: 'काटने के दिन 0, 3, 7, 14, 28 पर 1ml चमड़ी में तुरंत लगवाएं',
      cost: '₹100/डोज़'
    },
    chemicalRemedy: {
      title: 'घाव पर पोवीडोन आयोडीन 10%',
      desc: 'काटे गए स्थान पर तुरंत साबुन के बाद बीटाडीन लोशन लगाएं',
      cost: '₹80'
    },
    spraySchedule: 'लक्षण दिखने के बाद कोई इलाज संभव नहीं है। रोकथाम ही एकमात्र बचाव है।',
    audioCure: 'पशु को पागल कुत्ते के काटने का अंदेशा है। मुंह से लार बह रही है। बिना ग्लव्स लार न छुएं, घाव को साबुन से धोकर तुरंत एंटी-रेबीज टीका लगवाएं।'
  },

  cattle_calf_scours: {
    id: 'cattle_calf_scours',
    kingdom: 'livestock',
    category: 'cattle',
    crop: 'नवजात बछड़ा/बछिया (Calf)',
    name: 'बछड़ों का खूनी / सफेद दस्त (Calf Scours & Severe Dehydration)',
    pathogen: 'Rotavirus / Coronavirus / E. coli / Cryptosporidium',
    confidence: 99.2,
    severity: 'अत्यंत गंभीर • 48 घंटे में निर्जलीकरण (Dehydration) से बछड़े की मृत्यु',
    severityClass: 'badge-danger',
    affectedArea: 'आंत व पाचन तंत्र',
    symptoms: [
      'सफेद, पीला या खूनी बदबूदार पतला पानी जैसा दस्त',
      'आंखें गड्ढे में धंस जाना और त्वचा की चमड़ी खींचने पर वापस न लौटना',
      'दूध पीने से मना करना, शरीर का तापमान ठंडा पड़ना और लड़खड़ाना'
    ],
    visualPattern: 'calf_scours_sunken_eyes',
    organicRemedy: {
      title: 'देसी इलेक्ट्रोलाइट ओआरएस घोल',
      desc: '1L उबले गुनगुने पानी में 2 चम्मच चीनी/गुड़ + आधा चम्मच नमक + चौथाई चम्मच मीठा सोडा हर 2 घंटे में पिलाएं',
      cost: '₹10'
    },
    bioRemedy: {
      title: 'Calf Probiotic Paste & Colostrum Feeding',
      desc: 'जन्म के प्रथम 2 घंटे में 2 लीटर मां का पहला खीस (Colostrum) अनिवार्य पिलाएं',
      cost: 'प्राकृतिक'
    },
    chemicalRemedy: {
      title: 'Neblon पाउडर + Enrofloxacin 100mg बोलस',
      desc: 'नेबलॉन 15g + एरोफ्लोक्सासिन आधी गोली सुबह-शाम गुड़ में दें',
      cost: '₹80'
    },
    spraySchedule: 'बछड़े के पेट में कीड़े की दवा (Piperazine) 10 दिन की उम्र पर अवश्य दें।',
    audioCure: 'बछड़े को तेज दस्त और डिहाइड्रेशन है। तुरंत ओआरएस और नमक-गुड़ का पानी पिलाएं और नेबलॉन पाउडर दें।'
  },

  cattle_ephemeral_fever: {
    id: 'cattle_ephemeral_fever',
    kingdom: 'livestock',
    category: 'cattle',
    crop: 'गाय व भैंस (Cattle & Buffalo)',
    name: 'तीन दिनी बुखार / जकड़न बुखार (Bovine Ephemeral Fever - BEF)',
    pathogen: 'Bovine Ephemeral Fever Virus (मच्छर व कुलिकोइड्स द्वारा)',
    confidence: 98.6,
    severity: 'मध्यम • अचानक अकड़न व 3 दिन तक खड़ा न हो पाना',
    severityClass: 'badge-amber',
    affectedArea: 'जोड़, मांसपेशियां व रक्त',
    symptoms: [
      'अचानक 104-106°F तेज बुखार जो तीसरे दिन अपने आप उतरता है',
      'चारों पैरों में भारी दर्द, जकड़न व पशु का लड़खड़ाकर बैठ जाना',
      'आंखों व नाक से पानी, भूख बंद व जोड़ों में सूजन'
    ],
    visualPattern: 'ephemeral_stiffness',
    organicRemedy: {
      title: 'गिलोय व सोंठ काढ़ा',
      desc: '50g गिलोय + 25g सोंठ + 20g काली मिर्च को 1L पानी में उबालकर गुड़ मिलाकर पिलाएं',
      cost: '₹30'
    },
    bioRemedy: {
      title: 'धूम्रपान व मच्छर रोधी धुआं',
      desc: 'गौशाला में शाम को नीम पत्ती, कपूर व लोबान का धुआं करें',
      cost: '₹20'
    },
    chemicalRemedy: {
      title: 'Flunixin Meglumine (उदा: Megludyne) 15-20ml I/M',
      desc: 'या Meloxicam + Paracetamol (Melonex Plus 20ml मांस में) 3 दिन',
      cost: '₹280'
    },
    spraySchedule: 'पशु को जबरदस्ती खड़ा करने का प्रयास न करें, मुलायम बिछावन पर रखें।',
    audioCure: 'गाय में तीन दिनी जकड़न बुखार है। मेलोनेक्स प्लस इंजेक्शन लगवाएं और गिलोय का काढ़ा पिलाएं।'
  },

  cattle_anaplasmosis: {
    id: 'cattle_anaplasmosis',
    kingdom: 'livestock',
    category: 'cattle',
    crop: 'गाय व भैंस (Cattle & Buffalo)',
    name: 'एनाप्लाज्मोसिस / पीलिया टिक बुखार (Bovine Anaplasmosis)',
    pathogen: 'Anaplasma marginale (आरबीसी को नष्ट करने वाला जीवाणु)',
    confidence: 99.0,
    severity: 'गंभीर • भारी रक्ताल्पता (Severe Anemia) व पीलिया',
    severityClass: 'badge-danger',
    affectedArea: 'लाल रक्त कणिकाएं (RBC) व यकृत',
    symptoms: [
      'पशु की आंखें, मसूड़े व योनि की श्लेष्मा बिल्कुल सफेद या पीली पड़ जाना',
      '104-105°F तेज बुखार, सांस फूलना और पेशाब सामान्य (लाल नहीं) रहना',
      'दूध में भारी गिरावट, सुस्ती और अत्यंत कमजोरी'
    ],
    visualPattern: 'anaplasma_pale_eyes',
    organicRemedy: {
      title: 'लौह भस्म व पालक-गुड़ टॉनिक',
      desc: '250g गुड़ + 50g आंवला पाउडर + मुलेठी चूर्ण दिन में दो बार दें',
      cost: '₹50'
    },
    bioRemedy: {
      title: 'चिचड़ी नियंत्रण हेतु ब्यूटाक्स / नीम स्प्रे',
      desc: 'बाड़े और पशु की त्वचा पर चिचड़ी रोधी हर्बल छिड़काव',
      cost: '₹60'
    },
    chemicalRemedy: {
      title: 'Oxytetracycline LA 200mg/ml @ 20mg/kg (15-20ml गहरे मांस में)',
      desc: 'साथ में Feritas / Belamyl (आयरन व विटामिन B-कॉम्प्लेक्स) इंजेक्शन 10ml मांस में',
      cost: '₹420'
    },
    spraySchedule: 'चिचड़ियों (Ticks) का समूल नाश करें। सुई-सिरिंज को हमेशा नया इस्तेमाल करें।',
    audioCure: 'पशु को एनाप्लाज्मोसिस पीलिया बुखार है, आंखें सफेद पड़ रही हैं। ऑक्सीटेट्रासाइक्लिन एलए और लिवर टॉनिक इंजेक्शन लगवाएं।'
  },

  goat_fascioliasis: {
    id: 'goat_fascioliasis',
    kingdom: 'livestock',
    category: 'goat',
    crop: 'बकरी व भेड़ (Goat & Sheep)',
    name: 'यकृत कृमि / कलेजा कीड़ा रोग (Liver Fluke / Fascioliasis)',
    pathogen: 'Fasciola gigantica / Fasciola hepatica (परजीवी पत्ता कृमि)',
    confidence: 99.3,
    severity: 'गंभीर • जबड़े के नीचे सूजन (Bottle Jaw) व सूखापन',
    severityClass: 'badge-danger',
    affectedArea: 'यकृत (Liver) व पित्त नली',
    symptoms: [
      'निचले जबड़े के नीचे नरम पानी भरी थैली जैसी सूजन (Bottle Jaw)',
      'खून की भारी कमी, बाल रूखे और आसानी से झड़ने लगना',
      'कमजोरी, पतला दस्त और बकरियों का वजन लगातार गिरना'
    ],
    visualPattern: 'bottle_jaw_swelling',
    organicRemedy: {
      title: 'वायविडंग व नीम की छाल का काढ़ा',
      desc: '20g वायविडंग + 10g काला नमक पीसकर छाछ में मिलाकर पिलाएं',
      cost: '₹15'
    },
    bioRemedy: {
      title: 'घोंघा (Snail) नियंत्रण',
      desc: 'तालाब किनारे कॉपर सल्फेट 1:50,000 घोल छिड़ककर मध्यस्थ घोंघों को नष्ट करें',
      cost: '₹80'
    },
    chemicalRemedy: {
      title: 'Triclabendazole (उदा: Fasinex) @ 12 mg/kg',
      desc: 'या Oxyclozanide + Levamisole सिरप (10-15ml प्रति 30kg वजन)',
      cost: '₹120'
    },
    spraySchedule: 'बरसात के तुरंत बाद और सर्दी शुरू होने पर डीवर्मिंग अवश्य करें।',
    audioCure: 'बकरी के जबड़े के नीचे सूजन और कलेजा कीड़ा है। ऑक्सीक्लोज़ानाइड या ट्राइक्लेबेंडाज़ोल सिरप तुरंत पिलाएं।'
  },

  poultry_avian_influenza: {
    id: 'poultry_avian_influenza',
    kingdom: 'livestock',
    category: 'poultry',
    crop: 'मुर्गी पालन (Poultry / Broiler & Layer)',
    name: 'बर्ड फ्लू / एवियन इन्फ्लुएंजा (Avian Influenza - H5N1/H9N2)',
    pathogen: 'Highly Pathogenic Avian Influenza Virus (HPAI)',
    confidence: 99.9,
    severity: 'अत्यंत घातक • 24 घंटे में 80-100% मुर्गियों की सामूहिक मृत्यु',
    severityClass: 'badge-danger',
    affectedArea: 'श्वसन, पाचन व स्नायु तंत्र',
    symptoms: [
      'कलगी (Comb) और गलकंबल (Wattles) का नीला-बैंगनी पड़ जाना व सिर में सूजन',
      'टांगों के शल्कों पर लाल-नीले खून के धब्बे (Petechial hemorrhages)',
      'नाक-मुंह से झागदार लार, छींकें, गंभीर सांस फूलना व हरी दस्त'
    ],
    visualPattern: 'bird_flu_cyanotic_comb',
    organicRemedy: {
      title: 'सख्त बायो-सिक्योरिटी व फार्म तालाबंदी',
      desc: 'बाहरी व्यक्तियों व जंगली पक्षियों का प्रवेश पूरी तरह वर्जित करें, चूने का छिड़काव',
      cost: '₹150'
    },
    bioRemedy: {
      title: 'पोटेशियम परमैंगनेट (लाल दवा) विसंक्रमण',
      desc: 'पीने के पानी में 1:10,000 अनुपात में लाल दवा मिलाएं',
      cost: '₹20'
    },
    chemicalRemedy: {
      title: 'कोई रासायनिक इलाज नहीं (Notifiable Disease)',
      desc: 'तत्काल सरकारी पशु चिकित्सा विभाग को सूचित करें। कलिंग (Culling) व गहरे गड्ढे में दफनाना अनिवार्य।',
      cost: 'सरकारी मुआवजा'
    },
    spraySchedule: 'बीमार मुर्गियों का मांस या अंडा बाजार में न बेचें। 1962 पर तुरंत संपर्क करें।',
    audioCure: 'मुर्गियों में बर्ड फ्लू की तीव्र आशंका है, कलगी नीली पड़ रही है। तुरंत फार्म सील करें और सरकारी पशुपालन विभाग को सूचित करें।'
  },

  poultry_infectious_bronchitis: {
    id: 'poultry_infectious_bronchitis',
    kingdom: 'livestock',
    category: 'poultry',
    crop: 'मुर्गी पालन (Poultry)',
    name: 'संक्रामक ब्रोंकाइटिस (Infectious Bronchitis - IB)',
    pathogen: 'Avian Coronavirus (IBV)',
    confidence: 99.2,
    severity: 'गंभीर • अंडों का छिलका टेढ़ा-मेढ़ा व उत्पादन में भारी गिरावट',
    severityClass: 'badge-amber',
    affectedArea: 'श्वसन नलियां व अंडवाहिनी (Oviduct)',
    symptoms: [
      'मुंह खोलकर घुरघुराहट के साथ सांस लेना (Gasping, coughing, rales)',
      'अंडे की गुणवत्ता खराब: छिलका पतला, खुरदुरा व विकृत (Wrinkled eggs)',
      'अंडे की जर्दी पतली पानी जैसी होना और उत्पादन 50% गिरना'
    ],
    visualPattern: 'wrinkled_egg_shell',
    organicRemedy: {
      title: 'नीलगिरी तेल व लहसुन अर्क वाष्प',
      desc: 'शेड में नीलगिरी तेल की भाप दें और पीने के पानी में लहसुन रस 5ml/L दें',
      cost: '₹40'
    },
    bioRemedy: {
      title: 'IB Live Vaccine (H120 / Ma5)',
      desc: 'पहले दिन हैचरी में आई-ड्रॉप या स्प्रे द्वारा टीका लगाएं',
      cost: '₹120/1000 खुराक'
    },
    chemicalRemedy: {
      title: 'Tylosin Tartrate 100g / Doxycycline 10%',
      desc: 'पीने के पानी में 1g प्रति 2 लीटर पानी लगातार 4-5 दिन दें',
      cost: '₹340'
    },
    spraySchedule: 'शेड में अमोनिया गैस न बनने दें और वेंटिलेशन बेहतर रखें।',
    audioCure: 'मुर्गियों में संक्रामक ब्रोंकाइटिस है, अंडे टेढ़े-मेढ़े आ रहे हैं। पानी में टाइलोसिन एंटीबायोटिक दें और वेंटिलेशन सुधारें।'
  },

  swine_classical_fever: {
    id: 'swine_classical_fever',
    kingdom: 'livestock',
    category: 'swine',
    crop: 'सुअर पालन (Pig / Swine)',
    name: 'क्लासिकल स्वाइन फीवर / हॉग कॉलरा (Classical Swine Fever - CSF)',
    pathogen: 'Pestivirus (Flaviviridae)',
    confidence: 99.6,
    severity: 'अत्यंत घातक • कान, पेट और जांघों पर जामुनी-लाल धब्बे',
    severityClass: 'badge-danger',
    affectedArea: 'रक्त वाहिकाएं, त्वचा व आंतरिक अंग',
    symptoms: [
      '106-108°F तेज बुखार व सुअरों का एक-दूसरे पर ढेर लगाकर लेटना (Huddling)',
      'कानों के किनारों, थूथन, पेट व जांघों पर जामुनी-लाल चकत्ते',
      'दस्त, उल्टी व पिछले अंगों का लड़खड़ाना'
    ],
    visualPattern: 'swine_purple_skin',
    organicRemedy: {
      title: 'सख्त बायो-सिक्योरिटी व पृथक्करण',
      desc: 'बाहरी जूठन (Swill feeding) पूरी तरह बंद करें, उबला भोजन ही दें',
      cost: '₹50'
    },
    bioRemedy: {
      title: 'CSF Cell Culture Vaccine (ICAR-IVRI अनुशंसित)',
      desc: 'सुअर के बच्चों को 2 माह की उम्र पर 1ml चमड़ी में टीका लगाएं',
      cost: 'निःशुल्क / ₹15'
    },
    chemicalRemedy: {
      title: 'सहायक उपचार (Antipyretic + Broad Spectrum)',
      desc: 'Paracetamol 10-15ml + Enrofloxacin 10ml मांस में लक्षण राहत हेतु',
      cost: '₹180'
    },
    spraySchedule: 'वार्षिक टीकाकरण अनिवार्य है। बाड़े में 2% कास्टिक सोडा से सफाई करें।',
    audioCure: 'सुअरों में क्लासिकल स्वाइन फीवर है, त्वचा पर जामुनी धब्बे दिख रहे हैं। तुरंत अलग करें और स्वाइन फीवर टीका लगवाएं।'
  },

  swine_african_fever: {
    id: 'swine_african_fever',
    kingdom: 'livestock',
    category: 'swine',
    crop: 'सुअर पालन (Pig / Swine)',
    name: 'अफ्रीकी स्वाइन फीवर (African Swine Fever - ASF)',
    pathogen: 'African Swine Fever Virus (Asfarviridae - अत्यंत प्रतिरोधी)',
    confidence: 99.8,
    severity: '100% जानलेवा • विश्वव्यापी आपातकालीन संक्रामक रोग',
    severityClass: 'badge-danger',
    affectedArea: 'प्लीहा, लिम्फ नोड्स व संपूर्ण रक्त तंत्र',
    symptoms: [
      'अचानक 105-107°F तेज बुखार और 3 से 5 दिन में बिना लक्षण मृत्यु',
      'कान, पूंछ, छाती व पेट की त्वचा का गहरा नीला-बैंगनी पड़ जाना',
      'आंतरिक अंगों (प्लीहा व लिम्फ नोड्स) में अत्यधिक रक्तस्राव'
    ],
    visualPattern: 'asf_cyanosis',
    organicRemedy: {
      title: 'शव निस्तारण व फार्म कीटनाशन',
      desc: 'शव को गहरे गड्ढे में चूने और नमक के साथ दफनाएं, जूठन कभी न खिलाएं',
      cost: '₹200'
    },
    bioRemedy: {
      title: 'कोई व्यावसायिक टीका उपलब्ध नहीं',
      desc: 'बायो-सिक्योरिटी ही एकमात्र हथियार है। फार्म सीमा पर बाड़ लगाएं।',
      cost: '₹0'
    },
    chemicalRemedy: {
      title: 'विसंक्रमण: 2% सोडियम हाइपोक्लोराइट / Virkon S',
      desc: 'पूरे फार्म और औजारों पर विरकोन-एस 1% घोल का सघन स्प्रे करें',
      cost: '₹650/kg'
    },
    spraySchedule: 'तुरंत जिले के मुख्य पशु चिकित्सा अधिकारी (CVO) को रिपोर्ट करें।',
    audioCure: 'सुअरों में अफ्रीकी स्वाइन फीवर की आशंका है। इसका कोई इलाज या टीका नहीं है, तुरंत बाड़ा बंद करें और सरकारी डॉक्टर को दिखाएं।'
  },

  equine_glanders: {
    id: 'equine_glanders',
    kingdom: 'livestock',
    category: 'equine',
    crop: 'घोड़ा, खच्चर व गधा (Equine)',
    name: 'ग्लैंडर्स / फारसी रोग (Equine Glanders)',
    pathogen: 'Burkholderia mallei (घातक जूनोटिक जीवाणु)',
    confidence: 99.8,
    severity: 'अत्यंत खतरनाक जूनोटिक (इंसानों में फैलने वाला) • कानूनी रूप से अधिसूचित',
    severityClass: 'badge-danger',
    affectedArea: 'नासिका गुहा, फेफड़े व त्वचा',
    symptoms: [
      'नाक से गाढ़ा पीला-हरा बदबूदार मवाद रिसना और नाक के पर्दे पर अल्सर (घाव) बनना',
      'घाव भरने पर विशिष्ट तारे के आकार का निशान (Star-shaped scar) छूटना',
      'जबड़े के नीचे लिम्फ नोड्स का पत्थर की तरह कड़ा होकर सूज जाना'
    ],
    visualPattern: 'glanders_nasal_ulcer',
    organicRemedy: {
      title: 'सख्त संगरोध व व्यक्तिगत सुरक्षा उपकरण (PPE)',
      desc: 'संक्रमित जानवर के डिस्चार्ज को कभी न छुएं, यह मनुष्यों के लिए जानलेवा है',
      cost: '₹300'
    },
    bioRemedy: {
      title: 'मैलीन टेस्ट (Mallein Test - सीरम जांच)',
      desc: 'घोड़ों के मेले व परिवहन से पूर्व अनिवार्य निगेटिव प्रमाण पत्र',
      cost: 'सरकारी'
    },
    chemicalRemedy: {
      title: 'इलाज कानूनी रूप से प्रतिबंधित (Glanders and Farcy Act)',
      desc: 'रोग पुष्टि होने पर मानवीय तरीके से दया-मृत्यु (Euthanasia) व गहरा दफनाना अनिवार्य',
      cost: 'सरकारी मुआवजा'
    },
    spraySchedule: 'ग्लैंडर्स पॉजिटिव पशु का तुरंत निस्तारण किया जाता है ताकि यह इंसानों में न फैले।',
    audioCure: 'घोड़े में ग्लैंडर्स रोग का संदेह है, नाक से पीप आ रही है। यह बीमारी इंसानों में भी फैलती है, तुरंत पशु चिकित्सा विभाग को सूचित करें।'
  },

  equine_strangles: {
    id: 'equine_strangles',
    kingdom: 'livestock',
    category: 'equine',
    crop: 'घोड़ा, खच्चर व टट्टू (Equine)',
    name: 'स्ट्रेंगल्स / गले की गिल्टियां (Equine Strangles)',
    pathogen: 'Streptococcus equi subsp. equi',
    confidence: 99.4,
    severity: 'गंभीर संक्रामक • सांस नली दबने से दम घुटना',
    severityClass: 'badge-danger',
    affectedArea: 'गले की लसिका ग्रंथियां (Lymph nodes)',
    symptoms: [
      'निचले जबड़े के नीचे की ग्रंथियों में बड़े दर्दनाक फोड़े बनना',
      'फोड़े पकने पर भारी मात्रा में मवाद फूटना और गर्दन सीधी रखकर खड़ा होना',
      '103-105°F तेज बुखार, दाना-पानी निगलने में भयंकर कष्ट'
    ],
    visualPattern: 'strangles_abscess',
    organicRemedy: {
      title: 'गर्म सिकाई व अलसी की पुल्टिस',
      desc: 'फोड़े पर नीम पत्ती व अलसी की गर्म पुल्टिस बांधें ताकि फोड़ा जल्दी पककर फूट जाए',
      cost: '₹40'
    },
    bioRemedy: {
      title: 'घाव की सफाई व हाइड्रोजन पेरोक्साइड धावन',
      desc: 'फोड़ा फूटने के बाद लाल दवा या हाइड्रोजन पेरोक्साइड से मवाद धोएं',
      cost: '₹50'
    },
    chemicalRemedy: {
      title: 'Procaine Penicillin G @ 22,000 IU/kg I/M',
      desc: 'पेनिसिलिन इंजेक्शन 7 से 10 दिन मांस में + Flunixin Meglumine दर्द निवारक',
      cost: '₹480'
    },
    spraySchedule: 'बीमार घोड़े की बाल्टी, लगाम व ब्रश अलग रखें। पूरी तरह ठीक होने तक अलग रखें।',
    audioCure: 'घोड़े के गले में स्ट्रेंगल्स की गिल्टी है। अलसी की पुल्टिस से फोड़ा पकाएं और पेनिसिलिन इंजेक्शन लगवाएं।'
  },

  camel_surra: {
    id: 'camel_surra',
    kingdom: 'livestock',
    category: 'camel',
    crop: 'ऊंट (Camel)',
    name: 'सर्रा / तीबरसा रोग (Trypanosomiasis / Surra in Camels)',
    pathogen: 'Trypanosoma evansi (रक्त परजीवी - मक्खियों द्वारा प्रसार)',
    confidence: 99.2,
    severity: 'गंभीर दीर्घकालिक • कूबड़ का पिघलना व भारी दुर्बलता',
    severityClass: 'badge-danger',
    affectedArea: 'रक्त, कूबड़ (Hump) व तंत्रिका तंत्र',
    symptoms: [
      'रुक-रुक कर आने वाला बुखार, खून की भारी कमी (Anemia)',
      'ऊंट के कूबड़ (Hump) का आकार बिल्कुल घट जाना और लटक जाना',
      'पैरों व पेट के नीचे सूजन (Edema), कमजोरी और बाल झड़ना'
    ],
    visualPattern: 'surra_hump_wasting',
    organicRemedy: {
      title: 'नीम तेल व कैम्फर मक्खी रोधी लेप',
      desc: 'डंक मारने वाली मक्खियों (Tabanus flies) से बचाव हेतु नीम तेल का छिड़काव',
      cost: '₹60'
    },
    bioRemedy: {
      title: 'गुड़, तिल व मेथी पौष्टिक लड्डू',
      desc: 'ऊंट की रोग प्रतिरोधक क्षमता बढ़ाने के लिए प्रतिदिन 1kg देसी लड्डू दें',
      cost: '₹120'
    },
    chemicalRemedy: {
      title: 'Quinapyramine Sulfate + Chloride (उदा: Triquin / Antrycide Pro-salt)',
      desc: '10ml चमड़ी या मांस में एक बार + B-Complex इंजेक्शन 20ml',
      cost: '₹350'
    },
    spraySchedule: 'बरसात के मौसम में मक्खियों के प्रकोप से पहले प्रोफेलेक्टिक टीका लगवाएं।',
    audioCure: 'ऊंट में सर्रा तीबरसा का असर है, कूबड़ पिघल रहा है। ट्राइक्विन इंजेक्शन तुरंत लगवाएं और मक्खियों से बचाव करें।'
  },

  paddy_sheath_blight: {
    id: 'paddy_sheath_blight',
    kingdom: 'crop',
    category: 'cereals',
    crop: 'धान (Paddy / Rice)',
    name: 'धान का शीथ ब्लाइट / पर्णच्छद झुलसा (Rice Sheath Blight)',
    pathogen: 'Rhizoctonia solani (कवक / मृदा जनित फफूंद)',
    confidence: 99.4,
    severity: 'गंभीर • पानी की सतह से पत्तों तक सांप जैसी चित्तीदार धारियां',
    severityClass: 'badge-danger',
    affectedArea: 'तने का पर्णच्छद व पत्तियां',
    symptoms: [
      'पानी की सतह के पास तने के छिलके (Sheath) पर अंडाकार या सांप की केंचुल जैसे धब्बे',
      'धब्बों का केंद्र धूसर-सफेद और किनारा गहरा भूरा-बैंगनी होना',
      'संक्रमण ऊपर बढ़कर बालियों को सुखा देता है'
    ],
    visualPattern: 'sheath_blight_snake_skin',
    organicRemedy: {
      title: 'पंचगव्य व स्यूडोमोनास घोल',
      desc: 'पंचगव्य 30ml/L + स्यूडोमोनास फ्लोरीसेंस 10g/L पानी में मिलाकर छिड़कें',
      cost: '₹60/एकड़'
    },
    bioRemedy: {
      title: 'Trichoderma harzianum 2% WP',
      desc: '1kg प्रति एकड़ 50kg गोबर खाद में मिलाकर खेत में डालें',
      cost: '₹160/kg'
    },
    chemicalRemedy: {
      title: 'Hexaconazole 5% SC @ 2ml/L (उदा: Contaf Plus)',
      desc: 'या Validamycin 3% L @ 2.5ml/L (500ml प्रति 200L पानी प्रति एकड़)',
      cost: '₹380/500ml'
    },
    spraySchedule: 'कल्ले फूटने और बाली निकलने की अवस्था पर पानी की सतह को भिगोते हुए स्प्रे करें।',
    audioCure: 'धान में शीथ ब्लाइट है, तने पर चित्तीदार धब्बे दिख रहे हैं। तुरंत हेक्साकोनाज़ोल 2 मिली या वैलिडामाइसिन का छिड़काव करें।'
  },

  paddy_false_smut: {
    id: 'paddy_false_smut',
    kingdom: 'crop',
    category: 'cereals',
    crop: 'धान (Paddy / Rice)',
    name: 'धान का आभासी कंडवा / लेदा रोग (Rice False Smut)',
    pathogen: 'Ustilaginoidea virens (फूल अवस्था पर कवक संक्रमण)',
    confidence: 98.9,
    severity: 'मध्यम से गंभीर • दाने पीले-हरे मखमली गोलों में बदल जाते हैं',
    severityClass: 'badge-amber',
    affectedArea: 'बाली के दाने',
    symptoms: [
      'बाली के कुछ दाने बड़े पीले-नारंगी मखमली गोलों (Smut balls) में बदल जाते हैं',
      'बाद में इन गोलों का रंग हरा-काला होकर चूर्ण उड़ने लगता है',
      'चावल की गुणवत्ता व बाजार भाव में भारी गिरावट'
    ],
    visualPattern: 'false_smut_velvet_balls',
    organicRemedy: {
      title: 'खट्टी छाछ व हींग स्प्रे',
      desc: 'खट्टी छाछ 50ml/L फूल आने से पहले छिड़कें',
      cost: '₹30/एकड़'
    },
    bioRemedy: {
      title: 'बीज शोधन: Thiram 75% WP @ 2.5g/kg',
      desc: 'प्रमाणित बीज बोएं और नर्सरी से पहले बीज उपचार करें',
      cost: '₹40'
    },
    chemicalRemedy: {
      title: 'Copper Oxychloride 50% WP (500g) + Propiconazole (200ml)',
      desc: 'प्रति एकड़ 200L पानी में बूटिंग (बाली निकलने से ठीक पहले) अवस्था पर छिड़कें',
      cost: '₹460/एकड़'
    },
    spraySchedule: 'फूल खिलने के बाद छिड़काव बेअसर रहता है, गभोट अवस्था में ही स्प्रे करें।',
    audioCure: 'धान में झूठा कंडवा लेदा रोग है, दाने मखमली पीले गोले बन गए हैं। अगली बार गभोट अवस्था में कॉपर ऑक्सीक्लोराइड का स्प्रे करें।'
  },

  maize_turcicum_blight: {
    id: 'maize_turcicum_blight',
    kingdom: 'crop',
    category: 'cereals',
    crop: 'मक्का (Maize / Corn)',
    name: 'मक्का का टर्सिकम पत्ती झुलसा (Turcicum Leaf Blight / Northern Corn Blight)',
    pathogen: 'Exserohilum turcicum (कवक / Fungal Leaf Blight)',
    confidence: 99.1,
    severity: 'गंभीर • पत्तियां नाव के आकार में जलकर सूख जाती हैं',
    severityClass: 'badge-danger',
    affectedArea: 'पत्तियां व भुट्टे के आवरण',
    symptoms: [
      'पत्तियों पर नाव या सिगार के आकार के लंबे (2.5 से 15 सेमी) भूरे-धूसर धब्बे',
      'रोग बढ़ने पर पूरी पत्ती झुलसकर भूसे जैसी सूख जाती है',
      'भुट्टे में दाने छोटे और सिकुड़े रह जाते हैं'
    ],
    visualPattern: 'turcicum_cigar_lesions',
    organicRemedy: {
      title: 'दशपर्णी अर्क व नीम तेल स्प्रे',
      desc: '10,000 PPM नीम तेल @ 3ml/L + स्यूडोमोनास 5g/L',
      cost: '₹55/एकड़'
    },
    bioRemedy: {
      title: 'Trichoderma viride बीज उपचार @ 10g/kg',
      desc: 'बुवाई पूर्व बीज उपचार से प्राथमिक संक्रमण रुकता है',
      cost: '₹20'
    },
    chemicalRemedy: {
      title: 'Mancozeb 75% WP @ 2.5g/L (उदा: Dithane M-45)',
      desc: 'या Azoxystrobin 18.2% + Difenoconazole 11.4% SC (एमिस्टार टॉप) @ 1ml/L',
      cost: '₹540/200ml'
    },
    spraySchedule: 'निचली पत्तियों पर पहला धब्बा दिखते ही स्प्रे करें। 12 दिन बाद दोहराएं।',
    audioCure: 'मक्के में टर्सिकम पत्ती झुलसा है, पत्तियों पर नाव जैसे बड़े धब्बे हैं। तुरंत मैंकोजेब या एमिस्टार टॉप का छिड़काव करें।'
  },

  barley_powdery_mildew: {
    id: 'barley_powdery_mildew',
    kingdom: 'crop',
    category: 'cereals',
    crop: 'जौ (Barley)',
    name: 'जौ का चूर्णिल आसिता / पाउडरी मिल्ड्यू (Barley Powdery Mildew)',
    pathogen: 'Blumeria graminis f. sp. hordei',
    confidence: 98.7,
    severity: 'मध्यम से गंभीर • पत्तियों पर सफेद आटे जैसा चूर्ण',
    severityClass: 'badge-amber',
    affectedArea: 'पत्तियां व तना',
    symptoms: [
      'पत्तियों और तने की ऊपरी सतह पर सफेद रुई या आटे जैसे धब्बे',
      'धब्बे फैलकर पूरी पत्ती को ढक लेते हैं और बाद में भूरे हो जाते हैं',
      'पौधे की प्रकाश संश्लेषण क्षमता रुक जाती है'
    ],
    visualPattern: 'powdery_mildew_white_coating',
    organicRemedy: {
      title: 'दूध व बेकिंग सोडा घोल',
      desc: '100ml कच्चा दूध + 5g मीठा सोडा प्रति लीटर पानी में मिलाकर धूप में छिड़कें',
      cost: '₹35/एकड़'
    },
    bioRemedy: {
      title: 'Ampelomyces quisqualis बायो-फंगीसाइड',
      desc: '5g प्रति लीटर पानी में घोलकर छिड़कें',
      cost: '₹180/kg'
    },
    chemicalRemedy: {
      title: 'Wettable Sulphur 80% WDG (उदा: सल्फेक्स) @ 3g/L',
      desc: 'या Propiconazole 25% EC @ 1ml/L (200ml प्रति एकड़)',
      cost: '₹280/kg'
    },
    spraySchedule: 'तापमान 20-25°C और शुष्क मौसम में रोग तेजी से फैलता है। लक्षण दिखते ही गंधक का स्प्रे करें।',
    audioCure: 'जौ की पत्तियों पर सफेद आटे जैसा पाउडरी मिल्ड्यू है। घुलनशील गंधक 3 ग्राम प्रति लीटर या प्रोपिकोनाज़ोल का छिड़काव करें।'
  },

  chili_leaf_curl: {
    id: 'chili_leaf_curl',
    kingdom: 'crop',
    category: 'vegetables',
    crop: 'मिर्च (Chili / Pepper)',
    name: 'मिर्च का पर्ण कुंचन व मुरड़िया रोग (Chili Leaf Curl & Murda Disease)',
    pathogen: 'Chilli Leaf Curl Virus (ChiLCV - सफेद मक्खी द्वारा) + थ्रिप्स व माइट',
    confidence: 99.5,
    severity: 'अत्यंत गंभीर • पत्तियां नाव जैसी मुड़कर पौधा बौना रह जाता है',
    severityClass: 'badge-danger',
    affectedArea: 'शीर्ष पत्तियां व कलियां',
    symptoms: [
      'पत्तियां ऊपर की ओर नाव जैसी मुड़ना (थ्रिप्स/वायरस) या नीचे की ओर उल्टी मुड़ना (माइट)',
      'पौधे की बढ़वार रुकना, पत्तियां छोटी, मोटी व कुरकुरी होना',
      'फूल झड़ जाना और मिर्च न लगना'
    ],
    visualPattern: 'chili_curled_leaves',
    organicRemedy: {
      title: 'खट्टी छाछ + हींग + 10,000 PPM नीम तेल',
      desc: '50ml खट्टी छाछ + 3ml नीम तेल प्रति लीटर पानी हर 7 दिन पर छिड़कें',
      cost: '₹45/एकड़'
    },
    bioRemedy: {
      title: 'पीले और नीले चिपचिपे कार्ड (Sticky Traps)',
      desc: 'प्रति एकड़ 15 पीले और 15 नीले स्टिकी ट्रैप लगाएं',
      cost: '₹150/एकड़'
    },
    chemicalRemedy: {
      title: 'Diafenthiuron 50% WP (पेगासस) @ 1.25g/L',
      desc: '+ माइट्स हेतु: Spiromesifen 22.9% SC (ओबेरॉन) @ 1ml/L',
      cost: '₹550/100g'
    },
    spraySchedule: 'शुरुआती अवस्था से ही रस चूसक कीटों का नियंत्रण करें।',
    audioCure: 'मिर्च में मुरड़िया पत्ती मरोड़ा रोग है। पीले चिपचिपे कार्ड लगाएं और डायाफेन्थियुरॉन तथा ओबेरॉन का छिड़काव करें।'
  },

  cabbage_diamondback_moth: {
    id: 'cabbage_diamondback_moth',
    kingdom: 'crop',
    category: 'vegetables',
    crop: 'पत्तागोभी व फूलगोभी (Cabbage & Cauliflower)',
    name: 'पत्तागोभी का डायमंडबैक कीट / सुंडी (Diamondback Moth - DBM)',
    pathogen: 'Plutella xylostella (कीटनाशक प्रतिरोधी छोटी हरी इल्ली)',
    confidence: 99.7,
    severity: 'अत्यंत गंभीर • पत्तियों में छलनी जैसे अनगिनत छेद',
    severityClass: 'badge-danger',
    affectedArea: 'पत्तियां व गोभी का बंडल',
    symptoms: [
      'पत्तियों की निचली सतह पर हरी छोटी इल्लियां जो छूने पर धागे से लटक जाती हैं',
      'पत्तियों की ऊपरी त्वचा छोड़कर खिड़की जैसे पारदर्शी छेद (Windowing)',
      'गोभी का बंडल या फूल पूरी तरह छलनी होकर नष्ट हो जाना'
    ],
    visualPattern: 'dbm_windowing_holes',
    organicRemedy: {
      title: 'नीम बीज गिरी अर्क (NSKE 5%)',
      desc: '50g नीम बीज पाउडर 1 लीटर पानी में रात भर भिगोकर छानकर स्प्रे करें',
      cost: '₹40/एकड़'
    },
    bioRemedy: {
      title: 'Bacillus thuringiensis (Bt var. kurstaki) @ 2g/L',
      desc: 'शाम के समय पत्तियों की निचली सतह पर अच्छी तरह छिड़कें',
      cost: '₹220/500g'
    },
    chemicalRemedy: {
      title: 'Chlorantraniliprole 18.5% SC (कोराजन) @ 0.3ml/L (60ml/एकड़)',
      desc: 'या Spinetoram 11.7% SC @ 1ml/L',
      cost: '₹680/60ml'
    },
    spraySchedule: 'कीटनाशकों को बदल-बदल कर प्रयोग करें ताकि कीट में प्रतिरोधक क्षमता न बने।',
    audioCure: 'गोभी में डायमंडबैक सुंडी पत्तों को छलनी कर रही है। शाम को कोराजन 0.3 मिली प्रति लीटर या बीटी का छिड़काव करें।'
  },

  garlic_rust: {
    id: 'garlic_rust',
    kingdom: 'crop',
    category: 'vegetables',
    crop: 'लहसुन (Garlic)',
    name: 'लहसुन का रतुआ रोग (Garlic Rust)',
    pathogen: 'Puccinia allii (कवक / Allium Rust)',
    confidence: 99.0,
    severity: 'गंभीर • पत्तियां पीली पड़कर सूखती हैं, कंद छोटा रह जाता है',
    severityClass: 'badge-danger',
    affectedArea: 'पत्तियां व तना',
    symptoms: [
      'पत्तियों पर छोटे सफेद धब्बे जो बाद में नारंगी-लाल फफोले बन जाते हैं',
      'फफोले फूटने पर नारंगी चूर्ण निकलता है और पत्तियां पूरी तरह सूख जाती हैं',
      'लहसुन की गांठों का वजन 50% तक कम हो जाना'
    ],
    visualPattern: 'garlic_orange_pustules',
    organicRemedy: {
      title: 'गाय का ताजा गोमूत्र + हींग घोल',
      desc: '100ml गोमूत्र + 2g हींग प्रति लीटर पानी में मिलाकर स्प्रे करें',
      cost: '₹20'
    },
    bioRemedy: {
      title: 'Pseudomonas fluorescens 1% WP @ 5g/L',
      desc: 'फसल पर 15 दिन के अंतराल पर दो बार छिड़कें',
      cost: '₹140/kg'
    },
    chemicalRemedy: {
      title: 'Tebuconazole 50% + Trifloxystrobin 25% WG (नेटीवो) @ 0.7g/L',
      desc: 'या Mancozeb 75% WP @ 2.5g/L (500g प्रति एकड़)',
      cost: '₹580/100g'
    },
    spraySchedule: 'ओस सूखने के बाद ही स्प्रे करें। सिलिकॉन चिपको 5ml प्रति 15L टंकी में अवश्य मिलाएं।',
    audioCure: 'लहसुन में रतुआ रोग है, पत्तियों पर नारंगी फफोले हैं। नेटीवो 0.7 ग्राम प्रति लीटर या मैंकोजेब का सिलिकॉन चिपको के साथ छिड़काव करें।'
  },

  mango_powdery_mildew: {
    id: 'mango_powdery_mildew',
    kingdom: 'crop',
    category: 'fruits',
    crop: 'आम (Mango)',
    name: 'आम का चूर्णिल आसिता / बौर सड़न (Mango Powdery Mildew)',
    pathogen: 'Oidium mangiferae (कवक / Blossom Blight)',
    confidence: 99.4,
    severity: 'अत्यंत गंभीर • बौर सूखकर गिर जाता है, फल नहीं बनते',
    severityClass: 'badge-danger',
    affectedArea: 'बौर (Inflorescence) व छोटी पत्तियां',
    symptoms: [
      'बौर (फूलों के गुच्छों), नई पत्तियों और छोटे टिकोलों पर सफेद चूर्ण दिखना',
      'संक्रमित बौर भूरा-काला होकर सूख जाता है और हवा से झड़ जाता है',
      'फल बनने की दर 80-90% गिर जाना'
    ],
    visualPattern: 'mango_powdery_panicle',
    organicRemedy: {
      title: 'खट्टी छाछ व नीम तेल अर्क',
      desc: 'खट्टी छाछ 50ml + नीम तेल 3ml प्रति लीटर पानी बौर निकलने पर स्प्रे करें',
      cost: '₹50'
    },
    bioRemedy: {
      title: 'Ampelomyces quisqualis बायो-कवकनाशी',
      desc: '5g प्रति लीटर पानी में मिलाकर बौर पर छिड़कें',
      cost: '₹200/kg'
    },
    chemicalRemedy: {
      title: 'Hexaconazole 5% EC @ 1ml/L या Dinocap 48% EC @ 1ml/L',
      desc: 'या घुलनशील गंधक (Wettable Sulphur 80%) @ 2g/L पानी',
      cost: '₹340/500ml'
    },
    spraySchedule: 'पहला स्प्रे बौर खिलने से पहले, दूसरा फल सेट होने पर करें। पूर्ण फूल खिलने पर मधुमक्खी बचाने हेतु स्प्रे न करें।',
    audioCure: 'आम के बौर पर सफेद चूर्णिल फफूंद है। बौर बचाने के लिए तुरंत हेक्साकोनाज़ोल 1 मिली या घुलनशील गंधक 2 ग्राम का छिड़काव करें।'
  },

  banana_bunchy_top: {
    id: 'banana_bunchy_top',
    kingdom: 'crop',
    category: 'fruits',
    crop: 'केला (Banana)',
    name: 'केले का गुच्छा शीर्ष / बंची टॉप (Banana Bunchy Top Virus - BBTV)',
    pathogen: 'Banana Bunchy Top Babuvirus (केला माहू / Pentalonia nigronervosa द्वारा)',
    confidence: 99.5,
    severity: 'अत्यंत गंभीर • पौधा बौना रहकर शीर्ष पर पत्तियों का गुच्छा बन जाता है',
    severityClass: 'badge-danger',
    affectedArea: 'पौधे का शीर्ष भाग व पत्तियां',
    symptoms: [
      'नई पत्तियां छोटी, संकरी, खड़ी और शीर्ष पर एक साथ गुच्छे के रूप में निकलना',
      'पत्ती की नसों पर गहरे हरे रंग के डॉट-डैश (Morse code streaks) धारियां',
      'पौधे में घार (फल) बिल्कुल नहीं निकलती'
    ],
    visualPattern: 'bunchy_top_rosette',
    organicRemedy: {
      title: 'संक्रमित पौधे को समूल उखाड़ना (Eradication)',
      desc: 'संक्रमित पौधे को खोदकर जलाएं, मिट्टी में 500g चूना डालें',
      cost: 'शारीरिक श्रम'
    },
    bioRemedy: {
      title: 'Tissue Culture प्रमाणित रोगमुक्त पौधे',
      desc: 'केवल वायरस-मुक्त लैब प्रमाणित सकर्स या टिश्यू कल्चर पौधे ही लगाएं',
      cost: '₹18/पौधा'
    },
    chemicalRemedy: {
      title: 'माहू कीट नियंत्रण: Thiamethoxam 25% WG @ 0.3g/L',
      desc: 'या Imidacloprid 17.8% SL @ 0.5ml/L पर्ण कुंडलियों में स्प्रे करें',
      cost: '₹220/100ml'
    },
    spraySchedule: 'संक्रमित पौधे से कभी सकर्स न लें। पौधे को उखाड़ने से पहले माहू पर कीटनाशक स्प्रे करें।',
    audioCure: 'केले में बंची टॉप वायरस है, पत्तियां ऊपर गुच्छा बन गई हैं। रोगी पौधे को उखाड़कर नष्ट करें और माहू कीट पर थायमेथोक्सम का छिड़काव करें।'
  },

  groundnut_rust: {
    id: 'groundnut_rust',
    kingdom: 'crop',
    category: 'oilseeds',
    crop: 'मूंगफली (Groundnut / Peanut)',
    name: 'मूंगफली का रतुआ रोग (Groundnut Rust)',
    pathogen: 'Puccinia arachidis (कवक / Fungal Rust)',
    confidence: 98.9,
    severity: 'गंभीर • टिक्का रोग के साथ मिलकर 70% फसल नष्ट',
    severityClass: 'badge-danger',
    affectedArea: 'पत्तियां',
    symptoms: [
      'पत्तियों की निचली सतह पर नारंगी-भूरे रंग के उभरे हुए दानेदार फफोले (Pustules)',
      'ऊपरी सतह पर पीले धब्बे बनते हैं और पत्तियां मुड़कर सूख जाती हैं',
      'दानों का वजन व तेल की मात्रा कम हो जाना'
    ],
    visualPattern: 'groundnut_rust_pustules',
    organicRemedy: {
      title: 'खट्टी छाछ व हींग घोल',
      desc: '15 दिन पुरानी खट्टी छाछ 50ml/L में 2g हींग मिलाकर छिड़कें',
      cost: '₹25/एकड़'
    },
    bioRemedy: {
      title: 'Verticillium lecanii बायो-फंगीसाइड',
      desc: '5g प्रति लीटर पानी में मिलाकर पत्तियों की निचली सतह पर छिड़कें',
      cost: '₹190/kg'
    },
    chemicalRemedy: {
      title: 'Tebuconazole 25.9% EC (फॉलिकुर) @ 1.25ml/L',
      desc: 'या Chlorothalonil 75% WP (कवच) @ 2g/L (400g प्रति एकड़)',
      cost: '₹480/एकड़'
    },
    spraySchedule: 'बुवाई के 40-45 दिन बाद पहला स्प्रे करें। 15 दिन बाद आवश्यकतानुसार दोहराएं।',
    audioCure: 'मूंगफली में रतुआ रोग है, पत्तों के नीचे नारंगी फफोले हैं। टेबुकोनाज़ोल सवा मिली या क्लोरोथैलोनिल का छिड़काव करें।'
  },

  soybean_yellow_mosaic: {
    id: 'soybean_yellow_mosaic',
    kingdom: 'crop',
    category: 'oilseeds',
    crop: 'सोयाबीन (Soybean)',
    name: 'सोयाबीन पीला मोज़ेक विषाणु (Soybean Yellow Mosaic Virus - YMV)',
    pathogen: 'Mungbean Yellow Mosaic India Virus (सफेद मक्खी द्वारा प्रसार)',
    confidence: 99.4,
    severity: 'अत्यंत गंभीर • पत्तियां पीली पड़कर फलियों में दाने नहीं बनते',
    severityClass: 'badge-danger',
    affectedArea: 'पत्तियां व फलियां',
    symptoms: [
      'पत्तियों पर चमकीले पीले और हरे रंग के चित्तीदार धब्बे (Mosaic pattern)',
      'संक्रमण बढ़ने पर पूरी पत्तियां सुनहरी पीली होकर सूख जाती हैं',
      'फलियां छोटी, चपटी और बिना दाने की रह जाती हैं'
    ],
    visualPattern: 'soybean_mosaic_yellowing',
    organicRemedy: {
      title: 'नीम तेल 10,000 PPM @ 3ml/L',
      desc: '+ 15 पीले चिपचिपे ट्रैप प्रति एकड़ लगाएं',
      cost: '₹60/एकड़'
    },
    bioRemedy: {
      title: 'Beauveria bassiana बायो-इन्सेक्टिसाइड',
      desc: '5g प्रति लीटर पानी में मिलाकर सफेद मक्खी पर स्प्रे करें',
      cost: '₹160/kg'
    },
    chemicalRemedy: {
      title: 'Thiamethoxam 12.6% + Lambda Cyhalothrin 9.5% ZC (अलिका) @ 0.5ml/L',
      desc: 'या Acetamiprid 20% SP @ 0.5g/L (80g/एकड़)',
      cost: '₹380/100ml'
    },
    spraySchedule: 'बीज उपचार: Thiamethoxam 30% FS @ 10ml/kg बीज। फसल में सफेद मक्खी दिखते ही तुरंत स्प्रे करें।',
    audioCure: 'सोयाबीन में पीला मोज़ेक रोग है। पीले स्टिकी ट्रैप लगाएं और सफेद मक्खी को रोकने के लिए अलिका या थायमेथोक्सम का छिड़काव करें।'
  },

  rubber_powdery_mildew: {
    id: 'rubber_powdery_mildew',
    kingdom: 'crop',
    category: 'cash',
    crop: 'रबड़ (Natural Rubber)',
    name: 'रबड़ का चूर्णिल आसिता / पाउडरी मिल्ड्यू (Rubber Powdery Mildew)',
    pathogen: 'Oidium heveae',
    confidence: 98.8,
    severity: 'गंभीर • नई कोमल पत्तियों का गिरना व लेटेक्स में 30% कमी',
    severityClass: 'badge-danger',
    affectedArea: 'नई कोमल पत्तियां',
    symptoms: [
      'नई निकली कोमल पत्तियों पर सफेद चूर्णिल फफूंद की परत',
      'पत्तियां मुड़कर काली हो जाती हैं और समय से पहले गिर जाती हैं (Secondary leaf fall)',
      'रबड़ के दूध (Latex yield) में भारी कमी'
    ],
    visualPattern: 'rubber_powdery_leaves',
    organicRemedy: {
      title: 'गंधक धूमन (Sulphur Dusting)',
      desc: 'डस्टिंग सल्फर 325 मेश @ 12kg प्रति एकड़ सुबह ओस के समय ब्लोअर से बुरकें',
      cost: '₹350/एकड़'
    },
    bioRemedy: {
      title: 'सहनशील क्लोन का चयन (उदा: RRII 105, RRII 414)',
      desc: 'रोग प्रतिरोधी रबड़ क्लोन का ही रोपण करें',
      cost: 'प्राकृतिक'
    },
    chemicalRemedy: {
      title: 'Propiconazole 25% EC @ 1ml/L',
      desc: 'या Triadimefon 25% WP @ 1g/L पानी में घोलकर फोलियर स्प्रे',
      cost: '₹420/200ml'
    },
    spraySchedule: 'पत्ते निकलने के समय (फरवरी-मार्च) 10 दिन के अंतराल पर 3-4 बार सल्फर डस्टिंग करें।',
    audioCure: 'रबड़ के नए पत्तों पर सफेद चूर्णिल फफूंद है। सल्फर डस्टिंग करें या प्रोपिकोनाज़ोल का छिड़काव करें।'
  },

  coffee_berry_disease: {
    id: 'coffee_berry_disease',
    kingdom: 'crop',
    category: 'spices',
    crop: 'कॉफी (Coffee Arabica & Robusta)',
    name: 'कॉफी बेरी रोग / फल सड़न (Coffee Berry Disease - CBD)',
    pathogen: 'Colletotrichum kahawae (कवक)',
    confidence: 99.4,
    severity: 'अत्यंत गंभीर • हरे फल सड़कर काले पड़ जाते हैं और 70% फसल नष्ट',
    severityClass: 'badge-danger',
    affectedArea: 'कॉफी फल (Berries) व टहनियां',
    symptoms: [
      'हरी कच्ची बेरी पर गहरे काले धंसे हुए घाव (Anthracnose lesions)',
      'फल समय से पहले सूखकर ममीकृत (Mummified berries) होकर काले गिर जाते हैं',
      'फूलों और टहनियों पर भी काले धब्बे दिखना'
    ],
    visualPattern: 'coffee_berry_black_rot',
    organicRemedy: {
      title: 'बोर्डो मिश्रण 1% (Bordeaux Mixture 1%)',
      desc: '1kg कॉपर सल्फेट + 1kg अनबुझा चूना 100 लीटर पानी में मिलाकर स्प्रे करें',
      cost: '₹120/100L'
    },
    bioRemedy: {
      title: 'स्यूडोमोनास फ्लोरीसेंस 1% WP @ 5g/L',
      desc: 'मानसून से पूर्व और बाद में सघन छिड़काव',
      cost: '₹150/kg'
    },
    chemicalRemedy: {
      title: 'Copper Oxychloride 50% WP @ 3g/L + Pyraclostrobin 20% WG @ 1g/L',
      desc: 'प्रति एकड़ 200 लीटर पानी में मिलाकर फल बनने के समय छिड़कें',
      cost: '₹550/एकड़'
    },
    spraySchedule: 'वर्षा ऋतु के दौरान 3-4 सप्ताह के अंतराल पर नियमित बोर्डो स्प्रे करें।',
    audioCure: 'कॉफी के फलों पर काला सड़न रोग है। बोर्डो मिश्रण 1% या कॉपर ऑक्सीक्लोराइड का छिड़काव करें।'
  },

  tea_red_rust: {
    id: 'tea_red_rust',
    kingdom: 'crop',
    category: 'spices',
    crop: 'चाय (Tea)',
    name: 'चाय का लाल रतुआ रोग (Tea Red Rust)',
    pathogen: 'Cephaleuros virescens (परजीवी शैवाल / Algal Parasite)',
    confidence: 98.7,
    severity: 'मध्यम से गंभीर • टहनियों व पत्तियों पर मखमली नारंगी-लाल चकत्ते',
    severityClass: 'badge-amber',
    affectedArea: 'पत्तियां व तने',
    symptoms: [
      'पत्तियों और छोटी टहनियों पर गोलाकार मखमली नारंगी-लाल रतुआ जैसे धब्बे',
      'संक्रमित टहनी की छाल फट जाती है और नई पत्तियां आना बंद हो जाती हैं',
      'पौधे की शक्ति क्षीण होकर चाय की पत्ती उपज में भारी गिरावट'
    ],
    visualPattern: 'tea_orange_algal_spots',
    organicRemedy: {
      title: 'संतुलित पोटाश पोषण व जल निकासी',
      desc: 'म्यूरेट ऑफ पोटाश (MOP) खाद दें और छायादार पेड़ों की छंटाई करें',
      cost: '₹80'
    },
    bioRemedy: {
      title: 'तांबा आधारित बोर्डो मिश्रण 0.5%',
      desc: 'छंटाई (Pruning) के तुरंत बाद कटी शाखाओं पर लेप करें',
      cost: '₹70'
    },
    chemicalRemedy: {
      title: 'Copper Oxychloride 50% WP (ब्लाइटॉक्स) @ 2.5g/L',
      desc: 'प्रति एकड़ 500g दवा 200L पानी में घोलकर टहनियों को भिगोते हुए स्प्रे करें',
      cost: '₹340/500g'
    },
    spraySchedule: 'मई-जून में शैवाल बीजाणु बनने के समय 15 दिन के अंतर पर 2 स्प्रे करें।',
    audioCure: 'चाय की टहनियों पर नारंगी-लाल शैवाल का रतुआ है। छंटाई के बाद कॉपर ऑक्सीक्लोराइड का छिड़काव करें।'
  },

  cauliflower_clubroot: {
    id: 'cauliflower_clubroot',
    kingdom: 'crop',
    category: 'vegetables',
    crop: 'फूलगोभी व पत्तागोभी (Cole Crops)',
    name: 'गोभी का क्लब्रूट / गांठ रोग (Cauliflower & Cabbage Clubroot)',
    pathogen: 'Plasmodiophora brassicae (मृदा जनित प्रोटोजोआ परजीवी)',
    confidence: 99.3,
    severity: 'अत्यंत गंभीर • जड़ों में विकृत गांठें व पौधे का मुरझाना',
    severityClass: 'badge-danger',
    affectedArea: 'जड़ें (Roots)',
    symptoms: [
      'दोपहर की धूप में पौधे की पत्तियां मुरझाना और रात में पुनः सामान्य दिखना',
      'पौधे को उखाड़ने पर जड़ों में बड़ी उबड़-खाबड़ गांठें (Club-shaped root galls) दिखना',
      'पौधा पीला पड़कर फूल नहीं बना पाता और सूख जाता है'
    ],
    visualPattern: 'clubroot_root_galls',
    organicRemedy: {
      title: 'मिट्टी में बुझा चूना (Agricultural Lime)',
      desc: 'अम्लीय मिट्टी में 1 से 2 टन चूना प्रति हेक्टेयर मिलाकर pH 7.2 से ऊपर करें',
      cost: '₹400/एकड़'
    },
    bioRemedy: {
      title: 'Trichoderma viride + नीम खली 200kg/एकड़',
      desc: 'रोपाई पूर्व खेत की तैयारी में जमीन में अच्छी तरह मिलाएं',
      cost: '₹800/एकड़'
    },
    chemicalRemedy: {
      title: 'Fluazinam 39.5% SC @ 2ml/L या Cyazofamid @ 1.5ml/L',
      desc: 'रोपाई के समय पौधों की जड़ों के पास ड्रेंचिंग (Drenching) करें',
      cost: '₹620/100ml'
    },
    spraySchedule: 'फसल चक्र अपनाएं: कम से कम 4-5 साल तक सरसों-गोभी कुल की फसलें न लगाएं।',
    audioCure: 'गोभी की जड़ों में गांठ बन रही है और पौधा मुरझा रहा है। मिट्टी में चूना मिलाकर pH बढ़ाएं और फ्लूएज़िनम से जड़ों में ड्रेंचिंग करें।'
  },
'''

filepath = 'js/data/universal-diseases.js'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

target = '};\n\n/**\n * Returns all diseases as a flat array for search and auto-complete'
if target in content:
    updated = content.replace(target, new_diseases_code.strip() + '\n};\n\n/**\n * Returns all diseases as a flat array for search and auto-complete')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(updated)
    print("SUCCESS: Appended 30 global diseases to UNIVERSAL_DISEASES!")
else:
    # Try alternate target
    target2 = '};\n\nexport function getAllDiseases()'
    if target2 in content:
        updated = content.replace(target2, new_diseases_code.strip() + '\n};\n\nexport function getAllDiseases()')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(updated)
        print("SUCCESS: Appended with target2!")
    else:
        print("ERROR: Target marker not found in file")
