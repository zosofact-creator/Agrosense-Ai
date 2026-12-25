# Architecture

## Overview

```
Phone or computer                          server.py
┌───────────────────────────┐   /api/*    ┌──────────────────────────────┐
│ pages/*.html              │ ──────────► │ agro_expert / gemini_expert  │──► Gemini (if a key is set)
│ js/core  js/ui  js/api    │             │ agro_cv                      │
│ IndexedDB (farmer's data) │ ◄────────── │ universal_pathology_engine   │
│ sw.js (offline copies)    │   files     │ online_knowledge             │──► Open-Meteo, translation
└───────────────────────────┘             └──────────────────────────────┘
```

The browser does most of the work. If the server can't be reached, the assistant answers from `js/data/expert-knowledge.js` and the screens open from the service worker's copies.

## Server

`server.py` extends Python's `SimpleHTTPRequestHandler` in a threaded server. It opens the port first and loads the heavy modules in the background, so a host's health check passes quickly.

It serves only the files on its allowed list: a few root files, the app-link files in `.well-known/`, and the `pages`, `css`, `js`, `assets` and `lib` folders. Everything else, source code included, gets a 403.

### API

| Method and path | Purpose |
| --- | --- |
| `GET /api/health` | Health check |
| `POST /api/ai/chat` | Assistant answer (Gemini, then the built-in engine) |
| `GET /api/expert?q=` | Built-in engine only |
| `POST /api/scan/analyze` | Photo check |
| `GET`, `POST /api/diseases/lookup` | Disease lookup |
| `GET /api/market/realtime` | Mandi table. The prices are fixed sample data, despite the name. |
| `GET /api/agro/critical-alert` | Alerts for a place, from live weather |
| `GET /api/agro/predictive-risk` | 72-hour risk from typical conditions |
| `GET /api/agro/locate` | District for a position or network address |
| `POST /api/agro/translate` | Text translation |
| `GET`, `POST /api/tts` | Speech audio |
| `POST /api/auth/send-otp`, `POST /api/auth/verify-otp` | Phone login |
| `POST /api/auth/sync-profile` | Saves a farmer's profile to the login list. Needs the session cookie of a login with that number. |
| `GET /api/admin/logins` | Farmer login list. Needs the `X-Agro-Admin-Key` header. |
| `GET /api/trusted-farmers/ticket`, `GET /api/trusted-farmers/media` | Private photos, with a signed short-lived ticket |

Requests are limited per network address, bodies are capped at 10 MB, and other websites can't call the API unless they are in `ALLOWED_ORIGINS`.

### Photo checks

`agro_cv.py` looks for plant or animal tissue, refuses photos with neither, measures the damaged area by colour and shape, and matches the result with the disease data. It does not use a trained model, so its percentages are not measured accuracy.

### Farmer login list

Verified logins are saved in a local SQLite file under `data/`. When a cloud store is set, a copy goes to PostgreSQL or a private Gist, encrypted, or to a Supabase table, so the list survives a restart on hosts that clear their disk.

## Frontend

| Folder | Contents |
| --- | --- |
| `js/core` | Storage, languages, navigation, PIN lock, translation, service worker registration |
| `js/ui` | Page shell, bottom sheets, talking avatar, voice |
| `js/api` | Weather, place search, network helper |
| `js/data` | Crops, diseases, places, products, language files, offline assistant |
| `js/gis` | Field drawing and map layers |
| `js/ai` | Camera guidance |

Every screen calls `boot()` in `js/ui/shell.js`. It checks the PIN lock, loads the language, draws the navigation and registers the service worker.

Styles come in two layers: `styles.css` is the design system (colours, spacing, components) and `css/app.css` adds what the screens need on top.

## Offline support

`sw.js` keeps the app's screens and scripts, and serves the saved copy while it fetches a newer one. Its cache name contains `VERSION`, so changing that number is what sends an update to phones.
