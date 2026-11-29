import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


@pytest.fixture()
def client(monkeypatch):
    from fastapi.testclient import TestClient
    monkeypatch.setenv("DATABASE_PATH", os.path.join(tempfile.mkdtemp(), "t.db"))
    monkeypatch.delenv("AI_API_KEY", raising=False)
    from app.main import app
    with TestClient(app) as c:      # triggers lifespan -> seeds Anbu Stores
        yield c
