/**
 * AgroSense AI — Real-Life Talking AI Avatar Engine (Studio Grade)
 * 
 * True-to-Life Real Virtual AI Avatars based on Authentic Farmer References:
 * - Kisan Dayal Ji 👨‍🌾 (Warm, smiling middle-aged Indian farmer in sage-green textured kurta,
 *   white gamcha with red selvedge draped over shoulders, black styled hair & neat black mustache)
 * - Shanti Didi 👩‍🌾 (Friendly rural Krishi Sakhi & Agronomist in deep forest-green printed cotton
 *   saree draped over head with traditional border, red sindoor, round red bindi, gold nose stud,
 *   black beaded mangalsutra, and red & gold glass bangles)
 *
 * Capabilities:
 * - 60 FPS Canvas Rendering with Photographic Likeness & Seamless Micro-Animations
 * - Aspect-Ratio Preserved Distortion-Free Portrait Framing
 * - Organic Lip-Sync Visemes (Zero cartoon outlines, realistic mouth cavity & pearlescent teeth)
 * - Autonomic Eye Blinking (Smooth realistic eyelid closure every 3-4 seconds)
 * - Human Micro-Saccades & Corneal Specular Catchlights (Dynamic gaze tracking)
 * - Natural Upper-Torso Breathing Sway & Conversational Head Tilting/Nodding
 * - Articulated Real-Life Hand Gestures in Matching Attire:
 *   - Namaste 🙏: Hands folded respectfully in front of chest during greetings
 *   - Explaining 👐: Rhythmic alternating open palms emphasizing agricultural advice
 *   - Pointing 👉: Extended index finger pointing toward crop lesions / symptoms
 *   - Idle 🌿: Natural relaxed posture showing authentic seated portrait
 * - Zero Latency, 100% Client-Side Canvas Engine (Offline & High-DPI ready)
 */

// Global cache for avatar photographic reference assets
const AVATAR_ASSETS = {
  male: {
    name: 'Dayal Ji',
    role: 'Kisan Salahkar (AI Agro Expert)',
    src: '/assets/avatars/dayal_ji.jpg',
    relativeSrc: '../assets/avatars/dayal_ji.jpg',
    img: null,
    loaded: false,
    crop: { x: 165, y: 35, w: 640, h: 640 },
    landmarks: {
      leftEye:  { x: 440, y: 248, rx: 20, ry: 13 },
      rightEye: { x: 525, y: 236, rx: 20, ry: 13 },
      mouthCenter: { x: 491, y: 326, w: 76, h: 32 },
      chin: { x: 491, y: 395 }
    },
    skinTone: '#D49568',
    skinHighlight: '#E2AB82',
    skinDark: '#9C623C',
    lipColor: '#A85444',
    sleeveColor: '#5C6E56', // Sage-green woven kurta
    sleeveAccent: '#F8FAFC', // White gamcha
    sleeveBorder: '#DC2626', // Gamcha red selvedge
    bangleColor: '#CBD5E1'  // Silver Kada
  },
  female: {
    name: 'Shanti Didi',
    role: 'Krishi Sakhi & Agronomist',
    src: '/assets/avatars/shanti_didi.jpg',
    relativeSrc: '../assets/avatars/shanti_didi.jpg',
    img: null,
    loaded: false,
    crop: { x: 165, y: 45, w: 640, h: 640 },
    landmarks: {
      bindi: { x: 466, y: 228 },
      sindoor: { x: 452, y: 120 },
      leftEye:  { x: 432, y: 266, rx: 20, ry: 13 },
      rightEye: { x: 528, y: 248, rx: 20, ry: 13 },
      mouthCenter: { x: 486, y: 348, w: 76, h: 32 },
      chin: { x: 486, y: 410 }
    },
    skinTone: '#E5A67A',
    skinHighlight: '#F0B88E',
    skinDark: '#A86743',
    lipColor: '#BA5656',
    sleeveColor: '#163E26', // Deep forest green printed cotton saree
    sleeveAccent: '#F59E0B', // Golden zari border
    sleeveBorder: '#DC2626', // Red border line
    bangleColor: '#DC2626', // Traditional red glass bangles
    bangleGold: '#FBBF24'   // Gold rim bangles
  }
};

/**
 * Preloads photographic reference images
 */
function preloadAvatarAssets() {
  if (typeof window === 'undefined') return;
  ['male', 'female'].forEach((key) => {
    const asset = AVATAR_ASSETS[key];
    if (!asset.img) {
      asset.img = new Image();
      asset.img.onload = () => {
        asset.loaded = true;
      };
      asset.img.onerror = () => {
        if (!asset.img._retried) {
          asset.img._retried = true;
          const base = (window.location && window.location.origin && window.location.origin !== 'null') 
            ? window.location.origin 
            : '';
          asset.img.src = base + asset.src;
        } else {
          console.warn(`[TalkingAvatar] Photographic asset fallback for ${key}`);
        }
      };
      const isPages = window.location && window.location.pathname && window.location.pathname.includes('/pages/');
      asset.img.src = isPages ? asset.relativeSrc : asset.src;
      if (asset.img.complete && asset.img.naturalWidth > 0) {
        asset.loaded = true;
      }
    }
  });
}

preloadAvatarAssets();

export class TalkingAvatar {
  constructor(canvasElement, options = {}) {
    let targetCanvas = canvasElement;
    let targetOptions = options;
    if (canvasElement && !canvasElement.getContext && canvasElement.canvas) {
      targetCanvas = canvasElement.canvas;
      targetOptions = canvasElement;
    }
    this.canvas = typeof targetCanvas === 'string' ? document.getElementById(targetCanvas) : targetCanvas;
    if (!this.canvas) {
      throw new Error(`Avatar canvas not found: ${canvasElement}`);
    }
    this.ctx = this.canvas.getContext('2d');
    this.persona = targetOptions.persona || 'male';
    this.emotion = targetOptions.emotion || 'neutral';
    this.isSpeaking = false;
    this.audioContext = null;
    this.analyser = null;
    this.audioSource = null;
    this.dataArray = null;

    // Gesture state machine: 'idle', 'namaste', 'explaining', 'pointing'
    this.gesture = targetOptions.gesture || 'idle';
    this.targetGesture = this.gesture;
    this.gestureTransition = 1.0;
    this.gestureTimer = null;
    this.handCadencePhase = 0;

    // Blendshape parameters
    this.jawOpen = 0.0;
    this.mouthWidth = 1.0;
    this.smileIntensity = 0.25;
    this.cheekLift = 0.0;
    this.browRaise = 0.0;
    this.browFurrow = 0.0;
    this.blinkProgress = 0.0;
    this.isBlinking = false;
    this.headAngle = 0.0;
    this.headNod = 0.0;
    this.breathOffset = 0.0;

    // Gaze tracking & human micro-saccades
    this.gazeX = 0.0;
    this.gazeY = 0.0;
    this.targetGazeX = 0.0;
    this.targetGazeY = 0.0;
    this.lastSaccadeTime = performance.now();
    this.nextSaccadeInterval = 1800 + Math.random() * 2200;

    // Accessory physics (jhumkas / gamcha sway)
    this.accessoryAngle = 0.0;
    this.accessoryVelocity = 0.0;

    // Animation timing
    this.lastTime = performance.now();
    this.lastBlinkTime = performance.now();
    this.nextBlinkInterval = 2800 + Math.random() * 2600;
    this.running = true;
    this.visemePhase = 0;
    this.speechCadence = 0;

    this.currentText = '';
    this.onSpeechEnd = null;

    preloadAvatarAssets();

    this.setupHiDPI();
    this.startAnimationLoop();
  }

  setupHiDPI() {
    const dpr = window.devicePixelRatio || 1;
    const rect = this.canvas.getBoundingClientRect();
    const w = rect.width || this.canvas.width || 200;
    const h = rect.height || this.canvas.height || 220;

    this.canvas.width = w * dpr;
    this.canvas.height = h * dpr;
    this.canvas.style.width = `${w}px`;
    this.canvas.style.height = `${h}px`;
    this.ctx.scale(dpr, dpr);
    this.width = w;
    this.height = h;
  }

  setPersona(persona) {
    if (persona === 'male' || persona === 'female') {
      this.persona = persona;
    }
  }

  setEmotion(emotion) {
    this.emotion = emotion;
    if (emotion === 'happy' || emotion === 'encouraging') {
      this.smileIntensity = 0.7;
      this.browRaise = 0.35;
      this.browFurrow = 0.0;
    } else if (emotion === 'examining') {
      this.smileIntensity = 0.1;
      this.browRaise = 0.1;
      this.browFurrow = 0.45;
    } else if (emotion === 'alert') {
      this.smileIntensity = 0.0;
      this.browRaise = 0.75;
      this.browFurrow = 0.65;
    } else {
      this.smileIntensity = 0.25;
      this.browRaise = 0.1;
      this.browFurrow = 0.0;
    }
  }

  setGesture(gestureName, durationMs = 0) {
    if (['idle', 'namaste', 'explaining', 'pointing'].includes(gestureName)) {
      this.gesture = gestureName;
      this.gestureTransition = 0.0;
      if (this.gestureTimer) {
        clearTimeout(this.gestureTimer);
        this.gestureTimer = null;
      }
      if (durationMs > 0) {
        this.gestureTimer = setTimeout(() => {
          this.gesture = this.isSpeaking ? 'explaining' : 'idle';
          this.gestureTransition = 0.0;
        }, durationMs);
      }
    }
  }

  setSubtitle(text) {
    this.currentText = text;
  }

  connectAudioElement(audioElement) {
    try {
      if (!this.audioContext) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        this.audioContext = new AudioCtx();
      }
      if (this.audioContext.state === 'suspended') {
        this.audioContext.resume();
      }
      this.analyser = this.audioContext.createAnalyser();
      this.analyser.fftSize = 256;
      this.dataArray = new Uint8Array(this.analyser.frequencyBinCount);

      if (!this.audioSource) {
        this.audioSource = this.audioContext.createMediaElementSource(audioElement);
        this.audioSource.connect(this.analyser);
        this.analyser.connect(this.audioContext.destination);
      }
    } catch (e) {
      console.warn('[TalkingAvatar] AudioContext notice (phonetic fallback active):', e);
    }
  }

  startSpeaking(text = '', options = {}) {
    this.isSpeaking = true;
    this.visemePhase = 0;
    this.speechCadence = 0;
    if (text) this.setSubtitle(text);

    if (this.speechTimeout) {
      clearTimeout(this.speechTimeout);
      this.speechTimeout = null;
    }

    if (text) {
      const lower = text.toLowerCase();
      if (
        lower.includes('नमस्ते') ||
        lower.includes('प्रणाम') ||
        lower.includes('राम-राम') ||
        lower.includes('hello') ||
        lower.includes('welcome') ||
        lower.includes('जोहार')
      ) {
        this.setGesture('namaste', 3200);
      } else if (
        lower.includes('धब्बा') ||
        lower.includes('लक्षण') ||
        lower.includes('ब्लास्ट') ||
        lower.includes('झुलसा') ||
        lower.includes('रोग') ||
        lower.includes('देखिए') ||
        lower.includes('कीट') ||
        lower.includes('पत्ती')
      ) {
        this.setGesture('pointing', 3800);
      } else {
        this.setGesture('explaining');
      }
    } else {
      this.setGesture('explaining');
    }

    if (options.durationMs && options.durationMs > 0) {
      this.speechTimeout = setTimeout(() => {
        this.stopSpeaking();
      }, options.durationMs);
    }
  }

  testTalk(durationMs = 7000, text = 'नमस्ते किसान भाई! मैं आपका लाइव AI कृषि सलाहकार हूँ।') {
    this.setEmotion('encouraging');
    this.startSpeaking(text, { durationMs });
  }

  stopSpeaking() {
    this.isSpeaking = false;
    this.jawOpen = 0.0;
    this.mouthWidth = 1.0;
    if (this.speechTimeout) {
      clearTimeout(this.speechTimeout);
      this.speechTimeout = null;
    }
    if (this.gesture !== 'namaste') {
      this.setGesture('idle');
    }
  }

  start() {
    if (!this.running) {
      this.running = true;
      this.startAnimationLoop();
    }
  }

  stop() {
    this.running = false;
  }

  update(now) {
    const dt = Math.min(0.06, (now - this.lastTime) / 1000);
    this.lastTime = now;

    // 1. Natural Breathing & Conversational Micro-Movement
    this.breathOffset = Math.sin(now * 0.0022) * 1.8;
    this.headAngle = Math.sin(now * 0.0014) * 0.022;

    if (this.isSpeaking) {
      this.speechCadence += dt * 5.2;
      this.headNod = Math.sin(this.speechCadence * 1.3) * 0.025;
      this.handCadencePhase += dt * 4.4;
    } else {
      this.headNod += (0 - this.headNod) * 0.12;
      this.handCadencePhase += dt * 1.2;
    }

    // 2. Gesture Transition Interpolation
    if (this.gestureTransition < 1.0) {
      this.gestureTransition = Math.min(1.0, this.gestureTransition + dt * 3.5);
    }

    // 3. Natural Autonomic Eye Blinking (200-250ms duration)
    if (!this.isBlinking && now - this.lastBlinkTime > this.nextBlinkInterval) {
      this.isBlinking = true;
      this.blinkProgress = 0;
      this.lastBlinkTime = now;
      this.nextBlinkInterval = 2800 + Math.random() * 3200;
    }

    if (this.isBlinking) {
      this.blinkProgress += dt * 7.5;
      if (this.blinkProgress >= 1.0) {
        this.isBlinking = false;
        this.blinkProgress = 0;
      }
    }

    // 4. Human Micro-Saccades (Eye Gaze Movement)
    if (now - this.lastSaccadeTime > this.nextSaccadeInterval) {
      this.targetGazeX = (Math.random() - 0.5) * 3;
      this.targetGazeY = (Math.random() - 0.5) * 2;
      this.lastSaccadeTime = now;
      this.nextSaccadeInterval = 1800 + Math.random() * 2500;
    }
    this.gazeX += (this.targetGazeX - this.gazeX) * 0.15;
    this.gazeY += (this.targetGazeY - this.gazeY) * 0.15;

    // 5. Physics-Damped Accessory Sway
    const targetAccAngle = -this.headAngle * 1.8;
    const force = (targetAccAngle - this.accessoryAngle) * 22;
    this.accessoryVelocity = (this.accessoryVelocity + force * dt) * 0.88;
    this.accessoryAngle += this.accessoryVelocity * dt;

    // 6. Real-Time Studio Audio-Reactive Lip-Syncing
    if (this.isSpeaking) {
      let audioVolume = 0;

      // Primary: Sample AgroVoice unified Web Audio vocal energy
      if (typeof window !== 'undefined' && window.AgroVoice && typeof window.AgroVoice.getVoiceEnergy === 'function') {
        audioVolume = window.AgroVoice.getVoiceEnergy();
      }

      // Secondary: Check local media element analyser if directly attached
      if (audioVolume <= 0 && this.analyser && this.dataArray) {
        try {
          this.analyser.getByteFrequencyData(this.dataArray);
          let sum = 0;
          for (let i = 2; i < 28; i++) sum += this.dataArray[i];
          audioVolume = (sum / 26) / 255;
        } catch {}
      }

      if (audioVolume > 0.035) {
        // High-fidelity speech acoustic envelope: mouth opens organically to vocal power
        const targetJaw = Math.min(1.0, audioVolume * 2.85);
        this.jawOpen += (targetJaw - this.jawOpen) * 0.52;
        this.mouthWidth = 0.95 + Math.sin(now * 0.016) * 0.08;
      } else if (audioVolume > 0) {
        // Subtle micro-pause between spoken syllables
        this.jawOpen += (0.02 - this.jawOpen) * 0.38;
        this.mouthWidth += (1.0 - this.mouthWidth) * 0.35;
      } else {
        // Organic phonetic simulation fallback with natural breathing pauses
        this.visemePhase += dt * 10.5;
        // Pause jaw movement every ~2.5s for natural human conversational rhythm
        const cadencePause = Math.sin(now * 0.0018) > 0.75;
        if (cadencePause) {
          this.jawOpen += (0 - this.jawOpen) * 0.35;
          this.mouthWidth += (1.0 - this.mouthWidth) * 0.35;
        } else {
          const base = Math.sin(this.visemePhase) * 0.45 + 0.35;
          const harmonic = Math.sin(this.visemePhase * 1.5) * 0.22;
          const targetJaw = Math.max(0.08, Math.min(0.85, base + harmonic));
          this.jawOpen += (targetJaw - this.jawOpen) * 0.45;
          this.mouthWidth = 0.96 + Math.sin(this.visemePhase * 0.6) * 0.08;
        }
      }
      this.cheekLift += (this.smileIntensity * 0.85 - this.cheekLift) * 0.25;
    } else {
      // Natural resting mouth closure when silent
      this.jawOpen += (0 - this.jawOpen) * 0.35;
      this.mouthWidth += (1.0 - this.mouthWidth) * 0.35;
      this.cheekLift += (0 - this.cheekLift) * 0.2;
    }
  }

  draw() {
    const ctx = this.ctx;
    const w = this.width;
    const h = this.height;
    if (!w || !h) return;

    ctx.clearRect(0, 0, w, h);

    const asset = AVATAR_ASSETS[this.persona];

    if (asset && asset.loaded && asset.img) {
      // 1. High-Definition Real Photographic Avatar with Aspect Ratio Correction
      this.drawPhotorealisticAvatar(asset, w, h);
    } else {
      // 2. Procedural Fallback (Engineered to mirror authentic reference attire & likeness)
      this.drawProceduralAvatar(w, h);
    }

    // 3. Articulated Hand Gestures (Only drawn on procedural fallback, NEVER over authentic photo)
    if ((!asset || !asset.loaded || !asset.img) && this.gesture !== 'idle') {
      this.drawHandGestures(w, h, asset);
    }
  }

  /* ==========================================================================
     PHOTOREALISTIC AVATAR RENDERING ENGINE (ASPECT-RATIO PRESERVED)
     ========================================================================== */
  drawPhotorealisticAvatar(asset, w, h) {
    const ctx = this.ctx;
    const crop = asset.crop;
    const breathY = this.breathOffset * (h / 240);
    const headRot = this.headAngle * 0.28 + this.headNod * 0.18;

    // Aspect-ratio preservation so face is never vertically stretched or squished
    const canvasAspect = w / h;
    let sWidth = crop.w;
    let sHeight = crop.h;
    let sx = crop.x;
    let sy = crop.y;

    if (canvasAspect < 1.0) {
      sWidth = crop.h * canvasAspect;
      sx = crop.x + (crop.w - sWidth) / 2;
    } else if (canvasAspect > 1.0) {
      sHeight = crop.w / canvasAspect;
      sy = crop.y + (crop.h - sHeight) / 2;
    }

    // Transform function from 1024x1024 landmark coordinate to current canvas pixel
    const toCanvasX = (lx) => ((lx - sx) / sWidth) * w;
    const toCanvasY = (ly) => ((ly - sy) / sHeight) * h + breathY;
    const toCanvasScale = (val) => (val / sWidth) * w;

    ctx.save();

    // Subtle conversational tilt and natural breathing anchor around head
    const hx = w * 0.5;
    const hy = toCanvasY(asset.landmarks.leftEye.y + 35);
    ctx.translate(hx, hy);
    ctx.rotate(headRot);
    ctx.translate(-hx, -hy);

    // Draw the cropped portrait with pristine proportions
    ctx.drawImage(asset.img, sx, sy, sWidth, sHeight, 0, breathY, w, h);

    // Dynamic Eye Blinking on Photo
    this.drawPhotoEyes(asset, toCanvasX, toCanvasY, toCanvasScale, w, h);

    // Dynamic Organic Mouth Visemes on Photo
    this.drawPhotoMouth(asset, toCanvasX, toCanvasY, toCanvasScale, w, h);

    ctx.restore();
  }

  /**
   * Eye Blinking & Gaze overlay on real photograph
   */
  drawPhotoEyes(asset, toX, toY, toScale, w, h) {
    const ctx = this.ctx;
    const el = asset.landmarks.leftEye;
    const er = asset.landmarks.rightEye;

    const elx = toX(el.x);
    const ely = toY(el.y);
    const erx = toX(er.x);
    const ery = toY(er.y);
    const rx = toScale(el.rx);
    const ry = toScale(el.ry);

    if (this.isBlinking && this.blinkProgress > 0) {
      const blinkP = Math.sin(this.blinkProgress * Math.PI);
      const lidH = ry * 1.35 * blinkP;

      // Realistic skin-toned eyelid fold
      ctx.fillStyle = asset.skinTone;
      ctx.beginPath();
      ctx.ellipse(elx, ely, rx, lidH, 0, 0, Math.PI * 2);
      ctx.ellipse(erx, ery, rx, lidH, 0, 0, Math.PI * 2);
      ctx.fill();

      // Soft eyelid crease shadow
      ctx.strokeStyle = asset.skinDark;
      ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.ellipse(elx, ely - lidH * 0.35, rx * 0.85, lidH * 0.5, 0, Math.PI, 0);
      ctx.ellipse(erx, ery - lidH * 0.35, rx * 0.85, lidH * 0.5, 0, Math.PI, 0);
      ctx.stroke();

      // Curved natural eyelash line along closed seam
      ctx.strokeStyle = '#27170E';
      ctx.lineWidth = this.persona === 'female' ? 1.7 : 1.3;
      ctx.beginPath();
      ctx.ellipse(elx, ely + lidH * 0.35, rx * 0.9, lidH * 0.3, 0, 0, Math.PI);
      ctx.ellipse(erx, ery + lidH * 0.35, rx * 0.9, lidH * 0.3, 0, 0, Math.PI);
      ctx.stroke();
    } else {
      // Subtle micro-saccade specular catchlight
      const gx = this.gazeX * (w * 0.0015);
      const gy = this.gazeY * (h * 0.0015);

      ctx.fillStyle = 'rgba(255, 255, 255, 0.65)';
      ctx.beginPath();
      ctx.arc(elx + gx - rx * 0.15, ely + gy - ry * 0.15, rx * 0.15, 0, Math.PI * 2);
      ctx.arc(erx + gx - rx * 0.15, ery + gy - ry * 0.15, rx * 0.15, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  /**
   * Organic Viseme Lip-Syncing overlay on real photograph
   * Bold, lifelike aperture revealing pearlescent upper teeth row & oral cavity depth
   */
  drawPhotoMouth(asset, toX, toY, toScale, w, h) {
    const ctx = this.ctx;
    const m = asset.landmarks.mouthCenter;
    const mx = toX(m.x);
    const my = toY(m.y);
    const halfW = toScale(m.w * 0.48) * this.mouthWidth;
    const jaw = this.jawOpen;

    // Only active when speaking
    if (!this.isSpeaking || jaw < 0.04) {
      return; // Authentic photographic smile is untouched when idle
    }

    // Dynamic vertical aperture calibrated for visibility
    const baseH = Math.max(3.8, toScale(m.h) * 1.05);
    const openH = Math.max(2.4, jaw * baseH);

    ctx.save();
    // Natural organic mouth opening contour (curved upper Cupid's bow and lower lip contour)
    ctx.beginPath();
    ctx.moveTo(mx - halfW, my);
    ctx.quadraticCurveTo(mx, my - openH * 0.28, mx + halfW, my);
    ctx.quadraticCurveTo(mx, my + openH * 1.25, mx - halfW, my);
    ctx.closePath();
    ctx.clip();

    // 1. Dark oral cavity depth
    ctx.fillStyle = '#1B0505';
    ctx.fillRect(mx - halfW - 4, my - openH - 4, (halfW + 4) * 2, (openH + 4) * 3);

    // 2. Pearlescent upper teeth row
    const teethW = halfW * 1.35;
    const teethH = Math.max(2, openH * 0.52);
    const teethTop = my - openH * 0.24;
    ctx.fillStyle = '#FAFBFB';
    ctx.beginPath();
    ctx.roundRect(mx - teethW * 0.5, teethTop, teethW, teethH + 1, 2);
    ctx.fill();

    // Enamel gloss catchlight
    ctx.fillStyle = 'rgba(255, 255, 255, 0.45)';
    ctx.fillRect(mx - teethW * 0.35, teethTop + 0.5, teethW * 0.7, 1);

    // Natural tooth separation vertical grooves
    ctx.strokeStyle = 'rgba(180, 185, 192, 0.45)';
    ctx.lineWidth = 0.8;
    const step = teethW / 5.2;
    for (let tx = mx - teethW * 0.38; tx <= mx + teethW * 0.38; tx += step) {
      ctx.beginPath();
      ctx.moveTo(tx, teethTop);
      ctx.lineTo(tx, teethTop + teethH);
      ctx.stroke();
    }

    // 3. Lower tongue motion
    if (jaw > 0.22) {
      const tongueW = halfW * 0.88;
      const tongueH = openH * 0.58;
      const tongueY = my + openH * 0.52;
      const grad = ctx.createRadialGradient(mx, tongueY, 1, mx, tongueY, tongueW * 0.65);
      grad.addColorStop(0, '#DF6767');
      grad.addColorStop(1, '#B33E3E');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.ellipse(mx, tongueY, tongueW * 0.5, tongueH * 0.5, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    // 4. Subtle natural lip boundary shadow & highlight
    ctx.strokeStyle = asset.lipColor || '#9C4234';
    ctx.lineWidth = Math.max(1, toScale(1.8));
    ctx.globalAlpha = 0.5;
    ctx.beginPath();
    ctx.moveTo(mx - halfW, my);
    ctx.quadraticCurveTo(mx, my - openH * 0.28, mx + halfW, my);
    ctx.stroke();

    // Mandibular lower lip drop shadow
    ctx.fillStyle = 'rgba(0, 0, 0, 0.22)';
    ctx.globalAlpha = Math.min(0.4, jaw * 0.45);
    ctx.beginPath();
    ctx.ellipse(mx, my + openH * 0.95 + 1.5, halfW * 0.78, Math.max(1.5, openH * 0.25), 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1.0;
  }

  /* ==========================================================================
     ARTICULATED HAND & ARM GESTURE SYSTEM (NAMASTE, EXPLAINING, POINTING)
     ========================================================================== */
  drawHandGestures(w, h, asset) {
    const ctx = this.ctx;
    const cx = w * 0.5;
    const cy = h * 0.46 + this.breathOffset * (h / 240);
    const skinTone = asset ? asset.skinTone : (this.persona === 'female' ? '#E5A67A' : '#D49568');
    const skinHighlight = asset ? asset.skinHighlight : '#F0B88E';
    const shadowTone = asset ? asset.skinDark : (this.persona === 'female' ? '#A86743' : '#9C623C');
    const sleeveColor = asset ? asset.sleeveColor : (this.persona === 'female' ? '#163E26' : '#5C6E56');
    const borderAccent = asset ? asset.sleeveAccent : (this.persona === 'female' ? '#F59E0B' : '#FFFFFF');
    const cadence = this.handCadencePhase;

    ctx.save();

    if (this.gesture === 'namaste') {
      // 1. Namaste 🙏 (Respectful Indian greeting in front of chest)
      const handY = cy + (h * 0.24) + Math.sin(cadence) * 1.5;

      // Natural sleeves angled from bottom edges
      ctx.fillStyle = sleeveColor;
      // Left arm sleeve
      ctx.beginPath();
      ctx.moveTo(cx - (w * 0.38), h);
      ctx.quadraticCurveTo(cx - (w * 0.24), handY + (h * 0.08), cx - (w * 0.08), handY + 16);
      ctx.lineTo(cx - (w * 0.04), handY + 24);
      ctx.quadraticCurveTo(cx - (w * 0.20), h, cx - (w * 0.30), h);
      ctx.fill();

      // Right arm sleeve
      ctx.beginPath();
      ctx.moveTo(cx + (w * 0.38), h);
      ctx.quadraticCurveTo(cx + (w * 0.24), handY + (h * 0.08), cx + (w * 0.08), handY + 16);
      ctx.lineTo(cx + (w * 0.04), handY + 24);
      ctx.quadraticCurveTo(cx + (w * 0.20), h, cx + (w * 0.30), h);
      ctx.fill();

      // Sleeve Trim / Gold Border / Gamcha edge
      ctx.strokeStyle = borderAccent;
      ctx.lineWidth = 3.0;
      ctx.beginPath();
      ctx.moveTo(cx - (w * 0.10), handY + 14);
      ctx.lineTo(cx - (w * 0.05), handY + 24);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(cx + (w * 0.10), handY + 14);
      ctx.lineTo(cx + (w * 0.05), handY + 24);
      ctx.stroke();

      // Bangles / Kada (Separate paths for left and right to prevent bridging lines!)
      if (this.persona === 'female') {
        ctx.strokeStyle = '#DC2626';
        ctx.lineWidth = 3.2;
        ctx.beginPath();
        ctx.arc(cx - (w * 0.08), handY + 18, 6.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(cx + (w * 0.08), handY + 18, 6.5, 0, Math.PI * 2);
        ctx.stroke();

        ctx.strokeStyle = '#FBBF24';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(cx - (w * 0.07), handY + 18, 6.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(cx + (w * 0.07), handY + 18, 6.5, 0, Math.PI * 2);
        ctx.stroke();
      } else {
        ctx.strokeStyle = '#CBD5E1';
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.arc(cx - (w * 0.08), handY + 18, 6.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(cx + (w * 0.08), handY + 18, 6.5, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Ambient depth behind joined palms
      ctx.fillStyle = shadowTone;
      ctx.beginPath();
      ctx.ellipse(cx, handY + 6, w * 0.065, h * 0.075, 0, 0, Math.PI * 2);
      ctx.fill();

      // Joined Palms & Gracefully Tapered Fingers
      ctx.fillStyle = skinTone;
      ctx.beginPath();
      ctx.moveTo(cx - (w * 0.048), handY + 18);
      ctx.quadraticCurveTo(cx - (w * 0.058), handY - 2, cx - (w * 0.012), handY - (h * 0.10));
      ctx.lineTo(cx + (w * 0.012), handY - (h * 0.10));
      ctx.quadraticCurveTo(cx + (w * 0.058), handY - 2, cx + (w * 0.048), handY + 18);
      ctx.closePath();
      ctx.fill();

      // Dorsal palm soft highlight
      ctx.fillStyle = skinHighlight;
      ctx.beginPath();
      ctx.ellipse(cx, handY + 4, w * 0.028, h * 0.045, 0, 0, Math.PI * 2);
      ctx.fill();

      // Delicate finger parting crease line
      ctx.strokeStyle = shadowTone;
      ctx.lineWidth = 1.3;
      ctx.beginPath();
      ctx.moveTo(cx, handY - (h * 0.09));
      ctx.lineTo(cx, handY + 12);
      ctx.stroke();

    } else if (this.gesture === 'pointing') {
      // 2. Pointing Gesture 👉 (Active right arm pointing forward to diagnosis)
      const rightX = cx + (w * 0.22) + Math.cos(cadence * 0.5) * 3;
      const rightY = cy + (h * 0.22) + Math.sin(cadence * 0.5) * 2;

      // Right Pointing Arm emerging from lower right edge
      ctx.fillStyle = sleeveColor;
      ctx.beginPath();
      ctx.moveTo(cx + (w * 0.22), h);
      ctx.quadraticCurveTo(cx + (w * 0.26), rightY + 20, rightX, rightY + 10);
      ctx.lineTo(rightX + 6, rightY + 22);
      ctx.lineTo(cx + (w * 0.36), h);
      ctx.fill();

      // Wrist Trim & Bangles / Kada
      ctx.strokeStyle = borderAccent;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(rightX - 2, rightY + 10);
      ctx.lineTo(rightX + 4, rightY + 22);
      ctx.stroke();

      ctx.strokeStyle = this.persona === 'female' ? '#DC2626' : '#CBD5E1';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(rightX, rightY + 14, 5.5, 0, Math.PI * 2);
      ctx.stroke();

      // Hand with Extended Pointing Finger
      ctx.fillStyle = skinTone;
      ctx.beginPath();
      ctx.ellipse(rightX + 6, rightY + 8, 8, 7, 0.2, 0, Math.PI * 2);
      ctx.fill();

      ctx.beginPath();
      ctx.roundRect(rightX + 4, rightY - 8, 18, 6.5, 3.5);
      ctx.fill();

      ctx.fillStyle = 'rgba(255,255,255,0.45)';
      ctx.beginPath();
      ctx.ellipse(rightX + 20, rightY - 5, 2, 2.2, 0, 0, Math.PI * 2);
      ctx.fill();

    } else if (this.gesture === 'explaining') {
      // 3. Conversational Open Palms 👐 (Rhythmic conversational emphasis)
      const leftLift = Math.sin(cadence) * 5;
      const rightLift = Math.sin(cadence + 1.6) * 5;
      const leftY = cy + (h * 0.30) - leftLift;
      const rightY = cy + (h * 0.30) - rightLift;

      // Left Open Palm Forearm
      ctx.fillStyle = sleeveColor;
      ctx.beginPath();
      ctx.moveTo(cx - (w * 0.34), h);
      ctx.lineTo(cx - (w * 0.18), leftY + 12);
      ctx.lineTo(cx - (w * 0.13), leftY + 18);
      ctx.lineTo(cx - (w * 0.26), h);
      ctx.fill();

      // Right Open Palm Forearm
      ctx.beginPath();
      ctx.moveTo(cx + (w * 0.34), h);
      ctx.lineTo(cx + (w * 0.18), rightY + 12);
      ctx.lineTo(cx + (w * 0.13), rightY + 18);
      ctx.lineTo(cx + (w * 0.26), h);
      ctx.fill();

      // Separate Bangles / Kada paths (NO bridging lines!)
      ctx.strokeStyle = this.persona === 'female' ? '#DC2626' : '#CBD5E1';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(cx - (w * 0.16), leftY + 14, 5.5, 0, Math.PI * 2);
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(cx + (w * 0.16), rightY + 14, 5.5, 0, Math.PI * 2);
      ctx.stroke();

      // Left Hand & Fingers
      ctx.fillStyle = skinTone;
      ctx.beginPath();
      ctx.ellipse(cx - (w * 0.14), leftY + 4, 10, 8, -0.4, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.roundRect(cx - (w * 0.20), leftY - 4, 15, 5, 2.5);
      ctx.roundRect(cx - (w * 0.19), leftY - 8, 16, 5, 2.5);
      ctx.roundRect(cx - (w * 0.17), leftY - 12, 14, 4.5, 2.5);
      ctx.fill();

      // Right Hand & Fingers
      ctx.beginPath();
      ctx.ellipse(cx + (w * 0.14), rightY + 4, 10, 8, 0.4, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.roundRect(cx + (w * 0.12), leftY - 4, 15, 5, 2.5);
      ctx.roundRect(cx + (w * 0.10), rightY - 8, 16, 5, 2.5);
      ctx.roundRect(cx + (w * 0.09), rightY - 12, 14, 4.5, 2.5);
      ctx.fill();
    }

    ctx.restore();
  }

  /* ==========================================================================
     PROCEDURAL FALLBACK ENGINE (MATCHING AUTHENTIC REFERENCE ATTIRE)
     ========================================================================== */
  drawProceduralAvatar(w, h) {
    const ctx = this.ctx;
    const scale = Math.min(w / 180, h / 200);
    const cx = w / 2;
    const cy = h * 0.38 + this.breathOffset;

    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(this.headAngle + this.headNod);
    ctx.scale(scale, scale);
    ctx.translate(-cx, -cy);

    if (this.persona === 'female') {
      this.drawProceduralShantiDidi(cx, cy);
    } else {
      this.drawProceduralDayalJi(cx, cy);
    }

    ctx.restore();
  }

  drawProceduralShantiDidi(cx, cy) {
    const ctx = this.ctx;

    ctx.fillStyle = '#1D3B24';
    ctx.beginPath();
    ctx.ellipse(cx, cy + 92, 74, 52, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#143823';
    ctx.beginPath();
    ctx.moveTo(cx - 55, cy + 96);
    ctx.quadraticCurveTo(cx - 25, cy + 50, cx + 46, cy + 62);
    ctx.lineTo(cx + 56, cy + 98);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = '#F59E0B';
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.moveTo(cx - 52, cy + 92);
    ctx.quadraticCurveTo(cx - 24, cy + 48, cx + 46, cy + 60);
    ctx.stroke();

    ctx.fillStyle = '#C98557';
    ctx.beginPath();
    ctx.roundRect(cx - 14, cy + 28, 28, 28, 6);
    ctx.fill();

    ctx.fillStyle = '#E5A67A';
    ctx.beginPath();
    ctx.roundRect(cx - 12, cy + 26, 24, 26, 5);
    ctx.fill();

    ctx.strokeStyle = '#1E1B18';
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.arc(cx, cy + 34, 14, 0.2, Math.PI - 0.2);
    ctx.stroke();
    ctx.fillStyle = '#F59E0B';
    ctx.beginPath();
    ctx.arc(cx, cy + 48, 2.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#F0B78D';
    ctx.beginPath();
    ctx.ellipse(cx, cy, 38, 44, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#143823';
    ctx.beginPath();
    ctx.arc(cx, cy - 8, 47, Math.PI * 0.9, Math.PI * 2.1);
    ctx.lineTo(cx + 47, cy + 32);
    ctx.quadraticCurveTo(cx, cy - 22, cx - 47, cy + 32);
    ctx.fill();

    ctx.strokeStyle = '#F59E0B';
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.arc(cx, cy - 8, 46, Math.PI * 0.95, Math.PI * 2.05);
    ctx.stroke();

    ctx.fillStyle = '#1A110B';
    ctx.beginPath();
    ctx.arc(cx, cy - 14, 35, Math.PI * 1.15, Math.PI * 1.85);
    ctx.lineTo(cx, cy - 26);
    ctx.fill();

    ctx.fillStyle = '#DC2626';
    ctx.beginPath();
    ctx.ellipse(cx, cy - 23, 2, 4, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#DC2626';
    ctx.beginPath();
    ctx.arc(cx, cy - 16, 3.4, 0, Math.PI * 2);
    ctx.fill();

    this.drawJhumka(cx - 39, cy + 18, this.accessoryAngle);
    this.drawJhumka(cx + 39, cy + 18, -this.accessoryAngle);

    const browTilt = (this.browRaise * 3) - (this.browFurrow * 3);
    ctx.strokeStyle = '#27170E';
    ctx.lineWidth = 2.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(cx - 25, cy - 11 - browTilt);
    ctx.quadraticCurveTo(cx - 15, cy - 16 - this.browRaise * 4, cx - 6, cy - 10 + this.browFurrow * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(cx + 6, cy - 10 + this.browFurrow * 2);
    ctx.quadraticCurveTo(cx + 15, cy - 16 - this.browRaise * 4, cx + 25, cy - 11 - browTilt);
    ctx.stroke();

    this.drawProceduralEye(cx - 15, cy - 2);
    this.drawProceduralEye(cx + 15, cy - 2);

    ctx.strokeStyle = '#C98557';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(cx, cy - 7);
    ctx.lineTo(cx - 1.5, cy + 9);
    ctx.quadraticCurveTo(cx, cy + 12, cx + 3, cy + 9);
    ctx.stroke();

    ctx.fillStyle = '#FBBF24';
    ctx.beginPath();
    ctx.arc(cx + 4.5, cy + 8, 1.2, 0, Math.PI * 2);
    ctx.fill();

    this.drawProceduralMouth(cx, cy + 22, '#BA5656', '#8C3A3A');
  }

  drawProceduralDayalJi(cx, cy) {
    const ctx = this.ctx;

    ctx.fillStyle = '#586A52';
    ctx.beginPath();
    ctx.ellipse(cx, cy + 92, 74, 52, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#F8FAFC';
    ctx.beginPath();
    ctx.moveTo(cx - 36, cy + 44);
    ctx.quadraticCurveTo(cx - 42, cy + 70, cx - 40, cy + 100);
    ctx.lineTo(cx - 24, cy + 100);
    ctx.quadraticCurveTo(cx - 26, cy + 70, cx - 22, cy + 44);
    ctx.closePath();
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(cx + 36, cy + 44);
    ctx.quadraticCurveTo(cx + 42, cy + 70, cx + 40, cy + 100);
    ctx.lineTo(cx + 24, cy + 100);
    ctx.quadraticCurveTo(cx + 26, cy + 70, cx + 22, cy + 44);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = '#DC2626';
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    ctx.moveTo(cx - 39, cy + 50);
    ctx.lineTo(cx - 39, cy + 98);
    ctx.moveTo(cx + 39, cy + 50);
    ctx.lineTo(cx + 39, cy + 98);
    ctx.stroke();

    ctx.fillStyle = '#E2E8F0';
    for (let by = cy + 54; by <= cy + 86; by += 10) {
      ctx.beginPath();
      ctx.arc(cx, by, 1.8, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.fillStyle = '#C88B60';
    ctx.beginPath();
    ctx.roundRect(cx - 16, cy + 28, 32, 28, 6);
    ctx.fill();

    ctx.fillStyle = '#E0A175';
    ctx.beginPath();
    ctx.ellipse(cx, cy, 39, 45, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#1A1513';
    ctx.beginPath();
    ctx.arc(cx, cy - 14, 42, Math.PI * 0.85, Math.PI * 2.15);
    ctx.lineTo(cx + 42, cy + 6);
    ctx.quadraticCurveTo(cx + 40, cy - 18, cx + 20, cy - 36);
    ctx.quadraticCurveTo(cx - 20, cy - 36, cx - 40, cy - 18);
    ctx.lineTo(cx - 42, cy + 6);
    ctx.closePath();
    ctx.fill();

    const browTilt = (this.browRaise * 3) - (this.browFurrow * 3);
    ctx.strokeStyle = '#1F1B18';
    ctx.lineWidth = 3.2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(cx - 26, cy - 11 - browTilt);
    ctx.quadraticCurveTo(cx - 15, cy - 16 - this.browRaise * 4, cx - 6, cy - 10 + this.browFurrow * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(cx + 6, cy - 10 + this.browFurrow * 2);
    ctx.quadraticCurveTo(cx + 15, cy - 16 - this.browRaise * 4, cx + 26, cy - 11 - browTilt);
    ctx.stroke();

    this.drawProceduralEye(cx - 15, cy - 2);
    this.drawProceduralEye(cx + 15, cy - 2);

    ctx.strokeStyle = '#BD7B50';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.moveTo(cx - 28, cy - 2);
    ctx.lineTo(cx - 33, cy - 4);
    ctx.moveTo(cx + 28, cy - 2);
    ctx.lineTo(cx + 33, cy - 4);
    ctx.stroke();

    ctx.strokeStyle = '#B57448';
    ctx.lineWidth = 1.9;
    ctx.beginPath();
    ctx.moveTo(cx, cy - 8);
    ctx.lineTo(cx - 2, cy + 10);
    ctx.quadraticCurveTo(cx, cy + 13, cx + 3.5, cy + 10);
    ctx.stroke();

    ctx.fillStyle = '#1A1513';
    ctx.beginPath();
    ctx.moveTo(cx, cy + 13);
    ctx.quadraticCurveTo(cx - 16, cy + 10, cx - 30, cy + 12);
    ctx.quadraticCurveTo(cx - 34, cy + 8, cx - 30, cy + 6);
    ctx.quadraticCurveTo(cx - 15, cy + 14, cx, cy + 16);
    ctx.quadraticCurveTo(cx + 15, cy + 14, cx + 30, cy + 6);
    ctx.quadraticCurveTo(cx + 34, cy + 8, cx + 30, cy + 12);
    ctx.quadraticCurveTo(cx + 16, cy + 10, cx, cy + 13);
    ctx.fill();

    ctx.strokeStyle = '#BD7B50';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.arc(cx, cy + 34, 10, 0.2, Math.PI - 0.2);
    ctx.stroke();

    this.drawProceduralMouth(cx, cy + 24, '#A85444', '#80382B');
  }

  drawProceduralEye(ex, ey) {
    const ctx = this.ctx;
    const isBlinking = this.isBlinking;
    const blinkP = this.blinkProgress;

    ctx.fillStyle = '#FFFDF8';
    ctx.beginPath();
    ctx.ellipse(ex, ey, 10, 6.5, 0, 0, Math.PI * 2);
    ctx.fill();

    const gx = ex + this.gazeX * 0.6;
    const gy = ey + this.gazeY * 0.5;

    ctx.fillStyle = '#1E1B18';
    ctx.beginPath();
    ctx.arc(gx, gy, 5.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = this.persona === 'female' ? '#78350F' : '#5C2D13';
    ctx.beginPath();
    ctx.arc(gx, gy, 4.4, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#050505';
    ctx.beginPath();
    ctx.arc(gx, gy, 2.6, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(gx - 1.4, gy - 1.4, 1.3, 0, Math.PI * 2);
    ctx.arc(gx + 1.2, gy + 1.2, 0.7, 0, Math.PI * 2);
    ctx.fill();

    if (isBlinking && blinkP > 0) {
      const lidHeight = Math.sin(blinkP * Math.PI) * 7.2;
      ctx.fillStyle = this.persona === 'female' ? '#E5A67A' : '#D49568';
      ctx.beginPath();
      ctx.moveTo(ex - 11, ey - 6);
      ctx.quadraticCurveTo(ex, ey - 6 + lidHeight * 2, ex + 11, ey - 6);
      ctx.lineTo(ex + 11, ey - 7);
      ctx.lineTo(ex - 11, ey - 7);
      ctx.closePath();
      ctx.fill();
    }

    ctx.strokeStyle = '#1F150D';
    ctx.lineWidth = this.persona === 'female' ? 1.8 : 1.3;
    ctx.beginPath();
    ctx.arc(ex, ey - 1, 10.2, Math.PI * 1.15, Math.PI * 1.85);
    ctx.stroke();
  }

  drawProceduralMouth(mx, my, lipColor, darkTone) {
    const ctx = this.ctx;
    const jaw = this.jawOpen;
    const mw = this.mouthWidth;

    const halfW = 12 * mw;
    const openH = Math.max(1.5, jaw * 14);

    if (jaw > 0.12) {
      ctx.fillStyle = '#3F0D0C';
      ctx.beginPath();
      ctx.ellipse(mx, my, halfW * 0.85, openH * 0.75, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath();
      ctx.roundRect(mx - 7 * mw, my - openH * 0.65, 14 * mw, 3.2, 1.2);
      ctx.fill();

      if (jaw > 0.35) {
        ctx.fillStyle = '#E17070';
        ctx.beginPath();
        ctx.ellipse(mx, my + openH * 0.45, 6 * mw, 3.5, 0, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.fillStyle = lipColor;
    ctx.beginPath();
    ctx.moveTo(mx - halfW, my - 0.5);
    ctx.quadraticCurveTo(mx - halfW * 0.5, my - 2.8, mx, my - 1.5);
    ctx.quadraticCurveTo(mx + halfW * 0.5, my - 2.8, mx + halfW, my - 0.5);
    ctx.quadraticCurveTo(mx, my - openH * 0.3, mx - halfW, my - 0.5);
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(mx - halfW, my + 0.5);
    ctx.quadraticCurveTo(mx, my + openH * 0.5 + 3.8, mx + halfW, my + 0.5);
    ctx.quadraticCurveTo(mx, my + openH * 0.2, mx - halfW, my + 0.5);
    ctx.fill();

    ctx.strokeStyle = darkTone;
    ctx.lineWidth = 1.0;
    ctx.beginPath();
    ctx.moveTo(mx - halfW - 1, my);
    ctx.lineTo(mx - halfW + 1.5, my - 1);
    ctx.moveTo(mx + halfW + 1, my);
    ctx.lineTo(mx + halfW - 1.5, my - 1);
    ctx.stroke();
  }

  drawJhumka(jx, jy, angle) {
    const ctx = this.ctx;
    ctx.save();
    ctx.translate(jx, jy);
    ctx.rotate(angle);

    ctx.fillStyle = '#F59E0B';
    ctx.beginPath();
    ctx.arc(0, 0, 2.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.beginPath();
    ctx.arc(0, 6, 4.2, Math.PI, 0);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = '#FEF3C7';
    ctx.beginPath();
    ctx.arc(-3, 8.5, 1.0, 0, Math.PI * 2);
    ctx.arc(0, 9.2, 1.2, 0, Math.PI * 2);
    ctx.arc(3, 8.5, 1.0, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  startAnimationLoop() {
    let lastDrawTime = 0;
    const loop = (now) => {
      if (!this.running) return;

      // Visibility check: skip rendering if canvas is hidden or collapsed
      if (this.canvas && (this.canvas.offsetWidth === 0 || this.canvas.offsetHeight === 0 || this.canvas.style.display === 'none')) {
        requestAnimationFrame(loop);
        return;
      }

      // Adaptive Frame Rate:
      // When speaking or blinking, run at full 60 FPS (~16ms) for fluid lip sync & visemes
      // When idle, throttle to ~15 FPS (~66ms) to conserve CPU/GPU and ensure silky-smooth chat scrolling
      const isHighPriority = this.isSpeaking || this.isBlinking || this.gestureTransition < 1.0;
      const minInterval = isHighPriority ? 16 : 66;

      if (now - lastDrawTime >= minInterval) {
        lastDrawTime = now;
        this.update(now);
        this.draw();
      }

      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }

  destroy() {
    this.running = false;
    this.stopSpeaking();
    if (this.audioContext && this.audioContext.state !== 'closed') {
      try {
        this.audioContext.close();
      } catch (e) {}
    }
  }
}

export function mountAvatar(containerElement, options = {}) {
  const container = typeof containerElement === 'string' ? document.getElementById(containerElement) : containerElement;
  if (!container) return null;

  let canvas = container.querySelector('canvas.talking-avatar-canvas');
  if (!canvas) {
    canvas = document.createElement('canvas');
    canvas.className = 'talking-avatar-canvas';
    canvas.style.display = 'block';
    canvas.style.width = options.width ? `${options.width}px` : '100%';
    canvas.style.height = options.height ? `${options.height}px` : '100%';
    container.appendChild(canvas);
  }

  return new TalkingAvatar(canvas, options);
}
