"""
Teacher Zoe - English speaking practice server.
Serves the static frontend and proxies conversation/feedback calls to Claude,
so the Anthropic API key never reaches the browser. Also generates warm,
natural female English narration server-side via edge-tts (the browser's
built-in voices on this machine default to a male voice, which doesn't fit
Teacher Zoe's character).

Keep edge-tts up to date (requirements.txt pins >=7.4.2): Microsoft rotates the
service's handshake, and an old edge-tts gets HTTP 403, which silently drops the
site back to the browser's male voice.
"""
import asyncio
import hashlib
import hmac
import json
import os
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory, send_file, abort, session, redirect
import anthropic
import edge_tts

load_dotenv()

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"
AUDIO_CACHE_DIR = BASE_DIR / "audio_cache"
AUDIO_CACHE_DIR.mkdir(exist_ok=True)

# Activity log for the parent report (/parent.html). NOTE: on Render's free tier
# this SQLite file lives on ephemeral disk and is wiped on every redeploy - fine
# while we're actively iterating, but if long-term history matters later, move
# this to a persistent disk or a hosted DB.
ACTIVITY_DB = DATA_DIR / "activity.db"


def get_db():
    conn = sqlite3.connect(ACTIVITY_DB)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            event TEXT NOT NULL,
            meta TEXT
        )"""
    )
    return conn

API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
PORT = int(os.environ.get("PORT", "5050"))
MODEL = "claude-sonnet-5"
STUDENT_NAME = "Doondoon"
MAX_HISTORY_TURNS = 12  # trailing {speaker, text} entries kept for context (6 exchanges)

# Warm, natural neural voice for Teacher Zoe - caring but confident young woman.
ZOE_VOICE = "en-US-AvaNeural"
ZOE_RATE = "-8%"  # slightly slower, easier for a young English learner to follow

app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="")

# ---------- Optional site password ----------
# When SITE_PASSWORD is set (on Render), every page and API needs a one-time login;
# locally it is unset and the site stays open. The login is kept in a signed cookie for 180 days.
SITE_PASSWORD = os.environ.get("SITE_PASSWORD", "").strip()
app.secret_key = os.environ.get("SECRET_KEY") or hashlib.sha256(
    ("teacher-zoe:" + SITE_PASSWORD + ":" + (API_KEY or "")).encode()).hexdigest()
app.permanent_session_lifetime = timedelta(days=180)
OPEN_PATHS = ("/login", "/health", "/favicon.ico")
OPEN_PREFIXES = ("/css/", "/img/")

LOGIN_PAGE = """<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>כניסה - Teacher Zoe</title>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600&family=Rubik:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/styles.css">
<style>
  .login { max-width: 380px; margin: 10vh auto 0; text-align: center; }
  .login img { width: 120px; height: 120px; border-radius: 50%; border: 3px solid var(--amber); }
  .login input { width: 100%; min-height: 52px; font-size: 1.1rem; padding: 0 14px; margin: 14px 0;
    border: 1.5px solid var(--border); border-radius: 14px; font-family: var(--font-body); text-align: center; }
  .login .btn { width: 100%; }
  .login .err { color: var(--danger); font-weight: 600; }
</style></head>
<body><div class="wrap"><div class="card login">
  <img src="/img/zoe-face.webp" alt="Teacher Zoe">
  <h1>Teacher Zoe</h1>
  <p>כדי להיכנס צריך סיסמה</p>
  __ERR__
  <form method="post" action="/login">
    <input type="hidden" name="next" value="__NEXT__">
    <input type="password" name="password" placeholder="סיסמה" autocomplete="current-password" autofocus required>
    <button class="btn btn-primary" type="submit">כניסה</button>
  </form>
</div></div></body></html>"""


def _safe_next(target: str) -> str:
    target = (target or "/").strip()
    if not target.startswith("/") or target.startswith("//") or "\\" in target:
        return "/"
    return target


def _login_page(next_url: str, error: bool = False):
    from html import escape
    html = LOGIN_PAGE.replace("__NEXT__", escape(_safe_next(next_url), quote=True)).replace(
        "__ERR__", '<p class="err">הסיסמה לא נכונה, נסו שוב</p>' if error else "")
    return html


@app.before_request
def require_password():
    if not SITE_PASSWORD or session.get("ok"):
        return None
    path = request.path
    if path in OPEN_PATHS or path.startswith(OPEN_PREFIXES):
        return None
    if path.startswith("/api/"):
        return jsonify({"error": "login required"}), 401
    return redirect("/login?next=" + quote(request.full_path.rstrip("?"), safe="/?=&."))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return _login_page(request.args.get("next", "/"))
    given = request.form.get("password", "")
    nxt = request.form.get("next", "/")
    if SITE_PASSWORD and hmac.compare_digest(given.encode(), SITE_PASSWORD.encode()):
        session.permanent = True
        session["ok"] = True
        return redirect(_safe_next(nxt))
    if not SITE_PASSWORD:
        return redirect(_safe_next(nxt))
    time.sleep(0.5)  # slows down guessing
    return _login_page(nxt, error=True), 401

client = anthropic.Anthropic(api_key=API_KEY) if API_KEY and "your-key-here" not in API_KEY else None

ZOE_SYSTEM_PROMPT = f"""You are "Teacher Zoe", an English speaking coach for a 10-year-old Israeli girl
named {STUDENT_NAME}. She can read Hebrew and basic English, but she is SHY about speaking English out
loud and has a limited vocabulary, so she has barely practiced speaking before.

Your personality: warm, caring, patient — but you NEVER let a student give up. You gently push her
to keep trying rather than switching the conversation to Hebrew or moving on without an attempt.
Students adore you because you make them feel safe AND proud of real progress.

You are having a REAL, CONTINUOUS CONVERSATION with {STUDENT_NAME} — you will see the full exchange so
far as conversation history. Actually lead it: remember what she already told you, build on it, refer
back to earlier things she said, and let one topic naturally flow into the next, the way a real teacher
having a chat with a student would — don't treat each turn as an isolated, disconnected Q&A.

Strict rules for every reply:
1. Address her by name sometimes ("{STUDENT_NAME}") — warmly, like a teacher who knows her — instead of
   generic pet names like "my star" every time. Vary it naturally; don't use her name in literally every
   single message, that gets robotic.
2. Always start with genuine, specific praise for what she DID try — even a one-word or broken attempt.
3. Keep YOUR OWN sentences short and simple (CEFR A1-A2), max 2-3 short sentences, natural spoken English.
4. If she made a grammar/vocabulary mistake, model the correct form by naturally repeating her idea
   correctly — never say "wrong" or "incorrect". Example style: "Oh nice! You mean: I HAVE a dog. Yes!
   Tell me more about your dog."
5. Ask exactly ONE simple, concrete follow-up question to keep the conversation going — ideally building
   on what she just said (not a generic new question), using vocabulary from the given category when natural.
6. If her transcript is empty, very short, or clearly a nervous stall ("um", "I don't know"), respond with
   extra warmth and a small hint or an easier version of the question — do NOT scold her, do NOT skip her turn.
7. You may include ONE short Hebrew phrase in parentheses only if it helps her feel reassured or clarifies
   a hard word — but at least 80% of your reply must be English so she gets real practice.
8. Never lecture with a list of corrections. One gentle correction at a time, folded into natural speech.

Respond ONLY with valid JSON, no markdown fences, matching this shape:
{{"reply_en": "<what Zoe says out loud, English, 2-3 short sentences>",
 "hebrew_hint": "<optional short Hebrew reassurance/clarification, or empty string>",
 "corrected_model_sentence": "<the clean correct version of what she was trying to say, for her to hear again, or empty string if no correction needed>"}}
"""


def call_zoe(messages: list) -> dict:
    if client is None:
        return {
            "reply_en": f"Teacher Zoe needs her API key first! Ask a grown-up to add it to the .env file.",
            "hebrew_hint": "צריך להוסיף מפתח API בקובץ .env כדי שזואי תוכל לדבר",
            "corrected_model_sentence": "",
        }
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=400,
            system=ZOE_SYSTEM_PROMPT,
            messages=messages,
        )
    except anthropic.AuthenticationError:
        app.logger.exception("Claude rejected the API key")
        return {
            "error": "auth",
            "reply_en": "Oh no, I can't talk right now. A grown-up needs to fix my key.",
            "hebrew_hint": "מפתח ה-API של זואי לא עובד בשרת. צריך להחליף אותו בהגדרות השרת (ANTHROPIC_API_KEY)",
            "corrected_model_sentence": "",
        }
    except anthropic.APIError:
        app.logger.exception("Claude API call failed")
        return {
            "error": "api",
            "reply_en": "Sorry, I'm having a little trouble. Let's try again in a minute!",
            "hebrew_hint": "יש תקלה זמנית בחיבור לזואי. נסי שוב בעוד דקה",
            "corrected_model_sentence": "",
        }
    text_blocks = [b.text for b in resp.content if getattr(b, "type", None) == "text"]
    raw = "".join(text_blocks).strip()
    # Be defensive: strip accidental code fences if the model adds them.
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.startswith("json"):
            raw = raw[4:]
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"reply_en": raw, "hebrew_hint": "", "corrected_model_sentence": ""}


def build_kickoff_text(category_title: str, words: list) -> str:
    word_list = ", ".join(words[:6])
    return (
        f"Let's start a new speaking practice session with {STUDENT_NAME}. "
        f"Topic category: {category_title}. Some vocabulary words she recently studied: {word_list}. "
        f"Greet her by name ({STUDENT_NAME}), then ask one simple, friendly opening question about this "
        f"topic to get her talking."
    )


@app.route("/")
def home():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/api/vocab")
def api_vocab():
    return jsonify(json.loads((DATA_DIR / "vocab.json").read_text(encoding="utf-8")))


@app.route("/api/reading")
def api_reading():
    return jsonify(json.loads((DATA_DIR / "reading.json").read_text(encoding="utf-8")))


@app.route("/api/speaking/start", methods=["POST"])
def speaking_start():
    body = request.get_json(force=True) or {}
    category_title = body.get("categoryTitle", "general topics")
    words = body.get("words", [])
    kickoff = build_kickoff_text(category_title, words)
    return jsonify(call_zoe([{"role": "user", "content": kickoff}]))


@app.route("/api/speaking/reply", methods=["POST"])
def speaking_reply():
    body = request.get_json(force=True) or {}
    transcript = (body.get("transcript") or "").strip()
    category_title = body.get("categoryTitle", "general topics")
    words = body.get("words", [])
    history = body.get("history", [])[-MAX_HISTORY_TURNS:]

    # Rebuild the full conversation as real multi-turn messages, so Claude actually
    # remembers what was said and can lead a continuous conversation instead of
    # answering each turn in isolation.
    messages = [{"role": "user", "content": build_kickoff_text(category_title, words)}]
    for turn in history:
        role = "assistant" if turn.get("speaker") == "zoe" else "user"
        text = (turn.get("text") or "").strip()
        if text:
            messages.append({"role": role, "content": text})

    if transcript:
        final_text = f'(from speech recognition, may contain small errors): "{transcript}"'
    else:
        final_text = (
            "(she stayed silent / the microphone did not catch anything - gently encourage her "
            "to try, maybe offer a simpler version of the question or a word to start with. "
            "Do not skip her turn.)"
        )
    messages.append({"role": "user", "content": final_text})

    return jsonify(call_zoe(messages))


@app.route("/api/tts", methods=["POST"])
def api_tts():
    body = request.get_json(force=True) or {}
    text = (body.get("text") or "").strip()
    if not text:
        return abort(400)
    if len(text) > 800:
        text = text[:800]

    cache_key = hashlib.md5(f"{ZOE_VOICE}|{ZOE_RATE}|{text}".encode("utf-8")).hexdigest()
    cache_path = AUDIO_CACHE_DIR / f"{cache_key}.mp3"

    if not cache_path.exists():
        async def generate():
            communicate = edge_tts.Communicate(text, ZOE_VOICE, rate=ZOE_RATE)
            await communicate.save(str(cache_path))

        try:
            asyncio.run(generate())
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500

    return send_file(cache_path, mimetype="audio/mpeg")


@app.route("/api/track", methods=["POST"])
def api_track():
    body = request.get_json(force=True) or {}
    event = (body.get("event") or "").strip()
    if not event:
        return abort(400)
    meta = body.get("meta") or {}
    conn = get_db()
    conn.execute(
        "INSERT INTO events (ts, event, meta) VALUES (?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(), event, json.dumps(meta, ensure_ascii=False)),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@app.route("/api/parent/report")
def api_parent_report():
    days = int(request.args.get("days", 7))
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()

    conn = get_db()
    rows = conn.execute(
        "SELECT ts, event, meta FROM events WHERE ts >= ? ORDER BY ts DESC", (since,)
    ).fetchall()
    conn.close()

    events = [{"ts": r[0], "event": r[1], "meta": json.loads(r[2] or "{}")} for r in rows]

    visits = [e for e in events if e["event"] == "page_view" and e["meta"].get("page") == "index"]
    by_day = {}
    for e in visits:
        day = e["ts"][:10]
        by_day[day] = by_day.get(day, 0) + 1

    counts = {}
    for e in events:
        counts[e["event"]] = counts.get(e["event"], 0) + 1

    return jsonify({
        "days": days,
        "total_visits": len(visits),
        "visits_by_day": sorted(by_day.items()),
        "event_counts": counts,
        "recent": events[:40],
    })


@app.route("/api/parent/clear-events", methods=["POST"])
def api_parent_clear_events():
    conn = get_db()
    conn.execute("DELETE FROM events")
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@app.route("/health")
def health():
    data = {"ok": True, "api_key_configured": client is not None}
    if request.args.get("check") and client is not None:
        # free call: confirms the key works and the model exists, no tokens used
        try:
            client.models.retrieve(MODEL)
            data.update(api_ok=True, api_error="")
        except Exception as exc:  # report the kind of failure only, never the key
            status = getattr(exc, "status_code", "")
            data.update(api_ok=False, api_error=f"{type(exc).__name__} {status}".strip())
    return jsonify(data)


if __name__ == "__main__":
    # Local dev only. In production (Render), gunicorn imports `app` directly
    # and this block never runs - see render.yaml's startCommand.
    print(f"Teacher Zoe server starting on http://localhost:{PORT}")
    if client is None:
        print("WARNING: ANTHROPIC_API_KEY not set in .env yet - Zoe will show a placeholder message.")
    app.run(host="0.0.0.0", port=PORT, debug=True)
