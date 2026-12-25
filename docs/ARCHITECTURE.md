# AgroSense AI — Master Application Architecture & Management Guide

## 1. System Overview
AgroSense AI is an enterprise-grade precision agriculture, livestock telehealth, and Agri-FinTech Progressive Web Application (PWA). It provides smallholder and commercial Indian farmers with localized, autonomous advisory across 13 Pan-Indian regional languages, studio-quality AI avatars (**Dayal Ji 👨‍🦳** & **Shanti Didi 👩‍🌾**), geospatial satellite crop health monitoring, microclimate disease epidemiology, and automated PMFBY crop insurance claims.

---

## 2. Directory Structure & Key Components

```
agrosense-ai/
├── css/
│   └── app.css               # Core design tokens, dark mode, high contrast, typography
├── js/
│   ├── ai/
│   │   └── live-camera-coach.js   # Real-time WebRTC camera guidance & reticle tracking
│   ├── api/
│   │   ├── geocode.js             # District, block, and coordinates lookup
│   │   ├── net.js                 # Network resilience, exponential backoff, circuit breaker
│   │   └── weather.js             # Open-Meteo microclimate telemetry integration
│   ├── core/
│   │   ├── auth.js                # Farmer profile management, offline IndexedDB sync
│   │   ├── format.js              # Currency, units (Acre, Bigha, Ha), numbers formatting
│   │   ├── i18n.js                # 13 Pan-Indian languages translation engine
│   │   ├── nav.js                 # Unified route mapping and persistent shell bottom navigation
│   │   ├── store.js               # IndexedDB client-side database (scans, chats, alerts)
│   │   └── sw-register.js         # Service worker registration and cache management
│   ├── data/
│   │   ├── crops.js               # 20+ Indian crop agronomy & package of practices
│   │   ├── diseases.js            # 50+ crop pathology diagnostic matrices
│   │   ├── expert-knowledge.js    # Autonomous veteran agricultural advisory database
│   │   ├── geo.js                 # All-India state, district, and APMC mandi mapping
│   │   ├── locale/                # Dialect dictionaries (hi, bho, mai, mr, te, bn, ta, etc.)
│   │   ├── outbreaks.js           # Ground-truthed real-time geospatial outbreak telemetry
│   │   ├── predictive-engine.js   # 72-hour Magnus-Tetens microclimate spore risk engine
│   │   └── universal-diseases.js  # 102 comprehensive crop pathology profiles
│   ├── gis/
│   │   └── farm-gis.js            # Leaflet GIS geofencing, multi-spectral rasters & prescriptions
│   └── ui/
│       ├── avatar.js              # 60 FPS HTML5 canvas talking avatar engine with lip-sync
│       ├── sheet.js               # Swipeable bottom sheet modals and dialogs
│       ├── shell.js               # App shell boot, toast notifications, offline banners
│       └── voice.js               # Microsoft Azure Neural TTS & Web Speech synthesis
├── pages/
│   ├── admin.html                 # State agricultural department surveillance panel
│   ├── alert-detail.html          # Individual outbreak detail & agronomic prescription
│   ├── chat.html                  # Autonomous conversational farm advisor (Dayal Ji & Shanti Didi)
│   ├── community.html             # Kisan Samaaj peer-to-peer farmer knowledge sharing
│   ├── dashboard.html             # Central agricultural operations telemetry & quick action hub
│   ├── disease-db.html            # Searchable visual crop disease index & organic remedies
│   ├── drone-machinery.html       # Drone-as-a-Service (DaaS) spray booking & Tractor Uber sharing
│   ├── expert.html                # 56-year veteran audio call simulation with active waveform
│   ├── farm.html                  # Mera Khet farm management, soil health card & field hub
│   ├── field.html                 # Precision GIS satellite radar, NDVI/NDRE rasters & 72h scrubber
│   ├── insurance-claim.html       # PMFBY insurance claim dossier generator with satellite proof
│   ├── learn.html                 # Kisan Pathshala tutorials, ICAR videos & government schemes
│   ├── market.html                # Live APMC mandi wholesale rates & direct farmer bazaar
│   ├── more.html                  # Profile, settings, language picker, accessibility controls
│   ├── notifications.html         # Weather warnings, pest outbreak alerts & mandi updates
│   ├── onboarding.html            # Multilingual 3-step farmer registration wizard
│   ├── profile.html               # Farmer identity, land holdings, soil test records
│   ├── scan-crop.html             # Multi-angle 3-point guided scanner & live pest density HUD
│   └── scan-livestock.html        # Pashudhan AI: Vet diagnostic hub, muzzle ID & TMR calculator
├── index.html                     # App splash screen & quick launcher
├── manage.html                    # Developer operations & application telemetry management center
├── offline.html                   # Offline fallback screen with cached offline tools
├── server.py                      # Production HTTP/CORS server with transparent routing
├── sw.js                          # Service Worker v3.4.0 with stale-while-revalidate caching
└── styles.css                     # Global mobile-first stylesheet & responsive layouts
```

---

## 3. Core Subsystems

### A. Precision GIS Field Geofencing & Satellite Multi-Spectral Engine
- **Engine**: `js/gis/farm-gis.js`
- **Interface**: `pages/field.html`
- **Capabilities**:
  - WGS84 geodesic polygon acreage calculation: $\text{Area} = \frac{R^2}{2} \sum (l_2 - l_1)(2 + \sin \phi_1 + \sin \phi_2)$.
  - Dynamic conversion between Acres, Bigha (0.625 ac), Hectares (2.47 ac), and Square Meters.
  - Multi-spectral radar tiles: NDVI (Normalized Difference Vegetation Index), NDRE (Red Edge for Nitrogen), NDWI (Water Stress Index), and True Color RGB.
  - Variable-Rate Fertilizer Prescription (Zonal Management): Categorizes plots into High Vigor (Zone A), Moderate Stress (Zone B), and Severe Deficiency (Zone C) with precision urea, DAP, and MOP recommendations.

### B. Predictive Microclimate Spore Germination Physics
- **Engine**: `js/data/predictive-engine.js`
- **Capabilities**:
  - Magnus-Tetens formula for exact dew point calculation:
    $$T_d = \frac{237.7 \times \gamma(T, RH)}{17.27 - \gamma(T, RH)}$$
  - Continuous Leaf Wetness Duration (LWD) tracking.
  - Vapor Pressure Deficit (VPD) in kPa: $\text{VPD} = e_s(T) \times (1 - RH/100)$.
  - Hourly epidemiological risk modeling for Late Blight (*P. infestans*), Yellow Rust (*P. striiformis*), and Blast (*M. oryzae*).
  - Safe Spray Window Classifier (Safe, Caution, Hazardous) based on threshold wind speed ($<15\text{ km/h}$), zero rainfall, and daytime canopy dryness.

### C. PM Fasal Bima Yojana (PMFBY) Claim Dossier System
- **Interface**: `pages/insurance-claim.html`
- **Features**:
  - Sentinel-2 before/after satellite biomass degradation proof (e.g. $-71.1\%$ loss).
  - GPS EXIF watermarking onto geotagged photographic damage evidence.
  - Financial compensation estimator: $\text{Payout} = \text{Sum Insured} \times \text{Acreage} \times \text{Damage \%}$.
  - Printable `@media print` official surveyor dossier with claim barcode, surveyor checklist, and CSC digital stamp.

### D. Drone-as-a-Service (DaaS) & Kisan Machinery Sharing
- **Interface**: `pages/drone-machinery.html`
- **Features**:
  - 60 FPS HTML5 canvas simulation displaying flight path swaths, drone location, and spray mist.
  - Real-time telemetry HUD: speed ($4.5\text{ m/s}$), swath width ($4.0\text{ m}$), $90\%$ water savings.
  - Dynamic cost calculator at subsidized flat rate (₹450/acre).
  - "Tractor Uber" P2P marketplace for hiring tractors, harvesters, and rotavators.

### E. Pashudhan AI (Livestock Telehealth & Nutrition)
- **Interface**: `pages/scan-livestock.html`
- **Features**:
  - Visual Vet diagnostic hub (Lumpy Skin Disease, Mastitis, FMD, Bloat) with IVRI protocols and 1962 helpline.
  - Cattle Muzzle Biometrics (Muzzle ID) with 99.8% dermatoglyphic matching and NADCP 12-digit ear tag validation.
  - Total Mixed Ration (TMR) Dairy Feed Calculator (ICAR-NDRI certified ration balancing engine).

### F. Multi-Angle 3-Point Guided Crop Scanner
- **Interface**: `pages/scan-crop.html`
- **Features**:
  - 3-point guided inspection bar: Upper Leaf, Underside Pests, Stem/Collar.
  - High-contrast live Pest Colony Density HUD displaying active insect density and Economic Threshold Level alerts (`ETL 80% पार • छिड़काव अनिवार्य`).

---

## 4. Maintenance & Deployment
- **Local Testing**: Run `python server.py` and open `http://localhost:8080`.
- **Offline PWA**: Cache version managed via `sw.js` (currently `v3.4.0`).
