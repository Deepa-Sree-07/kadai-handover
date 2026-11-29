"""'Ask the shop's memory'. Answers ONLY from saved records and never invents.

Search is concept-based, not question-shape-based: it understands kinds (order, delivery, owner...),
status (pending/done), time (today/tomorrow/yesterday), shift and names, then falls back to searching
every saved sentence (including general notes and the original spoken text).
"""
import re
from datetime import timedelta

from . import ai, extractor, services
from .ai import NOT_FOUND

STOP = set("""what whats is the a an did does do anyone any about was were to of in on for me us my our there it its that this which who
whom when where how and or have has had been be are am i we you please can could would should shall will may might with at by from as if so
than then also just their them they he she his her anything something everything else more some many much all other still yet now tell
show give let know need needs""".split())
KIND_WORDS = {
    "commitment": set("order ordered orders reserve reserved reservation reservations book booked booking collect collection pickup pick "
                      "commitment commitments customer customers coming buy wants wanted advance ஆர்டர்".split()),
    "delivery": set("deliver delivered delivery deliveries supplier suppliers supply arrive arrived arrival stock shipment lorry truck "
                    "dispatch டெலிவரி".split()),
    "instruction": set("owner boss manager said say says told instruct instructed instruction instructions rule rules முதலாளி உரிமையாளர்".split()),
    "followup": set("call calls callback phone ring follow followup remind reminder inform message".split()),
}
PENDING_W = set("pending unfinished incomplete remaining left waiting open outstanding undone".split())
DONE_W = set("done completed complete finished collected received resolved closed".split())
SUMMARY_W = set("happened happen summary summarize summarise recap overview update updates handover handovers news previous last latest shift report".split())
SHIFTS = {"morning": "Morning", "afternoon": "Afternoon", "evening": "Evening"}
TODO_RE = re.compile(r"what (should|do|can|must) i|to ?do|need to|what next|what'?s left|\b(tasks?|chores?|jobs?|work)\b|pending|unfinished|incomplete|remaining")
YESNO_RE = re.compile(r"^(did|is|are|was|were|does|do|has|have|any|can)\b")


def stem(w: str) -> str:
    if re.match(r"[\u0B80-\u0BFF]", w):               # Tamil is agglutinative: match on a shortened prefix
        return w[: max(3, len(w) - 2)]
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def _tokens(q: str) -> list[str]:
    return [t for t in re.findall(r"[\w\u0B80-\u0BFF]+", q.lower()) if (len(t) > 1 and t not in STOP)]


def _hay(i: dict) -> str:
    return " ".join(str(i.get(k) or "") for k in ("title", "detail", "customer", "item", "quantity", "source_text", "h_worker")).lower()


def _status_text(i: dict) -> str:
    if i["kind"] == "note":
        return f"note, {i['handover_label']}"
    if i["kind"] == "delivery" and i["status"] == "pending":
        s = "delayed, not arrived yet" if i["delayed"] else "pending"
    elif i["kind"] == "commitment" and i["status"] == "pending":
        s = "waiting for pickup"
    else:
        s = "pending" if i["status"] == "pending" else i["status"]
    return s + (f", {i['due_label'].lower()}" if i["due_label"] and i["status"] == "pending" else "")


def _line(i: dict) -> str:
    return f"• {i['title']} ({_status_text(i)})"


def _records(items, handovers) -> str:
    lines = [f"Handover {h['handover_date']} {h['shift']} by {h['worker'] or 'unknown'}: {h['transcript']}" for h in handovers]
    return "\n".join(lines + [f"Item[{i['kind']}] {i['title']} | status={i['status']} | due={i['due_date']}" for i in items])


def answer(question: str) -> dict:
    items = services.list_items(notes=True)
    handovers = services.list_handovers()
    if not items and not handovers:
        return {"answer": NOT_FOUND, "item_ids": [], "mode": "demo"}
    provider = ai.get_provider()
    if provider:
        try:
            full = [services.get_handover(h["id"]) for h in handovers[:10]]
            text = provider.answer(question, _records(items, full))
            if text:
                return {"answer": text, "item_ids": [], "mode": "ai"}
        except Exception:
            pass
    text, ids = _rules(question, items, handovers)
    return {"answer": text, "item_ids": ids, "mode": "demo"}


def _rules(question: str, items: list[dict], handovers: list[dict]) -> tuple[str, list[int]]:
    q = question.lower().strip(" ?!.")
    toks = _tokens(q)
    t0 = services.today()
    times = {d: (t0 + timedelta(days=o)).isoformat() for d, o in (("today", 0), ("tonight", 0), ("tomorrow", 1), ("yesterday", -1)) if d in toks}
    shifts = {SHIFTS[t] for t in toks if t in SHIFTS}
    kinds = {k for k, ws in KIND_WORDS.items() if any(t in ws for t in toks)}
    want_pending = any(t in PENDING_W for t in toks) or bool(TODO_RE.search(q))
    want_done = any(t in DONE_W for t in toks) and not want_pending
    summary = any(t in SUMMARY_W for t in toks)
    known = set().union(*KIND_WORDS.values(), PENDING_W, DONE_W, SUMMARY_W, SHIFTS, {"today", "tonight", "tomorrow", "yesterday", "task", "tasks", "todo", "chore", "chores", "job", "jobs", "work"})
    ent = [t for t in toks if t not in known and not t.isdigit()]
    need = max(1, (len(ent) + 1) // 2)
    stems = [stem(t) for t in ent]

    # 1. "What happened ...?"  -> summary of a whole handover
    if summary and not ent and not kinds and not want_done:
        pool = [h for h in handovers if (not times or h["handover_date"] in times.values()) and (not shifts or h["shift"] in shifts)]
        if not pool:
            return NOT_FOUND, []
        h = services.get_handover(pool[0]["id"])
        who = f" by {h['worker']}" if h["worker"] else ""
        lines = [_line(i) for i in h["items"]]
        return f"{h['shift']} shift on {h['handover_date']}{who}. {h['summary']}.\n" + "\n".join(lines[:10]), [i["id"] for i in h["items"]]

    # 2. Search saved items (including general notes) by names / things mentioned
    hits, scores = items, {i["id"]: 0 for i in items}
    if ent:
        scores = {i["id"]: sum(s in _hay(i) for s in stems) for i in items}
        hits = [i for i in items if scores[i["id"]] >= need]
    elif not (kinds or times or shifts or want_pending or want_done):
        return NOT_FOUND, []
    if kinds:
        kf = [i for i in hits if i["kind"] in kinds]
        hits = kf if (kf or not ent) else hits
    elif not ent:
        hits = [i for i in hits if i["kind"] != "note"]
    if times:
        tf = [i for i in hits if i["due_date"] in times.values() or i["h_date"] in times.values()]
        hits = tf if (tf or not (ent or want_pending)) else hits
    if shifts:
        hits = [i for i in hits if i["h_shift"] in shifts] or ([] if not ent else hits)
    mismatch = False
    if want_pending or want_done:
        pre = hits
        hits = [i for i in hits if i["kind"] != "note" and (i["completed"] == want_done)]
        mismatch = bool(pre) and not hits and bool(ent)
        if mismatch:
            hits = pre
    if hits:
        hits = sorted(hits, key=lambda i: (-scores[i["id"]], services._sort_key(i)))
        if mismatch:
            head = "I found this, with its current status:"
        elif want_pending and not ent and not kinds:
            head = f"{len(hits)} item{'s' if len(hits) > 1 else ''} need attention:"
        else:
            head = ("Yes. " if YESNO_RE.match(q) else "") + f"I found {len(hits)} saved record{'s' if len(hits) > 1 else ''}:"
        return head + "\n" + "\n".join(_line(i) for i in hits[:8]), [i["id"] for i in hits]
    if want_pending and not ent and not kinds:
        return "Everything in the saved handovers is completed. Nothing is pending.", []

    # 3. Last resort: search every saved sentence of every handover's original text
    if ent:
        found = []
        for h in handovers:
            full = services.get_handover(h["id"])
            for s in extractor.split_sentences(full["transcript"]):
                sc = sum(st in s.lower() for st in stems)
                if sc >= need:
                    found.append((sc, h, s))
        if found:
            found.sort(key=lambda x: -x[0])
            lines = [f"• “{s}” — {h['shift']} shift, {h['handover_date']}" + (f" ({h['worker']})" if h["worker"] else "") for _, h, s in found[:3]]
            return "This was mentioned in the saved handovers:\n" + "\n".join(lines), []
    return NOT_FOUND, []
