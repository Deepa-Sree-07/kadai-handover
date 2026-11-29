"""Business logic: handovers, items, dashboard. Routes stay thin."""
import os
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from . import ai, db, extractor

KINDS = ("commitment", "task", "delivery", "instruction", "followup", "note")
KIND_LABELS = {"commitment": "customer commitment", "task": "pending task", "delivery": "delivery update",
               "instruction": "owner instruction", "followup": "follow-up", "note": "general note"}
VALID_STATUS = {"commitment": {"pending", "collected"}, "delivery": {"pending", "received", "resolved"},
                "task": {"pending", "done"}, "followup": {"pending", "done"}, "instruction": {"pending", "done"},
                "note": {"pending", "done"}}
SENSITIVE = re.compile(r"\b(otp|password|passcode|cvv|pin number|card number|account number|aadhaar)\b|\b\d{9,}\b", re.I)
PRIO = {"high": 0, "medium": 1, "low": 2}


def now() -> datetime:
    return datetime.now(ZoneInfo(os.getenv("TZ") or "Asia/Kolkata"))


def today() -> date:
    return now().date()


def current_shift(dt: datetime | None = None) -> str:
    h = (dt or now()).hour
    return "Morning" if h < 12 else "Afternoon" if h < 17 else "Evening"


def due_label(due: str | None) -> str:
    if not due:
        return ""
    d = date.fromisoformat(due)
    diff = (d - today()).days
    if diff == 0: return "Today"
    if diff == 1: return "Tomorrow"
    if diff == -1: return "Yesterday"
    if diff < 0: return f"{-diff} days ago"
    return d.strftime("%a %d %b")


def normalise_item(d: dict, base: date) -> dict:
    kind = d.get("kind") if d.get("kind") in KINDS else "note"
    status = d.get("status") or "pending"
    if kind == "note":
        status = "done"
    elif status not in VALID_STATUS[kind]:
        status = "pending"
    due = d.get("due_date")
    if hasattr(due, "isoformat"):
        due = due.isoformat()
    try:
        due = date.fromisoformat(due).isoformat() if due else None
    except ValueError:
        due = None
    return {"kind": kind, "title": (d.get("title") or "Untitled").strip()[:200], "detail": (d.get("detail") or "")[:400],
            "customer": d.get("customer") or None, "item": d.get("item") or None, "quantity": (str(d["quantity"]) if d.get("quantity") else None),
            "due_date": due, "priority": d.get("priority") if d.get("priority") in PRIO else "medium",
            "status": status, "delayed": bool(d.get("delayed")), "source_text": (d.get("source_text") or "")[:400]}


def extract_text(text: str, base: date | None = None) -> tuple[list[dict], str]:
    """Returns (items, mode). mode: 'ai' | 'demo' | 'demo-fallback' (AI configured but failed)."""
    base = base or today()
    provider = ai.get_provider()
    if provider:
        try:
            return [normalise_item(i, base) for i in provider.extract(text, base.isoformat())], "ai"
        except Exception:
            mode = "demo-fallback"
    else:
        mode = "demo"
    return [normalise_item(i, base) for i in extractor.extract(text, base)], mode


def summarise(items: list[dict]) -> str:
    if not items:
        return "No actionable updates."
    counts: dict[str, int] = {}
    for i in items:
        counts[i["kind"]] = counts.get(i["kind"], 0) + 1
    return f"{len(items)} updates: " + ", ".join(f"{n} {KIND_LABELS[k]}{'s' if n > 1 else ''}" for k, n in counts.items())


ITEM_SQL = ("SELECT i.*, h.shift AS h_shift, h.handover_date AS h_date, h.worker AS h_worker "
            "FROM items i JOIN handovers h ON h.id=i.handover_id")


def serialize_item(r) -> dict:
    d = dict(r)
    t = today().isoformat()
    pending = d["status"] == "pending"
    d["delayed"] = bool(d["delayed"])
    d["due_label"] = due_label(d["due_date"])
    d["overdue"] = bool(pending and d["due_date"] and d["due_date"] < t and d["kind"] != "note")
    d["due_today"] = bool(pending and d["due_date"] == t)
    d["completed"] = not pending
    d["handover_label"] = f"{date.fromisoformat(d['h_date']).strftime('%d %b')} · {d['h_shift']}"
    return d


def _sort_key(i: dict):
    return (i["completed"], not i["overdue"], not i["due_today"], PRIO.get(i["priority"], 1), i["due_date"] or "9999", -i["id"])


def list_items(kind: str | None = None, view: str = "all", notes: bool = False) -> list[dict]:
    with db.conn() as c:
        rows = c.execute(ITEM_SQL + (" WHERE 1=1" if notes else " WHERE i.kind!='note'") + (" AND i.kind=?" if kind else ""), (kind,) if kind else ()).fetchall()
    items = [serialize_item(r) for r in rows]
    flt = {"pending": lambda i: not i["completed"], "today": lambda i: i["due_today"], "overdue": lambda i: i["overdue"],
           "completed": lambda i: i["completed"], "all": lambda i: True}[view]
    return sorted(filter(flt, items), key=_sort_key)


def update_status(item_id: int, status: str, kinds: tuple[str, ...] | None = None) -> dict:
    with db.conn() as c:
        row = c.execute("SELECT kind FROM items WHERE id=?", (item_id,)).fetchone()
        if not row or (kinds and row["kind"] not in kinds):
            raise LookupError("Item not found")
        if status not in VALID_STATUS[row["kind"]]:
            raise ValueError(f"Status '{status}' is not valid for a {row['kind']}")
        c.execute("UPDATE items SET status=?, completed_at=? WHERE id=?",
                  (status, None if status == "pending" else now().isoformat(), item_id))
        r = c.execute(ITEM_SQL + " WHERE i.id=?", (item_id,)).fetchone()
    return serialize_item(r)


def create_handover(worker: str, shift: str, transcript: str, input_method: str = "text", items: list[dict] | None = None,
                    mode: str | None = None, when: datetime | None = None, is_demo: bool = False) -> dict:
    when = when or now()
    base = when.date()
    if items is None:
        items, mode = extract_text(transcript, base)
    else:
        items, mode = [normalise_item(i, base) for i in items], mode or "reviewed"
    with db.conn() as c:
        hid = c.execute("INSERT INTO handovers(worker,shift,transcript,summary,input_method,extraction_mode,is_demo,handover_date,created_at)"
                        " VALUES(?,?,?,?,?,?,?,?,?)", (worker.strip(), shift, transcript.strip(), summarise(items), input_method, mode,
                                                       int(is_demo), base.isoformat(), when.isoformat())).lastrowid
        for i in items:
            c.execute("INSERT INTO items(handover_id,kind,title,detail,customer,item,quantity,due_date,priority,status,delayed,source_text,created_at)"
                      " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (hid, i["kind"], i["title"], i["detail"], i["customer"], i["item"], i["quantity"], i["due_date"], i["priority"],
                       i["status"], int(i["delayed"]), i["source_text"], when.isoformat()))
    return get_handover(hid)


def get_handover(hid: int) -> dict | None:
    with db.conn() as c:
        h = c.execute("SELECT * FROM handovers WHERE id=?", (hid,)).fetchone()
        if not h:
            return None
        rows = c.execute(ITEM_SQL + " WHERE i.handover_id=? ORDER BY i.id", (hid,)).fetchall()
    return {**dict(h), "is_demo": bool(h["is_demo"]), "items": [serialize_item(r) for r in rows]}


def list_handovers(q: str = "") -> list[dict]:
    sql = ("SELECT h.*, (SELECT COUNT(*) FROM items i WHERE i.handover_id=h.id AND i.kind IN ('task','followup')) AS task_count,"
           " (SELECT COUNT(*) FROM items i WHERE i.handover_id=h.id AND i.kind='commitment') AS commitment_count,"
           " (SELECT COUNT(*) FROM items i WHERE i.handover_id=h.id AND i.kind!='note' AND i.status='pending') AS pending_count FROM handovers h")
    args: tuple = ()
    if q.strip():
        like = f"%{q.strip()}%"
        sql += (" WHERE h.transcript LIKE ? OR h.summary LIKE ? OR h.worker LIKE ? OR h.handover_date LIKE ? OR h.id IN"
                " (SELECT handover_id FROM items WHERE title LIKE ? OR customer LIKE ? OR item LIKE ?)")
        args = (like,) * 7
    with db.conn() as c:
        rows = c.execute(sql + " ORDER BY h.handover_date DESC, h.id DESC", args).fetchall()
    return [{**dict(r), "is_demo": bool(r["is_demo"])} for r in rows]


def dashboard() -> dict:
    items = list_items()
    pending = [i for i in items if not i["completed"]]
    hs = list_handovers()
    latest = get_handover(hs[0]["id"]) if hs else None
    attention = [i for i in pending if i["overdue"] or i["due_today"] or i["delayed"] or i["priority"] == "high"]
    return {
        "shop_name": db.get_setting("shop_name", "Anbu Stores"), "current_shift": current_shift(), "today": today().isoformat(),
        "counts": {"pending_tasks": sum(i["kind"] in ("task", "followup", "instruction") for i in pending),
                   "commitments": sum(i["kind"] == "commitment" for i in pending),
                   "deliveries_pending": sum(i["kind"] == "delivery" for i in pending),
                   "deliveries_delayed": sum(i["kind"] == "delivery" and i["delayed"] for i in pending),
                   "overdue": sum(i["overdue"] for i in pending), "completed": len(items) - len(pending)},
        "latest_handover": latest, "attention": attention[:6],
        "groups": {k: [i for i in pending if i["kind"] == k] for k in ("commitment", "delivery", "instruction", "followup", "task")},
        "carried_forward": [i for i in pending if latest and i["handover_id"] != latest["id"]],
        "completed": [i for i in items if i["completed"]][:8],
    }


def status_info() -> dict:
    p = ai.get_provider()
    return {"ai_mode": bool(p), "provider": p.name if p else None, "model": p.model if p else None,
            "mode_label": "AI mode" if p else "Demo mode (offline rules)", "shop_name": db.get_setting("shop_name", "Anbu Stores"),
            "language": db.get_setting("language", "en")}
