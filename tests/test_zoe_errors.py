"""When Claude can't be reached, the chat gets a clear message (not a 500), and /health?check=1 says why."""
import importlib
import sys
from pathlib import Path

import anthropic
import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _err(cls, status):
    req = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    return cls("boom", response=httpx.Response(status, request=req), body=None)


class FailingClient:
    def __init__(self, exc):
        self.exc = exc
        outer = self

        class _M:
            def create(self, **kw):
                raise outer.exc

            def retrieve(self, *a, **kw):
                raise outer.exc

        self.messages = _M()
        self.models = _M()


def load(monkeypatch, exc):
    monkeypatch.delenv("SITE_PASSWORD", raising=False)
    import server
    importlib.reload(server)
    monkeypatch.setattr(server, "client", FailingClient(exc))
    return server.app.test_client()


def test_bad_key_gives_friendly_reply_not_500(monkeypatch):
    c = load(monkeypatch, _err(anthropic.AuthenticationError, 401))
    r = c.post("/api/speaking/start", json={"categoryTitle": "Feelings", "words": ["happy"]})
    assert r.status_code == 200
    data = r.get_json()
    assert data["error"] == "auth"
    assert data["reply_en"] and data["hebrew_hint"]


def test_other_api_error_gives_friendly_reply(monkeypatch):
    c = load(monkeypatch, _err(anthropic.InternalServerError, 529))
    r = c.post("/api/speaking/reply", json={"transcript": "hi", "history": []})
    assert r.status_code == 200
    assert r.get_json()["error"] == "api"


def test_health_check_reports_auth_problem(monkeypatch):
    c = load(monkeypatch, _err(anthropic.AuthenticationError, 401))
    data = c.get("/health?check=1").get_json()
    assert data["api_ok"] is False
    assert "AuthenticationError" in data["api_error"]
    assert "sk-ant" not in str(data)


def test_plain_health_does_not_call_api(monkeypatch):
    c = load(monkeypatch, _err(anthropic.AuthenticationError, 401))
    data = c.get("/health").get_json()
    assert data["ok"] is True and "api_ok" not in data
