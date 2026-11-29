"""KadaiHandover REST API (FastAPI). Also serves the built React app when present."""
import os
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db, memory, seed, services

Kind = Literal["commitment", "task", "delivery", "instruction", "followup", "note"]
Status = Literal["pending", "done", "collected", "received", "resolved"]


class ItemIn(BaseModel):
    kind: Kind
    title: str = Field(min_length=1, max_length=200)
    detail: str = Field("", max_length=400)
    customer: str | None = Field(None, max_length=80)
    item: str | None = Field(None, max_length=120)
    quantity: str | None = Field(None, max_length=40)
    due_date: date | None = None
    priority: Literal["low", "medium", "high"] = "medium"
    status: Status = "pending"
    delayed: bool = False
    source_text: str = Field("", max_length=400)


class ExtractIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


class HandoverIn(BaseModel):
    worker: str = Field("", max_length=60)
    shift: Literal["Morning", "Afternoon", "Evening"]
    transcript: str = Field(min_length=1, max_length=4000)
    input_method: Literal["voice", "text"] = "text"
    extraction_mode: str = Field("reviewed", max_length=20)
    items: list[ItemIn] | None = Field(None, max_length=40)


class StatusIn(BaseModel):
    status: Status


class AskIn(BaseModel):
    question: str = Field(min_length=1, max_length=300)


class SettingsIn(BaseModel):
    shop_name: str | None = Field(None, min_length=1, max_length=60)
    language: Literal["en", "ta"] | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    seed.seed()          # creates the DB and loads Anbu Stores on first launch only
    yield


app = FastAPI(title="KadaiHandover API", version="1.0.0", lifespan=lifespan)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "KadaiHandover"}


@app.get("/api/status")
def status():
    return services.status_info()


@app.get("/api/dashboard")
def dashboard():
    return services.dashboard()


@app.post("/api/extract")
def extract(body: ExtractIn):
    items, mode = services.extract_text(body.text)
    return {"items": items, "mode": mode, "summary": services.summarise(items),
            "privacy_warning": bool(services.SENSITIVE.search(body.text))}


@app.post("/api/handovers", status_code=201)
def create_handover(body: HandoverIn):
    items = [i.model_dump() for i in body.items] if body.items is not None else None
    return services.create_handover(body.worker, body.shift, body.transcript, body.input_method, items, body.extraction_mode)


@app.get("/api/handovers")
def handovers(q: str = Query("", max_length=100)):
    return services.list_handovers(q)


@app.get("/api/handovers/{hid}")
def handover(hid: int):
    h = services.get_handover(hid)
    if not h:
        raise HTTPException(404, "Handover not found")
    return h


@app.post("/api/ask")
def ask(body: AskIn):
    return memory.answer(body.question)


def _items(kind: str | None, view: str):
    if view not in ("all", "pending", "today", "overdue", "completed"):
        raise HTTPException(400, "Invalid view")
    return services.list_items(kind, view)


def _patch(item_id: int, body: StatusIn, kinds=None):
    try:
        return services.update_status(item_id, body.status, kinds)
    except LookupError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/tasks")
def tasks(view: str = "all", kind: Kind | None = None):
    return _items(kind, view)


@app.patch("/api/tasks/{item_id}")
def patch_task(item_id: int, body: StatusIn):
    return _patch(item_id, body)


@app.get("/api/commitments")
def commitments(view: str = "all"):
    return _items("commitment", view)


@app.patch("/api/commitments/{item_id}")
def patch_commitment(item_id: int, body: StatusIn):
    return _patch(item_id, body, ("commitment",))


@app.get("/api/deliveries")
def deliveries(view: str = "all"):
    return _items("delivery", view)


@app.patch("/api/deliveries/{item_id}")
def patch_delivery(item_id: int, body: StatusIn):
    return _patch(item_id, body, ("delivery",))


@app.post("/api/demo/reset")
def reset_demo():
    seed.seed(reset=True)
    return {"ok": True, "message": "Demo data restored"}


@app.put("/api/settings")
def update_settings(body: SettingsIn):
    if body.shop_name:
        db.set_setting("shop_name", body.shop_name.strip())
    if body.language:
        db.set_setting("language", body.language)
    return services.status_info()


DIST = Path(os.getenv("FRONTEND_DIST", Path(__file__).resolve().parents[2] / "frontend" / "dist"))
if (DIST / "index.html").is_file():
    if (DIST / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, "Not found")
        f = (DIST / path).resolve()
        if path and f.is_file() and DIST.resolve() in f.parents:
            return FileResponse(f)
        return FileResponse(DIST / "index.html")
