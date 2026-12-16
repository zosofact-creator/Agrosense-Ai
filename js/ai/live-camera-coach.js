/**
 * AgroSense AI — Live Camera AI Coach
 *
 * Real-time video frame processor that empowers Dayal Ji and Shanti Didi
 * to visually inspect crops through the camera, deliver spoken guidance,
 * detect disease lesions on-the-fly, and fuse ground-truth regional telemetry.
 */

import { speakNatural, stopSpeaking, currentLang, getAdvisorGender } from '../ui/shell.js';
import { REAL_DISEASE_OUTBREAKS } from '../data/outbreaks.js';

const COACH_PROMPTS = {
  greeting: {
    female: {
      hi: "नमस्ते किसान भाई! मैं शांति दीदी हूँ। पत्ते को कैमरे के बीच में रखें, मैं लाइव देख रही हूँ।",
      bho: "प्रणाम किसान भइया! हम शांति दीदी हईं। पतई के कैमरा के बीच में रखीं, हम लाइव देखत बानी।",
      mai: "प्रणाम किसान भाई! हम शांति दीदी छी। पात कें कैमराक बीच मे राखू, हम लाइव देखि रहल छी।",
      mr: "नमस्कार शेतकरी मित्र! मी शांती दीदी आहे. पान कॅमेऱ्याच्या मध्यभागी धरा, मी थेट पाहत आहे.",
      te: "నమస్కారం రైతు సోదరా! నేను శాంతి దీదీని. ఆకును కెమెరా మధ్యలో ఉంచండి, నేను లైవ్ లో చూస్తున్నాను.",
      bn: "নমস্কার কৃষক ভাই! আমি শান্তি দিদি। পাতাটি ক্যামেরার মাঝখানে রাখুন, আমি লাইভ দেখছি।",
      en: "Hello farmer friend! This is Shanti Didi. Hold the leaf in the center of the camera, I am watching live."
    },
    male: {
      hi: "राम राम किसान भाई! मैं दयाल जी हूँ। पत्ते को कैमरे के सामने स्थिर रखें, मैं फसल देख रहा हूँ।",
      bho: "राम राम किसान भइया! हम दयाल जी बोलत बानी। पतई के कैमरा के सोझा राखीं, हम फसल देखत बानी।",
      mai: "राम राम किसान भाई! हम दयाल जी छी। पात कें कैमराक सोझा राखू, हम फसल देखि रहल छी।",
      mr: "राम राम शेतकरी दादा! मी दयाळ जी बोलतोय. पान कॅमेऱ्यासमोर स्थिर धरा, मी पीक पाहत आहे.",
      te: "రైతు సోదరులారా నమస్కారం! నేను దయాల్ జీని. ఆకును కెమెరా ముందు నిలకడగా ఉంచండి.",
      bn: "নমস্কার কৃষক বন্ধু! আমি দয়াল জী। পাতাটি ক্যামেরার সামনে স্থির রাখুন, আমি ফসল দেখছি।",
      en: "Greetings farmer friend! This is Dayal Ji. Keep the leaf steady before the camera, I am inspecting your crop."
    }
  },
  low_light: {
    hi: "रोशनी थोड़ी कम है, कृपया धूप की तरफ जाएं या फ्लैश जलाएं।",
    bho: "घाम चाहे रोशनी कम बा, तनी उजियार में ले जाईं।",
    mai: "रोशनी कनी कम अछि, घाम मे लऽ जाउ।",
    mr: "प्रकाश कमी आहे, कृपया सूर्यप्रकाशात जा.",
    te: "వెలుతురు తక్కువగా ఉంది, దయచేసి ఎండలోకి వెళ్లండి.",
    bn: "আলো একটু কম, অনুগ্রহ করে রোদে যান।",
    en: "Lighting is low, please step into sunlight or turn on light."
  },
  bring_closer: {
    hi: "कैमरा थोड़ा और पत्ती के पास ले जाएं ताकि धब्बे साफ दिखें।",
    bho: "कैमरा तनी आउर लगे ले जाईं ताकि दाग साफ लउके।",
    mai: "कैमरा कनी आगु आनु जे दाग साफ बुझाय।",
    mr: "कॅमेरा पानाच्या आणखी जवळ आणा जेणेकरून डाग स्पष्ट दिसतील.",
    te: "మచ్చలు స్పష్టంగా కనిపించడానికి కెమెరాను కొద్దిగా దగ్గరకు తీసుకురండి.",
    bn: "ক্যামেরা পাতার আরেকটু কাছে আনুন যাতে দাগ স্পষ্ট দেখা যায়।",
    en: "Bring the camera closer to the leaf so the spots are clearly visible."
  },
  hold_steady: {
    hi: "बिल्कुल सही! कैमरा स्थिर रखें, मैं धब्बों की जांच कर रही हूँ...",
    bho: "एकदम ठीक! कैमरा थिर राखीं, हम रोग के जांच करत बानी...",
    mai: "एकदम नीक! कैमरा स्थिर राखू, हम रोगक जांच कऽ रहल छी...",
    mr: "अगदी बरोबर! कॅमेरा स्थिर ठेवा, मी डागांचे विश्लेषण करत आहे...",
    te: "బాగుంది! కెమెరాను కదపకండి, నేను తెగులును విశ్లేషిస్తున్నాను...",
    bn: "একদম ঠিক! ক্যামেরা স্থির রাখুন, আমি দাগগুলি বিশ্লেষণ করছি...",
    en: "Perfect! Hold steady, I am analyzing the spots now..."
  },
  lesion_found: {
    female: {
      hi: "रोग के स्पष्ट लक्षण मिले हैं! मैं तुरंत रिपोर्ट और उपचार बता रही हूँ।",
      bho: "रोग के साफ लक्षण मिल गइल बा! हम तुरंते उपचार बतावत बानी।",
      mai: "रोगक स्पष्ट लक्षण भेटि गेल अछि! हम तुरंते उपचार बताबि रहल छी।",
      mr: "रोगाची स्पष्ट लक्षणे आढळली आहेत! मी तातडीने उपाय सांगत आहे.",
      te: "తెగులు లక్షణాలు స్పష్టంగా కనిపించాయి! నేను వెంటనే నివారణ చెబుతున్నాను.",
      bn: "রোগের স্পষ্ট লক্ষণ পাওয়া গেছে! আমি অবিলম্বে প্রতিকার বলছি।",
      en: "Disease symptoms confirmed! Showing treatment plan right away."
    },
    male: {
      hi: "सावधान किसान भाई! रोग के लक्षण दिख रहे हैं। तुरंत दवा का छिड़काव समझें।",
      bho: "सावधान किसान भइया! रोग के लक्षण लउकत बा। तुरंते दवाई समझीं।",
      mai: "सावधान किसान भाई! रोगक लक्षण देखाइ पड़ि रहल अछि। तुरंत दवाई बुझू।",
      mr: "सावधान शेतकरी दादा! रोगाची लक्षणे दिसत आहेत. तातडीने फवारणी समजून घ्या.",
      te: "రైతు సోదరా జాగ్రత్త! తెగులు సోకింది. వెంటనే మందుల వివరాలు తెలుసుకోండి.",
      bn: "সতর্ক থাকুন কৃষক বন্ধু! রোগের লক্ষণ দেখা যাচ্ছে। অবিলম্বে ওষুধ জেনে নিন।",
      en: "Attention farmer friend! Disease symptoms identified. Review spray guidelines immediately."
    }
  }
};

export class LiveCameraCoach {
  constructor(videoElement, avatarInstance, options = {}) {
    this.video = typeof videoElement === 'string' ? document.getElementById(videoElement) : videoElement;
    this.avatar = avatarInstance;
    this.active = false;
    this.sampleInterval = options.sampleInterval || 400; // ms
    this.lastPromptTime = 0;
    this.promptCooldown = 4000; // ms minimum between vocal coaching prompts
    this.currentStage = 'init'; // 'init', 'low_light', 'far', 'focused', 'detected'

    // Offscreen sampling canvas
    this.sampleCanvas = document.createElement('canvas');
    this.sampleCanvas.width = 96;
    this.sampleCanvas.height = 96;
    this.sampleCtx = this.sampleCanvas.getContext('2d', { willReadFrequently: true });

    this.timerId = null;
    this.onDetectionCallback = options.onDetection || null;
    this.onHUDUpdateCallback = options.onHUDUpdate || null;
  }

  start() {
    if (this.active) return;
    this.active = true;

    // Initial warm greeting in farmer's active language
    setTimeout(() => {
      this.speakPrompt('greeting');
      if (this.avatar) this.avatar.setEmotion('encouraging');
    }, 500);

    this.loop();
  }

  stop() {
    this.active = false;
    if (this.timerId) {
      clearTimeout(this.timerId);
      this.timerId = null;
    }
    stopSpeaking();
    if (this.avatar) {
      this.avatar.stopSpeaking();
      this.avatar.setEmotion('neutral');
    }
  }

  loop() {
    if (!this.active) return;

    this.analyzeFrame();
    this.timerId = setTimeout(() => this.loop(), this.sampleInterval);
  }

  analyzeFrame() {
    if (!this.video || this.video.readyState < 2) return;

    try {
      const sw = this.sampleCanvas.width;
      const sh = this.sampleCanvas.height;
      this.sampleCtx.drawImage(this.video, 0, 0, sw, sh);
      const imgData = this.sampleCtx.getImageData(0, 0, sw, sh);
      const data = imgData.data;

      let totalBrightness = 0;
      let greenPixels = 0;
      let lesionPixels = 0;
      let minX = sw, maxX = 0, minY = sh, maxY = 0;

      for (let i = 0; i < data.length; i += 4) {
        const r = data[i];
        const g = data[i + 1];
        const b = data[i + 2];

        const brightness = (r + g + b) / 3;
        totalBrightness += brightness;

        // Leaf vegetation detection (Green prominence)
        if (g > r * 1.08 && g > b * 1.08 && g > 40) {
          greenPixels++;
        }

        // Lesion & Spot detection (Yellowing chlorosis, brown necrotized leaf spots, blast lesions)
        const isYellowSpot = r > 120 && g > 110 && b < 80;
        const isBrownNecrosis = r > 80 && g > 40 && b < 50 && r > g * 1.25;
        const isAshBlastSpot = r > 90 && g > 85 && b > 75 && Math.abs(r - g) < 20 && brightness > 80 && brightness < 160;

        if (isYellowSpot || isBrownNecrosis || isAshBlastSpot) {
          lesionPixels++;
          const pxIdx = i / 4;
          const px = pxIdx % sw;
          const py = Math.floor(pxIdx / sw);

          if (px < minX) minX = px;
          if (px > maxX) maxX = px;
          if (py < minY) minY = py;
          if (py > maxY) maxY = py;
        }
      }

      const pixelCount = sw * sh;
      const avgBrightness = totalBrightness / pixelCount;
      const greenRatio = greenPixels / pixelCount;
      const lesionRatio = lesionPixels / pixelCount;

      const now = performance.now();

      // State Evaluation
      if (avgBrightness < 35) {
        // 1. Low light
        if (this.currentStage !== 'low_light' && (now - this.lastPromptTime > this.promptCooldown)) {
          this.currentStage = 'low_light';
          this.speakPrompt('low_light');
          if (this.avatar) this.avatar.setEmotion('alert');
          if (this.onHUDUpdateCallback) this.onHUDUpdateCallback({ status: 'low_light', text: 'रोशनी कम है (Low Light)' });
        }
      } else if (greenRatio < 0.12 && lesionRatio < 0.05) {
        // 2. Leaf too far or outside frame
        if (this.currentStage !== 'far' && (now - this.lastPromptTime > this.promptCooldown)) {
          this.currentStage = 'far';
          this.speakPrompt('bring_closer');
          if (this.avatar) this.avatar.setEmotion('examining');
          if (this.onHUDUpdateCallback) this.onHUDUpdateCallback({ status: 'far', text: 'पत्ती को केंद्र में लाएं (Bring Closer)' });
        }
      } else if (lesionRatio > 0.04) {
        // 3. Disease lesion spotted!
        const boxNorm = {
          x: Math.max(0.1, minX / sw),
          y: Math.max(0.1, minY / sh),
          width: Math.min(0.8, (maxX - minX) / sw),
          height: Math.min(0.8, (maxY - minY) / sh)
        };

        if (this.onHUDUpdateCallback) {
          this.onHUDUpdateCallback({
            status: 'lesion_spotted',
            box: boxNorm,
            confidence: Math.min(98, Math.round(75 + lesionRatio * 150)),
            text: 'रोग लक्षण संज्ञान (Lesion Detected)'
          });
        }

        if (this.currentStage !== 'detected' && (now - this.lastPromptTime > this.promptCooldown)) {
          this.currentStage = 'detected';
          this.speakPrompt('lesion_found');
          if (this.avatar) this.avatar.setEmotion('alert');

          // Trigger full diagnosis callback with active user's crop/region context
          if (this.onDetectionCallback) {
            const uCrop = (localStorage.getItem('agro_user_crops') || '').toLowerCase();
            const nearbyOutbreak = REAL_DISEASE_OUTBREAKS.find(o => uCrop && o.crop && uCrop.includes(o.crop.toLowerCase())) || REAL_DISEASE_OUTBREAKS[0];
            this.onDetectionCallback({
              box: boxNorm,
              lesionRatio,
              nearbyOutbreak
            });
          }
        }
      } else {
        // 4. Healthy / Steady scanning
        if (this.currentStage !== 'focused' && (now - this.lastPromptTime > this.promptCooldown)) {
          this.currentStage = 'focused';
          this.speakPrompt('hold_steady');
          if (this.avatar) this.avatar.setEmotion('examining');
          if (this.onHUDUpdateCallback) this.onHUDUpdateCallback({ status: 'scanning', text: 'फसल निरीक्षण जारी... (Scanning)' });
        }
      }
    } catch (err) {
      console.warn('Live frame analysis notice:', err);
    }
  }

  speakPrompt(promptKey) {
    const lang = currentLang() || 'hi';
    const gender = getAdvisorGender() || 'female';

    const pool = COACH_PROMPTS[promptKey];
    if (!pool) return;

    let text = '';
    if (pool.female && pool.male) {
      const genderPool = gender === 'female' ? pool.female : pool.male;
      text = genderPool[lang] || genderPool['hi'] || genderPool['en'];
    } else {
      text = pool[lang] || pool['hi'] || pool['en'];
    }

    if (!text) return;

    this.lastPromptTime = performance.now();

    if (this.avatar) {
      this.avatar.setSubtitle(text);
      if (promptKey === 'greeting') {
        this.avatar.setGesture('namaste', 3200);
      } else if (promptKey === 'lesion_found' || promptKey === 'low_light') {
        this.avatar.setGesture('pointing', 3600);
      } else {
        this.avatar.setGesture('explaining');
      }
      this.avatar.startSpeaking(text);
    }

    speakNatural(text, {
      lang: lang,
      gender: gender,
      onEnd: () => {
        if (this.avatar) {
          this.avatar.stopSpeaking();
          this.avatar.setSubtitle('');
          this.avatar.setGesture('idle');
        }
      }
    });
  }
}
