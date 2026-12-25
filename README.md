<p align="center">
  <img src="assets/logo.png" alt="AgroSense AI" width="260">
</p>

<h1 align="center">AgroSense AI</h1>

<p align="center">A farming assistant for Indian farmers, in 13 languages, that installs from the browser and keeps working with a weak connection.</p>

---

AgroSense AI is a web app that helps a farmer check a sick crop or animal, ask a question by voice or text, look at the weather for their field and learn what to do next. It is written for phones first and also runs on a computer.

- **Backend:** one Python server, `server.py`, with no web framework.
- **Frontend:** plain HTML, CSS and JavaScript modules, with no build step.
- **Offline:** a service worker keeps the screens available, and the farmer's records stay in the browser (IndexedDB).

## Features

| Area | What it does | Screen |
| --- | --- | --- |
| Assistant | Answers farming questions by text or voice as Dayal Ji or Shanti Didi. Uses Google Gemini when a key is set, and a built-in knowledge engine otherwise. | `pages/chat.html`, `pages/expert.html` |
| Crop and livestock scan | Checks a photo with OpenCV colour and shape rules and matches it to the disease database. | `pages/scan-crop.html` |
| Disease database | Searchable symptoms, prevention and treatment for crops and animals, available offline. | `pages/disease-db.html` |
| Weather and alerts | Local forecast and disease-risk alerts worked out from live Open-Meteo weather. | `pages/dashboard.html`, `pages/notifications.html` |
| Field map | Draw a field on satellite imagery and get its area in acres, bigha and hectares. | `pages/field.html` |
| Voice | Reads answers aloud with neural voices, then falls back to the browser's own voice. | every main screen |
| Languages | Hindi, Bhojpuri, Maithili, Marathi, Telugu, Bengali, Tamil, Gujarati, Kannada, Malayalam, Punjabi, Odia and English. | every screen |

## What is a demo today

Some screens show how a service would work but are not connected to a real one. The app marks them as a demo, and they should stay marked until the real service is connected.

| Screen | What is simulated |
| --- | --- |
| Mandi prices | A fixed price table in `online_knowledge.py`, not a live Agmarknet or eNAM feed. |
| Doctor home visit | The doctors, the token payment and the live tracking map. No one is sent and no money is taken. |
| Expert topics | The named doctors and scientists. The AI assistant answers instead. |
| Farm shop | Stock, orders, payment and delivery. Nothing is shipped. |
| Drone and tractor booking | The operators and the booking request. |
| Satellite crop health | The NDVI, NDRE and NDWI layers are generated in the browser. Only the base map is a real image. |
| Insurance claim | The before-and-after satellite proof and the sample damage photo. Nothing is sent to an insurer. |
| Cattle muzzle ID | Every scan shows the same sample animal. |
| Scan report | Made inside the app as a sample. No laboratory or government body issues or signs it. |
| Outbreak map | Sample outbreak records in `js/data/outbreaks.js`. |
| 72-hour field risk | Worked out from typical temperature and humidity, not from the live forecast. |
| Admin overview | The totals, charts and map. Only the farmer login list is real. |

> Scan results and advice are guidance, not a diagnosis. For a serious problem a farmer should call the Kisan Call Centre (1800-180-1551) or the animal helpline (1962).

## Run it on your computer

You need Python 3.10 or newer.

```bash
git clone https://github.com/zosofact-creator/Agrosense-Ai.git
cd Agrosense-Ai
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

Then open <http://localhost:8080>. On Windows you can double-click `start.bat` instead, and `stop.bat` to stop it.

The server also starts without the packages in `requirements.txt`. Photo scanning, neural voices, Gemini and PostgreSQL then stay off.

## Settings

Everything is set with environment variables, and all of them are optional on your own computer. Never commit a key.

| Variable | Purpose |
| --- | --- |
| `PORT` | Port to listen on. Default `8080`. |
| `GEMINI_API_KEY` | Turns on Gemini answers in the assistant. |
| `FAST2SMS_API_KEY` | Sends login codes by SMS through Fast2SMS. |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` | Sends login codes through Twilio instead. |
| `AGRO_HIDE_DEV_OTP` | Set to `1` on a public server, so that login codes only go out by SMS. |
| `AGRO_ADMIN_KEY` | Key for the farmer login list, 16 characters or more. If it is missing, one is created in `.agro_admin_key`. |
| `AGRO_ADMIN_TOKEN` | Allows changing the Gemini key from the same computer while the server runs. |
| `AGRO_SESSION_SECRET` | Signs session cookies, 16 characters or more. |
| `DATABASE_URL` | PostgreSQL store for the encrypted farmer login list. |
| `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` | Supabase store for the same list. |
| `AGRO_LOGINS_GIST_ID`, `AGRO_LOGINS_GITHUB_TOKEN` | Private GitHub Gist store for the same list. |
| `AGRO_FARMER_MEDIA_JSON` | Private photos for the Trusted Farmers section. |
| `ALLOWED_ORIGINS` | Extra sites allowed to call the API, separated by commas. |

## Put it online

Use any host that runs Python and sets `PORT`, such as Render.

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `python server.py`
- **Health check:** `/api/health`

Before you share the address, set `AGRO_ADMIN_KEY`, `AGRO_SESSION_SECRET`, an SMS provider and `AGRO_HIDE_DEV_OTP=1`.

## Project layout

```
server.py                      Web server and API
agro_expert.py                 Built-in knowledge engine for the assistant
gemini_expert.py               Gemini answers
agro_cv.py                     Photo checks (OpenCV)
universal_pathology_engine.py  Disease lookup
online_knowledge.py            Weather, alerts, translation and mandi table
universal_diseases.json        Disease data used by the server
pages/  js/  css/  styles.css  The app's screens, scripts and styles
assets/  lib/                  Images, audio, icons and Leaflet maps
sw.js  manifest.json           Offline support and install settings
docs/                          Architecture notes
scripts/                       Icon, audio and data builders, Windows helpers
tests/                         Automatic tests, and manual browser checks
```

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) explains how the parts fit together.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest

cd tests/frontend
npm install
npm test
```

The Python tests start the server and check its pages, API and access rules. The frontend tests look for undefined names in every script and open every screen in a simulated browser. GitHub runs both on every pull request.

## Android

`capacitor.config.json` and `twa-manifest.json` hold the settings for an Android build. The keystore files they name are not in this repository and must never be committed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, see [SECURITY.md](SECURITY.md).

## Licence

No licence has been chosen yet, so all rights are reserved.
