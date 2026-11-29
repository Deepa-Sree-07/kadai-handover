"""SQLite persistence (stdlib only). The DB path is read at call time so tests can redirect it."""
import os
import sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS handovers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  worker TEXT NOT NULL DEFAULT '',
  shift TEXT NOT NULL,
  transcript TEXT NOT NULL,
  summary TEXT NOT NULL DEFAULT '',
  input_method TEXT NOT NULL DEFAULT 'text',
  extraction_mode TEXT NOT NULL DEFAULT 'demo',
  is_demo INTEGER NOT NULL DEFAULT 0,
  handover_date TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  handover_id INTEGER NOT NULL REFERENCES handovers(id) ON DELETE CASCADE,
  kind TEXT NOT NULL,
  title TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  customer TEXT,
  item TEXT,
  quantity TEXT,
  due_date TEXT,
  priority TEXT NOT NULL DEFAULT 'medium',
  status TEXT NOT NULL DEFAULT 'pending',
  delayed INTEGER NOT NULL DEFAULT 0,
  source_text TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  completed_at TEXT
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_items_handover ON items(handover_id);
CREATE INDEX IF NOT EXISTS idx_items_status ON items(status);
"""


def db_path() -> str:
    default = os.path.join(os.path.dirname(__file__), "..", "..", "data", "kadai.db")
    return os.path.abspath(os.getenv("DATABASE_PATH", default))


@contextmanager
def conn():
    path = db_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    try:
        yield c
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()


def init() -> None:
    with conn() as c:
        c.executescript(SCHEMA)


def get_setting(key: str, default: str = "") -> str:
    with conn() as c:
        row = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with conn() as c:
        c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))
