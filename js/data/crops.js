/**
 * AgroSense AI — crop agronomy, stage calendar and water demand
 *
 * The prototype had no crop data at all: its "crop calendar" was static markup, and
 * the dashboard could not tell what stage anybody's field was actually in. Everything
 * the advisory engine, the dosage calculator and the P&L break-even need about a crop
 * lives here.
 *
 * Every record carries:
 *   id          stable key — referenced by fields, scans, MSP rows and disease hosts
 *   name/nameHi plus nameMr/Bn/Pa/Te/Ta/Gu where the crop matters in that state
 *   category    see CATEGORIES
 *   seasons     kharif | rabi | zaid | perennial — when it is sown
 *   duration    [min, max] days sowing → harvest across commonly grown varieties
 *   sowMonths   1–12, the main sowing window; used to flag late sowing
 *   soils       codes shared with SOIL_LABELS in data/geo.js
 *   tempOpt     [min, max] °C for growth; tempMin / tempMax are damage thresholds
 *   waterNeed   [min, max] mm for the whole season
 *   seedRate    { value, unit, note }
 *   spacing     row × plant, as printed on state extension leaflets
 *   npk         { n, p, k } kg/ha, state agriculture university recommendation
 *   yieldQha    [low, good] quintals per hectare
 *   costPerHa   indicative ₹/ha cost of cultivation — see COST_BASIS
 *   mspId       row in data/msp.js, or null where no MSP is declared
 *   critical    stage ids where moisture stress costs the most yield
 *   stages      see STAGE_TUPLE
 *   cycleStart  perennials only — the month (1–12) their annual cycle is measured from,
 *               because an orchard has no sowing date to count days from
 *
 * `kc` is the FAO-56 crop coefficient. It is what turns Open-Meteo's reference
 * evapotranspiration (ET0) into *this* crop's water demand at *this* point in its
 * life, which is how engine/advisory.js can give an irrigation figure in mm instead
 * of a vague "water your field".
 */

import { addDays, daysBetween, toDate } from '../core/format.js';
import { findState, soilMatches } from './geo.js';

/**
 * Cost figures are indicative all-India averages in the spirit of the CACP A2+FL
 * series. Real cost varies enormously by state, irrigation source and labour rate,
 * so economics.js treats these only as a starting estimate and prefers the farmer's
 * own ledger entries once they exist. Anything shown from this constant alone is
 * badged as an estimate in the UI, never as the farmer's actual cost.
 */
export const COST_BASIS = { year: '2024-25', source: 'CACP A2+FL, indicative', editable: true };

export const CATEGORIES = [
  { id: 'cereal', name: 'Cereals', nameHi: 'अनाज', icon: '🌾' },
  { id: 'pulse', name: 'Pulses', nameHi: 'दालें', icon: '🫘' },
  { id: 'oilseed', name: 'Oilseeds', nameHi: 'तिलहन', icon: '🌻' },
  { id: 'cash', name: 'Cash crops', nameHi: 'नकदी फ़सल', icon: '🧵' },
  { id: 'vegetable', name: 'Vegetables', nameHi: 'सब्ज़ियाँ', icon: '🥬' },
  { id: 'fruit', name: 'Fruits', nameHi: 'फल', icon: '🥭' },
  { id: 'spice', name: 'Spices', nameHi: 'मसाले', icon: '🌶️' },
  { id: 'plantation', name: 'Plantation', nameHi: 'बागान', icon: '🌴' },
  { id: 'fodder', name: 'Fodder', nameHi: 'चारा', icon: '🌿' },
];

/**
 * STAGE_TUPLE — stages are written as terse arrays so a crop's whole life fits on a
 * screen and stays diffable:
 *
 *   [ id, nameEn, nameHi, fromDay, toDay, kc, tasks, watch ]
 *
 * fromDay/toDay are days after sowing (DAS). For transplanted crops day 0 is nursery
 * sowing and the transplant stage says so in its own name. `tasks` are [en, hi] pairs
 * — real field operations due in that window. `watch` holds disease/pest ids resolved
 * against data/diseases.js at render time, so names stay translated in one place and
 * an id that does not exist simply is not shown.
 */
function stage([id, name, nameHi, from, to, kc, tasks = [], watch = []]) {
  return {
    id, name, nameHi, from, to, kc,
    tasks: tasks.map(([en, hi]) => ({ en, hi })),
    watch,
  };
}

/** Normalises one crop record: expands stage tuples, fills safe defaults. */
function crop(record) {
  const stages = (record.stages || []).map(stage);
  return {
    seasons: ['kharif'],
    soils: [],
    tempMin: 5,
    tempMax: 45,
    critical: [],
    mspId: null,
    diseases: [],
    ...record,
    stages,
    /** Total days the calendar covers — the last stage's end, not the duration range. */
    calendarDays: stages.length ? stages[stages.length - 1].to : 0,
  };
}

export const CROPS = [
  // ------------------------------------------------------------------ cereals
  crop({
    id: 'rice',
    name: 'Rice (Paddy)', nameHi: 'धान', nameMr: 'भात', nameBn: 'ধান', namePa: 'ਝੋਨਾ',
    nameTe: 'వరి', nameTa: 'நெல்', nameGu: 'ડાંગર',
    category: 'cereal', seasons: ['kharif', 'rabi'], duration: [110, 145],
    sowMonths: [6, 7], soils: ['clay', 'alluvial', 'coastal-alluvial', 'loam'],
    tempOpt: [22, 32], tempMin: 12, tempMax: 40, waterNeed: [900, 1500],
    seedRate: { value: 30, unit: 'kg/ha', note: 'transplanted — 60 kg/ha if direct-seeded' },
    spacing: '20 × 15 cm', npk: { n: 120, p: 60, k: 40 },
    yieldQha: [35, 65], costPerHa: 69000, mspId: 'paddy-common',
    critical: ['panicle', 'flowering'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 25, 1.05, [['Treat seed with carbendazim, then soak 24 h and incubate 24 h', 'बीज को कार्बेन्डाजिम से उपचारित करें, 24 घंटे भिगोकर 24 घंटे जमाव के लिए रखें'], ['Keep the nursery bed moist but never flooded', 'नर्सरी क्यारी नम रखें, पानी न भरें']], ['damping-off', 'bakanae']],
      ['transplant', 'Transplanting & establishment', 'रोपाई और जमाव', 25, 45, 1.10, [['Transplant 21–25 day seedlings, 2–3 per hill', '21–25 दिन की पौध, प्रति थान 2–3 पौधे रोपें'], ['Basal dose: all P and K plus one-third of the N', 'आधार खुराक: पूरा फॉस्फ़ोरस-पोटाश और एक-तिहाई नाइट्रोजन']], ['rice-stem-borer']],
      ['tillering', 'Tillering', 'कल्ले फूटना', 45, 70, 1.10, [['First top-dress: one-third N, 20–25 days after transplanting', 'पहली टॉप-ड्रेसिंग: रोपाई के 20–25 दिन बाद एक-तिहाई नाइट्रोजन'], ['Hold 2–5 cm standing water; weed by 25 days', '2–5 सेमी पानी रखें; 25 दिन तक निराई करें']], ['bacterial-leaf-blight', 'rice-stem-borer', 'rice-tungro']],
      ['panicle', 'Panicle initiation & booting', 'बाली बनना', 70, 95, 1.20, [['Final top-dress: remaining one-third N at panicle initiation', 'अंतिम टॉप-ड्रेसिंग: बाली बनते समय बची एक-तिहाई नाइट्रोजन'], ['Never let the field dry now — this stage decides your yield', 'अब खेत सूखने न दें — उपज इसी अवस्था पर टिकी है']], ['rice-blast', 'brown-planthopper', 'sheath-blight']],
      ['flowering', 'Flowering', 'फूल आना', 95, 115, 1.20, [['Keep 5 cm water; do not spray during full bloom', '5 सेमी पानी बनाए रखें; पूर्ण फूल पर छिड़काव न करें']], ['neck-blast', 'false-smut', 'brown-planthopper']],
      ['maturity', 'Grain filling & maturity', 'दाना भरना और पकना', 115, 140, 0.95, [['Drain the field 7–10 days before harvest', 'कटाई से 7–10 दिन पहले खेत का पानी निकाल दें'], ['Harvest at 20–22% grain moisture', '20–22% दाना नमी पर कटाई करें']], ['rice-bug', 'sheath-blight']],
    ],
  }),
  crop({
    id: 'wheat',
    name: 'Wheat', nameHi: 'गेहूँ', nameMr: 'गहू', nameBn: 'গম', namePa: 'ਕਣਕ',
    nameTe: 'గోధుమ', nameTa: 'கோதுமை', nameGu: 'ઘઉં',
    category: 'cereal', seasons: ['rabi'], duration: [120, 145],
    sowMonths: [11, 12], soils: ['alluvial', 'loam', 'black', 'calcareous'],
    tempOpt: [18, 25], tempMin: 4, tempMax: 35, waterNeed: [400, 650],
    seedRate: { value: 100, unit: 'kg/ha', note: '125 kg/ha for late sowing' },
    spacing: '22.5 cm rows', npk: { n: 120, p: 60, k: 40 },
    yieldQha: [35, 55], costPerHa: 52000, mspId: 'wheat',
    critical: ['cri', 'flowering'],
    stages: [
      ['cri', 'Crown root initiation', 'ताज जड़ बनना', 0, 25, 0.35, [['Irrigate at 20–25 days — the single most important watering for wheat', '20–25 दिन पर सिंचाई करें — गेहूँ की सबसे ज़रूरी सिंचाई'], ['Basal: full P and K with half the N at sowing', 'बुवाई पर पूरा फॉस्फ़ोरस-पोटाश और आधी नाइट्रोजन']], ['termite']],
      ['tillering', 'Tillering', 'कल्ले फूटना', 25, 50, 0.75, [['Top-dress the remaining N with the second irrigation', 'दूसरी सिंचाई के साथ बची नाइट्रोजन डालें'], ['Spray for broadleaf weeds by 30–35 days', '30–35 दिन तक चौड़ी पत्ती खरपतवार पर छिड़काव करें']], ['yellow-rust', 'aphid']],
      ['jointing', 'Jointing & booting', 'गाँठ बनना', 50, 75, 1.15, [['Irrigate at late jointing; check lower leaves for rust pustules', 'गाँठ अवस्था के अंत में सिंचाई; निचली पत्तियों पर रतुआ देखें']], ['yellow-rust', 'brown-rust', 'powdery-mildew']],
      ['flowering', 'Heading & flowering', 'बाली और फूल', 75, 100, 1.15, [['Keep soil moist through flowering; heat above 35 °C now shrivels grain', 'फूल आने तक नमी रखें; अब 35 °C से ऊपर गर्मी दाना सिकोड़ देती है']], ['karnal-bunt', 'loose-smut', 'brown-rust']],
      ['milk', 'Milk & dough', 'दूधिया और गुठली', 100, 125, 0.80, [['Last irrigation at dough stage; stop after that', 'गुठली अवस्था पर अंतिम सिंचाई; उसके बाद बंद करें']], ['aphid', 'brown-rust']],
      ['maturity', 'Maturity & harvest', 'पकना और कटाई', 125, 145, 0.35, [['Harvest when grain is hard and straw is golden, 12% moisture', 'दाना सख़्त और पुआल सुनहरा हो, 12% नमी पर कटाई']], []],
    ],
  }),
  crop({
    id: 'maize',
    name: 'Maize', nameHi: 'मक्का', nameMr: 'मका', nameBn: 'ভুট্টা', namePa: 'ਮੱਕੀ',
    nameTe: 'మొక్కజొన్న', nameTa: 'மக்காச்சோளம்', nameGu: 'મકાઈ',
    category: 'cereal', seasons: ['kharif', 'rabi', 'zaid'], duration: [90, 115],
    sowMonths: [6, 7], soils: ['loam', 'alluvial', 'red-loam', 'sandy-loam'],
    tempOpt: [21, 30], tempMin: 10, tempMax: 38, waterNeed: [400, 600],
    seedRate: { value: 20, unit: 'kg/ha', note: 'single-cross hybrid' },
    spacing: '60 × 20 cm', npk: { n: 150, p: 75, k: 50 },
    yieldQha: [45, 80], costPerHa: 48000, mspId: 'maize',
    critical: ['tasseling', 'silking'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.35, [['Sow on the side of the ridge at 4–5 cm depth', 'मेड़ के किनारे 4–5 सेमी गहराई पर बुवाई करें'], ['Basal: one-third N with full P and K', 'आधार: एक-तिहाई नाइट्रोजन के साथ पूरा फॉस्फ़ोरस-पोटाश']], ['seed-rot']],
      ['vegetative', 'Knee-high vegetative', 'घुटना ऊँचाई', 15, 40, 0.75, [['Top-dress one-third N at knee-high and earth up', 'घुटना ऊँचाई पर एक-तिहाई नाइट्रोजन दें और मिट्टी चढ़ाएँ'], ['Scout leaf whorls for fall armyworm twice a week', 'सप्ताह में दो बार पत्ती-गोभ में फ़ॉल आर्मीवर्म देखें']], ['fall-armyworm', 'turcicum-leaf-blight']],
      ['tasseling', 'Tasseling', 'नर फूल आना', 40, 60, 1.15, [['Final N dose before tasseling; do not delay', 'नर फूल से पहले अंतिम नाइट्रोजन खुराक; देर न करें'], ['Irrigate — maize cannot recover from stress at tasseling', 'सिंचाई करें — इस अवस्था के तनाव से मक्का उबर नहीं पाती']], ['fall-armyworm', 'maydis-leaf-blight']],
      ['silking', 'Silking & pollination', 'रेशा और परागण', 60, 75, 1.20, [['Keep the soil moist; a dry spell now leaves cobs half-filled', 'नमी बनाए रखें; अब सूखा पड़े तो भुट्टे अधूरे भरेंगे']], ['common-rust', 'banded-leaf-sheath-blight']],
      ['grainfill', 'Grain filling', 'दाना भरना', 75, 100, 0.90, [['One more irrigation at the dough stage', 'गुठली अवस्था पर एक और सिंचाई']], ['banded-leaf-sheath-blight']],
      ['maturity', 'Maturity', 'पकना', 100, 115, 0.55, [['Harvest when the black layer forms at the kernel base', 'दाने के आधार पर काली परत बनने पर कटाई करें']], []],
    ],
  }),
  crop({
    id: 'sorghum',
    name: 'Sorghum (Jowar)', nameHi: 'ज्वार', nameMr: 'ज्वारी', nameBn: 'জোয়ার', namePa: 'ਜਵਾਰ',
    nameTe: 'జొన్న', nameTa: 'சோளம்', nameGu: 'જુવાર',
    category: 'cereal', seasons: ['kharif', 'rabi'], duration: [100, 120],
    sowMonths: [6, 7], soils: ['black', 'black-regur', 'red-loam', 'shallow-murum'],
    tempOpt: [25, 32], tempMin: 12, tempMax: 40, waterNeed: [350, 500],
    seedRate: { value: 10, unit: 'kg/ha' },
    spacing: '45 × 15 cm', npk: { n: 80, p: 40, k: 40 },
    yieldQha: [20, 35], costPerHa: 34000, mspId: 'jowar-hybrid',
    critical: ['boot', 'grainfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 12, 0.30, [['Thin to one plant per hill at 10–12 days', '10–12 दिन पर प्रति थान एक पौधा रखें']], ['shoot-fly']],
      ['vegetative', 'Vegetative', 'बढ़वार', 12, 40, 0.70, [['Top-dress half the N at 30 days after a hoeing', '30 दिन पर गुड़ाई के बाद आधी नाइट्रोजन दें']], ['shoot-fly', 'stem-borer']],
      ['boot', 'Boot leaf', 'गोभ पत्ती', 40, 65, 1.05, [['Irrigate at boot leaf if the monsoon has broken', 'मानसून टूटा हो तो गोभ पत्ती पर सिंचाई करें']], ['sorghum-anthracnose', 'grain-mould']],
      ['flowering', 'Flowering', 'फूल आना', 65, 85, 1.05, [['Watch for midge in the opening panicle', 'खुलती बाली में मिज कीट देखें']], ['sorghum-midge', 'grain-mould']],
      ['grainfill', 'Grain filling', 'दाना भरना', 85, 105, 0.80, [['Bird scaring matters more than any spray now', 'अब किसी छिड़काव से ज़्यादा ज़रूरी है पक्षियों से बचाव']], ['grain-mould']],
      ['maturity', 'Maturity', 'पकना', 105, 120, 0.55, [['Harvest at 20% moisture and dry on a clean threshing floor', '20% नमी पर कटाई कर साफ़ खलिहान में सुखाएँ']], []],
    ],
  }),
  crop({
    id: 'bajra',
    name: 'Pearl millet (Bajra)', nameHi: 'बाजरा', nameMr: 'बाजरी', nameBn: 'বাজরা',
    namePa: 'ਬਾਜਰਾ', nameTe: 'సజ్జ', nameTa: 'கம்பு', nameGu: 'બાજરી',
    category: 'cereal', seasons: ['kharif', 'zaid'], duration: [75, 95],
    sowMonths: [6, 7], soils: ['sandy', 'desert-sandy', 'sandy-loam', 'red-loam'],
    tempOpt: [25, 35], tempMin: 12, tempMax: 45, waterNeed: [250, 400],
    seedRate: { value: 4, unit: 'kg/ha' },
    spacing: '45 × 12 cm', npk: { n: 80, p: 40, k: 20 },
    yieldQha: [18, 32], costPerHa: 26000, mspId: 'bajra',
    critical: ['flowering'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 12, 0.30, [['Sow shallow, 2–3 cm — deeper sowing kills the seedling in sandy soil', '2–3 सेमी उथली बुवाई — बलुई मिट्टी में गहरी बुवाई से पौध मर जाती है']], ['downy-mildew']],
      ['vegetative', 'Vegetative & tillering', 'बढ़वार और कल्ले', 12, 35, 0.70, [['Thin at 15 days; top-dress half the N after the first weeding', '15 दिन पर छँटाई; पहली निराई के बाद आधी नाइट्रोजन']], ['downy-mildew', 'shoot-fly']],
      ['flowering', 'Earhead & flowering', 'बाली और फूल', 35, 60, 1.00, [['If the monsoon fails now, one irrigation saves the crop', 'अब मानसून बिगड़े तो एक सिंचाई फ़सल बचा लेती है']], ['ergot', 'smut']],
      ['grainfill', 'Grain filling', 'दाना भरना', 60, 80, 0.75, [['Keep birds off the earheads from milk stage onward', 'दूधिया अवस्था से बालियों को पक्षियों से बचाएँ']], ['ergot']],
      ['maturity', 'Maturity', 'पकना', 80, 95, 0.35, [['Harvest earheads first, then cut the stover for fodder', 'पहले बालियाँ काटें, फिर चारे के लिए कड़बी काटें']], []],
    ],
  }),
  crop({
    id: 'ragi',
    name: 'Finger millet (Ragi)', nameHi: 'रागी / मंडुआ', nameMr: 'नाचणी', nameBn: 'রাগি',
    namePa: 'ਰਾਗੀ', nameTe: 'రాగి', nameTa: 'கேழ்வரகு', nameGu: 'નાગલી',
    category: 'cereal', seasons: ['kharif'], duration: [100, 125],
    sowMonths: [6, 7], soils: ['red-loam', 'red', 'laterite', 'sandy-loam'],
    tempOpt: [20, 30], tempMin: 10, tempMax: 38, waterNeed: [350, 500],
    seedRate: { value: 10, unit: 'kg/ha', note: '5 kg/ha for transplanting' },
    spacing: '30 × 10 cm', npk: { n: 60, p: 30, k: 30 },
    yieldQha: [20, 35], costPerHa: 30000, mspId: 'ragi',
    critical: ['flowering'],
    stages: [
      ['nursery', 'Nursery / sowing', 'नर्सरी / बुवाई', 0, 20, 0.40, [['Transplant 18–21 day seedlings for higher yield than broadcasting', 'छिटकवाँ से बेहतर उपज हेतु 18–21 दिन की पौध रोपें']], ['damping-off']],
      ['vegetative', 'Vegetative & tillering', 'बढ़वार और कल्ले', 20, 50, 0.75, [['Weed twice — ragi loses most yield to weeds, not pests', 'दो बार निराई करें — रागी की उपज कीट से नहीं, खरपतवार से घटती है']], ['blast']],
      ['flowering', 'Earhead & flowering', 'बाली और फूल', 50, 80, 1.00, [['Watch the neck of the earhead for blast lesions after rain', 'बारिश के बाद बाली की गर्दन पर ब्लास्ट के धब्बे देखें']], ['blast', 'neck-blast']],
      ['grainfill', 'Grain filling', 'दाना भरना', 80, 105, 0.75, [['Stop irrigation once fingers turn brown', 'बालियाँ भूरी होने पर सिंचाई बंद करें']], []],
      ['maturity', 'Maturity', 'पकना', 105, 125, 0.35, [['Harvest in two pickings as earheads mature unevenly', 'बालियाँ असमान पकती हैं, दो बार में कटाई करें']], []],
    ],
  }),
  crop({
    id: 'barley',
    name: 'Barley', nameHi: 'जौ', nameMr: 'जव', nameBn: 'যব', namePa: 'ਜੌਂ',
    nameTe: 'బార్లీ', nameTa: 'பார்லி', nameGu: 'જવ',
    category: 'cereal', seasons: ['rabi'], duration: [110, 130],
    sowMonths: [11, 12], soils: ['alluvial', 'sandy-loam', 'usar-sodic', 'saline-sodic'],
    tempOpt: [15, 25], tempMin: 2, tempMax: 33, waterNeed: [250, 400],
    seedRate: { value: 100, unit: 'kg/ha' },
    spacing: '22.5 cm rows', npk: { n: 60, p: 30, k: 20 },
    yieldQha: [30, 45], costPerHa: 38000, mspId: 'barley',
    critical: ['jointing'],
    stages: [
      ['germination', 'Germination & CRI', 'अंकुरण और ताज जड़', 0, 25, 0.35, [['Barley tolerates salt-affected land where wheat fails — sow it there', 'जहाँ गेहूँ नहीं होता, वहाँ ऊसर में जौ चलती है — वहीं बोएँ']], ['termite']],
      ['tillering', 'Tillering', 'कल्ले फूटना', 25, 55, 0.75, [['One irrigation at 30 days is usually enough for barley', 'जौ के लिए 30 दिन पर एक सिंचाई आमतौर पर पर्याप्त है']], ['aphid', 'loose-smut']],
      ['jointing', 'Jointing & heading', 'गाँठ और बाली', 55, 85, 1.15, [['Second irrigation at boot stage decides grain plumpness', 'गोभ अवस्था की दूसरी सिंचाई दाने की मोटाई तय करती है']], ['yellow-rust', 'powdery-mildew']],
      ['grainfill', 'Grain filling', 'दाना भरना', 85, 110, 0.75, [['Malt barley must not be over-irrigated late — protein rises', 'माल्ट जौ में देर से अधिक सिंचाई न करें — प्रोटीन बढ़ जाता है']], ['aphid']],
      ['maturity', 'Maturity', 'पकना', 110, 130, 0.30, [['Harvest promptly — barley shatters if left standing', 'समय पर कटाई करें — खड़ी जौ झड़ जाती है']], []],
    ],
  }),
  // ------------------------------------------------------------------- pulses
  crop({
    id: 'chickpea',
    name: 'Chickpea (Gram)', nameHi: 'चना', nameMr: 'हरभरा', nameBn: 'ছোলা', namePa: 'ਛੋਲੇ',
    nameTe: 'శనగ', nameTa: 'கொண்டைக்கடலை', nameGu: 'ચણા',
    category: 'pulse', seasons: ['rabi'], duration: [100, 130],
    sowMonths: [10, 11], soils: ['black', 'loam', 'sandy-loam', 'alluvial'],
    tempOpt: [15, 27], tempMin: 5, tempMax: 35, waterNeed: [250, 400],
    seedRate: { value: 75, unit: 'kg/ha', note: '100 kg/ha for bold-seeded kabuli' },
    spacing: '30 × 10 cm', npk: { n: 20, p: 60, k: 20 },
    yieldQha: [15, 25], costPerHa: 42000, mspId: 'gram',
    critical: ['flowering', 'podfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.40, [['Inoculate seed with Rhizobium — it replaces most of the N', 'बीज को राइज़ोबियम से उपचारित करें — यही नाइट्रोजन का काम करता है'], ['Sow on stored moisture; avoid pre-sowing irrigation', 'सुरक्षित नमी पर बुवाई करें; बुवाई-पूर्व सिंचाई से बचें']], ['collar-rot', 'wilt']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 45, 0.70, [['Nip the growing tips at 30–35 days to force more branches', '30–35 दिन पर शिखर तोड़ें ताकि शाखाएँ बढ़ें']], ['wilt', 'cutworm']],
      ['flowering', 'Flowering', 'फूल आना', 45, 75, 1.00, [['One light irrigation at flowering; heavy watering drops the flowers', 'फूल पर एक हल्की सिंचाई; अधिक पानी से फूल झड़ते हैं']], ['pod-borer', 'ascochyta-blight']],
      ['podfill', 'Pod filling', 'फली भरना', 75, 105, 0.90, [['Install pheromone traps for Helicoverpa; 5 traps per hectare', 'हेलिकोवर्पा हेतु प्रति हेक्टेयर 5 फ़ेरोमोन ट्रैप लगाएँ'], ['Second irrigation at pod fill if the soil has dried', 'मिट्टी सूखी हो तो फली भरते समय दूसरी सिंचाई']], ['pod-borer', 'botrytis-grey-mould']],
      ['maturity', 'Maturity', 'पकना', 105, 130, 0.35, [['Harvest when leaves yellow and pods rattle', 'पत्ते पीले पड़ें और फलियाँ खड़खड़ाएँ तब कटाई करें']], []],
    ],
  }),
  crop({
    id: 'pigeonpea',
    name: 'Pigeonpea (Tur / Arhar)', nameHi: 'अरहर / तूर', nameMr: 'तूर', nameBn: 'অড়হর',
    namePa: 'ਅਰਹਰ', nameTe: 'కంది', nameTa: 'துவரை', nameGu: 'તુવેર',
    category: 'pulse', seasons: ['kharif'], duration: [150, 220],
    sowMonths: [6, 7], soils: ['black', 'red-loam', 'loam', 'mixed-red-black'],
    tempOpt: [20, 30], tempMin: 10, tempMax: 38, waterNeed: [400, 650],
    seedRate: { value: 15, unit: 'kg/ha', note: '20 kg/ha for short-duration types' },
    spacing: '90 × 20 cm', npk: { n: 25, p: 50, k: 25 },
    yieldQha: [12, 22], costPerHa: 55000, mspId: 'tur',
    critical: ['flowering', 'podfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 20, 0.40, [['Sow on ridges — tur dies in waterlogged soil', 'मेड़ पर बुवाई करें — जलभराव में तूर मर जाती है']], ['wilt', 'phytophthora-blight']],
      ['vegetative', 'Vegetative', 'बढ़वार', 20, 70, 0.80, [['Intercrop with soybean or urad in the wide rows', 'चौड़ी कतारों में सोयाबीन या उड़द अंतरफ़सल लें'], ['Drain standing water within 24 hours', 'खड़ा पानी 24 घंटे में निकाल दें']], ['wilt', 'sterility-mosaic']],
      ['budding', 'Budding', 'कली आना', 70, 110, 1.05, [['Do not apply extra N now — it delays flowering', 'अब अतिरिक्त नाइट्रोजन न दें — फूल आना टल जाता है']], ['pod-borer', 'maruca']],
      ['flowering', 'Flowering', 'फूल आना', 110, 150, 1.15, [['Spray neem or Bt at first flowering, before pods form', 'पहले फूल पर, फली बनने से पहले नीम या बीटी छिड़कें']], ['pod-borer', 'pod-fly', 'maruca']],
      ['podfill', 'Pod filling', 'फली भरना', 150, 190, 1.00, [['Pod fly damage is invisible from outside — open 10 pods to check', 'फली-मक्खी बाहर से नहीं दिखती — जाँच हेतु 10 फलियाँ खोलें']], ['pod-fly', 'pod-borer']],
      ['maturity', 'Maturity', 'पकना', 190, 220, 0.45, [['Harvest when 80% of pods have turned brown', '80% फलियाँ भूरी होने पर कटाई करें']], []],
    ],
  }),
  crop({
    id: 'greengram',
    name: 'Green gram (Moong)', nameHi: 'मूँग', nameMr: 'मूग', nameBn: 'মুগ', namePa: 'ਮੂੰਗੀ',
    nameTe: 'పెసలు', nameTa: 'பாசிப்பயறு', nameGu: 'મગ',
    category: 'pulse', seasons: ['kharif', 'zaid'], duration: [60, 90],
    sowMonths: [3, 7], soils: ['loam', 'sandy-loam', 'alluvial', 'black'],
    tempOpt: [25, 35], tempMin: 12, tempMax: 42, waterNeed: [200, 350],
    seedRate: { value: 20, unit: 'kg/ha', note: '25 kg/ha in summer' },
    spacing: '30 × 10 cm', npk: { n: 20, p: 40, k: 20 },
    yieldQha: [8, 14], costPerHa: 36000, mspId: 'moong',
    critical: ['flowering', 'podfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 10, 0.40, [['Rhizobium plus PSB seed treatment; skip heavy urea', 'राइज़ोबियम और पीएसबी बीजोपचार करें; ज़्यादा यूरिया न दें']], ['seed-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 10, 30, 0.75, [['Weed once at 20 days — that is the whole weed control moong needs', '20 दिन पर एक निराई — मूँग को इतनी ही ज़रूरत होती है']], ['yellow-mosaic', 'whitefly']],
      ['flowering', 'Flowering', 'फूल आना', 30, 50, 1.05, [['Control whitefly early — it carries yellow mosaic virus', 'सफ़ेद मक्खी शुरू में ही रोकें — यही पीला मोज़ेक फैलाती है']], ['yellow-mosaic', 'thrips', 'powdery-mildew']],
      ['podfill', 'Pod filling', 'फली भरना', 50, 70, 0.90, [['Irrigate at pod fill in summer moong; skip it in the monsoon crop', 'ग्रीष्म मूँग में फली भरते समय सिंचाई; ख़रीफ़ में ज़रूरत नहीं']], ['pod-borer']],
      ['maturity', 'Maturity', 'पकना', 70, 90, 0.35, [['Pick in 2–3 rounds as pods blacken; whole-field cutting loses grain', 'फलियाँ काली होते ही 2–3 बार तुड़ाई करें; एक बार में काटने पर नुक़सान']], []],
    ],
  }),
  crop({
    id: 'blackgram',
    name: 'Black gram (Urad)', nameHi: 'उड़द', nameMr: 'उडीद', nameBn: 'মাসকলাই',
    namePa: 'ਮਾਂਹ', nameTe: 'మినుములు', nameTa: 'உளுந்து', nameGu: 'અડદ',
    category: 'pulse', seasons: ['kharif', 'zaid'], duration: [70, 95],
    sowMonths: [6, 7], soils: ['black', 'loam', 'clay', 'alluvial'],
    tempOpt: [25, 35], tempMin: 12, tempMax: 40, waterNeed: [250, 400],
    seedRate: { value: 20, unit: 'kg/ha' },
    spacing: '30 × 10 cm', npk: { n: 20, p: 40, k: 20 },
    yieldQha: [8, 14], costPerHa: 36000, mspId: 'urad',
    critical: ['flowering'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 10, 0.40, [['Urad tolerates heavier soil than moong — use it in low-lying plots', 'मूँग से भारी मिट्टी सह लेती है — नीची ज़मीन में उड़द लें']], ['seed-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 10, 32, 0.75, [['One hoeing at 20–25 days; keep the field drained', '20–25 दिन पर एक गुड़ाई; खेत से पानी निकलता रहे']], ['yellow-mosaic', 'whitefly']],
      ['flowering', 'Flowering', 'फूल आना', 32, 55, 1.05, [['Rogue out yellow-mosaic plants and burn them, do not compost', 'पीले मोज़ेक वाले पौधे उखाड़कर जलाएँ, खाद में न डालें']], ['yellow-mosaic', 'leaf-crinkle', 'thrips']],
      ['podfill', 'Pod filling', 'फली भरना', 55, 78, 0.90, [['Watch for pod bugs sucking developing grain', 'बनते दाने को चूसने वाले फली-बग देखें']], ['pod-borer']],
      ['maturity', 'Maturity', 'पकना', 78, 95, 0.35, [['Harvest early morning to reduce pod shattering', 'फली झड़ने से बचाने हेतु सुबह जल्दी कटाई करें']], []],
    ],
  }),
  crop({
    id: 'lentil',
    name: 'Lentil (Masur)', nameHi: 'मसूर', nameMr: 'मसूर', nameBn: 'মসুর', namePa: 'ਮਸਰ',
    nameTe: 'ఎర్ర పెసర', nameTa: 'மைசூர் பருப்பு', nameGu: 'મસૂર',
    category: 'pulse', seasons: ['rabi'], duration: [110, 135],
    sowMonths: [10, 11], soils: ['loam', 'alluvial', 'clay', 'calcareous'],
    tempOpt: [15, 25], tempMin: 2, tempMax: 32, waterNeed: [200, 350],
    seedRate: { value: 40, unit: 'kg/ha', note: '50 kg/ha for bold seed' },
    spacing: '25 × 5 cm', npk: { n: 20, p: 40, k: 20 },
    yieldQha: [10, 18], costPerHa: 34000, mspId: 'masur',
    critical: ['flowering', 'podfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.40, [['Utera sowing into standing paddy works where fields stay wet', 'जहाँ खेत गीला रहे, धान में उतेरा बुवाई करें']], ['collar-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 50, 0.70, [['Lentil needs almost no N — extra urea only grows leaf', 'मसूर को नाइट्रोजन की ज़रूरत नहीं — अतिरिक्त यूरिया से केवल पत्ती बढ़ती है']], ['wilt', 'rust']],
      ['flowering', 'Flowering', 'फूल आना', 50, 85, 1.10, [['One irrigation at flowering doubles yield in dry rabi years', 'सूखे रबी में फूल पर एक सिंचाई उपज दोगुनी कर देती है']], ['rust', 'aphid']],
      ['podfill', 'Pod filling', 'फली भरना', 85, 115, 0.85, [['Rust spreads fast in February fog — check leaf undersides', 'फ़रवरी की धुंध में रतुआ तेज़ फैलता है — पत्ती की निचली सतह देखें']], ['rust', 'pod-borer']],
      ['maturity', 'Maturity', 'पकना', 115, 135, 0.30, [['Harvest when the lower pods turn brown; do not wait for all', 'निचली फलियाँ भूरी हों तब कटाई करें; सभी का इंतज़ार न करें']], []],
    ],
  }),
  crop({
    id: 'fieldpea',
    name: 'Field pea', nameHi: 'मटर', nameMr: 'वाटाणा', nameBn: 'মটর', namePa: 'ਮਟਰ',
    nameTe: 'బటాణీ', nameTa: 'பட்டாணி', nameGu: 'વટાણા',
    category: 'pulse', seasons: ['rabi'], duration: [100, 130],
    sowMonths: [10, 11], soils: ['loam', 'alluvial', 'clay'],
    tempOpt: [13, 24], tempMin: 2, tempMax: 30, waterNeed: [250, 400],
    seedRate: { value: 80, unit: 'kg/ha' },
    spacing: '30 × 10 cm', npk: { n: 20, p: 60, k: 40 },
    yieldQha: [15, 25], costPerHa: 38000, mspId: null,
    critical: ['flowering', 'podfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.45, [['Sow by mid-November — late peas run into powdery mildew', 'नवंबर मध्य तक बोएँ — देर से बोई मटर में चूर्णिल आसिता लगती है']], ['seed-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 45, 0.75, [['Support tall varieties before they lodge', 'लंबी क़िस्मों को गिरने से पहले सहारा दें']], ['powdery-mildew', 'aphid']],
      ['flowering', 'Flowering', 'फूल आना', 45, 75, 1.15, [['Irrigate at flowering, then again at pod fill — no more', 'फूल पर सिंचाई, फिर फली भरते समय — इससे अधिक नहीं']], ['powdery-mildew', 'pod-borer']],
      ['podfill', 'Pod filling', 'फली भरना', 75, 105, 1.05, [['For fresh market, pick pods every 4–5 days', 'हरी मटर हेतु हर 4–5 दिन तुड़ाई करें']], ['pod-borer', 'aphid']],
      ['maturity', 'Maturity', 'पकना', 105, 130, 0.35, [['For dry grain, harvest when pods dry but before they shatter', 'दाने हेतु फली सूखने पर, झड़ने से पहले कटाई करें']], []],
    ],
  }),
  // ----------------------------------------------------------------- oilseeds
  crop({
    id: 'mustard',
    name: 'Mustard / Rapeseed', nameHi: 'सरसों', nameMr: 'मोहरी', nameBn: 'সরিষা',
    namePa: 'ਸਰੋਂ', nameTe: 'ఆవాలు', nameTa: 'கடுகு', nameGu: 'રાઈ',
    category: 'oilseed', seasons: ['rabi'], duration: [110, 140],
    sowMonths: [10, 11], soils: ['loam', 'sandy-loam', 'alluvial', 'saline-sodic'],
    tempOpt: [15, 25], tempMin: 3, tempMax: 32, waterNeed: [240, 400],
    seedRate: { value: 5, unit: 'kg/ha' },
    spacing: '45 × 15 cm', npk: { n: 80, p: 40, k: 40 },
    yieldQha: [15, 25], costPerHa: 40000, mspId: 'rapeseed-mustard',
    critical: ['flowering', 'siliqua'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.35, [['Sow by 20 October in north India; every late week costs yield', 'उत्तर भारत में 20 अक्तूबर तक बोएँ; हर देर उपज घटाती है'], ['Apply 25 kg/ha sulphur — mustard oil content depends on it', '25 किग्रा/हे गंधक दें — तेल की मात्रा इसी पर निर्भर है']], ['damping-off']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 40, 0.70, [['Thin to 15 cm at 20 days; top-dress half the N with first irrigation', '20 दिन पर 15 सेमी दूरी रखें; पहली सिंचाई के साथ आधी नाइट्रोजन']], ['aphid', 'white-rust']],
      ['flowering', 'Flowering', 'फूल आना', 40, 75, 1.10, [['Irrigate at flowering; aphid colonies build on the flower stalk now', 'फूल पर सिंचाई; अब फूल-डंठल पर माहू की बस्ती बनती है']], ['mustard-aphid', 'alternaria-blight', 'white-rust']],
      ['siliqua', 'Siliqua (pod) filling', 'फली भरना', 75, 110, 0.95, [['Second irrigation at pod fill; spray only after 4 pm to spare bees', 'फली भरते समय दूसरी सिंचाई; मधुमक्खी बचाने हेतु शाम 4 बजे बाद ही छिड़काव']], ['mustard-aphid', 'alternaria-blight']],
      ['maturity', 'Maturity', 'पकना', 110, 140, 0.30, [['Harvest at 75% pod yellowing — fully dry pods shatter', '75% फली पीली होने पर कटाई करें — पूरी सूखी फली झड़ जाती है']], []],
    ],
  }),
  crop({
    id: 'groundnut',
    name: 'Groundnut', nameHi: 'मूँगफली', nameMr: 'भुईमूग', nameBn: 'চীনাবাদাম',
    namePa: 'ਮੂੰਗਫਲੀ', nameTe: 'వేరుశనగ', nameTa: 'நிலக்கடலை', nameGu: 'મગફળી',
    category: 'oilseed', seasons: ['kharif', 'zaid'], duration: [100, 130],
    sowMonths: [6, 7], soils: ['sandy-loam', 'red-loam', 'loam', 'coastal-sandy'],
    tempOpt: [25, 33], tempMin: 15, tempMax: 40, waterNeed: [450, 650],
    seedRate: { value: 100, unit: 'kg/ha', note: 'kernels, bunch type' },
    spacing: '30 × 10 cm', npk: { n: 25, p: 50, k: 75 },
    yieldQha: [18, 30], costPerHa: 60000, mspId: 'groundnut',
    critical: ['pegging', 'podfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.40, [['Treat kernels with Trichoderma against collar rot', 'कॉलर रॉट से बचाव हेतु दाने ट्राइकोडर्मा से उपचारित करें'], ['Apply 400 kg/ha gypsum at sowing for pod filling', 'फली भरने हेतु बुवाई पर 400 किग्रा/हे जिप्सम दें']], ['collar-rot', 'stem-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 40, 0.75, [['Two hoeings before flowering; stop hoeing once pegs appear', 'फूल से पहले दो गुड़ाई; सुइयाँ बनने पर गुड़ाई बंद करें']], ['leaf-miner', 'tikka-leaf-spot']],
      ['pegging', 'Pegging', 'सुई बनना', 40, 65, 1.05, [['Earth up lightly so pegs reach moist soil', 'हल्की मिट्टी चढ़ाएँ ताकि सुइयाँ नम मिट्टी तक पहुँचें'], ['Never let the top soil dry at pegging', 'सुई बनते समय ऊपरी मिट्टी सूखने न दें']], ['tikka-leaf-spot', 'rust']],
      ['podfill', 'Pod development', 'फली विकास', 65, 100, 1.10, [['Water stress now leaves empty shells and raises aflatoxin risk', 'अब पानी की कमी से खोखली फली और अफ़लाटॉक्सिन का ख़तरा']], ['rust', 'tikka-leaf-spot', 'aflatoxin']],
      ['maturity', 'Maturity', 'पकना', 100, 130, 0.55, [['Dig when the inner shell shows dark veins; dry pods to 8% moisture', 'खोल के भीतर काली नसें दिखें तब खोदें; 8% नमी तक सुखाएँ']], ['aflatoxin']],
    ],
  }),
  crop({
    id: 'soybean',
    name: 'Soybean', nameHi: 'सोयाबीन', nameMr: 'सोयाबीन', nameBn: 'সয়াবিন',
    namePa: 'ਸੋਇਆਬੀਨ', nameTe: 'సోయాచిక్కుడు', nameTa: 'சோயா', nameGu: 'સોયાબીન',
    category: 'oilseed', seasons: ['kharif'], duration: [90, 110],
    sowMonths: [6, 7], soils: ['black', 'black-regur', 'loam', 'mixed-red-black'],
    tempOpt: [25, 32], tempMin: 15, tempMax: 38, waterNeed: [450, 600],
    seedRate: { value: 65, unit: 'kg/ha' },
    spacing: '45 × 5 cm', npk: { n: 25, p: 60, k: 40 },
    yieldQha: [18, 28], costPerHa: 42000, mspId: 'soybean-yellow',
    critical: ['flowering', 'podfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 12, 0.40, [['Sow only after 100 mm of rain has fallen', '100 मिमी वर्षा हो जाने के बाद ही बुवाई करें'], ['Broad-bed furrow planting saves the crop in heavy rain years', 'भारी वर्षा वाले वर्षों में चौड़ी क्यारी-नाली विधि फ़सल बचाती है']], ['seed-rot', 'collar-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 12, 35, 0.75, [['Post-emergence weedicide by 20 days, or hoe twice', '20 दिन तक खरपतवारनाशी, या दो गुड़ाई करें']], ['girdle-beetle', 'semilooper']],
      ['flowering', 'Flowering', 'फूल आना', 35, 60, 1.10, [['Scout for girdle beetle ring-cuts on stems and cut those shoots out', 'तने पर गर्डल बीटल के छल्लेदार कट देखें और वे शाखाएँ काट दें']], ['girdle-beetle', 'yellow-mosaic', 'rust']],
      ['podfill', 'Pod filling', 'फली भरना', 60, 85, 1.15, [['A dry spell at pod fill is the biggest yield loss in soybean', 'फली भरते समय सूखा सोयाबीन की सबसे बड़ी हानि है']], ['rust', 'pod-borer', 'anthracnose']],
      ['maturity', 'Maturity', 'पकना', 85, 110, 0.50, [['Harvest at 14–15% moisture; delay cracks the seed coat', '14–15% नमी पर कटाई; देर से बीज का छिलका फटता है']], []],
    ],
  }),
  crop({
    id: 'sunflower',
    name: 'Sunflower', nameHi: 'सूरजमुखी', nameMr: 'सूर्यफूल', nameBn: 'সূর্যমুখী',
    namePa: 'ਸੂਰਜਮੁਖੀ', nameTe: 'ప్రొద్దుతిరుగుడు', nameTa: 'சூரியகாந்தி', nameGu: 'સૂરજમુખી',
    category: 'oilseed', seasons: ['rabi', 'zaid', 'kharif'], duration: [90, 110],
    sowMonths: [1, 2], soils: ['loam', 'black', 'sandy-loam', 'alluvial'],
    tempOpt: [20, 30], tempMin: 8, tempMax: 38, waterNeed: [400, 550],
    seedRate: { value: 8, unit: 'kg/ha', note: 'hybrid' },
    spacing: '60 × 30 cm', npk: { n: 80, p: 60, k: 40 },
    yieldQha: [15, 25], costPerHa: 40000, mspId: 'sunflower',
    critical: ['budding', 'flowering'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 12, 0.35, [['Apply 20 kg/ha sulphur and 10 kg/ha zinc sulphate at sowing', 'बुवाई पर 20 किग्रा/हे गंधक और 10 किग्रा/हे ज़िंक सल्फ़ेट दें']], ['seed-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 12, 35, 0.70, [['Thin to one plant per hill by 15 days', '15 दिन तक प्रति थान एक पौधा रखें']], ['jassid', 'alternaria-blight']],
      ['budding', 'Star bud', 'कली अवस्था', 35, 55, 1.00, [['Irrigate at star bud — the first critical stage', 'तारा-कली पर सिंचाई — पहली नाज़ुक अवस्था']], ['alternaria-blight', 'head-borer']],
      ['flowering', 'Flowering', 'फूल आना', 55, 75, 1.15, [['Hand-pollinate by rubbing heads or keep 5 bee hives per hectare', 'सिरों को रगड़कर परागण करें या प्रति हेक्टेयर 5 मधुमक्खी बक्से रखें']], ['head-borer', 'necrosis-virus']],
      ['grainfill', 'Seed filling', 'दाना भरना', 75, 95, 0.90, [['Bird damage peaks now — net or scare the heads', 'अब पक्षी नुक़सान अधिक — जाल लगाएँ या रखवाली करें']], ['head-rot']],
      ['maturity', 'Maturity', 'पकना', 95, 110, 0.40, [['Harvest when the back of the head turns lemon yellow', 'सिर का पिछला भाग नींबू-पीला होने पर कटाई करें']], []],
    ],
  }),
  crop({
    id: 'sesame',
    name: 'Sesame (Til)', nameHi: 'तिल', nameMr: 'तीळ', nameBn: 'তিল', namePa: 'ਤਿਲ',
    nameTe: 'నువ్వులు', nameTa: 'எள்', nameGu: 'તલ',
    category: 'oilseed', seasons: ['kharif', 'zaid'], duration: [80, 100],
    sowMonths: [6, 7], soils: ['sandy-loam', 'loam', 'red-loam', 'alluvial'],
    tempOpt: [25, 35], tempMin: 15, tempMax: 42, waterNeed: [300, 450],
    seedRate: { value: 5, unit: 'kg/ha' },
    spacing: '30 × 10 cm', npk: { n: 40, p: 20, k: 20 },
    yieldQha: [5, 10], costPerHa: 28000, mspId: 'sesamum',
    critical: ['flowering'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 12, 0.35, [['Mix seed with sand for even, shallow sowing', 'समान उथली बुवाई हेतु बीज को रेत में मिलाएँ']], ['seedling-blight']],
      ['vegetative', 'Vegetative', 'बढ़वार', 12, 35, 0.70, [['Thin at 15 days; sesame will not tolerate waterlogging even briefly', '15 दिन पर छँटाई; तिल थोड़ा भी जलभराव नहीं सहती']], ['phyllody', 'leaf-webber']],
      ['flowering', 'Flowering', 'फूल आना', 35, 60, 1.10, [['Remove phyllody-affected plants — leafy flowers never set seed', 'फिलोडी वाले पौधे हटाएँ — पत्तीनुमा फूल में बीज नहीं बनता']], ['phyllody', 'leaf-webber', 'gall-fly']],
      ['capsule', 'Capsule filling', 'फली भरना', 60, 80, 0.90, [['One irrigation at capsule fill if it has not rained', 'वर्षा न हुई हो तो फली भरते समय एक सिंचाई']], ['capsule-borer']],
      ['maturity', 'Maturity', 'पकना', 80, 100, 0.25, [['Cut when lower capsules yellow, stack upright and shake out seed', 'निचली फलियाँ पीली हों तब काटें, खड़ा गट्ठर लगाकर बीज झाड़ें']], []],
    ],
  }),
  crop({
    id: 'castor',
    name: 'Castor', nameHi: 'अरंडी', nameMr: 'एरंड', nameBn: 'রেড়ি', namePa: 'ਅਰਿੰਡ',
    nameTe: 'ఆముదం', nameTa: 'ஆமணக்கு', nameGu: 'દિવેલા',
    category: 'oilseed', seasons: ['kharif'], duration: [150, 210],
    sowMonths: [7, 8], soils: ['sandy-loam', 'red-loam', 'black', 'loam'],
    tempOpt: [20, 32], tempMin: 12, tempMax: 42, waterNeed: [500, 700],
    seedRate: { value: 5, unit: 'kg/ha', note: 'hybrid' },
    spacing: '90 × 45 cm', npk: { n: 80, p: 40, k: 20 },
    yieldQha: [15, 30], costPerHa: 45000, mspId: null,
    critical: ['spike1', 'spike2'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.35, [['Soak seed 12 hours before sowing for even germination', 'समान अंकुरण हेतु बीज 12 घंटे भिगोएँ']], ['seedling-blight']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 50, 0.80, [['Top-dress N in three splits — castor keeps producing spikes', 'नाइट्रोजन तीन बार में दें — अरंडी लगातार माला देती है']], ['semilooper', 'wilt']],
      ['spike1', 'Primary spike', 'प्रथम माला', 50, 100, 1.15, [['Harvest the primary spike as soon as capsules brown, to push secondaries', 'फली भूरी होते ही प्रथम माला तोड़ें ताकि अगली मालाएँ बनें']], ['capsule-borer', 'botrytis']],
      ['spike2', 'Secondary spikes', 'द्वितीय मालाएँ', 100, 160, 1.10, [['Irrigate every 15–20 days through spike development', 'माला बनते समय हर 15–20 दिन सिंचाई करें']], ['capsule-borer', 'semilooper']],
      ['maturity', 'Later pickings', 'बाद की तुड़ाई', 160, 210, 0.60, [['Pick in 3–4 rounds; dry capsules split and lose seed', '3–4 बार तुड़ाई करें; सूखी फली फटकर बीज गिरा देती है']], []],
    ],
  }),
  // -------------------------------------------------------------- cash crops
  crop({
    id: 'cotton',
    name: 'Cotton', nameHi: 'कपास', nameMr: 'कापूस', nameBn: 'তুলা', namePa: 'ਨਰਮਾ',
    nameTe: 'పత్తి', nameTa: 'பருத்தி', nameGu: 'કપાસ',
    category: 'cash', seasons: ['kharif'], duration: [160, 210],
    sowMonths: [5, 6], soils: ['black', 'black-regur', 'alluvial', 'red-loam'],
    tempOpt: [21, 32], tempMin: 15, tempMax: 42, waterNeed: [700, 1000],
    seedRate: { value: 1.5, unit: 'kg/ha', note: 'Bt hybrid, 450 g per packet' },
    spacing: '90 × 60 cm', npk: { n: 120, p: 60, k: 60 },
    yieldQha: [15, 28], costPerHa: 80000, mspId: 'cotton-medium',
    critical: ['flowering', 'bollfill'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 15, 0.35, [['Sow only refuge (non-Bt) rows around the field as the packet instructs', 'पैकेट के अनुसार खेत के चारों ओर रेफ़्यूज (नॉन-बीटी) कतार अवश्य बोएँ']], ['seedling-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 55, 0.70, [['Two hoeings and earthing up by 45 days', '45 दिन तक दो गुड़ाई और मिट्टी चढ़ाना'], ['Install 5 pheromone traps per hectare for pink bollworm now', 'अब गुलाबी सुंडी हेतु प्रति हेक्टेयर 5 फ़ेरोमोन ट्रैप लगाएँ']], ['jassid', 'whitefly', 'thrips']],
      ['squaring', 'Squaring', 'घेंटी बनना', 55, 85, 1.00, [['Top-dress N in splits; stop after peak flowering', 'नाइट्रोजन बाँटकर दें; अधिकतम फूल के बाद बंद करें']], ['pink-bollworm', 'whitefly', 'leaf-curl-virus']],
      ['flowering', 'Flowering & boll set', 'फूल और घेंटी', 85, 130, 1.15, [['Open 20 flowers weekly and check for pink bollworm larvae inside', 'सप्ताह में 20 फूल खोलकर भीतर गुलाबी सुंडी देखें'], ['Never let the crop wilt at boll set', 'घेंटी बनते समय फ़सल मुरझाने न दें']], ['pink-bollworm', 'american-bollworm', 'bacterial-blight']],
      ['bollfill', 'Boll development', 'घेंटी विकास', 130, 175, 1.05, [['Skip late N — it delays maturity and invites sucking pests', 'देर से नाइट्रोजन न दें — पकना टलता है और रस-चूसक कीट आते हैं']], ['pink-bollworm', 'boll-rot', 'para-wilt']],
      ['picking', 'Picking', 'चुनाई', 175, 210, 0.65, [['Pick dry, fully open bolls in 3–4 rounds; keep trash out of the lot', '3–4 बार सूखी खुली घेंटी चुनें; कचरा न मिलाएँ']], ['boll-rot']],
    ],
  }),
  crop({
    id: 'sugarcane',
    name: 'Sugarcane', nameHi: 'गन्ना', nameMr: 'ऊस', nameBn: 'আখ', namePa: 'ਗੰਨਾ',
    nameTe: 'చెరకు', nameTa: 'கரும்பு', nameGu: 'શેરડી',
    category: 'cash', seasons: ['perennial'], duration: [300, 365],
    sowMonths: [2, 3], soils: ['alluvial', 'loam', 'black', 'clay'],
    tempOpt: [22, 34], tempMin: 12, tempMax: 42, waterNeed: [1500, 2500],
    seedRate: { value: 75, unit: 'q/ha', note: 'three-budded setts' },
    spacing: '90 cm rows', npk: { n: 250, p: 85, k: 85 },
    yieldQha: [700, 1000], costPerHa: 150000, mspId: 'sugarcane-frp',
    critical: ['tillering', 'grand'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 45, 0.45, [['Treat setts in carbendazim before planting', 'रोपाई से पहले टुकड़ों को कार्बेन्डाजिम से उपचारित करें'], ['Keep the furrow moist; germination decides your final stand', 'नाली नम रखें; अंकुरण से ही अंतिम पौध-संख्या तय होती है']], ['sett-rot', 'termite']],
      ['tillering', 'Tillering', 'कल्ले फूटना', 45, 120, 0.85, [['Two-thirds of the N by 90 days, then earth up', '90 दिन तक दो-तिहाई नाइट्रोजन, फिर मिट्टी चढ़ाएँ'], ['Gap-fill any blanks before 45 days', '45 दिन से पहले ख़ाली जगह भरें']], ['early-shoot-borer', 'termite']],
      ['grand', 'Grand growth', 'तेज़ बढ़वार', 120, 270, 1.25, [['Irrigate every 10–12 days in summer — this is peak water demand', 'गर्मी में हर 10–12 दिन सिंचाई — अब पानी की सबसे अधिक ज़रूरत'], ['Trash mulch the interspace to cut evaporation and weeds', 'वाष्पीकरण और खरपतवार घटाने हेतु पत्ती की पलवार बिछाएँ']], ['top-borer', 'pyrilla', 'red-rot']],
      ['maturity', 'Maturity & ripening', 'पकना', 270, 330, 0.80, [['Stop irrigation 3–4 weeks before harvest to raise sugar recovery', 'चीनी रिकवरी बढ़ाने हेतु कटाई से 3–4 सप्ताह पहले सिंचाई बंद करें'], ['Prop the canes together against lodging', 'गिरने से बचाने हेतु गन्ने बाँधकर सहारा दें']], ['red-rot', 'smut', 'woolly-aphid']],
      ['harvest', 'Harvest / ratoon', 'कटाई / पेड़ी', 330, 365, 0.70, [['Cut at ground level — a high stubble ruins the ratoon crop', 'ज़मीन के बराबर काटें — ऊँचा ठूँठ पेड़ी फ़सल बिगाड़ता है'], ['Mill within 24 hours of cutting; sucrose falls fast after that', 'कटाई के 24 घंटे में मिल भेजें; उसके बाद शर्करा तेज़ी से घटती है']], []],
    ],
  }),
  crop({
    id: 'jute',
    name: 'Jute', nameHi: 'जूट / पटसन', nameMr: 'ज्यूट', nameBn: 'পাট', namePa: 'ਜੂਟ',
    nameTe: 'జనుము', nameTa: 'சணல்', nameGu: 'જ્યુટ',
    category: 'cash', seasons: ['kharif'], duration: [110, 140],
    sowMonths: [3, 4], soils: ['alluvial', 'loam', 'clay', 'terai'],
    tempOpt: [24, 35], tempMin: 15, tempMax: 40, waterNeed: [500, 750],
    seedRate: { value: 7, unit: 'kg/ha', note: 'Capsularis, line sown' },
    spacing: '25 × 7 cm', npk: { n: 60, p: 30, k: 30 },
    yieldQha: [20, 30], costPerHa: 52000, mspId: 'jute',
    critical: ['vegetative'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 20, 0.40, [['Line sowing beats broadcasting — weeding becomes possible', 'कतार बुवाई छिटकवाँ से बेहतर — निराई संभव होती है']], ['seedling-blight']],
      ['thinning', 'Thinning', 'छँटाई', 20, 40, 0.70, [['Thin to 7 cm at 20–25 days; crowded jute gives thin, weak fibre', '20–25 दिन पर 7 सेमी दूरी रखें; घनी जूट का रेशा पतला रहता है']], ['stem-rot', 'semilooper']],
      ['vegetative', 'Rapid elongation', 'तेज़ बढ़वार', 40, 90, 1.10, [['Top-dress N at 40 days; jute grows nearly all its height now', '40 दिन पर नाइट्रोजन दें; अब जूट की पूरी लंबाई बनती है']], ['stem-rot', 'jute-mite']],
      ['harvest', 'Harvest & retting', 'कटाई और सड़ाना', 90, 125, 0.60, [['Cut at small-pod stage for the best fibre strength', 'सर्वोत्तम रेशा हेतु छोटी फली अवस्था पर कटाई करें'], ['Ret in clean, slow-moving water for 12–18 days, not in mud', '12–18 दिन साफ़ बहते पानी में सड़ाएँ, कीचड़ में नहीं']], []],
      ['extraction', 'Fibre extraction', 'रेशा निकालना', 125, 140, 0.30, [['Wash the fibre well and sun-dry on a bamboo rack, not on soil', 'रेशा अच्छी तरह धोकर बाँस की टाँड पर सुखाएँ, ज़मीन पर नहीं']], []],
    ],
  }),
  // ---------------------------------------------------------------- vegetables
  crop({
    id: 'potato',
    name: 'Potato', nameHi: 'आलू', nameMr: 'बटाटा', nameBn: 'আলু', namePa: 'ਆਲੂ',
    nameTe: 'బంగాళదుంప', nameTa: 'உருளைக்கிழங்கு', nameGu: 'બટાટા',
    category: 'vegetable', seasons: ['rabi'], duration: [75, 110],
    sowMonths: [10, 11], soils: ['sandy-loam', 'loam', 'alluvial'],
    tempOpt: [16, 24], tempMin: 3, tempMax: 32, waterNeed: [450, 650],
    seedRate: { value: 25, unit: 'q/ha', note: '35–45 mm seed tubers' },
    spacing: '60 × 20 cm', npk: { n: 180, p: 80, k: 100 },
    yieldQha: [200, 350], costPerHa: 120000, mspId: null,
    critical: ['stolon', 'tuberfill'],
    stages: [
      ['sprouting', 'Sprouting', 'अंकुरण', 0, 20, 0.50, [['Plant certified, sprouted seed 5–7 cm deep on ridges', 'प्रमाणित अंकुरित बीज मेड़ पर 5–7 सेमी गहरा लगाएँ'], ['First light irrigation right after planting', 'रोपाई के तुरंत बाद पहली हल्की सिंचाई']], ['black-scurf']],
      ['vegetative', 'Vegetative', 'बढ़वार', 20, 40, 0.80, [['Earth up at 25–30 days and top-dress the remaining N', '25–30 दिन पर मिट्टी चढ़ाकर बची नाइट्रोजन दें']], ['early-blight', 'aphid']],
      ['stolon', 'Stolon & tuber initiation', 'कंद बनना शुरू', 40, 60, 1.10, [['Keep the soil evenly moist — never let it dry then flood', 'मिट्टी समान नम रखें — सूखने के बाद भरपूर पानी न दें'], ['Watch for late blight once night temperature falls below 15 °C with fog', 'रात का तापमान 15 °C से नीचे और धुंध हो तो पछेती झुलसा देखें']], ['late-blight', 'early-blight']],
      ['tuberfill', 'Tuber bulking', 'कंद भरना', 60, 90, 1.15, [['This is when yield is made — irrigate every 7–10 days', 'उपज अब बनती है — हर 7–10 दिन सिंचाई करें']], ['late-blight', 'potato-tuber-moth']],
      ['maturity', 'Maturity', 'पकना', 90, 110, 0.75, [['Cut the haulm 10–15 days before digging so skins set', 'खोदने से 10–15 दिन पहले पत्तियाँ काट दें ताकि छिलका पक्का हो'], ['Cure tubers in shade for a week before storage', 'भंडारण से पहले कंद एक सप्ताह छाया में रखें']], ['tuber-rot']],
    ],
  }),
  crop({
    id: 'tomato',
    name: 'Tomato', nameHi: 'टमाटर', nameMr: 'टोमॅटो', nameBn: 'টমেটো', namePa: 'ਟਮਾਟਰ',
    nameTe: 'టొమాటో', nameTa: 'தக்காளி', nameGu: 'ટામેટા',
    category: 'vegetable', seasons: ['rabi', 'kharif', 'zaid'], duration: [110, 150],
    sowMonths: [6, 11], soils: ['loam', 'sandy-loam', 'red-loam', 'alluvial'],
    tempOpt: [20, 27], tempMin: 10, tempMax: 35, waterNeed: [400, 600],
    seedRate: { value: 400, unit: 'g/ha', note: 'hybrid, raised nursery' },
    spacing: '60 × 45 cm', npk: { n: 120, p: 80, k: 60 },
    yieldQha: [250, 500], costPerHa: 130000, mspId: null,
    critical: ['flowering', 'fruitfill'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 25, 0.60, [['Raise the nursery on a 15 cm bed and cover with 40-mesh net against virus vectors', 'नर्सरी 15 सेमी ऊँची क्यारी पर बनाएँ और विषाणु-वाहक से बचाव हेतु 40-मेश जाली लगाएँ']], ['damping-off']],
      ['transplant', 'Transplanting', 'रोपाई', 25, 45, 0.75, [['Transplant 25–30 day seedlings in the evening, then irrigate', '25–30 दिन की पौध शाम को रोपें, फिर सिंचाई करें'], ['Dip roots in Trichoderma slurry before planting', 'रोपाई से पहले जड़ें ट्राइकोडर्मा घोल में डुबाएँ']], ['damping-off', 'bacterial-wilt']],
      ['vegetative', 'Vegetative & staking', 'बढ़वार और सहारा', 45, 70, 0.95, [['Stake the plants before they lodge; remove lower suckers', 'गिरने से पहले सहारा दें; निचले सकर हटाएँ'], ['Yellow sticky traps at 10 per hectare for whitefly', 'सफ़ेद मक्खी हेतु प्रति हेक्टेयर 10 पीले चिपचिपे ट्रैप']], ['leaf-curl-virus', 'whitefly', 'early-blight']],
      ['flowering', 'Flowering', 'फूल आना', 70, 95, 1.15, [['Uneven watering now causes blossom drop and fruit cracking', 'अब असमान सिंचाई से फूल झड़ते और फल फटते हैं'], ['Spray 0.5% calcium nitrate against blossom-end rot', 'ब्लॉसम-एंड रॉट हेतु 0.5% कैल्शियम नाइट्रेट छिड़कें']], ['fruit-borer', 'leaf-curl-virus', 'late-blight']],
      ['fruitfill', 'Fruit development', 'फल विकास', 95, 130, 1.15, [['Pheromone traps for fruit borer; pick and destroy bored fruit', 'फल-छेदक हेतु फ़ेरोमोन ट्रैप; छेदित फल तोड़कर नष्ट करें']], ['fruit-borer', 'late-blight', 'bacterial-wilt']],
      ['harvest', 'Harvesting', 'तुड़ाई', 130, 150, 0.85, [['Pick at breaker stage for distant markets, ripe for local sale', 'दूर मंडी हेतु कच्ची-पकी, स्थानीय बिक्री हेतु पकी तुड़ाई करें']], ['fruit-rot']],
    ],
  }),
  crop({
    id: 'onion',
    name: 'Onion', nameHi: 'प्याज़', nameMr: 'कांदा', nameBn: 'পেঁয়াজ', namePa: 'ਪਿਆਜ਼',
    nameTe: 'ఉల్లిపాయ', nameTa: 'வெங்காயம்', nameGu: 'ડુંગળી',
    category: 'vegetable', seasons: ['rabi', 'kharif'], duration: [120, 160],
    sowMonths: [10, 11], soils: ['loam', 'sandy-loam', 'black', 'alluvial'],
    tempOpt: [15, 25], tempMin: 5, tempMax: 35, waterNeed: [350, 550],
    seedRate: { value: 8, unit: 'kg/ha', note: 'nursery raised' },
    spacing: '15 × 10 cm', npk: { n: 110, p: 60, k: 60 },
    yieldQha: [250, 400], costPerHa: 100000, mspId: null,
    critical: ['bulbing'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 40, 0.70, [['Sow on raised beds; 45-day seedlings transplant best', 'ऊँची क्यारी पर बोएँ; 45 दिन की पौध रोपाई हेतु सर्वोत्तम']], ['damping-off']],
      ['transplant', 'Transplanting', 'रोपाई', 40, 60, 0.80, [['Trim the seedling tips before planting to reduce transpiration', 'रोपाई से पहले पौध के सिरे काटें ताकि वाष्पोत्सर्जन घटे'], ['Apply 25 kg/ha sulphur — it drives pungency and keeping quality', '25 किग्रा/हे गंधक दें — तीखापन और भंडारण गुण इसी से']], ['damping-off', 'thrips']],
      ['vegetative', 'Vegetative', 'बढ़वार', 60, 95, 1.00, [['Weed thrice — onion cannot compete with weeds at all', 'तीन बार निराई करें — प्याज़ खरपतवार से मुक़ाबला नहीं कर सकती'], ['Watch for silvery streaks from thrips on young leaves', 'नई पत्तियों पर थ्रिप्स की चाँदी जैसी लकीरें देखें']], ['thrips', 'purple-blotch']],
      ['bulbing', 'Bulb development', 'गाँठ बनना', 95, 135, 1.05, [['Irrigate every 8–10 days; stop nitrogen now or necks stay thick', 'हर 8–10 दिन सिंचाई; अब नाइट्रोजन बंद करें वरना गर्दन मोटी रहेगी']], ['purple-blotch', 'stemphylium-blight', 'thrips']],
      ['maturity', 'Maturity & curing', 'पकना और सुखाना', 135, 160, 0.75, [['Stop irrigation when 50% of the tops fall over', '50% पत्तियाँ गिरने पर सिंचाई बंद करें'], ['Cure bulbs in shade for 2–3 weeks with 2 cm neck left on', 'गाँठ 2 सेमी गर्दन सहित 2–3 सप्ताह छाया में सुखाएँ']], ['bulb-rot']],
    ],
  }),
  crop({
    id: 'brinjal',
    name: 'Brinjal', nameHi: 'बैंगन', nameMr: 'वांगे', nameBn: 'বেগুন', namePa: 'ਬੈਂਗਣ',
    nameTe: 'వంకాయ', nameTa: 'கத்தரிக்காய்', nameGu: 'રીંગણ',
    category: 'vegetable', seasons: ['kharif', 'rabi', 'zaid'], duration: [140, 180],
    sowMonths: [6, 11], soils: ['loam', 'sandy-loam', 'clay', 'alluvial'],
    tempOpt: [22, 30], tempMin: 12, tempMax: 40, waterNeed: [450, 650],
    seedRate: { value: 400, unit: 'g/ha', note: 'hybrid' },
    spacing: '60 × 60 cm', npk: { n: 120, p: 60, k: 60 },
    yieldQha: [250, 400], costPerHa: 110000, mspId: null,
    critical: ['flowering', 'fruiting'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 30, 0.60, [['Raise under net; 30-day seedlings are ideal', 'जाली के नीचे नर्सरी; 30 दिन की पौध सर्वोत्तम']], ['damping-off']],
      ['transplant', 'Transplanting', 'रोपाई', 30, 50, 0.75, [['Do not follow tomato, chilli or potato in the same plot', 'उसी खेत में टमाटर, मिर्च या आलू के बाद न लगाएँ']], ['bacterial-wilt', 'damping-off']],
      ['vegetative', 'Vegetative', 'बढ़वार', 50, 80, 0.95, [['Clip and destroy wilted shoot tips weekly — that is shoot borer', 'हर सप्ताह मुरझाई शाखा-सिरे काटकर नष्ट करें — यही प्ररोह छेदक है']], ['shoot-fruit-borer', 'jassid', 'little-leaf']],
      ['flowering', 'Flowering', 'फूल आना', 80, 110, 1.05, [['Pheromone traps at 12 per hectare for shoot and fruit borer', 'प्ररोह-फल छेदक हेतु प्रति हेक्टेयर 12 फ़ेरोमोन ट्रैप']], ['shoot-fruit-borer', 'little-leaf', 'phomopsis-blight']],
      ['fruiting', 'Fruiting', 'फल आना', 110, 160, 1.05, [['Pick every 4–5 days; over-mature fruit stops new flowering', 'हर 4–5 दिन तुड़ाई करें; अधिक पका फल नए फूल रोक देता है']], ['shoot-fruit-borer', 'phomopsis-blight', 'mite']],
      ['harvest', 'Later pickings', 'बाद की तुड़ाई', 160, 180, 0.90, [['Rogue out little-leaf plants — they will never bear', 'लिटल-लीफ वाले पौधे उखाड़ दें — उनमें फल नहीं आएगा']], ['little-leaf']],
    ],
  }),
  crop({
    id: 'okra',
    name: 'Okra (Bhindi)', nameHi: 'भिंडी', nameMr: 'भेंडी', nameBn: 'ঢেঁড়স', namePa: 'ਭਿੰਡੀ',
    nameTe: 'బెండకాయ', nameTa: 'வெண்டைக்காய்', nameGu: 'ભીંડા',
    category: 'vegetable', seasons: ['zaid', 'kharif'], duration: [90, 120],
    sowMonths: [2, 7], soils: ['loam', 'sandy-loam', 'alluvial'],
    tempOpt: [24, 32], tempMin: 15, tempMax: 42, waterNeed: [350, 500],
    seedRate: { value: 12, unit: 'kg/ha', note: '18 kg/ha in summer' },
    spacing: '45 × 20 cm', npk: { n: 100, p: 50, k: 50 },
    yieldQha: [100, 180], costPerHa: 75000, mspId: null,
    critical: ['flowering', 'fruiting'],
    stages: [
      ['germination', 'Germination', 'अंकुरण', 0, 12, 0.50, [['Soak seed 6 hours; summer sowing needs the higher seed rate', 'बीज 6 घंटे भिगोएँ; ग्रीष्म बुवाई में बीज दर अधिक रखें']], ['seed-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 12, 35, 0.75, [['Hoe at 20 days and top-dress a third of the N', '20 दिन पर गुड़ाई कर एक-तिहाई नाइट्रोजन दें']], ['yellow-vein-mosaic', 'whitefly', 'jassid']],
      ['flowering', 'Flowering', 'फूल आना', 35, 55, 1.00, [['Remove yellow-vein-mosaic plants at first sight, roots and all', 'पीली शिरा मोज़ेक वाले पौधे दिखते ही जड़ सहित हटाएँ']], ['yellow-vein-mosaic', 'shoot-fruit-borer']],
      ['fruiting', 'Fruiting', 'फल आना', 55, 95, 1.05, [['Pick every 2–3 days at tender stage; fibre sets in fast', 'हर 2–3 दिन कोमल अवस्था में तुड़ाई करें; रेशा जल्दी बनता है'], ['Irrigate every 5–7 days in summer', 'गर्मी में हर 5–7 दिन सिंचाई करें']], ['shoot-fruit-borer', 'mite', 'powdery-mildew']],
      ['harvest', 'Later pickings', 'बाद की तुड़ाई', 95, 120, 0.80, [['A ratoon flush is possible if you cut back and irrigate', 'कटाई-छँटाई और सिंचाई से दूसरी फ़सल संभव है']], ['powdery-mildew']],
    ],
  }),
  crop({
    id: 'chilli',
    name: 'Chilli', nameHi: 'मिर्च', nameMr: 'मिरची', nameBn: 'লঙ্কা', namePa: 'ਮਿਰਚ',
    nameTe: 'మిరప', nameTa: 'மிளகாய்', nameGu: 'મરચાં',
    category: 'spice', seasons: ['kharif', 'rabi'], duration: [150, 210],
    sowMonths: [5, 6], soils: ['black', 'red-loam', 'loam', 'sandy-loam'],
    tempOpt: [20, 30], tempMin: 12, tempMax: 38, waterNeed: [500, 700],
    seedRate: { value: 1, unit: 'kg/ha', note: 'nursery raised' },
    spacing: '60 × 45 cm', npk: { n: 120, p: 60, k: 60 },
    yieldQha: [20, 30], costPerHa: 115000, mspId: null,
    critical: ['flowering', 'fruiting'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 35, 0.60, [['Cover the nursery with 40-mesh net — thrips carry leaf curl in early', 'नर्सरी 40-मेश जाली से ढकें — थ्रिप्स शुरू में ही मुरड़ा फैलाते हैं']], ['damping-off']],
      ['transplant', 'Transplanting', 'रोपाई', 35, 60, 0.75, [['Transplant 35–40 day seedlings; irrigate the same evening', '35–40 दिन की पौध रोपें; उसी शाम सिंचाई करें']], ['damping-off', 'thrips']],
      ['vegetative', 'Vegetative', 'बढ़वार', 60, 95, 0.95, [['Blue sticky traps for thrips, yellow for whitefly, 15 each per hectare', 'थ्रिप्स हेतु नीले, सफ़ेद मक्खी हेतु पीले — प्रति हेक्टेयर 15-15 ट्रैप']], ['thrips', 'leaf-curl-complex', 'mite']],
      ['flowering', 'Flowering', 'फूल आना', 95, 130, 1.05, [['Do not overdose nitrogen — flowers drop and plants go leafy', 'नाइट्रोजन अधिक न दें — फूल झड़ते हैं और पौधा पत्तीदार हो जाता है']], ['leaf-curl-complex', 'anthracnose', 'fruit-borer']],
      ['fruiting', 'Green fruit', 'हरा फल', 130, 175, 1.10, [['Pick green chilli every 8–10 days, or leave for dry red', 'हरी मिर्च हर 8–10 दिन तोड़ें, या लाल सुखाने हेतु छोड़ें']], ['anthracnose', 'fruit-borer', 'mite']],
      ['dryred', 'Dry red harvest', 'लाल मिर्च कटाई', 175, 210, 0.90, [['Dry on a clean floor or tarpaulin to 10% moisture, never on bare soil', 'साफ़ फ़र्श या तिरपाल पर 10% नमी तक सुखाएँ, नंगी ज़मीन पर नहीं']], ['fruit-rot', 'aflatoxin']],
    ],
  }),
  crop({
    id: 'cauliflower',
    name: 'Cauliflower', nameHi: 'फूलगोभी', nameMr: 'फुलकोबी', nameBn: 'ফুলকপি',
    namePa: 'ਫੁੱਲ ਗੋਭੀ', nameTe: 'కాలీఫ్లవర్', nameTa: 'காலிஃபிளவர்', nameGu: 'ફૂલકોબી',
    category: 'vegetable', seasons: ['rabi', 'kharif'], duration: [90, 130],
    sowMonths: [8, 10], soils: ['loam', 'sandy-loam', 'alluvial'],
    tempOpt: [15, 22], tempMin: 5, tempMax: 30, waterNeed: [350, 500],
    seedRate: { value: 500, unit: 'g/ha' },
    spacing: '45 × 45 cm', npk: { n: 120, p: 60, k: 60 },
    yieldQha: [200, 300], costPerHa: 90000, mspId: null,
    critical: ['curd'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 28, 0.70, [['Match the variety to your sowing date — early types bolt in cold', 'क़िस्म बुवाई तिथि के अनुसार चुनें — अगेती क़िस्म ठंड में फूट जाती है']], ['damping-off']],
      ['transplant', 'Transplanting', 'रोपाई', 28, 45, 0.80, [['Apply 2 kg/ha borax and 20 kg/ha molybdenum-bearing mix to prevent browning and whiptail', 'भूरापन और व्हिपटेल रोकने हेतु 2 किग्रा/हे बोरेक्स दें']], ['damping-off']],
      ['vegetative', 'Vegetative', 'बढ़वार', 45, 70, 0.95, [['Top-dress N at 30 days after transplanting and earth up', 'रोपाई के 30 दिन बाद नाइट्रोजन दें और मिट्टी चढ़ाएँ']], ['diamondback-moth', 'aphid']],
      ['curd', 'Curd formation', 'फूल बनना', 70, 105, 1.05, [['Blanch by tying outer leaves over the curd for a white head', 'सफ़ेद फूल हेतु बाहरी पत्तियाँ बाँधकर ढकें'], ['Keep the soil evenly moist — dryness makes ricey, loose curds', 'नमी समान रखें — सूखने पर फूल दानेदार और ढीला होता है']], ['diamondback-moth', 'black-rot', 'downy-mildew']],
      ['harvest', 'Harvest', 'कटाई', 105, 130, 0.95, [['Cut when the curd is compact, before it starts to open', 'फूल गठीला हो, खुलने से पहले काटें']], ['black-rot']],
    ],
  }),
  crop({
    id: 'cabbage',
    name: 'Cabbage', nameHi: 'पत्तागोभी', nameMr: 'कोबी', nameBn: 'বাঁধাকপি',
    namePa: 'ਬੰਦ ਗੋਭੀ', nameTe: 'క్యాబేజీ', nameTa: 'முட்டைக்கோஸ்', nameGu: 'કોબીજ',
    category: 'vegetable', seasons: ['rabi'], duration: [90, 130],
    sowMonths: [9, 10], soils: ['loam', 'sandy-loam', 'alluvial'],
    tempOpt: [15, 22], tempMin: 4, tempMax: 30, waterNeed: [350, 500],
    seedRate: { value: 500, unit: 'g/ha' },
    spacing: '45 × 45 cm', npk: { n: 120, p: 60, k: 60 },
    yieldQha: [250, 400], costPerHa: 85000, mspId: null,
    critical: ['heading'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 28, 0.70, [['Sow on raised beds; transplant at 4–5 true leaves', 'ऊँची क्यारी पर बोएँ; 4–5 सच्ची पत्तियों पर रोपें']], ['damping-off']],
      ['transplant', 'Transplanting', 'रोपाई', 28, 45, 0.80, [['Water immediately after transplanting and again on the third day', 'रोपाई के तुरंत बाद और तीसरे दिन सिंचाई करें']], ['damping-off']],
      ['vegetative', 'Frame building', 'ढाँचा बनना', 45, 70, 0.95, [['Spray Bt or neem for diamondback moth — it resists most chemicals', 'डायमंडबैक मॉथ हेतु बीटी या नीम छिड़कें — यह अधिकांश रसायन सह लेती है']], ['diamondback-moth', 'aphid', 'cabbage-butterfly']],
      ['heading', 'Head formation', 'गाँठ बनना', 70, 105, 1.05, [['Steady moisture makes solid heads; erratic watering splits them', 'समान नमी से गठीली गाँठ; असमान सिंचाई से गाँठ फटती है']], ['diamondback-moth', 'black-rot']],
      ['harvest', 'Harvest', 'कटाई', 105, 130, 0.95, [['Harvest when the head feels firm under thumb pressure', 'अंगूठे से दबाकर देखें, कड़ी होने पर कटाई करें']], ['black-rot']],
    ],
  }),
  crop({
    id: 'garlic',
    name: 'Garlic', nameHi: 'लहसुन', nameMr: 'लसूण', nameBn: 'রসুন', namePa: 'ਲਸਣ',
    nameTe: 'వెల్లుల్లి', nameTa: 'பூண்டு', nameGu: 'લસણ',
    category: 'spice', seasons: ['rabi'], duration: [130, 165],
    sowMonths: [10, 11], soils: ['loam', 'sandy-loam', 'black'],
    tempOpt: [13, 24], tempMin: 3, tempMax: 32, waterNeed: [350, 500],
    seedRate: { value: 500, unit: 'kg/ha', note: 'cloves' },
    spacing: '15 × 10 cm', npk: { n: 100, p: 50, k: 50 },
    yieldQha: [100, 180], costPerHa: 120000, mspId: null,
    critical: ['bulbing'],
    stages: [
      ['planting', 'Planting & sprouting', 'रोपाई और अंकुरण', 0, 25, 0.70, [['Plant single, healthy cloves 5 cm deep, tip upward', 'एक-एक स्वस्थ कली 5 सेमी गहरी, नुकीला सिरा ऊपर रखकर लगाएँ']], ['clove-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 25, 70, 0.90, [['Weed by hand — garlic roots are shallow and easily cut', 'हाथ से निराई करें — लहसुन की जड़ें उथली और जल्दी कटती हैं']], ['thrips', 'purple-blotch']],
      ['bulbing', 'Bulb development', 'गाँठ बनना', 70, 130, 1.00, [['Irrigate every 8–10 days; withhold nitrogen after bulbing starts', 'हर 8–10 दिन सिंचाई; गाँठ बनने पर नाइट्रोजन बंद करें']], ['purple-blotch', 'stemphylium-blight']],
      ['maturity', 'Maturity & curing', 'पकना और सुखाना', 130, 165, 0.70, [['Stop irrigation 12–15 days before digging; cure 3 weeks in shade', 'खोदने से 12–15 दिन पहले सिंचाई बंद; 3 सप्ताह छाया में सुखाएँ']], ['bulb-rot']],
    ],
  }),
  crop({
    id: 'carrot',
    name: 'Carrot', nameHi: 'गाजर', nameMr: 'गाजर', nameBn: 'গাজর', namePa: 'ਗਾਜਰ',
    nameTe: 'క్యారెట్', nameTa: 'கேரட்', nameGu: 'ગાજર',
    category: 'vegetable', seasons: ['rabi'], duration: [90, 120],
    sowMonths: [9, 11], soils: ['sandy-loam', 'loam', 'alluvial'],
    tempOpt: [15, 22], tempMin: 5, tempMax: 30, waterNeed: [350, 450],
    seedRate: { value: 5, unit: 'kg/ha' },
    spacing: '30 × 8 cm', npk: { n: 60, p: 40, k: 60 },
    yieldQha: [200, 300], costPerHa: 70000, mspId: null,
    critical: ['rootgrowth'],
    stages: [
      ['sowing', 'Sowing & germination', 'बुवाई और अंकुरण', 0, 15, 0.70, [['Sow thinly on ridges in deeply worked, stone-free soil — clods fork the roots', 'गहरी जुताई, पत्थर-रहित मिट्टी की मेड़ पर पतला बोएँ — ढेले से जड़ टेढ़ी होती है']], ['damping-off']],
      ['seedling', 'Thinning', 'छँटाई', 15, 40, 0.80, [['Thin to 8 cm apart at 25 days — crowding gives thin, forked roots', '25 दिन पर 8 सेमी दूरी पर छँटाई करें — भीड़ से जड़ पतली रहती है']], ['aphid']],
      ['rootgrowth', 'Root development', 'जड़ बनना', 40, 85, 1.00, [['Irrigate lightly every 8–10 days; never let the bed dry then flood — roots split', 'हर 8–10 दिन हल्की सिंचाई; सूखने के बाद भारी सिंचाई से जड़ फटती है']], ['leaf-blight', 'aphid']],
      ['harvest', 'Harvest', 'खुदाई', 85, 120, 0.85, [['Water lightly a day before digging so roots lift whole', 'खुदाई से एक दिन पहले हल्की सिंचाई करें ताकि जड़ पूरी निकले']], []],
    ],
  }),
  crop({
    id: 'radish',
    name: 'Radish', nameHi: 'मूली', nameMr: 'मुळा', nameBn: 'মুলা', namePa: 'ਮੂਲੀ',
    nameTe: 'ముల్లంగి', nameTa: 'முள்ளங்கி', nameGu: 'મૂળા',
    category: 'vegetable', seasons: ['rabi', 'kharif'], duration: [40, 60],
    sowMonths: [9, 12], soils: ['sandy-loam', 'loam', 'alluvial'],
    tempOpt: [15, 25], tempMin: 5, tempMax: 32, waterNeed: [200, 300],
    seedRate: { value: 10, unit: 'kg/ha' },
    spacing: '30 × 8 cm', npk: { n: 60, p: 40, k: 40 },
    yieldQha: [150, 250], costPerHa: 45000, mspId: null,
    critical: ['rootgrowth'],
    stages: [
      ['sowing', 'Sowing', 'बुवाई', 0, 10, 0.70, [['A 45-day crop — good for filling a gap between two main crops', '45 दिन की फ़सल — दो मुख्य फ़सलों के बीच खाली समय भरने हेतु उपयुक्त']], []],
      ['vegetative', 'Leaf growth', 'पत्ती बढ़वार', 10, 25, 0.85, [['Thin and hoe once at 15 days', '15 दिन पर एक बार छँटाई और गुड़ाई करें']], ['aphid', 'flea-beetle']],
      ['rootgrowth', 'Root swelling', 'जड़ मोटी होना', 25, 45, 0.95, [['Keep moisture steady — a dry check makes roots pungent and woody', 'नमी समान रखें — सूखने पर मूली कड़वी और रेशेदार होती है']], ['aphid']],
      ['harvest', 'Harvest', 'खुदाई', 45, 60, 0.85, [['Pull while young — over-mature radish turns hollow and hot', 'कच्ची अवस्था में उखाड़ें — अधिक पकने पर पोली और तीखी हो जाती है']], []],
    ],
  }),
  crop({
    id: 'bottlegourd',
    name: 'Bottle gourd', nameHi: 'लौकी', nameMr: 'दुधी भोपळा', nameBn: 'লাউ',
    namePa: 'ਘੀਆ', nameTe: 'సొరకాయ', nameTa: 'சுரைக்காய்', nameGu: 'દૂધી',
    category: 'vegetable', seasons: ['zaid', 'kharif'], duration: [90, 120],
    sowMonths: [2, 3, 6, 7], soils: ['sandy-loam', 'loam', 'alluvial'],
    tempOpt: [24, 32], tempMin: 12, tempMax: 40, waterNeed: [400, 550],
    seedRate: { value: 4, unit: 'kg/ha' },
    spacing: '2 m × 1 m on channels', npk: { n: 80, p: 50, k: 50 },
    yieldQha: [200, 350], costPerHa: 75000, mspId: null,
    critical: ['flowering', 'fruiting'],
    stages: [
      ['sowing', 'Sowing', 'बुवाई', 0, 12, 0.60, [['Soak seed overnight; sow 2–3 seeds per pit on the channel side', 'बीज रातभर भिगोएँ; नाली के किनारे प्रति गड्ढा 2–3 बीज बोएँ']], ['seedling-rot']],
      ['vine', 'Vine growth', 'बेल बढ़ना', 12, 40, 0.85, [['Train vines onto a bamboo trellis — fruit stays clean and straight', 'बेल को बाँस की मचान पर चढ़ाएँ — फल साफ़ और सीधा रहता है']], ['red-pumpkin-beetle', 'downy-mildew']],
      ['flowering', 'Flowering', 'फूल आना', 40, 60, 1.00, [['Do not spray insecticide in the morning — bees pollinate the female flowers', 'सुबह कीटनाशक न छिड़कें — मधुमक्खियाँ मादा फूलों का परागण करती हैं']], ['fruit-fly', 'powdery-mildew']],
      ['fruiting', 'Fruiting', 'फल लगना', 60, 100, 1.00, [['Pick every 3–4 days while the skin is soft and hairy', 'हर 3–4 दिन तोड़ाई करें, जब छिलका मुलायम और रोएँदार हो']], ['fruit-fly', 'downy-mildew']],
      ['harvest', 'Late harvest', 'अंतिम तुड़ाई', 100, 120, 0.85, [['Stop picking once fruit turns hard-skinned; keep a few for seed', 'छिलका कड़ा होने पर तोड़ाई बंद करें; कुछ फल बीज हेतु रखें']], []],
    ],
  }),
  crop({
    id: 'watermelon',
    name: 'Watermelon', nameHi: 'तरबूज़', nameMr: 'कलिंगड', nameBn: 'তরমুজ',
    namePa: 'ਤਰਬੂਜ਼', nameTe: 'పుచ్చకాయ', nameTa: 'தர்பூசணி', nameGu: 'તરબૂચ',
    category: 'fruit', seasons: ['zaid'], duration: [85, 110],
    sowMonths: [1, 2, 3], soils: ['sandy', 'sandy-loam', 'riverine-sand'],
    tempOpt: [24, 33], tempMin: 15, tempMax: 42, waterNeed: [400, 600],
    seedRate: { value: 3, unit: 'kg/ha' },
    spacing: '2.5 m × 0.6 m', npk: { n: 80, p: 50, k: 60 },
    yieldQha: [250, 400], costPerHa: 80000, mspId: null,
    critical: ['fruitset', 'sizing'],
    stages: [
      ['sowing', 'Sowing', 'बुवाई', 0, 12, 0.55, [['River-bed sandy soil suits it best; add 10 kg FYM per pit', 'नदी किनारे की बलुई मिट्टी सर्वोत्तम; प्रति गड्ढा 10 किग्रा गोबर खाद दें']], ['seedling-rot']],
      ['vine', 'Vine spread', 'बेल फैलना', 12, 40, 0.80, [['Spread vines in one direction so tractor-free paths stay open', 'बेल एक दिशा में फैलाएँ ताकि चलने का रास्ता खुला रहे']], ['red-pumpkin-beetle', 'aphid']],
      ['fruitset', 'Flowering & fruit set', 'फूल और फल बनना', 40, 60, 0.95, [['Hand-pollinate early morning if bee activity is low', 'मधुमक्खी कम हो तो सुबह हाथ से परागण करें']], ['fruit-fly', 'downy-mildew', 'anthracnose']],
      ['sizing', 'Fruit sizing', 'फल बढ़ना', 60, 90, 1.00, [['Irrigate every 5–6 days; place straw under fruit to stop ground rot', 'हर 5–6 दिन सिंचाई; फल के नीचे पुआल रखें ताकि सड़न न हो']], ['fruit-fly', 'anthracnose']],
      ['harvest', 'Harvest', 'तुड़ाई', 90, 110, 0.75, [['Cut irrigation 7 days before harvest for sweetness; ripe fruit sounds hollow', 'मिठास हेतु तुड़ाई से 7 दिन पहले सिंचाई बंद; पका फल थपथपाने पर पोली आवाज़ देता है']], []],
    ],
  }),
  crop({
    id: 'mango',
    name: 'Mango', nameHi: 'आम', nameMr: 'आंबा', nameBn: 'আম', namePa: 'ਅੰਬ',
    nameTe: 'మామిడి', nameTa: 'மாம்பழம்', nameGu: 'કેરી',
    category: 'fruit', seasons: ['perennial'], duration: [1825, 3650],
    sowMonths: [7, 8], soils: ['loam', 'alluvial', 'laterite', 'red'],
    tempOpt: [24, 30], tempMin: 10, tempMax: 44, waterNeed: [700, 1000],
    seedRate: { value: 100, unit: 'grafts/ha', note: '10 × 10 m spacing' },
    spacing: '10 × 10 m', npk: { n: 1000, p: 500, k: 1000, unit: 'g/tree/year at full bearing' },
    yieldQha: [80, 150], costPerHa: 95000, mspId: null,
    critical: ['flowering', 'fruitset'],
    cycleStart: 11,
    perennialNote: 'Stage days below are the annual cycle from 1 November, not from planting.',
    stages: [
      ['dormant', 'Post-harvest pruning & rest', 'कटाई बाद छँटाई और विश्राम', 0, 45, 0.65, [['Prune dead and crossing branches right after harvest, not in flowering', 'कटाई के तुरंत बाद सूखी और आपस में रगड़ती शाखाएँ काटें, फूल के समय नहीं'], ['Apply FYM and full P and K dose in the basin now', 'अब थाले में गोबर खाद और पूरी फ़ॉस्फ़ोरस-पोटाश मात्रा दें']], ['dieback', 'stem-borer']],
      ['flowering', 'Panicle emergence & bloom', 'बौर आना', 45, 105, 0.75, [['Withhold irrigation from panicle emergence to fruit set — water now causes leaf flush instead of flowers', 'बौर आने से फल बनने तक सिंचाई रोकें — अब पानी देने से फूल की जगह पत्ती निकलती है'], ['Hopper is the main enemy at bloom; spray only at dusk to spare pollinators', 'बौर पर भुनगा मुख्य शत्रु; परागणकों को बचाने हेतु केवल शाम को छिड़काव करें']], ['mango-hopper', 'powdery-mildew', 'anthracnose']],
      ['fruitset', 'Fruit set & pea stage', 'फल बनना', 105, 150, 0.85, [['Resume light irrigation after marble stage to stop fruit drop', 'गोली अवस्था के बाद हल्की सिंचाई शुरू करें ताकि फल न गिरें']], ['fruit-fly', 'anthracnose', 'mealybug']],
      ['sizing', 'Fruit development', 'फल बढ़ना', 150, 210, 1.00, [['Irrigate every 10–12 days; bag high-value fruit against fruit fly', 'हर 10–12 दिन सिंचाई; फल मक्खी से बचाव हेतु अच्छे फलों पर थैली चढ़ाएँ']], ['fruit-fly', 'spongy-tissue']],
      ['harvest', 'Maturity & harvest', 'पकना और तुड़ाई', 210, 260, 0.85, [['Harvest with 1 cm stalk using a net pole — latex burn spoils the skin', 'जाली वाले डंडे से 1 सेमी डंठल सहित तोड़ें — दूध लगने से छिलका ख़राब होता है']], ['fruit-fly', 'anthracnose']],
      ['flush', 'Vegetative flush', 'नई बढ़वार', 260, 365, 0.75, [['Let the tree build next year’s shoots; nitrogen only in this window', 'पेड़ को अगले साल की शाखाएँ बनाने दें; नाइट्रोजन केवल इसी समय दें']], ['leaf-webber', 'dieback']],
    ],
  }),
  crop({
    id: 'banana',
    name: 'Banana', nameHi: 'केला', nameMr: 'केळी', nameBn: 'কলা', namePa: 'ਕੇਲਾ',
    nameTe: 'అరటి', nameTa: 'வாழை', nameGu: 'કેળા',
    category: 'fruit', seasons: ['perennial'], duration: [330, 400],
    sowMonths: [6, 7, 2], soils: ['loam', 'alluvial', 'clay-loam'],
    tempOpt: [25, 32], tempMin: 13, tempMax: 40, waterNeed: [1400, 1800],
    seedRate: { value: 3086, unit: 'suckers/ha', note: 'tissue-culture plants at 1.8 × 1.8 m' },
    spacing: '1.8 × 1.8 m', npk: { n: 200, p: 60, k: 300 },
    yieldQha: [400, 700], costPerHa: 250000, mspId: null,
    critical: ['bunching', 'filling'],
    stages: [
      ['planting', 'Planting & establishment', 'रोपाई और जमाव', 0, 45, 0.50, [['Prefer tissue-culture plants — uniform bunches and no weevil carry-over', 'टिशू कल्चर पौधे चुनें — गुच्छे एक-समान और घुन का संक्रमण नहीं'], ['Drip plus mulch cuts water use by nearly half on this crop', 'इस फ़सल में ड्रिप और मल्च से लगभग आधा पानी बचता है']], ['nematode', 'rhizome-weevil']],
      ['vegetative', 'Vegetative growth', 'बढ़वार', 45, 150, 1.00, [['Split nitrogen and potash into monthly doses — a single heavy dose leaches away', 'नाइट्रोजन और पोटाश मासिक किश्तों में दें — एक बार भारी मात्रा बह जाती है'], ['Remove all suckers until the bunch emerges', 'गुच्छा निकलने तक सभी पिल्ले हटाएँ']], ['sigatoka', 'panama-wilt', 'banana-aphid']],
      ['bunching', 'Bunch emergence', 'गुच्छा निकलना', 150, 210, 1.10, [['Stake every plant before bunching — a loaded plant falls in the first storm', 'गुच्छा निकलने से पहले हर पौधे को सहारा दें — भरा पौधा पहली आँधी में गिर जाता है'], ['Remove the male bud a week after the last hand opens', 'अंतिम हाथ खुलने के एक सप्ताह बाद नर कली हटाएँ']], ['sigatoka', 'bunchy-top']],
      ['filling', 'Bunch filling', 'गुच्छा भरना', 210, 300, 1.10, [['Never let the soil dry now — water stress here shows as thin, ridged fingers', 'अब मिट्टी सूखने न दें — इस समय पानी की कमी से फल पतले और धारीदार रहते हैं'], ['Sleeve the bunch to prevent scarring and sunburn', 'दाग़ और धूप से बचाव हेतु गुच्छे पर स्लीव चढ़ाएँ']], ['sigatoka', 'thrips']],
      ['harvest', 'Harvest & ratoon', 'कटाई और पेड़ी', 300, 380, 0.90, [['Harvest at three-quarter fullness for distant markets', 'दूर की मंडी हेतु तीन-चौथाई भराव पर कटाई करें'], ['Keep one healthy follower sucker for the ratoon crop', 'पेड़ी फ़सल हेतु एक स्वस्थ पिल्ला छोड़ें']], ['crown-rot']],
    ],
  }),
  crop({
    id: 'guava',
    name: 'Guava', nameHi: 'अमरूद', nameMr: 'पेरू', nameBn: 'পেয়ারা', namePa: 'ਅਮਰੂਦ',
    nameTe: 'జామ', nameTa: 'கொய்யா', nameGu: 'જામફળ',
    category: 'fruit', seasons: ['perennial'], duration: [1095, 3650],
    sowMonths: [7, 8], soils: ['loam', 'alluvial', 'sandy-loam', 'red'],
    tempOpt: [23, 30], tempMin: 8, tempMax: 43, waterNeed: [800, 1000],
    seedRate: { value: 277, unit: 'plants/ha', note: '6 × 6 m spacing' },
    spacing: '6 × 6 m', npk: { n: 600, p: 300, k: 600, unit: 'g/tree/year at full bearing' },
    yieldQha: [150, 250], costPerHa: 85000, mspId: null,
    critical: ['fruitset', 'sizing'],
    cycleStart: 4,
    perennialNote: 'Annual cycle from 1 April, timed for the high-value winter (mrig bahar) crop.',
    stages: [
      ['bahar', 'Bahar treatment & rest', 'बहार उपचार और विश्राम', 0, 45, 0.60, [['For the sweet winter crop, withhold water through April–May and let leaves drop', 'मीठी जाड़े की फ़सल हेतु अप्रैल–मई में पानी रोकें और पत्तियाँ गिरने दें'], ['Prune 20–30 cm of last season’s shoots — guava fruits on new growth', 'पिछले मौसम की 20–30 सेमी शाखा काटें — अमरूद नई बढ़वार पर फल देता है']], ['wilt']],
      ['flowering', 'Flowering', 'फूल आना', 45, 90, 0.80, [['Irrigate and manure once flowering starts to hold the set', 'फूल शुरू होने पर सिंचाई और खाद दें ताकि फल टिके']], ['fruit-fly', 'anthracnose']],
      ['fruitset', 'Fruit set', 'फल बनना', 90, 150, 0.95, [['Thin to one fruit per shoot for market-grade size', 'बाज़ार योग्य आकार हेतु प्रति शाखा एक फल रखें']], ['fruit-fly', 'mealybug']],
      ['sizing', 'Fruit development', 'फल बढ़ना', 150, 240, 1.00, [['Bag fruit at lime size — the cheapest, safest fruit-fly control there is', 'नींबू के आकार पर थैली चढ़ाएँ — फल मक्खी का सबसे सस्ता और सुरक्षित उपाय']], ['fruit-fly', 'wilt']],
      ['harvest', 'Harvest', 'तुड़ाई', 240, 330, 0.85, [['Pick at colour break in 3–4 rounds; guava does not ripen well off a green pick', 'रंग बदलने पर 3–4 बार में तोड़ें; कच्चा तोड़ा फल ठीक नहीं पकता']], ['fruit-fly']],
      ['rest', 'Post-harvest', 'कटाई बाद', 330, 365, 0.70, [['Apply FYM and repair basins before the next cycle', 'अगले चक्र से पहले गोबर खाद दें और थाले सुधारें']], []],
    ],
  }),
  crop({
    id: 'papaya',
    name: 'Papaya', nameHi: 'पपीता', nameMr: 'पपई', nameBn: 'পেঁপে', namePa: 'ਪਪੀਤਾ',
    nameTe: 'బొప్పాయి', nameTa: 'பப்பாளி', nameGu: 'પપૈયા',
    category: 'fruit', seasons: ['perennial'], duration: [300, 900],
    sowMonths: [6, 7, 2], soils: ['sandy-loam', 'loam', 'alluvial'],
    tempOpt: [25, 32], tempMin: 12, tempMax: 42, waterNeed: [1000, 1400],
    seedRate: { value: 500, unit: 'g/ha', note: '~2500 plants/ha at 2 × 2 m' },
    spacing: '2 × 2 m', npk: { n: 250, p: 250, k: 500, unit: 'g/plant/year' },
    yieldQha: [400, 900], costPerHa: 180000, mspId: null,
    critical: ['flowering', 'fruiting'],
    stages: [
      ['nursery', 'Nursery', 'नर्सरी', 0, 45, 0.50, [['Raise seedlings in poly bags; papaya hates root disturbance', 'पॉली बैग में पौध तैयार करें; पपीते की जड़ छेड़ना नुक़सानदेह है']], ['damping-off']],
      ['planting', 'Planting', 'रोपाई', 45, 90, 0.65, [['Plant on 30 cm raised mounds — waterlogging kills papaya within days', '30 सेमी ऊँची मेड़ पर लगाएँ — जलभराव से पपीता कुछ दिनों में मर जाता है'], ['Plant 3 seedlings per pit and keep one hermaphrodite after flowering', 'प्रति गड्ढा 3 पौधे लगाएँ, फूल आने पर एक उभयलिंगी रखें']], ['collar-rot', 'damping-off']],
      ['vegetative', 'Vegetative growth', 'बढ़वार', 90, 150, 0.85, [['Control aphids strictly — they spread ring spot virus, which has no cure', 'माहू का सख़्ती से नियंत्रण करें — यह रिंग स्पॉट वायरस फैलाता है, जिसका इलाज नहीं']], ['ringspot-virus', 'aphid', 'mite']],
      ['flowering', 'Flowering', 'फूल आना', 150, 200, 1.00, [['Rogue out all pure male plants once sex is clear', 'लिंग स्पष्ट होने पर सभी नर पौधे निकाल दें']], ['ringspot-virus', 'powdery-mildew']],
      ['fruiting', 'Fruiting', 'फल लगना', 200, 300, 1.05, [['Irrigate every 6–8 days without fail; papaya fruits continuously and stops if stressed', 'हर 6–8 दिन नियमित सिंचाई; पपीता लगातार फल देता है और तनाव में रुक जाता है']], ['ringspot-virus', 'anthracnose', 'mite']],
      ['harvest', 'Continuous harvest', 'लगातार तुड़ाई', 300, 730, 0.95, [['Pick at one yellow streak for transport; economic life is about 2.5 years', 'ढुलाई हेतु एक पीली धारी पर तोड़ें; आर्थिक जीवन लगभग 2.5 वर्ष']], ['anthracnose', 'stem-rot']],
    ],
  }),
  crop({
    id: 'citrus',
    name: 'Citrus (Kinnow / Sweet orange)', nameHi: 'नींबू वर्गीय (किन्नू/संतरा)',
    nameMr: 'संत्रा', nameBn: 'কমলা', namePa: 'ਕਿੰਨੂ', nameTe: 'బత్తాయి',
    nameTa: 'ஆரஞ்சு', nameGu: 'સંતરા',
    category: 'fruit', seasons: ['perennial'], duration: [1460, 7300],
    sowMonths: [7, 8, 2], soils: ['sandy-loam', 'loam', 'alluvial', 'black'],
    tempOpt: [20, 30], tempMin: 5, tempMax: 42, waterNeed: [900, 1200],
    seedRate: { value: 277, unit: 'plants/ha', note: '6 × 6 m spacing' },
    spacing: '6 × 6 m', npk: { n: 800, p: 300, k: 600, unit: 'g/tree/year at full bearing' },
    yieldQha: [150, 250], costPerHa: 110000, mspId: null,
    critical: ['fruitset', 'sizing'],
    cycleStart: 12,
    perennialNote: 'Annual cycle from 1 December, matching the ambe bahar flowering of north Indian citrus.',
    stages: [
      ['rest', 'Winter rest & pruning', 'शीत विश्राम और छँटाई', 0, 45, 0.60, [['Remove water shoots below the graft union and any gummosis-affected bark', 'कलम जोड़ के नीचे की फुनगियाँ और गोंद-रोग वाली छाल हटाएँ'], ['Whitewash trunks against sunscald and borer entry', 'तने पर चूना करें — धूप से झुलसन और छेदक से बचाव']], ['gummosis', 'citrus-canker']],
      ['flowering', 'Flowering', 'फूल आना', 45, 90, 0.70, [['Irrigate lightly and evenly at bloom; heavy flooding drops flowers', 'फूल के समय हल्की समान सिंचाई; भारी सिंचाई से फूल झड़ते हैं']], ['citrus-psylla', 'greening']],
      ['fruitset', 'Fruit set & drop', 'फल बनना और झड़ना', 90, 150, 0.85, [['Some natural drop is normal; heavy drop usually means water stress or psylla', 'कुछ फल गिरना सामान्य; अधिक गिरना पानी की कमी या सिल्ला का संकेत']], ['fruit-drop', 'citrus-psylla', 'mite']],
      ['sizing', 'Fruit development', 'फल बढ़ना', 150, 270, 1.00, [['Keep the basin uniformly moist — alternate dry and wet splits the rind', 'थाला समान नम रखें — सूखा-गीला बदलने से छिलका फटता है'], ['Zinc and iron sprays fix the yellow-mottled leaves common in citrus', 'ज़िंक और आयरन का छिड़काव पत्तियों का पीलापन ठीक करता है']], ['citrus-canker', 'mite', 'greening']],
      ['harvest', 'Colour break & harvest', 'रंग आना और तुड़ाई', 270, 340, 0.85, [['Clip fruit with the button intact — pulled fruit rots in transit', 'फल डंठल सहित कैंची से काटें — खींचा फल ढुलाई में सड़ता है']], ['fruit-fly', 'brown-rot']],
      ['flush', 'Post-harvest flush', 'कटाई बाद बढ़वार', 340, 365, 0.75, [['Apply FYM and the full P and K dose now, before the next bloom', 'अगले बौर से पहले अब गोबर खाद और पूरी फ़ॉस्फ़ोरस-पोटाश मात्रा दें']], ['leaf-miner', 'citrus-psylla']],
    ],
  }),
  crop({
    id: 'grapes',
    name: 'Grapes', nameHi: 'अंगूर', nameMr: 'द्राक्ष', nameBn: 'আঙুর', namePa: 'ਅੰਗੂਰ',
    nameTe: 'ద్రాక్ష', nameTa: 'திராட்சை', nameGu: 'દ્રાક્ષ',
    category: 'fruit', seasons: ['perennial'], duration: [1095, 7300],
    sowMonths: [1, 2, 6], soils: ['loam', 'sandy-loam', 'black', 'medium-black'],
    tempOpt: [20, 32], tempMin: 8, tempMax: 42, waterNeed: [700, 900],
    seedRate: { value: 1666, unit: 'vines/ha', note: '3 × 2 m on a Y trellis' },
    spacing: '3 × 2 m', npk: { n: 500, p: 500, k: 1000, unit: 'g/vine/year' },
    yieldQha: [200, 350], costPerHa: 320000, mspId: null,
    critical: ['bloom', 'berrysizing'],
    cycleStart: 4,
    perennialNote: 'Annual cycle from 1 April — foundation pruning in April, fruit pruning in October.',
    stages: [
      ['foundation', 'Foundation pruning & cane growth', 'आधार छँटाई और बेल बढ़वार', 0, 150, 0.60, [['April back-pruning builds the canes that will carry October’s bunches', 'अप्रैल की छँटाई से वे बेलें बनती हैं जो अक्टूबर में गुच्छे देंगी'], ['Monsoon downy mildew decides this crop — spray on forecast, not on symptoms', 'मानसून में डाउनी मिल्ड्यू निर्णायक है — लक्षण देखकर नहीं, पूर्वानुमान देखकर छिड़काव करें']], ['downy-mildew', 'anthracnose']],
      ['fruitprune', 'Fruit pruning & bud break', 'फल छँटाई और कली फूटना', 150, 190, 0.50, [['Prune to 6–8 buds per cane in October and apply hydrogen cyanamide as advised locally', 'अक्टूबर में प्रति बेल 6–8 कलियाँ रखकर छँटाई करें']], ['powdery-mildew', 'thrips']],
      ['bloom', 'Bloom & berry set', 'फूल और दाना बनना', 190, 220, 0.75, [['Do not irrigate heavily at bloom; wet canopy at flowering is what invites downy mildew', 'फूल के समय भारी सिंचाई न करें; गीली बेल डाउनी मिल्ड्यू को बुलाती है'], ['Thin shoulders and tips of each bunch for uniform berries', 'समान दानों हेतु गुच्छे के कंधे और सिरे छाँटें']], ['downy-mildew', 'powdery-mildew', 'thrips']],
      ['berrysizing', 'Berry development', 'दाना बढ़ना', 220, 290, 1.05, [['Drip daily in small doses; grape roots are shallow and salt-sensitive', 'रोज़ थोड़ी-थोड़ी ड्रिप सिंचाई; अंगूर की जड़ें उथली और लवण-संवेदनशील हैं'], ['Observe the pre-harvest interval on every spray if you sell for export', 'निर्यात हेतु बेचें तो हर छिड़काव का प्रतीक्षा काल अवश्य मानें']], ['powdery-mildew', 'mealybug', 'anthracnose']],
      ['harvest', 'Ripening & harvest', 'पकना और तुड़ाई', 290, 340, 0.80, [['Harvest on TSS, not on colour — 16–18 °Brix for table grapes', 'रंग नहीं, मिठास देखकर तुड़ाई करें — टेबल अंगूर हेतु 16–18 ब्रिक्स']], ['botrytis', 'cracking']],
      ['rest', 'Post-harvest rest', 'कटाई बाद विश्राम', 340, 365, 0.60, [['Rest the vine and repair the trellis before April pruning', 'अप्रैल छँटाई से पहले बेल को विश्राम दें और मचान सुधारें']], []],
    ],
  }),
  crop({
    id: 'pomegranate',
    name: 'Pomegranate', nameHi: 'अनार', nameMr: 'डाळिंब', nameBn: 'বেদানা',
    namePa: 'ਅਨਾਰ', nameTe: 'దానిమ్మ', nameTa: 'மாதுளை', nameGu: 'દાડમ',
    category: 'fruit', seasons: ['perennial'], duration: [1095, 7300],
    sowMonths: [7, 8, 2], soils: ['sandy-loam', 'loam', 'black', 'red'],
    tempOpt: [25, 35], tempMin: 8, tempMax: 45, waterNeed: [600, 900],
    seedRate: { value: 1111, unit: 'plants/ha', note: '4.5 × 3 m or 3 × 3 m high density' },
    spacing: '4.5 × 3 m', npk: { n: 600, p: 250, k: 250, unit: 'g/plant/year' },
    yieldQha: [120, 250], costPerHa: 220000, mspId: null,
    critical: ['fruitset', 'sizing'],
    cycleStart: 5,
    perennialNote: 'Annual cycle from 1 May for mrig bahar; hasta bahar growers shift this by four months.',
    stages: [
      ['rest', 'Bahar rest & pruning', 'बहार विश्राम और छँटाई', 0, 40, 0.55, [['Stress the plant for 45 days, then prune and irrigate to force one clean flowering', '45 दिन तनाव दें, फिर छँटाई और सिंचाई कर एक साथ फूल लाएँ'], ['Remove and burn all bacterial-blight affected wood — it survives on debris', 'तेलिया रोग वाली सभी टहनियाँ काटकर जलाएँ — यह अवशेष पर बचा रहता है']], ['bacterial-blight', 'wilt']],
      ['flowering', 'Flowering', 'फूल आना', 40, 80, 0.70, [['Keep the canopy dry at bloom; bacterial blight spreads in rain splash', 'फूल के समय पत्तियाँ सूखी रखें; तेलिया रोग बारिश के छींटों से फैलता है']], ['bacterial-blight', 'thrips']],
      ['fruitset', 'Fruit set', 'फल बनना', 80, 130, 0.90, [['Retain 4–6 well-spaced fruits per branch; the rest only steal size', 'प्रति शाखा 4–6 दूर-दूर फल रखें; बाक़ी केवल आकार घटाते हैं']], ['anar-butterfly', 'bacterial-blight']],
      ['sizing', 'Aril development', 'दाना भरना', 130, 190, 1.00, [['Bag fruit against anar butterfly instead of repeat spraying', 'बार-बार छिड़काव के बजाय फल पर थैली चढ़ाकर अनार तितली रोकें'], ['Uniform drip prevents the cracking that rejects fruit at the mandi', 'समान ड्रिप सिंचाई से फल नहीं फटता, मंडी में अस्वीकार नहीं होता']], ['anar-butterfly', 'cracking', 'mite']],
      ['harvest', 'Harvest', 'तुड़ाई', 190, 240, 0.75, [['Harvest when the calyx closes in and the fruit gives a metallic sound', 'फूल का कटोरा भीतर मुड़ने और धात्विक आवाज़ आने पर तोड़ें']], ['fruit-rot']],
      ['flush', 'Post-harvest flush', 'कटाई बाद बढ़वार', 240, 365, 0.65, [['Feed FYM now and plan the next bahar date on paper', 'अब गोबर खाद दें और अगली बहार की तिथि लिख कर तय करें']], ['shot-hole-borer']],
    ],
  }),
  crop({
    id: 'apple',
    name: 'Apple', nameHi: 'सेब', nameMr: 'सफरचंद', nameBn: 'আপেল', namePa: 'ਸੇਬ',
    nameTe: 'ఆపిల్', nameTa: 'ஆப்பிள்', nameGu: 'સફરજન',
    category: 'fruit', seasons: ['perennial'], duration: [1460, 10950],
    sowMonths: [1, 2, 12], soils: ['loam', 'mountain-soil', 'sandy-loam'],
    tempOpt: [15, 24], tempMin: -5, tempMax: 35, waterNeed: [800, 1100],
    seedRate: { value: 500, unit: 'plants/ha', note: 'spur types on M9 rootstock go far denser' },
    spacing: '4 × 4 m (spur) to 6 × 6 m', npk: { n: 700, p: 350, k: 700, unit: 'g/tree/year at bearing' },
    yieldQha: [100, 200], costPerHa: 180000, mspId: null,
    critical: ['bloom', 'sizing'],
    cycleStart: 12,
    perennialNote: 'Annual cycle from 1 December. Needs 1000–1500 chilling hours below 7 °C — hence only high-hill districts.',
    stages: [
      ['dormant', 'Dormancy & pruning', 'शीत निद्रा और छँटाई', 0, 75, 0.40, [['Prune in dormancy and paint cuts; open the centre so light reaches every spur', 'निद्रा काल में छँटाई करें और कटे भाग पर लेप लगाएँ; बीच खुला रखें ताकि प्रकाश पहुँचे'], ['Apply the full FYM and P–K dose before bud swell', 'कली फूलने से पहले पूरी गोबर खाद और फ़ॉस्फ़ोरस-पोटाश मात्रा दें']], ['san-jose-scale', 'canker']],
      ['budbreak', 'Bud break & green tip', 'कली फूटना', 75, 105, 0.50, [['The green-tip spray is the one that decides scab for the whole season', 'हरी नोक अवस्था का छिड़काव पूरे मौसम के स्कैब को तय करता है']], ['apple-scab', 'powdery-mildew']],
      ['bloom', 'Bloom & fruit set', 'फूल और फल बनना', 105, 140, 0.65, [['Place 2–3 bee colonies per hectare and keep a pollinizer within 10 m of every tree', 'प्रति हेक्टेयर 2–3 मधुमक्खी बॉक्स रखें और हर पेड़ से 10 मीटर में परागकण क़िस्म रखें'], ['No insecticide during open bloom — it kills the pollinators you depend on', 'खुले फूल पर कीटनाशक न छिड़कें — इससे परागणकर्ता मर जाते हैं']], ['apple-scab', 'blossom-thrips']],
      ['sizing', 'Cell division & sizing', 'फल बढ़ना', 140, 250, 1.00, [['Thin to one fruit per cluster within 30 days of set — this is what makes A-grade size', 'फल बनने के 30 दिन में प्रति गुच्छा एक फल रखें — इससे ही ए-ग्रेड आकार मिलता है'], ['Calcium sprays now prevent bitter pit in storage', 'अब कैल्शियम छिड़काव से भंडारण में बिटर पिट नहीं होता']], ['codling-moth', 'apple-scab', 'woolly-aphid']],
      ['harvest', 'Maturity & harvest', 'पकना और तुड़ाई', 250, 310, 0.85, [['Judge maturity by starch-iodine and seed colour, not by size alone', 'पकाव केवल आकार से नहीं, स्टार्च परीक्षण और बीज के रंग से देखें'], ['Pick with a lifting twist so the stalk stays on the fruit', 'ऊपर उठाकर घुमाकर तोड़ें ताकि डंठल फल पर रहे']], ['codling-moth', 'blue-mould']],
      ['leaffall', 'Post-harvest to leaf fall', 'कटाई बाद पत्ती गिरना', 310, 365, 0.60, [['A post-harvest urea spray builds next year’s flower buds', 'कटाई बाद यूरिया छिड़काव अगले साल की फूल कलियाँ बनाता है']], ['canker']],
    ],
  }),
  crop({
    id: 'turmeric',
    name: 'Turmeric', nameHi: 'हल्दी', nameMr: 'हळद', nameBn: 'হলুদ', namePa: 'ਹਲਦੀ',
    nameTe: 'పసుపు', nameTa: 'மஞ்சள்', nameGu: 'હળદર',
    category: 'spice', seasons: ['kharif'], duration: [240, 270],
    sowMonths: [5, 6], soils: ['loam', 'clay-loam', 'red', 'alluvial'],
    tempOpt: [20, 30], tempMin: 12, tempMax: 38, waterNeed: [1200, 1500],
    seedRate: { value: 2000, unit: 'kg/ha', note: 'mother or finger rhizomes' },
    spacing: '30 × 20 cm on ridges', npk: { n: 60, p: 50, k: 120 },
    yieldQha: [200, 300], costPerHa: 150000, mspId: null,
    critical: ['rhizome'],
    stages: [
      ['planting', 'Planting & sprouting', 'रोपाई और अंकुरण', 0, 45, 0.60, [['Treat seed rhizomes before planting and mulch heavily with green leaf', 'बीज गाँठ उपचारित करके लगाएँ और हरी पत्तियों से मोटी मल्चिंग करें']], ['rhizome-rot']],
      ['vegetative', 'Tillering', 'बढ़वार', 45, 120, 0.95, [['Earth up and re-mulch at 60 and 90 days — turmeric needs a deep, loose ridge', '60 और 90 दिन पर मिट्टी चढ़ाएँ और दोबारा मल्च करें']], ['leaf-blotch', 'shoot-borer']],
      ['rhizome', 'Rhizome bulking', 'गाँठ बनना', 120, 210, 1.10, [['Keep the ridge moist but never standing in water — rot starts in waterlogged patches', 'मेड़ नम रखें पर पानी न भरे — सड़न जलभराव वाले हिस्सों से शुरू होती है'], ['Potash matters more than nitrogen from here on', 'अब से नाइट्रोजन से अधिक पोटाश महत्वपूर्ण है']], ['rhizome-rot', 'leaf-spot', 'shoot-borer']],
      ['maturity', 'Maturity & harvest', 'पकना और खुदाई', 210, 270, 0.75, [['Stop irrigation when leaves yellow and dry; dig, boil and sun-dry to 10% moisture', 'पत्तियाँ पीली सूखने पर सिंचाई बंद करें; खोदकर उबालें और 10% नमी तक धूप में सुखाएँ']], ['rhizome-rot']],
    ],
  }),
  crop({
    id: 'ginger',
    name: 'Ginger', nameHi: 'अदरक', nameMr: 'आले', nameBn: 'আদা', namePa: 'ਅਦਰਕ',
    nameTe: 'అల్లం', nameTa: 'இஞ்சி', nameGu: 'આદુ',
    category: 'spice', seasons: ['kharif'], duration: [210, 240],
    sowMonths: [4, 5], soils: ['loam', 'sandy-loam', 'laterite', 'red'],
    tempOpt: [22, 30], tempMin: 14, tempMax: 35, waterNeed: [1300, 1600],
    seedRate: { value: 1800, unit: 'kg/ha' },
    spacing: '25 × 20 cm on beds', npk: { n: 75, p: 50, k: 50 },
    yieldQha: [150, 250], costPerHa: 200000, mspId: null,
    critical: ['rhizome'],
    stages: [
      ['planting', 'Planting & sprouting', 'रोपाई और अंकुरण', 0, 45, 0.55, [['Plant on raised beds with drains cut — ginger will not survive standing water', 'ऊँची क्यारी और नालियाँ बनाकर लगाएँ — अदरक जलभराव नहीं सहती'], ['Never replant seed from a rot-affected plot', 'सड़न वाले खेत का बीज दोबारा न लगाएँ']], ['soft-rot', 'rhizome-rot']],
      ['vegetative', 'Vegetative', 'बढ़वार', 45, 120, 0.95, [['Mulch three times with green leaf; it is the standard practice, not an optional extra', 'हरी पत्तियों से तीन बार मल्चिंग करें; यह अनिवार्य है, वैकल्पिक नहीं']], ['soft-rot', 'shoot-borer', 'leaf-spot']],
      ['rhizome', 'Rhizome bulking', 'गाँठ बनना', 120, 195, 1.05, [['Drain the bed within hours of heavy rain — soft rot kills whole patches in a week', 'भारी बारिश के कुछ घंटों में क्यारी से पानी निकालें — मृदु सड़न एक सप्ताह में पूरा हिस्सा नष्ट करती है']], ['soft-rot', 'nematode']],
      ['maturity', 'Maturity & harvest', 'पकना और खुदाई', 195, 240, 0.75, [['Harvest green ginger from 6 months for the fresh market, dry ginger at 8 months', 'हरी अदरक 6 माह से, सोंठ हेतु 8 माह पर खुदाई करें']], ['soft-rot']],
    ],
  }),
  crop({
    id: 'coriander',
    name: 'Coriander', nameHi: 'धनिया', nameMr: 'धणे', nameBn: 'ধনে', namePa: 'ਧਨੀਆ',
    nameTe: 'కొత్తిమీర', nameTa: 'கொத்தமல்லி', nameGu: 'ધાણા',
    category: 'spice', seasons: ['rabi'], duration: [90, 120],
    sowMonths: [10, 11], soils: ['loam', 'black', 'sandy-loam', 'medium-black'],
    tempOpt: [15, 25], tempMin: 5, tempMax: 32, waterNeed: [300, 400],
    seedRate: { value: 15, unit: 'kg/ha', note: '25 kg/ha for leaf crop' },
    spacing: '30 × 10 cm', npk: { n: 40, p: 30, k: 20 },
    yieldQha: [12, 20], costPerHa: 40000, mspId: null,
    critical: ['flowering', 'seedfill'],
    stages: [
      ['sowing', 'Sowing', 'बुवाई', 0, 15, 0.50, [['Rub the seed lightly to split the double kernel — germination improves sharply', 'बीज को हल्का रगड़कर दो भाग करें — अंकुरण बहुत बेहतर होता है']], ['damping-off']],
      ['vegetative', 'Vegetative', 'बढ़वार', 15, 45, 0.80, [['One leaf cutting at 40 days gives extra income without hurting seed yield much', '40 दिन पर एक बार पत्ती कटाई से अतिरिक्त आय, बीज उपज पर कम असर']], ['aphid', 'powdery-mildew']],
      ['flowering', 'Flowering', 'फूल आना', 45, 75, 1.00, [['Irrigate at flowering; aphid arrives with the warm spell — scout weekly', 'फूल पर सिंचाई करें; गर्मी बढ़ते ही माहू आता है — साप्ताहिक निगरानी करें']], ['aphid', 'powdery-mildew', 'wilt']],
      ['seedfill', 'Seed filling', 'दाना भरना', 75, 105, 0.90, [['Powdery mildew at seed fill turns grain small and dull — treat with sulphur early', 'दाना भरते समय भभूतिया रोग से दाना छोटा और फीका होता है — गंधक का शीघ्र प्रयोग करें']], ['powdery-mildew', 'aphid']],
      ['harvest', 'Harvest', 'कटाई', 105, 120, 0.55, [['Cut when seed turns greenish-brown; over-dry heads shatter and lose aroma', 'दाना हरा-भूरा होने पर काटें; अधिक सूखने पर दाना झड़ता और सुगंध घटती है']], []],
    ],
  }),
  crop({
    id: 'cumin',
    name: 'Cumin', nameHi: 'जीरा', nameMr: 'जिरे', nameBn: 'জিরা', namePa: 'ਜੀਰਾ',
    nameTe: 'జీలకర్ర', nameTa: 'சீரகம்', nameGu: 'જીરું',
    category: 'spice', seasons: ['rabi'], duration: [100, 120],
    sowMonths: [11, 12], soils: ['sandy-loam', 'sandy', 'loam'],
    tempOpt: [20, 28], tempMin: 5, tempMax: 32, waterNeed: [250, 350],
    seedRate: { value: 12, unit: 'kg/ha' },
    spacing: '25 × 5 cm', npk: { n: 30, p: 20, k: 0 },
    yieldQha: [6, 10], costPerHa: 45000, mspId: null,
    critical: ['flowering', 'seedfill'],
    stages: [
      ['sowing', 'Sowing & germination', 'बुवाई और अंकुरण', 0, 20, 0.45, [['Sow in flat beds and give a very light first irrigation — seed washes out easily', 'सपाट क्यारी में बोएँ और पहली सिंचाई बहुत हल्की दें — बीज बह जाता है']], ['damping-off', 'wilt']],
      ['vegetative', 'Vegetative', 'बढ़वार', 20, 50, 0.70, [['Cumin cannot compete with weeds — hand weed twice in the first 45 days', 'जीरा खरपतवार से नहीं लड़ पाता — पहले 45 दिन में दो बार निराई करें']], ['blight', 'wilt']],
      ['flowering', 'Flowering', 'फूल आना', 50, 80, 0.95, [['Blight follows every cloudy, dewy spell — spray preventively on such forecasts', 'बादल और ओस के बाद झुलसा आता है — ऐसे पूर्वानुमान पर पहले ही छिड़काव करें']], ['blight', 'powdery-mildew', 'aphid']],
      ['seedfill', 'Seed filling', 'दाना भरना', 80, 105, 0.85, [['Stop irrigation once seed is set; late water invites blight and lodging', 'दाना बनने पर सिंचाई बंद करें; देर की सिंचाई झुलसा और गिरने का कारण है']], ['blight']],
      ['harvest', 'Harvest', 'कटाई', 105, 120, 0.50, [['Harvest in the morning dew so seed does not shatter, then dry in shade', 'सुबह ओस में काटें ताकि दाना न झड़े, फिर छाया में सुखाएँ']], []],
    ],
  }),
  crop({
    id: 'fenugreek',
    name: 'Fenugreek (Methi)', nameHi: 'मेथी', nameMr: 'मेथी', nameBn: 'মেথি',
    namePa: 'ਮੇਥੀ', nameTe: 'మెంతులు', nameTa: 'வெந்தயம்', nameGu: 'મેથી',
    category: 'spice', seasons: ['rabi'], duration: [110, 130],
    sowMonths: [10, 11], soils: ['loam', 'sandy-loam', 'black', 'medium-black'],
    tempOpt: [15, 25], tempMin: 4, tempMax: 32, waterNeed: [300, 400],
    seedRate: { value: 25, unit: 'kg/ha' },
    spacing: '25 × 8 cm', npk: { n: 25, p: 40, k: 20, note: 'legume — fixes its own nitrogen' },
    yieldQha: [12, 20], costPerHa: 38000, mspId: null,
    critical: ['flowering', 'podfill'],
    stages: [
      ['sowing', 'Sowing', 'बुवाई', 0, 12, 0.45, [['A short, low-cost rabi crop that also leaves nitrogen behind for the next one', 'कम लागत की छोटी रबी फ़सल, अगली फ़सल हेतु नाइट्रोजन भी छोड़ती है']], ['damping-off']],
      ['vegetative', 'Vegetative', 'बढ़वार', 12, 45, 0.75, [['One leaf cutting at 30 days is possible if you are growing for seed too', 'बीज हेतु उगा रहे हों तो 30 दिन पर एक पत्ती कटाई संभव है']], ['aphid', 'powdery-mildew']],
      ['flowering', 'Flowering', 'फूल आना', 45, 80, 1.00, [['Irrigate at flowering; missing this one irrigation costs the most yield', 'फूल पर सिंचाई करें; यही सिंचाई छूटने पर सबसे अधिक उपज घटती है']], ['powdery-mildew', 'aphid', 'downy-mildew']],
      ['podfill', 'Pod filling', 'फली भरना', 80, 110, 0.85, [['Sulphur dust checks powdery mildew, which otherwise shrivels the seed', 'गंधक चूर्ण से भभूतिया रुकता है, वरना दाना सिकुड़ जाता है']], ['powdery-mildew', 'root-rot']],
      ['harvest', 'Harvest', 'कटाई', 110, 130, 0.50, [['Harvest when the lower pods yellow; thresh gently to protect seed colour', 'नीचे की फलियाँ पीली होने पर काटें; रंग बचाने हेतु हल्की मड़ाई करें']], []],
    ],
  }),
  crop({
    id: 'coconut',
    name: 'Coconut', nameHi: 'नारियल', nameMr: 'नारळ', nameBn: 'নারকেল', namePa: 'ਨਾਰੀਅਲ',
    nameTe: 'కొబ్బరి', nameTa: 'தென்னை', nameGu: 'નાળિયેર',
    category: 'plantation', seasons: ['perennial'], duration: [2190, 21900],
    sowMonths: [5, 6, 9], soils: ['coastal-alluvial', 'laterite', 'sandy', 'red'],
    tempOpt: [25, 32], tempMin: 15, tempMax: 40, waterNeed: [1300, 2000],
    seedRate: { value: 175, unit: 'palms/ha', note: '7.5 × 7.5 m triangular' },
    spacing: '7.5 × 7.5 m', npk: { n: 500, p: 320, k: 1200, unit: 'g/palm/year' },
    yieldQha: [80, 150], costPerHa: 120000, mspId: null,
    critical: ['summer'],
    cycleStart: 1,
    perennialNote: 'A bearing palm carries all stages at once; the year is split by the operations each season demands.',
    stages: [
      ['postmonsoon', 'Post-monsoon basin work', 'मानसून बाद थाला कार्य', 0, 90, 0.90, [['Open the basin, add FYM plus the potash dose — coconut is a potash crop above all', 'थाला खोलें, गोबर खाद और पोटाश दें — नारियल सबसे अधिक पोटाश चाहता है'], ['Fill leaf axils with the recommended sand–neem mix against rhinoceros beetle', 'गैंडा भृंग से बचाव हेतु पत्ती की गाँठों में बालू-नीम मिश्रण भरें']], ['rhinoceros-beetle', 'bud-rot']],
      ['summer', 'Summer stress period', 'ग्रीष्म तनाव काल', 90, 180, 1.00, [['Irrigate 200 litres per palm every 4 days in summer — nut set eight months later depends on it', 'गर्मी में हर 4 दिन प्रति पेड़ 200 लीटर पानी दें — आठ माह बाद की फल-बंधन इसी पर निर्भर है'], ['Mulch the basin with husk or coir pith to hold moisture', 'नमी रोकने हेतु थाले में जटा या कॉयर पिथ की मल्चिंग करें']], ['eriophyid-mite', 'black-headed-caterpillar']],
      ['monsoon', 'Monsoon growth', 'मानसून बढ़वार', 180, 270, 0.95, [['Bud rot starts in the monsoon — remove and burn affected crowns immediately', 'बड रॉट मानसून में शुरू होता है — प्रभावित शिखर तुरंत काटकर जलाएँ'], ['Grow a green-manure cover in the interspace and dig it in', 'बीच की जगह में हरी खाद उगाकर मिट्टी में मिलाएँ']], ['bud-rot', 'leaf-rot', 'stem-bleeding']],
      ['harvest', 'Harvest rounds', 'तुड़ाई चक्र', 270, 365, 0.90, [['Harvest every 45–60 days; 11-month nuts for copra, 7-month for tender water', 'हर 45–60 दिन तुड़ाई; खोपरा हेतु 11 माह, पानी हेतु 7 माह के फल'], ['Never leave dry bunches on the crown — they shelter beetles', 'सूखे गुच्छे शिखर पर न छोड़ें — उनमें भृंग छिपते हैं']], ['rhinoceros-beetle', 'red-palm-weevil']],
    ],
  }),
  crop({
    id: 'tea',
    name: 'Tea', nameHi: 'चाय', nameMr: 'चहा', nameBn: 'চা', namePa: 'ਚਾਹ',
    nameTe: 'తేయాకు', nameTa: 'தேயிலை', nameGu: 'ચા',
    category: 'plantation', seasons: ['perennial'], duration: [1095, 36500],
    sowMonths: [6, 7], soils: ['laterite', 'acidic-loam', 'mountain-soil', 'red'],
    tempOpt: [18, 28], tempMin: 8, tempMax: 35, waterNeed: [1800, 2500],
    seedRate: { value: 13000, unit: 'plants/ha', note: 'vegetative clones, 1.2 × 0.6 m double hedge' },
    spacing: '1.2 × 0.6 m', npk: { n: 150, p: 40, k: 100 },
    yieldQha: [15, 30], costPerHa: 220000, mspId: null,
    critical: ['firstflush', 'monsoonflush'],
    cycleStart: 12,
    perennialNote: 'Annual cycle from 1 December. Needs an acidic soil of pH 4.5–5.5 — lime will ruin a tea field.',
    stages: [
      ['dormant', 'Winter dormancy & pruning', 'शीत निद्रा और छँटाई', 0, 75, 0.75, [['Prune or skiff in dormancy to reset the plucking table height', 'निद्रा काल में छँटाई कर तोड़ाई सतह की ऊँचाई ठीक करें'], ['Test soil pH every second year; tea fails above pH 6', 'हर दूसरे वर्ष मिट्टी का pH जाँचें; pH 6 से ऊपर चाय नहीं चलती']], ['red-spider-mite', 'dieback']],
      ['firstflush', 'First flush', 'पहली तोड़ाई', 75, 150, 0.95, [['Pluck two leaves and a bud every 7–10 days — coarse plucking drops the grade', 'हर 7–10 दिन दो पत्ती और एक कली तोड़ें — मोटी तोड़ाई से श्रेणी गिरती है']], ['tea-mosquito-bug', 'blister-blight']],
      ['monsoonflush', 'Monsoon flush', 'मानसून तोड़ाई', 150, 270, 1.05, [['Peak crop and peak blister blight together — keep the shade trees thinned for airflow', 'सबसे अधिक उपज और ब्लिस्टर ब्लाइट साथ आते हैं — हवा हेतु छाया पेड़ छाँटें'], ['Split nitrogen into 4–5 rounds across the flushing season', 'तोड़ाई मौसम में नाइट्रोजन 4–5 किश्तों में दें']], ['blister-blight', 'helopeltis', 'looper']],
      ['autumnflush', 'Autumn flush', 'शरद तोड़ाई', 270, 340, 0.90, [['The autumn flush carries the season’s best aroma — do not stop plucking early', 'शरद तोड़ाई की सुगंध सर्वोत्तम होती है — जल्दी तोड़ाई बंद न करें']], ['red-spider-mite', 'thrips']],
      ['rest', 'Pre-pruning rest', 'छँटाई पूर्व विश्राम', 340, 365, 0.80, [['Let the bush recover and plan the pruning cycle for next season', 'झाड़ी को सुधरने दें और अगले मौसम का छँटाई चक्र तय करें']], []],
    ],
  }),
  crop({
    id: 'coffee',
    name: 'Coffee', nameHi: 'कॉफ़ी', nameMr: 'कॉफी', nameBn: 'কফি', namePa: 'ਕਾਫੀ',
    nameTe: 'కాఫీ', nameTa: 'காபி', nameGu: 'કોફી',
    category: 'plantation', seasons: ['perennial'], duration: [1460, 21900],
    sowMonths: [6, 7], soils: ['laterite', 'red', 'mountain-soil', 'loam'],
    tempOpt: [18, 28], tempMin: 10, tempMax: 35, waterNeed: [1500, 2500],
    seedRate: { value: 2500, unit: 'plants/ha', note: 'arabica 2 × 2 m; robusta wider' },
    spacing: '2 × 2 m (arabica) / 3 × 3 m (robusta)', npk: { n: 120, p: 90, k: 120 },
    yieldQha: [8, 18], costPerHa: 200000, mspId: null,
    critical: ['blossom', 'beanfill'],
    cycleStart: 12,
    perennialNote: 'Annual cycle from 1 December. Grown under a two-tier shade canopy, which is why Indian coffee fetches a shade-grown premium.',
    stages: [
      ['postharvest', 'Post-harvest pruning', 'कटाई बाद छँटाई', 0, 75, 0.85, [['Handle-prune and desucker right after harvest, and regulate the shade canopy', 'कटाई के तुरंत बाद छँटाई और अनावश्यक शाखाएँ हटाएँ, छाया नियंत्रित करें']], ['white-stem-borer', 'coffee-rust']],
      ['blossom', 'Blossom & backing showers', 'बौर और सिंचाई', 75, 135, 0.90, [['If pre-monsoon showers fail, give one heavy blossom irrigation — the whole crop is set here', 'मानसून पूर्व बारिश न हो तो एक भारी बौर सिंचाई दें — पूरी फ़सल यहीं तय होती है'], ['A backing shower 15–20 days after blossom holds the set berries', 'बौर के 15–20 दिन बाद दूसरी सिंचाई से दाने टिकते हैं']], ['coffee-rust', 'mealybug']],
      ['beanfill', 'Berry expansion & bean fill', 'दाना बढ़ना और भरना', 135, 270, 1.00, [['Split fertiliser into pre- and post-monsoon rounds; white stem borer scouting is essential in arabica', 'खाद मानसून पूर्व और बाद में बाँटें; अरेबिका में सफ़ेद तना छेदक की निगरानी अनिवार्य'], ['Trace out and uproot borer-affected plants — there is no spray cure once inside', 'छेदक-ग्रस्त पौधे खोजकर उखाड़ें — भीतर घुसने के बाद कोई छिड़काव काम नहीं करता']], ['white-stem-borer', 'coffee-rust', 'black-rot']],
      ['harvest', 'Ripening & picking', 'पकना और तुड़ाई', 270, 340, 0.90, [['Pick only fully red cherries in 2–3 rounds; green cherry ruins the cup', 'केवल पूरी लाल चेरी 2–3 बार में तोड़ें; हरी चेरी स्वाद बिगाड़ती है'], ['Pulp within 24 hours for washed parchment, or dry evenly for cherry', 'धुली पार्चमेंट हेतु 24 घंटे में पल्पिंग करें, या समान रूप से सुखाएँ']], ['berry-borer']],
      ['rest', 'Post-harvest rest', 'कटाई बाद विश्राम', 340, 365, 0.85, [['Repair drains and shade before the next blossom', 'अगले बौर से पहले नालियाँ और छाया दुरुस्त करें']], []],
    ],
  }),
  crop({
    id: 'blackpepper',
    name: 'Black pepper', nameHi: 'काली मिर्च', nameMr: 'काळी मिरी', nameBn: 'গোলমরিচ',
    namePa: 'ਕਾਲੀ ਮਿਰਚ', nameTe: 'మిరియాలు', nameTa: 'மிளகு', nameGu: 'કાળા મરી',
    category: 'plantation', seasons: ['perennial'], duration: [1095, 10950],
    sowMonths: [5, 6], soils: ['laterite', 'red', 'loam', 'forest-loam'],
    tempOpt: [20, 30], tempMin: 12, tempMax: 38, waterNeed: [2000, 3000],
    seedRate: { value: 1100, unit: 'vines/ha', note: 'trained on living standards at 3 × 3 m' },
    spacing: '3 × 3 m on live standards', npk: { n: 100, p: 40, k: 140 },
    yieldQha: [8, 20], costPerHa: 140000, mspId: null,
    critical: ['spike', 'berryfill'],
    cycleStart: 5,
    perennialNote: 'Annual cycle from 1 May, when the pre-monsoon showers trigger spiking.',
    stages: [
      ['premonsoon', 'Pre-monsoon preparation', 'मानसून पूर्व तैयारी', 0, 40, 0.75, [['Trail the vine back onto its standard and lop the shade tree before the rains', 'बारिश से पहले बेल को सहारे पर चढ़ाएँ और छाया पेड़ छाँटें'], ['Apply lime and FYM in the basin now, fertiliser after the rains set in', 'अब थाले में चूना और गोबर खाद दें, खाद बारिश जमने के बाद']], ['slow-decline', 'phytophthora-foot-rot']],
      ['spike', 'Spike emergence', 'बाली निकलना', 40, 90, 0.90, [['Spiking follows the first monsoon showers — a dry June means a thin crop', 'पहली मानसून बारिश पर बाली निकलती है — सूखा जून यानी कम उपज']], ['pollu-beetle', 'phytophthora-foot-rot']],
      ['berryfill', 'Berry development', 'दाना भरना', 90, 210, 1.00, [['Foot rot kills vines in the wet months — drain the basin and spray Bordeaux mixture', 'बरसात में फुट रॉट बेल मार देता है — थाले से पानी निकालें और बोर्डो मिश्रण छिड़कें'], ['Pollu beetle hollows the berry; scout spikes weekly through the monsoon', 'पोल्लू भृंग दाना खोखला करता है; मानसून में साप्ताहिक निगरानी करें']], ['pollu-beetle', 'phytophthora-foot-rot', 'anthracnose']],
      ['harvest', 'Harvest', 'तुड़ाई', 210, 300, 0.85, [['Harvest when one or two berries per spike turn orange — earlier gives light, hollow corns', 'प्रति बाली एक-दो दाने नारंगी होने पर तोड़ें — जल्दी तोड़ने पर दाना हल्का रहता है'], ['Blanch spikes in hot water for one minute, then sun-dry — gives uniform black colour', 'बालियों को एक मिनट गर्म पानी में डुबोकर धूप में सुखाएँ — समान काला रंग मिलता है']], ['slow-decline']],
      ['rest', 'Post-harvest rest', 'तुड़ाई बाद विश्राम', 300, 365, 0.75, [['Cut and remove dead vines and hanging shoots before the next cycle', 'अगले चक्र से पहले सूखी बेल और लटकती शाखाएँ हटाएँ']], []],
    ],
  }),
  crop({
    id: 'cashew',
    name: 'Cashew', nameHi: 'काजू', nameMr: 'काजू', nameBn: 'কাজু', namePa: 'ਕਾਜੂ',
    nameTe: 'జీడిమామిడి', nameTa: 'முந்திரி', nameGu: 'કાજુ',
    category: 'plantation', seasons: ['perennial'], duration: [1095, 10950],
    sowMonths: [6, 7], soils: ['laterite', 'coastal-alluvial', 'red', 'sandy'],
    tempOpt: [24, 33], tempMin: 12, tempMax: 42, waterNeed: [700, 1200],
    seedRate: { value: 200, unit: 'grafts/ha', note: '7 × 7 m; high density 5 × 5 m' },
    spacing: '7 × 7 m', npk: { n: 500, p: 125, k: 125, unit: 'g/tree/year at bearing' },
    yieldQha: [8, 20], costPerHa: 70000, mspId: null,
    critical: ['flowering', 'nutfill'],
    cycleStart: 10,
    perennialNote: 'Annual cycle from 1 October, when the post-monsoon flush and flowering begin.',
    stages: [
      ['flush', 'Post-monsoon flush', 'मानसून बाद बढ़वार', 0, 60, 0.65, [['Apply the full fertiliser dose in a circular trench at the canopy edge after the rains', 'बारिश बाद छत्र के किनारे गोलाकार नाली में पूरी खाद दें'], ['Tea mosquito bug attacks this tender flush — the first of two critical sprays goes here', 'टी मॉस्किटो बग इसी कोमल बढ़वार पर हमला करता है — पहला महत्वपूर्ण छिड़काव यहीं']], ['tea-mosquito-bug']],
      ['flowering', 'Flowering', 'फूल आना', 60, 120, 0.75, [['Two well-timed sprays at flush and flowering decide the whole cashew crop', 'बढ़वार और फूल पर दो सही समय के छिड़काव पूरी काजू फ़सल तय करते हैं']], ['tea-mosquito-bug', 'anthracnose']],
      ['nutfill', 'Nut development', 'दाना बनना', 120, 190, 0.90, [['Cashew is largely rainfed, but 2–3 summer irrigations lift nut weight noticeably', 'काजू मुख्यतः वर्षा आधारित है, पर 2–3 ग्रीष्म सिंचाई से दाने का वज़न बढ़ता है']], ['tea-mosquito-bug', 'stem-root-borer']],
      ['harvest', 'Harvest', 'तुड़ाई', 190, 260, 0.80, [['Collect fallen nuts every 3–4 days, dry to 8–9% moisture and bag away from moisture', 'हर 3–4 दिन गिरे दाने बटोरें, 8–9% नमी तक सुखाकर सूखी जगह भरें'], ['Do not pluck nuts from the tree — only fully mature dropped nuts grade well', 'पेड़ से दाने न तोड़ें — केवल पूरी तरह पके गिरे दाने अच्छी श्रेणी देते हैं']], ['stem-root-borer']],
      ['rest', 'Monsoon rest', 'मानसून विश्राम', 260, 365, 0.70, [['Inspect trunks for borer gum and swab affected bark before the next flush', 'तने पर छेदक का गोंद देखें और अगली बढ़वार से पहले उपचार करें']], ['stem-root-borer']],
    ],
  }),
  crop({
    id: 'gardenpea',
    name: 'Garden pea', nameHi: 'मटर', nameMr: 'वाटाणा', nameBn: 'মটরশুঁটি',
    namePa: 'ਮਟਰ', nameTe: 'బటాణీ', nameTa: 'பட்டாணி', nameGu: 'વટાણા',
    category: 'vegetable', seasons: ['rabi'], duration: [90, 120],
    sowMonths: [10, 11], soils: ['loam', 'sandy-loam', 'alluvial'],
    tempOpt: [13, 22], tempMin: 2, tempMax: 30, waterNeed: [300, 400],
    seedRate: { value: 100, unit: 'kg/ha' },
    spacing: '30 × 10 cm', npk: { n: 25, p: 60, k: 40, note: 'legume — needs little nitrogen' },
    yieldQha: [80, 120], costPerHa: 60000, mspId: null,
    critical: ['flowering', 'podfill'],
    stages: [
      ['sowing', 'Sowing', 'बुवाई', 0, 12, 0.50, [['Early sowing catches the high October–November market rate', 'अगेती बुवाई अक्टूबर–नवंबर के ऊँचे भाव पकड़ती है']], ['seed-rot', 'damping-off']],
      ['vegetative', 'Vegetative', 'बढ़वार', 12, 45, 0.80, [['Hoe once and support tall varieties with a low string trellis', 'एक बार गुड़ाई करें और लंबी क़िस्मों को रस्सी का सहारा दें']], ['aphid', 'powdery-mildew']],
      ['flowering', 'Flowering', 'फूल आना', 45, 70, 1.10, [['Irrigate at flowering; powdery mildew arrives with warm, dry afternoons', 'फूल पर सिंचाई करें; गर्म-सूखी दोपहर में भभूतिया रोग आता है']], ['powdery-mildew', 'pod-borer', 'aphid']],
      ['podfill', 'Pod filling', 'फली भरना', 70, 95, 1.10, [['Pick every 4–5 days while pods are tender and well filled', 'हर 4–5 दिन तोड़ाई करें, जब फली मुलायम और भरी हो']], ['pod-borer', 'powdery-mildew']],
      ['harvest', 'Late picking', 'अंतिम तुड़ाई', 95, 120, 0.90, [['Leave the last flush for dry seed, or plough in the haulm as green manure', 'अंतिम फ़सल बीज हेतु छोड़ें, या हरी खाद के रूप में जोत दें']], []],
    ],
  }),
  crop({
    id: 'berseem',
    name: 'Berseem', nameHi: 'बरसीम', nameMr: 'बरसीम', nameBn: 'বারসিম', namePa: 'ਬਰਸੀਮ',
    nameTe: 'బెర్సీమ్', nameTa: 'பெர்சீம்', nameGu: 'બરસીમ',
    category: 'fodder', seasons: ['rabi'], duration: [180, 240],
    sowMonths: [10, 11], soils: ['loam', 'clay-loam', 'alluvial'],
    tempOpt: [15, 25], tempMin: 2, tempMax: 35, waterNeed: [600, 800],
    seedRate: { value: 25, unit: 'kg/ha', note: 'add 2 kg/ha mustard for the first cut' },
    spacing: 'broadcast in standing water', npk: { n: 25, p: 80, k: 40 },
    yieldQha: [800, 1200], costPerHa: 45000, mspId: null,
    critical: ['cuts'],
    stages: [
      ['sowing', 'Sowing & establishment', 'बुवाई और जमाव', 0, 25, 0.55, [['Broadcast into 5 cm of standing water for even germination', 'समान अंकुरण हेतु 5 सेमी खड़े पानी में छिटकवाँ बुवाई करें'], ['Remove chicory (kasni) seed from the lot — it is the main weed problem in berseem', 'बीज से कासनी निकाल दें — बरसीम में यही मुख्य खरपतवार है']], ['seed-rot']],
      ['firstcut', 'First cut', 'पहली कटाई', 25, 60, 0.85, [['Take the first cut at 50–55 days; earlier cutting weakens regrowth', 'पहली कटाई 50–55 दिन पर करें; जल्दी काटने से दोबारा बढ़वार कमज़ोर होती है']], ['aphid', 'root-rot']],
      ['cuts', 'Regular cutting cycle', 'नियमित कटाई चक्र', 60, 195, 1.05, [['Cut every 25–30 days, 5 cm above ground, and irrigate right after each cut', 'हर 25–30 दिन, ज़मीन से 5 सेमी ऊपर काटें और हर कटाई के तुरंत बाद सिंचाई करें'], ['Six to seven cuts of green fodder through the lean winter months', 'कमज़ोर सर्दी के महीनों में छह-सात हरे चारे की कटाई']], ['stem-rot', 'aphid']],
      ['seed', 'Seed crop', 'बीज फ़सल', 195, 240, 0.80, [['Leave the last growth for seed and keep bee colonies nearby for pollination', 'अंतिम बढ़वार बीज हेतु छोड़ें और परागण हेतु मधुमक्खी बॉक्स पास रखें']], ['stem-rot']],
    ],
  }),
  crop({
    id: 'napier',
    name: 'Hybrid napier', nameHi: 'हाइब्रिड नेपियर', nameMr: 'संकरित नेपियर',
    nameBn: 'নেপিয়ার ঘাস', namePa: 'ਨੇਪੀਅਰ', nameTe: 'నేపియర్', nameTa: 'நேப்பியர்',
    nameGu: 'નેપિયર',
    category: 'fodder', seasons: ['perennial'], duration: [730, 1460],
    sowMonths: [2, 3, 6, 7], soils: ['loam', 'clay-loam', 'alluvial', 'red'],
    tempOpt: [25, 35], tempMin: 10, tempMax: 42, waterNeed: [1200, 1800],
    seedRate: { value: 20000, unit: 'stem cuttings/ha', note: 'two-budded setts or rooted slips' },
    spacing: '75 × 50 cm', npk: { n: 150, p: 60, k: 40, note: 'plus 50 kg N after every second cut' },
    yieldQha: [1500, 2500], costPerHa: 60000, mspId: null,
    critical: ['cuts'],
    stages: [
      ['planting', 'Planting & establishment', 'रोपाई और जमाव', 0, 60, 0.60, [['Plant setts at 45° with one bud below soil; keep moist for three weeks', 'कलम 45° कोण पर लगाएँ, एक आँख मिट्टी के नीचे; तीन सप्ताह नमी रखें'], ['One planting yields fodder for 3–4 years — the cheapest green fodder per litre of milk', 'एक बार रोपाई से 3–4 वर्ष चारा — दूध के प्रति लीटर सबसे सस्ता हरा चारा']], ['seedling-rot']],
      ['firstcut', 'First cut', 'पहली कटाई', 60, 90, 0.95, [['First cut at 75–80 days, then let the clump build tillers', 'पहली कटाई 75–80 दिन पर, फिर झुंड को कल्ले बनाने दें']], ['stem-borer']],
      ['cuts', 'Cutting cycle', 'कटाई चक्र', 90, 730, 1.15, [['Cut every 40–45 days at 15 cm height; 6–8 cuts a year under irrigation', 'हर 40–45 दिन, 15 सेमी ऊँचाई पर काटें; सिंचित में साल में 6–8 कटाई'], ['Feed at 1–1.5 m height — taller grass is high in oxalate and low in protein', '1–1.5 मीटर ऊँचाई पर खिलाएँ — अधिक बढ़ी घास में ऑक्सलेट अधिक, प्रोटीन कम'], ['Top-dress nitrogen after every second cut or yield falls away', 'हर दूसरी कटाई के बाद नाइट्रोजन दें, वरना उपज घट जाती है']], ['stem-borer', 'leaf-blight']],
    ],
  }),
];

/* ======================================================================
 * Query layer — everything pages and engines ask of the crop database.
 * ==================================================================== */

const BY_ID = new Map(CROPS.map((c) => [c.id, c]));

export const TOTAL_CROPS = CROPS.length;

export function findCrop(id) {
  return BY_ID.get(id) || null;
}

export function findCategory(id) {
  return CATEGORIES.find((c) => c.id === id) || null;
}

export function isPerennial(crop) {
  return !!crop && crop.seasons.includes('perennial');
}

export function cropsByCategory(categoryId) {
  return CROPS.filter((c) => c.category === categoryId);
}

/** Perennials are returned for every season — an orchard is always in the ground. */
export function cropsBySeason(season) {
  return CROPS.filter((c) => c.seasons.includes(season) || c.seasons.includes('perennial'));
}

/** Crops whose main sowing window includes `month` (1–12). */
export function cropsSownIn(month) {
  return CROPS.filter((c) => (c.sowMonths || []).includes(month));
}

/** Every name field a record can carry — used for search and for select labels. */
const NAME_FIELDS = ['name', 'nameHi', 'nameMr', 'nameBn', 'namePa', 'nameTe', 'nameTa', 'nameGu'];

/**
 * Search across all eight name fields at once, so a farmer typing "धान", "paddy",
 * "நெல்" or "dhan" all reach rice. Latin queries are also matched loosely against
 * the id, which is how "dhaan" and "arhar" style spellings still land.
 */
export function searchCrops(query, limit = 12) {
  const q = String(query || '').trim().toLowerCase();
  if (!q) return [];
  const scored = [];
  for (const c of CROPS) {
    let best = 0;
    for (const field of NAME_FIELDS) {
      const v = c[field];
      if (!v) continue;
      const s = String(v).toLowerCase();
      if (s === q) { best = Math.max(best, 100); continue; }
      if (s.startsWith(q)) { best = Math.max(best, 80); continue; }
      if (s.includes(q)) best = Math.max(best, 60);
    }
    if (c.id.startsWith(q)) best = Math.max(best, 70);
    else if (c.id.includes(q)) best = Math.max(best, 50);
    if (best) scored.push({ crop: c, score: best });
  }
  scored.sort((a, b) => b.score - a.score || a.crop.name.localeCompare(b.crop.name));
  return scored.slice(0, limit).map((s) => s.crop);
}

/**
 * Options for a <select>. Shape matches stateOptions() in geo.js so the same
 * rendering helper works for both; the caller picks label vs labelHi by language.
 */
export function cropOptions({ season = null, category = null } = {}) {
  let list = CROPS;
  if (season) list = list.filter((c) => c.seasons.includes(season) || c.seasons.includes('perennial'));
  if (category) list = list.filter((c) => c.category === category);
  return list.map((c) => ({
    value: c.id, label: c.name, labelHi: c.nameHi, category: c.category,
  }));
}

/** Options grouped by category — for the crop picker's section headers. */
export function cropOptionGroups({ season = null } = {}) {
  return CATEGORIES.map((cat) => ({
    ...cat,
    crops: cropOptions({ season, category: cat.id }),
  })).filter((g) => g.crops.length);
}

/* ------------------------------------------------------------- stage engine */

/**
 * Start of the annual cycle a perennial is currently in — 1 `cycleStart` of this
 * year, or of last year when that date has not arrived yet.
 */
export function cycleAnchor(crop, date = new Date()) {
  const d = toDate(date);
  const anchor = new Date(d.getFullYear(), (crop?.cycleStart || 1) - 1, 1);
  if (anchor.getTime() > d.getTime()) anchor.setFullYear(anchor.getFullYear() - 1);
  return anchor;
}

/**
 * Day within a perennial's annual cycle, counted from its `cycleStart` month.
 * A mango tree planted eight years ago has no useful "days after sowing", but it
 * does have a position in this year's cycle, and that is what decides whether the
 * advice today is "withhold irrigation, it is flowering" or "prune now".
 */
export function cycleDay(crop, date = new Date()) {
  return Math.max(0, daysBetween(cycleAnchor(crop, date), date));
}

/** The date a crop's calendar is measured from: the sowing date, or the cycle anchor. */
export function calendarAnchor(crop, sowDate, date = new Date()) {
  if (!crop) return null;
  return isPerennial(crop) ? cycleAnchor(crop, date) : (sowDate ? toDate(sowDate) : null);
}

/**
 * Position in the crop's calendar, in days. Annual crops count from the sowing
 * date; perennials use their annual cycle. Returns null when an annual crop has
 * no sowing date recorded — callers must then ask the farmer rather than guess.
 */
export function dayIndex(crop, sowDate, date = new Date()) {
  if (!crop) return null;
  if (isPerennial(crop)) return cycleDay(crop, date);
  if (!sowDate) return null;
  return daysBetween(sowDate, date);
}

/** The stage a crop is in on `date`, or null before sowing / after the calendar ends. */
export function stageOn(crop, sowDate, date = new Date()) {
  const day = dayIndex(crop, sowDate, date);
  if (day === null || day < 0) return null;
  const stages = crop.stages || [];
  return stages.find((s) => day >= s.from && day < s.to)
    || (stages.length && day >= stages[stages.length - 1].to ? stages[stages.length - 1] : null);
}

export function stageIndexOn(crop, sowDate, date = new Date()) {
  const st = stageOn(crop, sowDate, date);
  if (!st) return -1;
  return (crop.stages || []).indexOf(st);
}

/** The stage after the current one, with the date it starts. */
export function nextStageOn(crop, sowDate, date = new Date()) {
  const idx = stageIndexOn(crop, sowDate, date);
  const stages = crop.stages || [];
  if (idx < 0 || idx >= stages.length - 1) return null;
  const next = stages[idx + 1];
  const anchor = calendarAnchor(crop, sowDate, date);
  if (!anchor) return { ...next, startsOn: null, daysAway: null };
  const startsOn = addDays(anchor, next.from);
  return { ...next, startsOn, daysAway: Math.max(0, daysBetween(date, startsOn)) };
}

/**
 * FAO-56 crop coefficient today. Falls back to 0.8 — a mid-season average — only
 * when the crop has no calendar at all, and never silently for a known crop, so a
 * missing stage shows up as a data bug rather than a plausible wrong number.
 */
export function kcOn(crop, sowDate, date = new Date()) {
  const st = stageOn(crop, sowDate, date);
  if (st && Number.isFinite(st.kc)) return st.kc;
  return crop?.stages?.length ? null : 0.8;
}

/** Field operations due in the current stage, as [{en, hi}]. */
export function tasksDue(crop, sowDate, date = new Date()) {
  return stageOn(crop, sowDate, date)?.tasks || [];
}

/** Disease/pest ids worth watching in the current stage — resolve against diseases.js. */
export function watchOn(crop, sowDate, date = new Date()) {
  return stageOn(crop, sowDate, date)?.watch || [];
}

/** True when today falls in a stage the crop record flags as moisture-critical. */
export function isCriticalNow(crop, sowDate, date = new Date()) {
  const st = stageOn(crop, sowDate, date);
  return !!st && (crop.critical || []).includes(st.id);
}

/** 0–100 through the calendar. Perennials report progress through the annual cycle. */
export function progressPct(crop, sowDate, date = new Date()) {
  const day = dayIndex(crop, sowDate, date);
  const total = isPerennial(crop) ? 365 : crop?.calendarDays;
  if (day === null || !total) return 0;
  return Math.max(0, Math.min(100, Math.round((day / total) * 100)));
}

/** Expected harvest window from the duration range — [earliest, latest] Dates. */
export function harvestWindow(crop, sowDate) {
  if (!crop || !sowDate || isPerennial(crop)) return null;
  const [min, max] = crop.duration || [crop.calendarDays, crop.calendarDays];
  return { from: addDays(sowDate, min), to: addDays(sowDate, max) };
}

/** Days until the earliest expected harvest; negative once that date has passed. */
export function daysToHarvest(crop, sowDate, date = new Date()) {
  const win = harvestWindow(crop, sowDate);
  if (!win) return null;
  return daysBetween(date, win.from);
}

/**
 * The whole calendar with real dates attached — what the field page's timeline and
 * the dashboard's "what to do this week" card render from.
 */
export function stageTimeline(crop, sowDate, date = new Date()) {
  if (!crop) return [];
  const day = dayIndex(crop, sowDate, date);
  const anchor = calendarAnchor(crop, sowDate, date);
  return (crop.stages || []).map((s) => ({
    ...s,
    critical: (crop.critical || []).includes(s.id),
    startsOn: anchor ? addDays(anchor, s.from) : null,
    endsOn: anchor ? addDays(anchor, s.to) : null,
    state: day === null ? 'unknown'
      : day >= s.to ? 'done'
        : day >= s.from ? 'current' : 'upcoming',
  }));
}

/* -------------------------------------------------------------- water demand */

/**
 * Today's crop water demand in mm: ETc = kc × ET0.
 *
 * `et0mm` comes from Open-Meteo's `et0_fao_evapotranspiration` — a real measured
 * reference figure for the farmer's own coordinates, not a table lookup. Returns
 * null when either input is missing, because a made-up irrigation number is worse
 * than none.
 */
export function waterDemandMm(crop, sowDate, et0mm, date = new Date()) {
  const kc = kcOn(crop, sowDate, date);
  if (kc === null || !Number.isFinite(Number(et0mm))) return null;
  return Math.round(kc * Number(et0mm) * 10) / 10;
}

/** Litres needed to apply `mm` over `areaHa`. 1 mm over 1 ha = 10,000 litres. */
export function mmToLitres(mm, areaHa) {
  if (!Number.isFinite(Number(mm)) || !Number.isFinite(Number(areaHa))) return null;
  return Math.round(Number(mm) * Number(areaHa) * 10000);
}

/** Mid-point of the crop's whole-season water requirement, in mm. */
export function seasonWaterMm(crop) {
  const [lo, hi] = crop?.waterNeed || [];
  if (!Number.isFinite(lo) || !Number.isFinite(hi)) return null;
  return Math.round((lo + hi) / 2);
}

/* ------------------------------------------------------- per-field arithmetic */

/**
 * Scale the seed rate to the farmer's actual plot. This is the calculation the
 * prototype's "dosage calculator" only pretended to do — it printed a fixed number
 * regardless of area.
 */
export function seedForArea(crop, areaHa) {
  const rate = crop?.seedRate;
  if (!rate || !Number.isFinite(Number(areaHa))) return null;
  const perHa = Number(rate.value);
  if (!Number.isFinite(perHa)) return null;
  const unit = String(rate.unit || '');
  const total = perHa * Number(areaHa);
  // Units are written per hectare ("kg/ha", "g/ha", "plants/ha") — strip the /ha.
  return { value: Math.round(total * 100) / 100, unit: unit.replace(/\s*\/\s*ha$/, ''), note: rate.note || null };
}

/** Nutrient requirement for the plot in kg, plus the straight-fertiliser equivalent. */
export function npkForArea(crop, areaHa) {
  const npk = crop?.npk;
  if (!npk || !Number.isFinite(Number(areaHa))) return null;
  const a = Number(areaHa);
  const n = (Number(npk.n) || 0) * a;
  const p = (Number(npk.p) || 0) * a;
  const k = (Number(npk.k) || 0) * a;
  const round = (v) => Math.round(v * 10) / 10;
  return {
    n: round(n), p: round(p), k: round(k),
    note: npk.note || null,
    perTreeBasis: !!npk.unit,      // orchards quote g/tree/year, not kg/ha
    // DAP is 18% N and 46% P2O5; urea 46% N; MOP 60% K2O. Meet P from DAP first,
    // then top up the nitrogen it already supplied — the way it is actually worked
    // out at the fertiliser shop.
    fertiliser: npk.unit ? null : (() => {
      const dap = p / 0.46;
      const nFromDap = dap * 0.18;
      const urea = Math.max(0, (n - nFromDap)) / 0.46;
      const mop = k / 0.60;
      return { urea: round(urea), dap: round(dap), mop: round(mop) };
    })(),
  };
}

/** Expected produce in quintals for the plot, as a low–good range. */
export function expectedYield(crop, areaHa) {
  const [lo, hi] = crop?.yieldQha || [];
  if (!Number.isFinite(lo) || !Number.isFinite(hi) || !Number.isFinite(Number(areaHa))) return null;
  const a = Number(areaHa);
  return { low: Math.round(lo * a), good: Math.round(hi * a), unit: 'quintal' };
}

/** Indicative cost of cultivation for the plot — see COST_BASIS before showing it. */
export function estimatedCost(crop, areaHa) {
  if (!Number.isFinite(crop?.costPerHa) || !Number.isFinite(Number(areaHa))) return null;
  return { amount: Math.round(crop.costPerHa * Number(areaHa)), basis: COST_BASIS };
}

/**
 * Is the farmer sowing inside the recommended window? Late sowing is one of the
 * commonest and most costly mistakes, and it is worth saying so plainly.
 */
export function sowingWindowStatus(crop, sowDate = new Date()) {
  const months = crop?.sowMonths || [];
  if (!months.length) return { status: 'unknown', months };
  const m = toDate(sowDate).getMonth() + 1;
  if (months.includes(m)) return { status: 'ontime', months };
  const prev = m === 1 ? 12 : m - 1;
  const next = m === 12 ? 1 : m + 1;
  if (months.includes(next)) return { status: 'early', months };
  if (months.includes(prev)) return { status: 'late', months };
  return { status: 'off-season', months };
}

/* ---------------------------------------------------------------- suitability */

/**
 * States where each crop is genuinely a leading crop — the top producing or
 * largest-area states, not merely places it will grow.
 *
 * This exists because season and soil alone tie almost everything. Punjab in rabi
 * matches barley, wheat, gram, mustard and peas equally well on soil and season,
 * but a Punjabi farmer opening a suggestion list and seeing barley above wheat
 * would rightly stop trusting the app. Coconut must lead in Kerala, cotton in
 * Gujarat, tea in Assam. Kept as one auditable table rather than a field on each
 * record so the whole picture can be checked at a glance.
 */
export const MAJOR_STATES = {
  rice: ['WB', 'UP', 'PB', 'OD', 'BR', 'AP', 'TG', 'TN', 'AS', 'CG', 'JH', 'KL', 'MN', 'TR', 'HR'],
  wheat: ['UP', 'PB', 'HR', 'MP', 'RJ', 'BR', 'GJ', 'UK', 'HP', 'JK'],
  maize: ['KA', 'MP', 'BR', 'TG', 'MH', 'TN', 'AP', 'RJ', 'UP', 'HP', 'JH'],
  sorghum: ['MH', 'KA', 'RJ', 'MP', 'TG', 'AP', 'TN'],
  bajra: ['RJ', 'UP', 'HR', 'GJ', 'MH', 'MP', 'KA', 'TN'],
  ragi: ['KA', 'TN', 'UK', 'MH', 'AP', 'OD', 'TG'],
  barley: ['RJ', 'UP', 'MP', 'HR', 'PB', 'UK', 'HP'],
  chickpea: ['MP', 'MH', 'RJ', 'KA', 'AP', 'UP', 'GJ', 'TG'],
  pigeonpea: ['MH', 'KA', 'MP', 'UP', 'GJ', 'TG', 'JH', 'AP'],
  greengram: ['RJ', 'MH', 'KA', 'MP', 'TN', 'GJ', 'AP', 'OD', 'BR'],
  blackgram: ['MP', 'UP', 'TN', 'AP', 'RJ', 'MH', 'TG', 'JH', 'KL'],
  lentil: ['MP', 'UP', 'BR', 'WB', 'JH', 'RJ'],
  fieldpea: ['UP', 'MP', 'BR', 'OD', 'JH'],
  mustard: ['RJ', 'HR', 'MP', 'UP', 'WB', 'GJ', 'AS', 'JK', 'PB'],
  groundnut: ['GJ', 'RJ', 'TN', 'AP', 'KA', 'MH', 'TG', 'MP', 'OD', 'KL'],
  soybean: ['MP', 'MH', 'RJ', 'KA', 'TG', 'GJ', 'CG'],
  sunflower: ['KA', 'AP', 'TG', 'MH', 'OD', 'TN', 'BR'],
  sesame: ['MP', 'RJ', 'UP', 'WB', 'GJ', 'TN', 'MH', 'OD'],
  castor: ['GJ', 'RJ', 'AP', 'TG', 'TN', 'OD'],
  cotton: ['GJ', 'MH', 'TG', 'RJ', 'KA', 'AP', 'HR', 'PB', 'MP', 'TN', 'OD'],
  sugarcane: ['UP', 'MH', 'KA', 'TN', 'BR', 'GJ', 'HR', 'PB', 'UK', 'AP', 'TG'],
  jute: ['WB', 'BR', 'AS', 'OD', 'TR', 'ML'],
  potato: ['UP', 'WB', 'BR', 'GJ', 'MP', 'PB', 'AS', 'HP', 'JH', 'HR'],
  tomato: ['MP', 'AP', 'KA', 'GJ', 'OD', 'WB', 'MH', 'TG', 'BR', 'CG'],
  onion: ['MH', 'MP', 'KA', 'GJ', 'BR', 'RJ', 'AP', 'HR', 'TG'],
  brinjal: ['WB', 'OD', 'GJ', 'BR', 'MP', 'AP', 'KA', 'MH', 'TG', 'AS'],
  okra: ['WB', 'BR', 'GJ', 'OD', 'AP', 'JH', 'MP', 'AS', 'TG'],
  chilli: ['AP', 'TG', 'MP', 'KA', 'OD', 'WB', 'TN', 'MH', 'AS'],
  cauliflower: ['WB', 'MP', 'BR', 'GJ', 'OD', 'HR', 'UP', 'JH', 'AS'],
  cabbage: ['WB', 'OD', 'MP', 'BR', 'GJ', 'AS', 'JH', 'HP', 'UK'],
  garlic: ['MP', 'RJ', 'GJ', 'UP', 'PB', 'HR', 'MH', 'AS'],
  carrot: ['HR', 'PB', 'UP', 'KA', 'AP', 'HP', 'UK', 'WB'],
  radish: ['WB', 'HR', 'BR', 'PB', 'UP', 'AS', 'HP', 'OD'],
  bottlegourd: ['UP', 'BR', 'WB', 'MP', 'HR', 'PB', 'RJ', 'OD', 'AS'],
  gardenpea: ['UP', 'MP', 'JH', 'HP', 'PB', 'BR', 'UK', 'HR'],
  watermelon: ['UP', 'AP', 'KA', 'TN', 'OD', 'WB', 'BR', 'RJ', 'TG'],
  mango: ['UP', 'AP', 'KA', 'BR', 'GJ', 'TN', 'TG', 'MH', 'WB', 'OD', 'JH'],
  banana: ['TN', 'MH', 'GJ', 'AP', 'KA', 'MP', 'BR', 'TG', 'WB', 'KL', 'AS'],
  guava: ['MP', 'UP', 'BR', 'MH', 'AP', 'CG', 'GJ', 'PB', 'HR', 'TG'],
  papaya: ['AP', 'GJ', 'MH', 'KA', 'MP', 'WB', 'TG', 'AS', 'BR'],
  citrus: ['MH', 'MP', 'AP', 'PB', 'RJ', 'GJ', 'TG', 'NL', 'AS', 'HP', 'MZ'],
  grapes: ['MH', 'KA', 'TN', 'AP', 'TG', 'PB', 'HR'],
  pomegranate: ['MH', 'KA', 'GJ', 'AP', 'RJ', 'TG', 'MP'],
  apple: ['JK', 'HP', 'UK', 'AR', 'LA', 'SK', 'NL'],
  turmeric: ['TG', 'MH', 'TN', 'AP', 'OD', 'KA', 'WB', 'AS', 'ML', 'MZ'],
  ginger: ['KL', 'KA', 'AS', 'ML', 'MZ', 'OD', 'WB', 'AR', 'SK', 'NL', 'MN'],
  coriander: ['RJ', 'MP', 'GJ', 'AP', 'TG', 'TN', 'MH', 'KA'],
  cumin: ['GJ', 'RJ', 'MP', 'UP'],
  fenugreek: ['RJ', 'GJ', 'MP', 'UP', 'MH', 'TN'],
  coconut: ['KL', 'TN', 'KA', 'AP', 'OD', 'WB', 'GA', 'MH', 'AN', 'LD', 'PY'],
  tea: ['AS', 'WB', 'TN', 'KL', 'TR', 'HP', 'AR', 'KA', 'SK', 'MN', 'NL'],
  coffee: ['KA', 'KL', 'TN', 'AP', 'OD', 'NL', 'MN', 'MZ'],
  blackpepper: ['KL', 'KA', 'TN', 'AN', 'PY'],
  cashew: ['MH', 'AP', 'OD', 'KA', 'KL', 'TN', 'WB', 'GA', 'GJ', 'JH', 'AN'],
  berseem: ['PB', 'HR', 'UP', 'RJ', 'MP', 'BR', 'GJ', 'MH'],
  napier: ['TN', 'KA', 'AP', 'MH', 'GJ', 'PB', 'HR', 'KL', 'TG', 'UP'],
};

const WEIGHTS = { season: 0.32, soil: 0.28, window: 0.22, major: 0.18 };

/**
 * Rough national scale of each crop: 1 = staple or major commercial crop, 2 =
 * mainstream, 3 = niche or regional.
 *
 * Used only to break ties between crops that score identically on season, soil and
 * sowing window. Without it, Punjab in November suggested barley above wheat purely
 * because "barley" sorts first — technically true, agronomically absurd. A crop
 * being tier 3 nationally does not push it down in a state where it leads: the
 * state-rank term above outranks this, which is why black pepper still tops Kerala.
 */
export const CROP_TIER = {
  rice: 1, wheat: 1, maize: 1, sugarcane: 1, cotton: 1, chickpea: 1, pigeonpea: 1,
  mustard: 1, groundnut: 1, soybean: 1, potato: 1, onion: 1, tomato: 1, banana: 1,
  mango: 1, coconut: 1, chilli: 1, turmeric: 1, tea: 1, coffee: 1,

  sorghum: 2, bajra: 2, greengram: 2, blackgram: 2, lentil: 2, sunflower: 2, jute: 2,
  brinjal: 2, okra: 2, cauliflower: 2, cabbage: 2, garlic: 2, gardenpea: 2,
  watermelon: 2, guava: 2, papaya: 2, citrus: 2, grapes: 2, pomegranate: 2, apple: 2,
  ginger: 2, coriander: 2, cashew: 2, blackpepper: 2, berseem: 2, napier: 2,

  ragi: 3, barley: 3, fieldpea: 3, sesame: 3, castor: 3, carrot: 3, radish: 3,
  bottlegourd: 3, cumin: 3, fenugreek: 3,
};

export function cropTier(crop) {
  return CROP_TIER[crop?.id] || 3;
}

/**
 * How well a crop fits a place and a moment, on season, soil group, sowing window
 * and whether the crop is actually a major one in that state.
 *
 * This is deliberately a rule-of-thumb match, and the UI must say so: a real
 * recommendation would need the farmer's irrigation source, land holding, market
 * access and last three seasons' rotation. `reasons` and `misses` are returned so
 * the card can show *why* a crop scored what it did instead of an opaque number.
 */
export function suitabilityScore(crop, { stateId = null, season = null, month = null } = {}) {
  const reasons = [];
  const misses = [];
  let score = 0;

  if (season) {
    if (crop.seasons.includes(season) || crop.seasons.includes('perennial')) {
      score += WEIGHTS.season; reasons.push('season');
    } else misses.push('season');
  }

  if (stateId) {
    const stateSoils = findState(stateId)?.soils || [];
    if (soilMatches(crop.soils, stateSoils)) { score += WEIGHTS.soil; reasons.push('soil'); }
    else misses.push('soil');

    // Lists in MAJOR_STATES are written in rough national production order, so a
    // state near the front means the crop is a bigger deal there. It is a proxy,
    // not a statistic — but it is what separates wheat from barley in Punjab, and
    // coconut from groundnut in Kerala, instead of leaving them tied alphabetically.
    const rank = (MAJOR_STATES[crop.id] || []).indexOf(stateId);
    if (rank >= 0) {
      score += WEIGHTS.major * (rank < 5 ? 1 : rank < 10 ? 0.7 : 0.5);
      reasons.push(rank < 5 ? 'leading' : 'major');
    } else misses.push('major');
  }

  if (month) {
    if ((crop.sowMonths || []).includes(month)) { score += WEIGHTS.window; reasons.push('window'); }
    else if (crop.seasons.includes('perennial')) { score += WEIGHTS.window * 0.5; reasons.push('perennial'); }
    else misses.push('window');
  }

  // Normalise against only the criteria we were actually given.
  const applied = (season ? WEIGHTS.season : 0)
    + (stateId ? WEIGHTS.soil + WEIGHTS.major : 0)
    + (month ? WEIGHTS.window : 0);
  return {
    score: applied ? Math.round((score / applied) * 100) / 100 : 0,
    reasons,
    misses,
  };
}

/** True when the crop is a leading crop of that state, not merely able to grow there. */
export function isMajorIn(crop, stateId) {
  return (MAJOR_STATES[crop?.id] || []).includes(stateId);
}

/**
 * Crops worth considering in a district right now, best fit first. Pass `month`
 * to weigh the sowing window, or leave it out to rank on season and soil only.
 *
 * Ties are extremely common — dozens of crops match a state's season and soil
 * equally well — so tied crops are interleaved across categories rather than
 * sorted by yield. Quintals of tomato and quintals of gram are not comparable
 * numbers, and ranking on them would have buried every pulse under the
 * vegetables. A farmer opening this list should see a cereal, a pulse, an oilseed
 * and a vegetable, not six high-tonnage crops.
 */
export function suitableCrops(stateId, { season = null, month = null, limit = 12, minScore = 0.5 } = {}) {
  const matched = CROPS
    .map((crop) => ({ crop, ...suitabilityScore(crop, { stateId, season, month }) }))
    .filter((r) => r.score >= minScore);

  const order = new Map(CATEGORIES.map((c, i) => [c.id, i]));
  matched.sort((a, b) => b.score - a.score
    || (order.get(a.crop.category) ?? 99) - (order.get(b.crop.category) ?? 99)
    || cropTier(a.crop) - cropTier(b.crop)
    || a.crop.name.localeCompare(b.crop.name));

  // Round-robin across categories inside each score band.
  const out = [];
  const bands = new Map();
  for (const r of matched) {
    if (!bands.has(r.score)) bands.set(r.score, new Map());
    const byCat = bands.get(r.score);
    if (!byCat.has(r.crop.category)) byCat.set(r.crop.category, []);
    byCat.get(r.crop.category).push(r);
  }
  for (const byCat of [...bands.entries()].sort((a, b) => b[0] - a[0]).map((e) => e[1])) {
    const queues = [...byCat.values()];
    let drained = false;
    while (!drained && out.length < limit) {
      drained = true;
      for (const q of queues) {
        if (!q.length) continue;
        drained = false;
        out.push(q.shift());
        if (out.length >= limit) break;
      }
    }
    if (out.length >= limit) break;
  }
  return out;
}

/** Crops recorded as growing on a given soil code, for the soil-report card. */
export function cropsForSoil(soilCode) {
  return CROPS.filter((c) => soilMatches(c.soils, [soilCode]));
}
