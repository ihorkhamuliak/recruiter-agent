import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.update(WEB_PASSWORD="test-password-123456", API_KEY="test-api-key-1234567890",  # gitleaks:allow (fake)
                  SESSION_SECRET="test-session-secret-123456", COOKIE_SECURE="0")

from fastapi.testclient import TestClient  # noqa: E402

from app import main  # noqa: E402
from app.guard import Budget, RateLimit  # noqa: E402

API = {"Authorization": "Bearer test-api-key-1234567890"}


class StubModel:
    def __init__(self, text="Stub answer.", stop_reason="end_turn"):
        self.calls, self.text, self.stop_reason = [], text, stop_reason

    def __call__(self, messages):
        self.calls.append(messages)
        usage = SimpleNamespace(input_tokens=3000, output_tokens=200,
                                cache_creation_input_tokens=0, cache_read_input_tokens=0)
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.text)],
                               stop_reason=self.stop_reason, usage=usage)


@pytest.fixture
def stub(monkeypatch, tmp_path):
    model = StubModel()
    monkeypatch.setattr(main, "call_model", model)
    monkeypatch.setattr(main, "limiter", RateLimit(per_minute=15, per_day=150, global_per_day=600))
    monkeypatch.setattr(main, "login_limiter", RateLimit(per_minute=5, per_day=50, global_per_day=500))
    monkeypatch.setattr(main, "budget", Budget(tmp_path / "spend.json", daily_usd=0.50, total_usd=2.50))
    return model


@pytest.fixture(scope="session")
def _app_client():
    with TestClient(main.app) as c:  # MCP session manager may start only once per process
        yield c


@pytest.fixture
def client(stub, _app_client):
    _app_client.cookies.clear()
    yield _app_client
