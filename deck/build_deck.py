"""Editable source for the KadaiHandover pitch deck. Run:  python deck/build_deck.py  -> deck/KadaiHandover-pitch.pdf
Edit the SLIDES content below (text only) and re-run. Requires: pip install reportlab"""
import os
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

W, H = 1280, 720
GREEN, DARK, SOFT, ORANGE, CREAM, INK, MUTE = (HexColor(c) for c in ("#1b4332", "#14301f", "#e7eee7", "#c9a24a", "#f6f1e7", "#23301f", "#6b7466"))
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "docs", "screenshots")
c = canvas.Canvas(os.path.join(HERE, "KadaiHandover-pitch.pdf"), pagesize=(W, H))
c.setTitle("KadaiHandover - Pitch Deck"); c.setAuthor("KadaiHandover team")


def text(x, y, s, size=26, font="Helvetica", color=INK, width=None, lead=1.3):
    c.setFillColor(color); c.setFont(font, size)
    for line in (simpleSplit(s, font, size, width) if width else [s]):
        c.drawString(x, y, line); y -= size * lead
    return y


def base(n, title, kicker=""):
    c.setFillColor(CREAM); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(GREEN); c.rect(0, H - 120, W, 120, fill=1, stroke=0)
    c.setFillColor(ORANGE); c.rect(0, H - 126, W, 6, fill=1, stroke=0)
    text(60, H - 78, title, 44, "Times-Bold", white)
    if kicker: text(W - 60 - c.stringWidth(kicker, "Helvetica", 20), H - 76, kicker, 20, "Helvetica", SOFT)
    text(60, 30, "KadaiHandover  |  The shop remembers - even when the shopkeeper leaves.", 14, color=MUTE)
    text(W - 90, 30, f"{n}/10", 14, color=MUTE)


def bullets(items, x=70, y=H - 190, size=28, width=700, gap=18):
    for it in items:
        c.setFillColor(ORANGE); c.circle(x, y + size * 0.3, 7, fill=1, stroke=0)
        y = text(x + 26, y, it, size, width=width) - gap
    return y


def card(x, y, w, h, title, body, fill=SOFT):
    c.setFillColor(fill); c.roundRect(x, y, w, h, 18, fill=1, stroke=0)
    text(x + 20, y + h - 38, title, 24, "Helvetica-Bold", DARK, w - 40)
    text(x + 20, y + h - 72, body, 18, color=INK, width=w - 40)


def shot(name, x, y, h):
    p = os.path.join(SHOTS, name)
    if os.path.exists(p):
        w = h * 780 / 1688
        c.setFillColor(DARK); c.roundRect(x - 6, y - 6, w + 12, h + 12, 22, fill=1, stroke=0)
        c.drawImage(p, x, y, w, h, preserveAspectRatio=True)


# 1 Intro
c.setFillColor(GREEN); c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(ORANGE); c.rect(0, 250, W, 8, fill=1, stroke=0)
text(80, 520, "KadaiHandover", 96, "Times-Bold", white)
text(80, 440, "The shop remembers - even when the shopkeeper leaves.", 36, color=SOFT, width=1000)
text(80, 190, "Voice-first AI shift handover and shared memory for small Indian shops", 26, color=white, width=1000)
text(80, 120, "Hackathon theme: Livelihoods and small business   |   Team: [add names]   |   github.com/[your-username]/kadai-handover", 18, color=SOFT)
c.showPage()
# 2 Problem
base(2, "The problem", "Information gets lost between shifts")
bullets(["A customer orders oil tins and will collect tomorrow - only one person knows.",
         "The milk delivery has not arrived - nobody follows up.",
         "The owner gives an instruction out loud - the next shift never hears it.",
         "Callbacks and unfinished tasks live in memory, notebooks and WhatsApp.",
         "When one person leaves and another takes over, the shop forgets."], width=1100, size=30)
c.showPage()
# 3 Users
base(3, "Who it is for", "Ordinary small shops, not IT teams")
names = ["Kirana stores", "Tea shops", "Bakeries", "Salons", "Family-run shops", "Small retailers"]
for i, nme in enumerate(names):
    card(70 + (i % 3) * 385, 380 - (i // 3) * 190, 360, 160, nme, "Several people share the counter across shifts.")
text(70, 110, "Design goals: big buttons, English + Tamil, works by voice or typing, no training needed.", 22, color=MUTE, width=1100)
c.showPage()
# 4 Solution
base(4, "The solution", "Speak once. The shop remembers.")
bullets(["The outgoing worker speaks (or types) what happened - in English, Tamil or a mix.",
         "KadaiHandover sorts it into commitments, deliveries, owner instructions, follow-ups and tasks.",
         "The next worker sees what needs attention and can simply ask: \"Did Kumar reserve anything?\"",
         "Not billing, POS or inventory - just the forgotten information between shifts."], width=640, size=26)
shot("01-dashboard-mobile.png", 930, 70, 500)
c.showPage()
# 5 How it works
base(5, "How it works", "Five simple steps")
steps = [("1", "Outgoing worker speaks"), ("2", "AI organizes it"), ("3", "Memory is saved"), ("4", "Next shift asks"), ("5", "Open tasks continue")]
for i, (n, s) in enumerate(steps):
    x = 60 + i * 238
    c.setFillColor(GREEN if i % 2 == 0 else DARK); c.roundRect(x, 300, 210, 190, 20, fill=1, stroke=0)
    text(x + 20, 440, n, 56, "Helvetica-Bold", ORANGE)
    text(x + 20, 390, s, 24, "Helvetica-Bold", white, 170)
    if i < 4:
        c.setFillColor(ORANGE); p = c.beginPath(); p.moveTo(x + 214, 410); p.lineTo(x + 234, 395); p.lineTo(x + 214, 380); p.close(); c.drawPath(p, fill=1, stroke=0)
text(60, 220, "Unfinished items carry forward automatically. Completed items stay in history - nothing is deleted.", 24, color=INK, width=1150)
text(60, 150, "The worker can edit the transcript and the organized result before saving.", 24, color=MUTE, width=1150)
c.showPage()
# 6 Features
base(6, "Product features", "All working in the prototype")
feats = [("Voice handover", "Speak or type, edit, then save."), ("Customer commitments", "Reservations: collected / pending."), ("Delivery updates", "Pending, delayed, received."),
         ("Task tracking", "Today, overdue, completed, carried forward."), ("Shop memory assistant", "Answers only from saved records."), ("Searchable history", "Open any earlier shift.")]
for i, (a, b) in enumerate(feats):
    card(60 + (i % 2) * 400, 440 - (i // 2) * 170, 380, 150, a, b)
shot("03-ask-memory-mobile.png", 875, 120, 430); shot("04-tasks-mobile.png", 1075, 120, 430)
c.showPage()
# 7 Architecture
base(7, "Technical architecture", "Simple, free, runs anywhere")
boxes = [(60, "Browser", "React + Vite + TypeScript\nWeb Speech API (voice in)\nSpeech synthesis (voice out)"), (450, "FastAPI backend", "REST API + validation\nRule-based extractor & answerer\nOptional AI provider layer"), (840, "SQLite", "Handovers, items, settings\nDocker volume keeps data")]
for x, t_, b in boxes:
    c.setFillColor(SOFT); c.roundRect(x, 400, 360, 190, 18, fill=1, stroke=0)
    text(x + 20, 555, t_, 26, "Helvetica-Bold", DARK)
    y = 515
    for ln in b.split("\n"): y = text(x + 20, y, ln, 19, width=330)
for x in (425, 815):
    c.setFillColor(ORANGE); c.rect(x, 490, 22, 8, fill=1, stroke=0)
text(60, 340, "Dependencies, availability and costs - honestly:", 22, "Helvetica-Bold", DARK)
bullets(["Open-source stack; one command: docker compose up --build. No paid service needed.",
         "Works WITHOUT any API key: built-in rules handle common English/Tanglish patterns.",
         "Voice input depends on the browser (best in Chrome/Edge); Tamil support varies. Typing always works.",
         "Optional AI mode uses a provider key set on the server; usage would be pay-per-use. Keys never reach the browser."], x=70, y=300, size=19, width=1120, gap=8)
c.showPage()
# 8 Impact
base(8, "Impact", "Proposed pilot targets - not proven results")
card(60, 380, 560, 190, "What should improve", "Fewer forgotten customer pick-ups, fewer missed deliveries and callbacks, and smoother shift changes.")
card(660, 380, 560, 190, "How we would measure it", "Count missed commitments and unanswered handover questions per week, before vs after, with each pilot shop.")
bullets(["Target to test: a handover takes about a minute.", "Target to test: no customer commitment lost between shifts.", "Target to test: workers use it unaided after one demo."], y=320, size=26, width=1100)
text(60, 90, "These are goals to validate in a pilot. We have no user statistics or pilot results yet.", 20, color=MUTE, width=1150)
c.showPage()
# 9 Launch
base(9, "Launch plan", "Start small, learn, then grow")
phases = [("Now", "Working prototype\nDemo shop: Anbu Stores"), ("Pilot", "A handful of local shops\n(kirana, tea, bakery)"), ("Improve", "Feedback on voice, Tamil\nand wording of answers"), ("Expand", "Installable mobile app,\nWhatsApp share, more languages")]
for i, (a, b) in enumerate(phases):
    x = 60 + i * 300
    c.setFillColor(GREEN if i == 0 else SOFT); c.roundRect(x, 300, 275, 230, 18, fill=1, stroke=0)
    text(x + 20, 485, a, 32, "Helvetica-Bold", white if i == 0 else DARK)
    y = 435
    for ln in b.split("\n"): y = text(x + 20, y, ln, 20, color=white if i == 0 else INK, width=240)
text(60, 220, "Costs stay low: one small server or a shop laptop. Hosting options are in docs/DEPLOYMENT.md.", 22, color=MUTE, width=1150)
c.showPage()
# 10 Closing
c.setFillColor(GREEN); c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(ORANGE); c.rect(0, 330, W, 8, fill=1, stroke=0)
text(80, 450, "The shop remembers.", 80, "Times-Bold", white)
text(80, 370, "Every shift starts informed.", 56, color=SOFT)
text(80, 200, "KadaiHandover   |   github.com/[your-username]/kadai-handover   |   Demo video: [YouTube link]", 22, color=white, width=1100)
c.showPage()
c.save()
print("wrote", os.path.join(HERE, "KadaiHandover-pitch.pdf"))
