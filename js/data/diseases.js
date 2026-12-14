/**
 * AgroSense AI — crop disease and pest database
 *
 * Two things depend on this file:
 *   1. engine/diagnose.js scores a scan against these records. It combines on-device
 *      image features (engine/vision.js) with the farmer's answers to a symptom
 *      questionnaire and returns a *ranked* top three with an honest confidence
 *      number — never one confident-looking answer, because a wrong single answer
 *      here costs a farmer a spray, a season, or both.
 *   2. The stage `watch` lists in data/crops.js reference these ids, so every pest
 *      name shown on the dashboard or in the calendar is translated here, once.
 *
 * Records come in two depths, and the difference is visible in the UI:
 *   full   has `features`, `q`, `symptoms`, `favours` and `manage`. Can be diagnosed,
 *          has a detail page, and can be recommended a management plan.
 *   brief  name, type and hosts only, flagged `brief: true`. The calendar can still
 *          say "watch for this" in the farmer's language, but the UI must not invent
 *          a management plan it does not have — it points to the KVK and the Kisan
 *          Call Centre instead.
 *
 * Nothing in here is a substitute for a laboratory test or a KVK visit, and every
 * screen that shows a diagnosis says so.
 */

/* --------------------------------------------------------------- vocabularies */

/**
 * One shared vocabulary for both halves of the diagnosis, so vision output and
 * questionnaire answers score against the same record fields without a mapping
 * layer in between. engine/vision.js emits `pattern` and `hue` values from this
 * list; the questionnaire offers the same values as options.
 */
export const HUES = ['yellow', 'orange', 'brown', 'dark-brown', 'black', 'white', 'grey', 'purple', 'red', 'none'];

export const PATTERNS = [
  'spots', 'concentric-rings', 'blotches', 'streaks', 'mosaic', 'powder', 'mould',
  'yellowing', 'wilting', 'holes', 'rot', 'galls', 'webbing', 'insects', 'gum', 'boring',
];

export const PARTS = ['leaf', 'stem', 'fruit', 'root', 'flower', 'whole-plant', 'tuber', 'ear'];

export const DISTRIBUTION = [
  'lower-leaves', 'upper-leaves', 'leaf-edges', 'patches', 'scattered-plants',
  'whole-field', 'stem-base', 'fruit-only',
];

export const WEATHER = ['rain-humid', 'cloudy-dewy', 'hot-dry', 'cool-nights', 'normal'];

export const INSECT_SEEN = ['none', 'aphid', 'whitefly', 'hopper', 'caterpillar', 'mite', 'beetle', 'fly', 'bug'];

export const TYPES = [
  { id: 'fungal', name: 'Fungal disease', nameHi: 'फफूँद रोग', icon: '🍄' },
  { id: 'bacterial', name: 'Bacterial disease', nameHi: 'जीवाणु रोग', icon: '🦠' },
  { id: 'viral', name: 'Viral disease', nameHi: 'विषाणु रोग', icon: '🧬' },
  { id: 'insect', name: 'Insect pest', nameHi: 'कीट', icon: '🐛' },
  { id: 'mite', name: 'Mite', nameHi: 'माइट/मकड़ी', icon: '🕷️' },
  { id: 'nematode', name: 'Nematode', nameHi: 'सूत्रकृमि', icon: '🪱' },
  { id: 'deficiency', name: 'Nutrient disorder', nameHi: 'पोषक तत्व विकार', icon: '🧪' },
  { id: 'abiotic', name: 'Weather / physiological', nameHi: 'मौसम/शारीरिक विकार', icon: '🌡️' },
  { id: 'storage', name: 'Storage problem', nameHi: 'भंडारण समस्या', icon: '📦' },
];

/* ------------------------------------------------------- symptom questionnaire */

/**
 * The questions engine/diagnose.js asks when the photo alone is not enough — which
 * is most of the time. Each is answerable by looking at the plant, needs no
 * agronomy vocabulary, and maps directly onto a record's `q` field.
 *
 * `weight` is how much agreement on this question moves the score. Part-affected
 * and appearance are the strongest discriminators; weather is a weak prior.
 */
export const SYMPTOM_QUESTIONS = [
  {
    id: 'part', weight: 1.4, multiple: false,
    prompt: 'Which part of the plant shows the problem?',
    promptHi: 'पौधे के किस भाग में समस्या है?',
    options: [
      ['leaf', 'Leaves', 'पत्तियाँ'],
      ['stem', 'Stem or branches', 'तना या शाखा'],
      ['fruit', 'Fruit, pod or boll', 'फल, फली या घेंटा'],
      ['flower', 'Flowers or ear', 'फूल या बाली'],
      ['root', 'Roots', 'जड़'],
      ['tuber', 'Tuber or bulb', 'कंद या गाँठ'],
      ['whole-plant', 'The whole plant', 'पूरा पौधा'],
    ],
  },
  {
    id: 'look', weight: 1.4, multiple: true,
    prompt: 'What do you see on it?',
    promptHi: 'उस पर क्या दिख रहा है?',
    options: [
      ['spots', 'Small distinct spots', 'छोटे अलग-अलग धब्बे'],
      ['concentric-rings', 'Spots with rings inside, like a target', 'धब्बों में छल्ले, निशाने जैसे'],
      ['blotches', 'Large irregular patches', 'बड़े बेढंगे चकत्ते'],
      ['streaks', 'Long streaks or stripes', 'लंबी धारियाँ'],
      ['mosaic', 'Mottled light-and-dark mosaic', 'हल्के-गहरे चितकबरे धब्बे'],
      ['powder', 'Dry white or grey powder', 'सूखा सफ़ेद या भूरा चूर्ण'],
      ['mould', 'Damp fuzzy mould', 'नम रोएँदार फफूँद'],
      ['yellowing', 'Yellowing without spots', 'बिना धब्बे पीलापन'],
      ['wilting', 'Drooping or wilting', 'मुरझाना या लटकना'],
      ['holes', 'Holes or chewed edges', 'छेद या कटे किनारे'],
      ['rot', 'Soft, wet rot or bad smell', 'गीली सड़न या दुर्गंध'],
      ['galls', 'Swellings, galls or knots', 'सूजन, गाँठ या गोले'],
      ['webbing', 'Fine webbing or dust under leaves', 'पत्ती के नीचे जाली या धूल'],
      ['insects', 'Insects sitting on the plant', 'पौधे पर कीट बैठे हैं'],
      ['gum', 'Gum or ooze from the bark', 'छाल से गोंद या रिसाव'],
      ['boring', 'Bore holes with sawdust-like waste', 'छेद और बुरादा जैसा कचरा'],
    ],
  },
  {
    id: 'colour', weight: 1.0, multiple: false,
    prompt: 'What colour is the affected area?',
    promptHi: 'प्रभावित भाग का रंग क्या है?',
    options: [
      ['yellow', 'Yellow', 'पीला'],
      ['orange', 'Orange or rust-coloured', 'नारंगी या जंग जैसा'],
      ['brown', 'Brown', 'भूरा'],
      ['dark-brown', 'Dark brown', 'गहरा भूरा'],
      ['black', 'Black', 'काला'],
      ['white', 'White', 'सफ़ेद'],
      ['grey', 'Grey', 'धूसर'],
      ['purple', 'Purple or reddish', 'बैंगनी या लालिमा'],
      ['none', 'No colour change', 'रंग नहीं बदला'],
    ],
  },
  {
    id: 'where', weight: 1.1, multiple: false,
    prompt: 'Where in the field or on the plant did it start?',
    promptHi: 'खेत या पौधे में कहाँ से शुरू हुआ?',
    options: [
      ['lower-leaves', 'Older, lower leaves first', 'पहले पुरानी, नीचे की पत्तियाँ'],
      ['upper-leaves', 'New, upper leaves first', 'पहले नई, ऊपर की पत्तियाँ'],
      ['leaf-edges', 'From the leaf edges inward', 'पत्ती के किनारों से भीतर'],
      ['patches', 'In patches spreading outward', 'चकत्तों में फैलते हुए'],
      ['scattered-plants', 'Odd plants here and there', 'यहाँ-वहाँ अलग-अलग पौधे'],
      ['whole-field', 'Across the whole field together', 'पूरे खेत में एक साथ'],
      ['stem-base', 'At the base of the stem', 'तने के आधार पर'],
      ['fruit-only', 'Only on the fruit', 'केवल फल पर'],
    ],
  },
  {
    id: 'weather', weight: 0.7, multiple: false,
    prompt: 'What has the weather been like this past week?',
    promptHi: 'पिछले सप्ताह मौसम कैसा रहा?',
    options: [
      ['rain-humid', 'Rain and high humidity', 'बारिश और अधिक नमी'],
      ['cloudy-dewy', 'Cloudy with heavy dew', 'बादल और भारी ओस'],
      ['hot-dry', 'Hot and dry', 'गर्म और सूखा'],
      ['cool-nights', 'Cool nights', 'ठंडी रातें'],
      ['normal', 'Nothing unusual', 'कुछ ख़ास नहीं'],
    ],
  },
  {
    id: 'insect', weight: 1.0, multiple: false,
    prompt: 'Do you see any insects?',
    promptHi: 'कोई कीट दिखाई दे रहा है?',
    options: [
      ['none', 'None', 'कोई नहीं'],
      ['aphid', 'Tiny soft green or black insects in clusters', 'झुंड में छोटे मुलायम हरे या काले कीट'],
      ['whitefly', 'Small white flies that fly up when disturbed', 'छूने पर उड़ने वाली सफ़ेद मक्खियाँ'],
      ['hopper', 'Small hopping insects', 'छोटे कूदने वाले कीट (भुनगा)'],
      ['caterpillar', 'Caterpillars or grubs', 'सुंडी या इल्ली'],
      ['mite', 'Almost invisible dots, leaves look dusty', 'लगभग न दिखने वाले बिंदु, पत्ती धूल जैसी'],
      ['beetle', 'Beetles', 'भृंग'],
      ['fly', 'Flies around the fruit', 'फल के आसपास मक्खियाँ'],
      ['bug', 'Shield-shaped or stink bugs', 'ढाल जैसे या बदबूदार बग'],
    ],
  },
  {
    id: 'speed', weight: 0.8, multiple: false,
    prompt: 'How fast is it spreading?',
    promptHi: 'यह कितनी तेज़ी से फैल रहा है?',
    options: [
      ['fast', 'Very fast — noticeably worse in 2–3 days', 'बहुत तेज़ — 2–3 दिन में साफ़ बढ़ गया'],
      ['steady', 'Steadily over one or two weeks', 'एक-दो सप्ताह में धीरे-धीरे'],
      ['slow', 'Slowly, over a month or more', 'महीने भर या अधिक में धीरे'],
      ['static', 'Not spreading', 'फैल नहीं रहा'],
    ],
  },
];

/* --------------------------------------------------------------- record helper */

/**
 * Normalises one record. `full` records must carry `features` and `q`; anything
 * without them is marked `brief` so the UI can withhold a management plan rather
 * than improvise one.
 */
function dz(record) {
  const brief = !record.features && !record.q;
  return {
    type: 'fungal',
    hosts: [],
    severity: 'medium',
    symptoms: [],
    favours: [],
    manage: null,
    confuseWith: [],
    organic: null,
    ...record,
    brief,
  };
}

/** Shorthand for the [en, hi] pairs used throughout. */
const p = (en, hi) => ({ en, hi });

export const DISEASES = [
  /* __DISEASES_BODY__ */
];
