# KadaiHandover

> **The shop remembers — even when the shopkeeper leaves.**
> Voice-first AI shift handover and shared memory assistant for small Indian shops.

Hackathon theme: **Livelihoods and small business**.

## Overview
KadaiHandover is a simple, mobile-first web app. The outgoing worker *speaks or types* what happened in their shift. The app sorts it into customer commitments, deliveries, owner instructions, follow-ups and tasks, saves it, and lets the next worker **see it and ask questions** ("Did Kumar reserve anything?"). Unfinished items carry forward automatically.

It is deliberately **not** a billing app, POS, accounting tool, inventory system, ERP or CRM. It only solves the forgotten-information gap between shifts.

## Problem
Small shops run on verbal hand-offs, notebooks and WhatsApp. When one person leaves and another takes over, customer pick-ups, late deliveries, callbacks and the owner's instructions get lost.

## Solution
1. Outgoing worker speaks (or types) → 2. text is organized into categories → 3. worker checks/edits the preview and saves → 4. next shift sees a dashboard and can ask the memory assistant → 5. open items continue into the next shift.

## Target users
Kirana shops, tea shops, bakeries, small groceries, salons, local retail and family-run shops where several people share the counter. UI is large-button, English + Tamil labels, with typing always available.

## Features (all implemented)
| Area | What it does |
|---|---|
| Voice-first handover | Browser speech recognition (mic only starts on click), live transcript, editable text, English/Tamil voice language, clear listening status, friendly errors, text fallback |
| Memory organizer | Rule-based extraction works offline (customer, item, quantity, dates like *tomorrow/Friday*, delays, owner instructions, follow-ups, tasks). Optional AI provider. Preview is editable before saving |
| Dashboard | Greeting, shift, "What needs attention?", counts, previous-shift summary, carried-forward items, owner instructions, follow-ups, completed |
| Ask the shop's memory | Chat over *everything saved* — organized items, general notes and the original spoken text. Understands names, kinds (orders, deliveries, owner instructions, calls), status (pending/done), time (today/tomorrow/yesterday) and shift. Text + voice answers (browser TTS). Never invents: otherwise replies *"I couldn't find that information in the shop's saved handovers."* |
| Tasks | Pending / Today / Overdue / Completed; mark done or pending; carries forward; history is never deleted |
| Commitments | e.g. *Kumar — 2 oil tins — Collect tomorrow — Pending* → mark collected |
| Deliveries | Pending / Delayed / Received / Resolved |
| History | Searchable list of every handover, open any one |
| Demo shop | "Anbu Stores" with fictional data, loads on first launch, **Reset Demo Data** button |
| Settings | Shop name, language, AI/voice status, reset, privacy |

Mode badges always show **Demo mode vs AI mode**, and **Voice recognition vs Text input**.

## Architecture
```
Browser (React + Vite + TypeScript)  ──REST──►  FastAPI  ──►  SQLite (file, Docker volume)
  Web Speech API (voice in)                      ├─ rule-based extractor & answerer (always available)
  speechSynthesis (voice out)                    └─ optional AI provider layer (OpenAI-compatible / Anthropic)
```
- `backend/app/extractor.py` rules · `memory.py` question answering · `ai.py` provider abstraction · `services.py` logic · `main.py` API
- `frontend/src` pages, speech helpers, i18n · one container serves API **and** built UI on port 8000.

## Quick start — Docker (one command)
```bash
docker compose up --build
```
Open **http://localhost:8000**. No `.env` and no API key needed. Data persists in the `kadai-data` volume (`docker compose down -v` wipes it).

## Local development
```bash
# backend (Python 3.11+)
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000

# frontend (Node 20+), in another terminal
cd frontend && npm install && npm run dev      # http://localhost:5173 (proxies /api to :8000)
# or: npm run build  → the backend then serves the UI itself at http://localhost:8000
```
Tests: `cd backend && pytest` (20 tests: extractor, full API flow, and a regression test that asks questions about a newly saved handover).

## API overview (`/api`, docs at `/docs`)
`GET /health` · `GET /status` · `GET /dashboard` · `POST /extract` · `POST /handovers` · `GET /handovers?q=` · `GET /handovers/{id}` · `POST /ask` · `GET /tasks?view=pending|today|overdue|completed` · `PATCH /tasks/{id}` · `GET|PATCH /commitments[/{id}]` · `GET|PATCH /deliveries[/{id}]` · `PUT /settings` · `POST /demo/reset`

## Demo instructions
Launch → the dashboard already shows Anbu Stores. Try **Record Handover → Use example → Organize → Save**, then **Ask**: *"What should I do now?"*, *"Is the milk delivery still pending?"*, *"What did the owner tell us?"*, *"What is the WiFi password?"* (→ not found). Mark a task done on **Tasks**. Full video script: [DEMO_VIDEO.md](DEMO_VIDEO.md).

## AI fallback explanation
With no key, the app uses the built-in rules (not a static mock: it processes any new text). Rules cover English, Tanglish and some Tamil-script keywords and are simple by design — the worker can always edit the preview. To enable AI, copy `.env.example` to `.env` and set `AI_PROVIDER` (`openai` or `anthropic`) and `AI_API_KEY` (optionally `AI_MODEL`, `AI_BASE_URL`). Keys stay on the server. If the AI call fails, the app falls back to rules and says so (`demo-fallback`). New providers: add a small class in `backend/app/ai.py`. *The AI provider code is written to each vendor's documented HTTP API but has not been exercised against a live key in this repo's tests (a failure path is tested).*

## Voice limitations
- Uses the browser's Web Speech API: best in **Chrome/Edge**; not in Firefox. Needs HTTPS or `localhost`.
- In Chrome the audio is processed by Google's speech service (needs internet). The app itself never stores or uploads audio.
- Tamil and mixed Tamil-English accuracy varies by browser/device; never assume it is perfect. Typing always works and the transcript is editable.
- Text-to-speech depends on voices installed on the device (Tamil voice may be absent).

## Privacy
No passwords, OTPs, bank or card details are requested; the app warns if text looks like them. Demo data is fictional. Handovers live in the server's SQLite file. In AI mode, handover *text* is sent to your chosen provider; in Demo mode nothing leaves the server. Extraction is labelled as AI/rule-generated and is editable before saving.

## Future improvements
Installable PWA/offline queue, WhatsApp-friendly summaries, better Tamil/Tanglish understanding, worker logins, reminders, owner weekly digest.

## Screenshots
See [`docs/screenshots/`](docs/screenshots) — dashboard, handover preview, memory assistant, tasks, desktop view.

## Project team
- Team name: `[your team]`  · Member 1: `[name, role]` · Member 2: `[name, role]` · Contact: `[email]`

## Deployment
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). License: MIT.
