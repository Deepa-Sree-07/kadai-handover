from datetime import date

from app.extractor import extract

BASE = date(2026, 11, 29)  # a Sunday
TEXT = ("Kumar ordered two oil tins. He will come tomorrow. Milk delivery hasn't arrived. "
        "Owner said keep the new rice bags in the back. Call Selvi about her pending order. Bread delivery is expected in the evening.")


def by_kind(items, kind):
    return [i for i in items if i["kind"] == kind]


def test_spec_example_commitment_with_pronoun_merge():
    items = extract(TEXT, BASE)
    c = by_kind(items, "commitment")
    assert len(c) == 1                       # "He will come tomorrow" merges into Kumar's order
    assert c[0]["customer"] == "Kumar" and c[0]["quantity"] == "2" and c[0]["item"] == "oil tins"
    assert c[0]["due_date"] == "2026-11-30"


def test_delivery_delay_and_expected():
    d = by_kind(extract(TEXT, BASE), "delivery")
    milk = next(i for i in d if i["item"] == "Milk")
    assert milk["delayed"] and milk["status"] == "pending" and milk["priority"] == "high"
    bread = next(i for i in d if i["item"] == "Bread")
    assert not bread["delayed"] and "evening" in bread["detail"]


def test_instruction_followup_and_received():
    items = extract(TEXT + " Sugar stock came, five bags received.", BASE)
    assert by_kind(items, "instruction")[0]["title"].lower().startswith("keep the new rice bags")
    assert by_kind(items, "followup")[0]["customer"] == "Selvi"
    assert next(i for i in by_kind(items, "delivery") if "Sugar" in i["title"])["status"] == "received"


def test_task_with_due_today_and_note():
    items = extract("Pay the tea powder bill today. The shop was busy.", BASE)
    assert items[0]["kind"] == "task" and items[0]["due_date"] == "2026-11-29"
    assert items[1]["kind"] == "note" and items[1]["status"] == "done"


def test_weekday_quantity_units_and_lowercase_speech():
    items = extract("ramesh reserved 2 kg sugar and will collect on friday", BASE)
    assert items[0]["customer"] == "Ramesh" and items[0]["quantity"] == "2 kg" and items[0]["item"] == "sugar"
    assert items[0]["due_date"] == "2026-12-04"


def test_tamil_keywords():
    items = extract("பால் டெலிவரி வரவில்லை. முதலாளி சொன்னார் அரிசி பின்னால் வைக்க", BASE)
    assert items[0]["kind"] == "delivery" and items[0]["delayed"]
    assert items[1]["kind"] == "instruction"
