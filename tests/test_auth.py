"""Site password gate: active only when SITE_PASSWORD is set (on Render), off locally."""
import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def make_client(monkeypatch, password):
    if password is None:
        monkeypatch.delenv("SITE_PASSWORD", raising=False)
    else:
        monkeypatch.setenv("SITE_PASSWORD", password)
    import server
    importlib.reload(server)
    server.app.config["TESTING"] = True
    return server.app.test_client()


def test_no_password_set_site_is_open(monkeypatch):
    c = make_client(monkeypatch, None)
    assert c.get("/index.html").status_code == 200
    assert c.get("/api/vocab").status_code == 200


def test_page_redirects_to_login(monkeypatch):
    c = make_client(monkeypatch, "zoe123")
    r = c.get("/vocab.html")
    assert r.status_code == 302
    assert "/login?next=/vocab.html" in r.headers["Location"]


def test_api_is_401_without_login(monkeypatch):
    c = make_client(monkeypatch, "zoe123")
    assert c.get("/api/vocab").status_code == 401
    assert c.post("/api/speaking/start", json={}).status_code == 401
    assert c.post("/api/tts", json={"text": "hi"}).status_code == 401


def test_health_and_login_page_stay_open(monkeypatch):
    c = make_client(monkeypatch, "zoe123")
    assert c.get("/health").status_code == 200
    r = c.get("/login")
    assert r.status_code == 200
    assert "סיסמה" in r.get_data(as_text=True)


def test_wrong_password_rejected(monkeypatch):
    c = make_client(monkeypatch, "zoe123")
    r = c.post("/login", data={"password": "nope", "next": "/"})
    assert r.status_code == 401
    assert c.get("/api/vocab").status_code == 401


def test_right_password_unlocks_and_returns_to_next(monkeypatch):
    c = make_client(monkeypatch, "zoe123")
    r = c.post("/login", data={"password": "zoe123", "next": "/reading.html"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/reading.html")
    assert c.get("/api/vocab").status_code == 200
    assert c.get("/vocab.html").status_code == 200


@pytest.mark.parametrize("bad", ["https://evil.example", "//evil.example", "javascript:alert(1)"])
def test_next_cannot_leave_the_site(monkeypatch, bad):
    c = make_client(monkeypatch, "zoe123")
    r = c.post("/login", data={"password": "zoe123", "next": bad})
    assert r.headers["Location"].endswith("/")
    assert "evil" not in r.headers["Location"]
