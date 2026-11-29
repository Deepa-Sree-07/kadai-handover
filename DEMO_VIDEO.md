# KadaiHandover — Demo video package (max 3:00, YouTube public/unlisted)

**Title:** KadaiHandover — The shop remembers, even when the shopkeeper leaves (Voice AI for small shops)

**Description (paste into YouTube):**
> KadaiHandover is a voice-first AI shift-handover assistant for small Indian shops (kirana, tea shops, bakeries, salons). A worker speaks what happened; the app organizes it into customer commitments, deliveries, owner instructions, follow-ups and tasks; the next shift sees it and can ask questions answered only from saved records. Works offline in demo mode, no API key needed.
> Livelihoods & small business theme.
> GitHub: https://github.com/[your-username]/kadai-handover
> Built with React, FastAPI, SQLite, Web Speech API, optional AI. Demo shop "Anbu Stores" uses fictional data.
> #KadaiHandover #SmallBusiness #VoiceAI #Livelihoods #India #Hackathon #FastAPI #React

**Thumbnail concept:** Cream background, deep-green banner "THE SHOP REMEMBERS", big orange microphone icon beside a phone screenshot of the dashboard (red "Overdue" tile visible), logo bottom-left. Readable at small size.

## Before recording — checklist
- [ ] `docker compose up --build` running; open http://localhost:8000 in **Chrome** (voice works there).
- [ ] Settings → **Reset Demo Data**, then go to Home. Language English.
- [ ] Browser zoom 110–125%, close other tabs, silence notifications, DevTools closed.
- [ ] Phone-width window (or Chrome device toolbar, 390×844) looks best; do the last scene on desktop width.
- [ ] Test microphone once beforehand (Allow permission). Have the typing fallback ready — if voice mis-hears, say so honestly and type.
- [ ] Practise once; keep to ~2:30.

## Script and scenes (only real, running app on screen)
| Time | Show on screen | Say |
|---|---|---|
| **0:00–0:20** Problem | Home dashboard briefly, then talk over it | "In small shops, shift changes happen by word of mouth. A customer ordered oil, milk hasn't come, the owner left an instruction — and by the next shift it's forgotten. KadaiHandover is the shop's shared memory." |
| **0:20–0:55** New handover | Tap **Record Handover**. Name "Ravi", Evening. Click 🎙️ **Start listening**, speak: *"Kumar ordered two oil tins. He will come tomorrow. Milk delivery hasn't arrived. The owner said to keep the new rice bags in the back."* Show transcript and status "Listening…", click **Stop**; fix any word | "The outgoing worker just speaks — English, Tamil or a mix. The text is editable, and typing always works if the mic doesn't." |
| **0:55–1:20** AI organization | Click **Organize my update**; point at the preview: commitment (Kumar, 2 oil tins, due tomorrow), delivery (delayed), owner instruction. Edit one title, **Save handover** | "It sorts the update into commitments, deliveries and instructions. Shown as demo mode — works with no API key; AI mode is optional. The worker checks it before saving." |
| **1:20–1:50** Next shift | **Home**: attention list, counts, Kumar commitment "Tomorrow". Go to **Ask**; tap *"Is the milk delivery still pending?"* (answer + voice), then type *"What is the WiFi password?"* | "The next worker sees what needs attention and can ask questions. Answers come only from saved handovers — if it's not there, it says so, instead of guessing." |
| **1:50–2:15** Task continuation | **Tasks**: show the Overdue tab (yesterday's tea bill), tap **Mark done**, show Completed tab; open **Commitments** → *Mark collected*; open **History** and search "Kumar" | "Unfinished items carry forward automatically; completing one never deletes history. Everything is searchable." |
| **2:15–2:30** Closing | Settings → Privacy, then dashboard | "For kirana shops, tea shops, bakeries and salons: no training, works by voice or typing. The shop remembers. Every shift starts informed." |

Optional extra 15 s: mention docker compose up --build and show the GitHub repo.

## Record and upload (easiest way)
1. **Windows:** `Win+G` Game Bar → Record (or OBS Studio). **Mac:** `Shift+Cmd+5` → Record Selected Portion (enable microphone). **Phone demo:** use the built-in screen recorder.
2. Record voice + screen in one take (re-record if over 3:00). Trim in Clipchamp/iMovie if needed.
3. YouTube Studio → **Create → Upload video** → paste title/description above → thumbnail → **Visibility: Public or Unlisted** (not Private) → Publish.
4. Paste the YouTube link into the hackathon form, README and the deck's last slide.
