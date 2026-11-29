import os

SPEC = "Kumar ordered two oil tins. He will come tomorrow. Milk delivery hasn't arrived. Owner said keep new rice bags in the back."


def test_health_and_status(client):
    assert client.get("/api/health").json()["status"] == "ok"
    s = client.get("/api/status").json()
    assert s["ai_mode"] is False and "Demo" in s["mode_label"]


def test_demo_data_loaded_and_dashboard(client):
    d = client.get("/api/dashboard").json()
    assert d["shop_name"] == "Anbu Stores"
    assert d["counts"]["commitments"] == 1 and d["counts"]["deliveries_delayed"] == 1
    assert d["counts"]["overdue"] == 1            # yesterday's unpaid tea bill
    assert d["latest_handover"]["worker"] == "Priya"
    assert len(d["carried_forward"]) >= 2          # unfinished items from the older shift


def test_extract_endpoint_and_privacy_flag(client):
    r = client.post("/api/extract", json={"text": SPEC}).json()
    assert r["mode"] == "demo" and {i["kind"] for i in r["items"]} >= {"commitment", "delivery", "instruction"}
    assert client.post("/api/extract", json={"text": "customer OTP is 123456"}).json()["privacy_warning"] is True


def test_create_handover_generates_tasks_and_persists(client):
    h = client.post("/api/handovers", json={"worker": "Ravi", "shift": "Evening", "transcript": SPEC + " Call Anand tomorrow."}).json()
    assert h["id"] and len(h["items"]) == 4
    assert client.get(f"/api/handovers/{h['id']}").json()["worker"] == "Ravi"
    assert any("Anand" in t["title"] for t in client.get("/api/tasks?view=pending").json())


def test_edited_items_are_saved_as_given(client):
    items = [{"kind": "task", "title": "Lock the back door", "priority": "high"}]
    h = client.post("/api/handovers", json={"shift": "Evening", "transcript": "x", "items": items, "extraction_mode": "reviewed"}).json()
    assert h["items"][0]["title"] == "Lock the back door" and h["extraction_mode"] == "reviewed"


def test_complete_task_and_carry_forward(client):
    pending = client.get("/api/tasks?view=pending").json()
    task = next(t for t in pending if t["kind"] == "task" and t["overdue"])
    done = client.patch(f"/api/tasks/{task['id']}", json={"status": "done"}).json()
    assert done["completed"] and done["status"] == "done"
    assert task["id"] not in [t["id"] for t in client.get("/api/tasks?view=pending").json()]
    assert task["id"] in [t["id"] for t in client.get("/api/tasks?view=completed").json()]
    client.patch(f"/api/tasks/{task['id']}", json={"status": "pending"})          # can be reopened
    assert task["id"] in [t["id"] for t in client.get("/api/tasks?view=overdue").json()]
    # a new handover must NOT remove still-open items from earlier shifts
    before = len(client.get("/api/tasks?view=pending").json())
    client.post("/api/handovers", json={"shift": "Evening", "transcript": "Cleaned the floor."})
    assert len(client.get("/api/tasks?view=pending").json()) == before
    assert len(client.get("/api/handovers").json()) == 3                           # history never deleted


def test_commitments_and_deliveries_status_rules(client):
    c = client.get("/api/commitments").json()[0]
    assert c["customer"] == "Kumar" and c["due_label"] == "Tomorrow"
    assert client.patch(f"/api/commitments/{c['id']}", json={"status": "collected"}).json()["completed"]
    assert client.patch(f"/api/commitments/{c['id']}", json={"status": "received"}).status_code == 400
    d = next(i for i in client.get("/api/deliveries").json() if i["delayed"])
    assert client.patch(f"/api/deliveries/{d['id']}", json={"status": "received"}).json()["status"] == "received"
    assert client.patch(f"/api/deliveries/{c['id']}", json={"status": "received"}).status_code == 404
    assert client.patch("/api/tasks/99999", json={"status": "done"}).status_code == 404


def test_memory_answers_from_records(client):
    ask = lambda q: client.post("/api/ask", json={"question": q}).json()["answer"]
    assert "Kumar" in ask("Did Kumar reserve anything?") and "oil" in ask("Did anyone reserve oil yesterday?")
    assert "delayed" in ask("Is the milk delivery still pending?")
    assert "rice bags" in ask("What did the owner tell us?")
    assert "Priya" in ask("What happened in the previous shift?")
    assert "Murugan" in ask("What happened yesterday?")
    assert "need attention" in ask("What should I do now?")
    assert "Selvi" in ask("What tasks are incomplete?")


def test_memory_never_invents(client):
    nf = "I couldn't find that information in the shop's saved handovers."
    for q in ["Did Ravi reserve anything?", "Is the cigarette delivery pending?", "What is the WiFi password?", "Who won the cricket match?"]:
        assert client.post("/api/ask", json={"question": q}).json()["answer"] == nf, q


def test_history_search_and_reset(client):
    assert len(client.get("/api/handovers?q=Kumar").json()) == 1
    assert len(client.get("/api/handovers?q=Murugan").json()) == 1
    assert client.get("/api/handovers?q=zzzz").json() == []
    client.post("/api/handovers", json={"shift": "Evening", "transcript": "Some note here."})
    assert client.post("/api/demo/reset").json()["ok"]
    hs = client.get("/api/handovers").json()
    assert len(hs) == 2 and all(h["is_demo"] for h in hs)


def test_validation_and_settings(client):
    assert client.post("/api/handovers", json={"shift": "Night", "transcript": "x"}).status_code == 422
    assert client.post("/api/handovers", json={"shift": "Morning", "transcript": ""}).status_code == 422
    assert client.get("/api/handovers/9999").status_code == 404
    assert client.get("/api/tasks?view=bogus").status_code == 400
    assert client.put("/api/settings", json={"shop_name": "Lakshmi Tea", "language": "ta"}).json()["shop_name"] == "Lakshmi Tea"
    assert client.get("/api/dashboard").json()["shop_name"] == "Lakshmi Tea"


def test_data_survives_restart(client):
    client.post("/api/handovers", json={"shift": "Evening", "transcript": "Zebra crossing note."})
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as again:                  # simulates a restart against the same DB file
        assert len(again.get("/api/handovers?q=Zebra").json()) == 1
        assert len(again.get("/api/handovers").json()) == 3


def test_ai_failure_falls_back_to_rules(client, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "openai"); monkeypatch.setenv("AI_API_KEY", "fake"); monkeypatch.setenv("AI_BASE_URL", "http://127.0.0.1:9")
    r = client.post("/api/extract", json={"text": SPEC}).json()
    assert r["mode"] == "demo-fallback" and len(r["items"]) >= 3
    assert "Kumar" in client.post("/api/ask", json={"question": "Did Kumar reserve anything?"}).json()["answer"]


def _ask(client, q):
    return client.post("/api/ask", json={"question": q}).json()["answer"]


def test_questions_about_newly_saved_handover(client):
    """Regression: things the worker adds and saves must be answerable (items, notes and raw text)."""
    nf = "I couldn't find that information in the shop's saved handovers."
    client.post("/api/handovers", json={"worker": "Ravi", "shift": "Evening", "transcript":
        "Ramesh wants 3 kg sugar on Friday. The freezer is making a loud noise. Pay the electricity bill tomorrow. "
        "Gas cylinder delivery came at 4 PM. Selvi's husband will pick up the medicines. Call Anand about the mixie."})
    assert "sugar" in _ask(client, "Does Ramesh want anything?")
    assert "freezer" in _ask(client, "What is wrong with the freezer?")                # a general note
    assert "electricity" in _ask(client, "Which bill should I pay?")
    assert "electricity" in _ask(client, "What do I need to do tomorrow?")
    assert "Gas cylinder" in _ask(client, "Did the gas cylinder arrive?")
    assert "Anand" in _ask(client, "Who should I call?")
    assert "Ravi" in _ask(client, "What happened in the last shift?")
    assert "Kumar" in _ask(client, "Who is coming tomorrow?")
    assert "rice bags" in _ask(client, "What did the owner say?")
    assert "Selvi" in _ask(client, "medicines")                                        # raw-text fallback
    assert _ask(client, "Is the gas cylinder delivery still pending?").startswith("I found this")  # honest status
    assert _ask(client, "Did Suresh ask for anything?") == nf
    assert _ask(client, "hello") == nf
