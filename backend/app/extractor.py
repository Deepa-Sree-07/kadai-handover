"""Deterministic rule-based extractor: the offline 'demo mode' brain.

Handles English, Tanglish (romanised Tamil) and a small set of Tamil-script keywords.
It is intentionally simple and transparent; the worker can always edit the preview.
"""
import re
from datetime import date, timedelta

NUMBERS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "dozen": 12, "half": 0.5, "ஒன்று": 1, "இரண்டு": 2, "மூன்று": 3}
UNIT = r"(?:kgs?|kilos?|litres?|liters?|l|ml|g|packets?|tins?|bags?|bottles?|boxes|box|dozen|pieces?|pcs|loaves|cans?)"
NOT_NAMES = {"he", "she", "they", "customer", "someone", "anyone", "the", "a", "an", "one", "owner", "boss", "we", "i",
             "it", "also", "then", "and", "please", "new", "old", "milk", "bread", "supplier", "everyone", "nobody", "husband", "wife",
             "son", "daughter", "friend", "brother", "sister", "mother", "father", "neighbour", "neighbor"}
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

INSTR = re.compile(r"\b(owner|boss|manager|malik|sir|madam|annachi)\b.*\b(said|told|asked|instructed|wants|says|want)\b"
                   r"|\b(said|told us|instructed)\b.*\b(owner|boss|manager)\b|owner'?s? (instruction|order)|instruction:"
                   r"|முதலாளி|உரிமையாளர்|muthalali|muthalaali", re.I)
FOLLOW = re.compile(r"\b(call|phone|ring|callback|call back|follow[- ]?up|remind|inform|get back to|whatsapp|message)\b"
                    r"|கூப்பிடு|அழை|போன் செய்", re.I)
DELIV = re.compile(r"\b(deliver\w*|supplier|supply|shipment|lorry|truck|dispatch\w*|consignment)\b|டெலிவரி|"
                   r"\b(?:stock|goods|bags|cartons|boxes|packets|crates)\b.*\b(?:came|arrived|received|reached)\b|"
                   r"\b(?:came|arrived|received|reached)\b.*\b(?:stock|goods|bags|cartons|boxes|packets|crates)\b", re.I)
COMMIT = re.compile(r"\b(ordered|reserved|booked|pre-?order\w*|set aside|asked for|wants?|wanted|collect\w*|"
                    r"keep (?:\w+ ){0,4}aside|will (?:come|collect|pick)|coming to (?:collect|pick))\b|ஆர்டர்|வருவார்", re.I)
TASK = re.compile(r"\b(need to|needs to|have to|has to|must|should|to do|todo|pending|clean|refill|restock|re-?order|"
                  r"pay|payment|check|count|arrange|prepare|update|remember|don'?t forget|make sure|unfinished|"
                  r"not done|incomplete|yet to)\b", re.I)
URGENT = re.compile(r"\b(urgent|asap|immediately|important|first thing|right away)\b|அவசர", re.I)
NEGATE = re.compile(r"n't|\bnot\b|\bnever\b|yet to|still waiting|delay|\blate\b|missing|வரவில்லை|varala", re.I)
DELAYED = re.compile(r"n't|\bnot\b (?:yet )?(?:arrived|come|delivered|reached|received)|delay|\blate\b|still waiting|"
                     r"missing|வரவில்லை|varala", re.I)
ARRIVED = re.compile(r"\b(arrived|received|came|reached|delivered|landed)\b|வந்தது|vandhuduchu", re.I)
PRONOUN = re.compile(r"^(he|she|they|the customer|customer|அவர்)\b", re.I)


def split_sentences(text: str) -> list[str]:
    text = text.replace("\u2019", "'")
    parts = re.split(r"(?<=[.!?।])\s+|\n+|;\s*|\s+(?:and then|also)\s+|"
                     r"\s+and\s+(?=(?:the\s+)?(?:owner|boss|manager)\b)|\s*,\s*(?=(?:the\s+)?(?:owner|boss|manager)\b)", text)
    return [p.strip(" .!?;,-•") for p in parts if p and len(p.strip(" .!?;,-•")) >= 3]


def find_due(low: str, base: date) -> date | None:
    if re.search(r"day after tomorrow|நாளை மறுநாள்", low):
        return base + timedelta(days=2)
    if re.search(r"tomorrow|நாளை|naalai|nalai", low):
        return base + timedelta(days=1)
    if re.search(r"\b(today|tonight|this evening|this morning|this afternoon|evening|morning|afternoon)\b|இன்று|indru", low):
        return base
    if "next week" in low:
        return base + timedelta(days=7)
    for i, name in enumerate(WEEKDAYS):
        if re.search(rf"\b{name}\b", low):
            return base + timedelta(days=((i - base.weekday()) % 7) or 7)
    return None


def find_clock(low: str) -> str:
    m = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b", low)
    if m:
        return f"{m.group(1)}{':' + m.group(2) if m.group(2) else ''} {m.group(3).upper()}"
    m = re.search(r"\b(morning|afternoon|evening|night)\b", low)
    return f"in the {m.group(1)}" if m else ""


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


def _name(s: str) -> str | None:
    m = re.search(r"\b([A-Z][a-z]{2,})'s\s+(husband|wife|son|daughter|friend|brother|sister|mother|father|neighbou?r)\b", s)
    if m:
        return f"{m.group(1)}'s {m.group(2)}"
    m = re.search(r"\b([A-Za-z]+)(?:\s+(?:anna|akka|sir|madam|ji))?\s+(?:has\s+)?(?:ordered|reserved|booked|wants?|wanted|"
                  r"asked for|will (?:come|collect|pick)|is coming)\b", s, re.I)
    if m and m.group(1).lower() not in NOT_NAMES:
        return m.group(1).title()
    m = re.search(r"\b(?i:call|phone|inform|remind|message|for|to)\s+(?:back\s+)?([A-Z][a-z]{2,})\b", s)
    if m and m.group(1).lower() not in NOT_NAMES:
        return m.group(1)
    return None


def _parse_item(s: str) -> tuple[str | None, str | None]:
    m = re.search(r"\b(?:ordered|reserved|booked|wants?|wanted|asked for|keep aside|set aside|pre-?ordered?|need(?:s|ed)?|pick(?:ing)? up|collect)\s+"
                  r"(?:for\s+)?(?:some\s+)?(.+)", s, re.I)
    if not m:
        return None, None
    seg = re.sub(r"^(?:the|his|her|their|my|some)\s+", "", m.group(1), flags=re.I)
    seg = re.split(r"(?:\s+(?:and\s+(?=(?:he|she|they|will|is|wants?)\b)|but\b|he\b|she\b|they\b|will\b|is\b|to\b|for\b|on\b|by\b|"
                   r"at\b|tomorrow\b|today\b|tonight\b|day after\b|this\b|next\b|in the\b)|[,.;])", seg, maxsplit=1, flags=re.I)[0].strip()
    n = re.match(rf"(\d+(?:\.\d+)?|{'|'.join(NUMBERS)})\s*({UNIT}\b)?\s*(?:of\s+)?(.*)", seg, re.I)
    if not n:
        return None, seg or None
    num = NUMBERS.get(n.group(1).lower(), n.group(1))
    num = int(num) if isinstance(num, float) and num.is_integer() else num
    qty = f"{num} {n.group(2)}".strip() if n.group(2) else str(num)
    return qty, (n.group(3).strip() or None)


def _base(kind: str, s: str, **kw) -> dict:
    d = {"kind": kind, "title": _cap(s), "detail": "", "customer": None, "item": None, "quantity": None,
         "due_date": None, "priority": "medium", "delayed": False, "status": "pending", "source_text": s}
    d.update(kw)
    return d


def extract(text: str, base: date | None = None) -> list[dict]:
    base = base or date.today()
    out: list[dict] = []
    for s in split_sentences(text):
        low = s.lower()
        due = find_due(low, base)
        due_s = due.isoformat() if due else None
        clock = find_clock(low)
        prio = "high" if URGENT.search(low) else "medium"
        if INSTR.search(low):
            body = re.sub(r"^.*?\b(?:said|told(?: us| me)?|asked(?: us)?|instructed(?: us)?|says|wants)\b\s*(?:that\s+|us to\s+|to\s+)?",
                          "", s, count=1, flags=re.I).strip() or s
            out.append(_base("instruction", body, detail="Instruction from the owner", due_date=due_s, priority=prio, source_text=s))
        elif FOLLOW.search(low):
            out.append(_base("followup", s, customer=_name(s), due_date=due_s, priority=prio, detail=clock))
        elif DELIV.search(low):
            delayed = bool(DELAYED.search(low))
            arrived = bool(ARRIVED.search(low)) and not NEGATE.search(low)
            m = re.search(r"\b([A-Za-z]+)\s+(?:delivery|supply)", s)
            goods = m.group(1).title() if m and m.group(1).lower() not in {"the", "a", "no", "new", "our"} else None
            out.append(_base("delivery", s, item=goods, delayed=delayed, due_date=due_s,
                             status="received" if arrived else "pending", priority="high" if delayed or prio == "high" else "medium",
                             detail=f"Expected {clock}" if clock and not arrived else ""))
        elif COMMIT.search(low):
            prev = next((o for o in reversed(out) if o["kind"] == "commitment"), None)
            if PRONOUN.match(low) and prev and not prev["due_date"] and due_s:
                prev["due_date"] = due_s          # "He will come tomorrow." -> attach to Kumar's order
                prev["detail"] = prev["detail"] or (f"Around {clock}" if clock else "")
                continue
            who = _name(s)
            qty, goods = _parse_item(s)
            what = " ".join(x for x in (qty, goods) if x)
            title = f"{who or 'Customer'} — {what}" if what else f"{who or 'Customer'} — collection expected"
            out.append(_base("commitment", title, customer=who, item=goods, quantity=qty, due_date=due_s, priority=prio,
                             detail=f"Around {clock}" if clock else "", source_text=s))
        elif TASK.search(low):
            out.append(_base("task", s, due_date=due_s, priority=prio, customer=_name(s)))
        else:
            out.append(_base("note", s, status="done", priority="low"))
    return out
