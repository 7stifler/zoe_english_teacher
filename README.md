# Teacher Zoe — English Practice

Personal English-practice site (speaking, vocabulary, reading) built for a
10-year-old, with an AI mentor ("Teacher Zoe") powered by Claude.

## Run locally

```bash
pip install -r requirements.txt
cp .env.example .env   # then edit .env and paste your real ANTHROPIC_API_KEY
python server.py
```

Open http://localhost:5050 in **Chrome** (the speaking module needs
Chrome's speech recognition support).

## UI tests

Browser tests for every page at phone, tablet, laptop and wide-screen sizes
(layout, overflow, navigation, contrast, keyboard access). They drive the
installed Microsoft Edge through `playwright-core`, so no browser download is
needed.

```bash
python server.py            # in one terminal (port 5050)
cd tests/ui
npm install                 # first time only
npm test                    # all tests
npm test vocab.test.js      # one file
```

Screenshots land in `tests/ui/shots/` (git-ignored). The tests stub
`/api/track` and `/api/parent/report` reads where needed, so they never add
rows to the parent report, and they never call the Claude chat endpoints or
text-to-speech.

Avatars: the source images live in `assets-src/avatars/`; rebuild the WebP
files in `static/img/` with `python scripts/build_avatars.py`.

## Deploy to Render

1. Push this folder to a GitHub repo (see commands below).
2. On [render.com](https://render.com), **New → Blueprint**, connect the repo.
   Render reads `render.yaml` automatically.
3. When prompted, paste your `ANTHROPIC_API_KEY` as an environment variable
   (Render asks for it because `render.yaml` marks it `sync: false` — it's
   never stored in the repo).
   Also add `SITE_PASSWORD`: with it set, the site shows a login page first
   (one login per device, kept for 180 days). Leave it empty and the site is
   open to anyone who has the link — and every chat with Zoe is billed to your
   API key.
4. Deploy. Render gives you a public URL (e.g. `teacher-zoe.onrender.com`)
   reachable from any device.

**Free tier note:** the free plan spins the server down after ~15 minutes of
no traffic, so the first request after a break takes ~30-50s to wake up.
Upgrade to a paid instance later if that delay bothers her.

### First-time GitHub push

```bash
cd teacher_zoe
git init
git add .
git commit -m "Teacher Zoe - initial version"
git branch -M main
git remote add origin <your-empty-github-repo-url>
git push -u origin main
```

## Project structure

- `server.py` — Flask backend: proxies Claude calls (keeps the API key
  server-side) and generates Teacher Zoe's voice via edge-tts.
- `data/vocab.json`, `data/reading.json` — content, easy to extend.
- `static/` — the frontend (no build step, plain HTML/CSS/JS).
- `audio_cache/` — generated voice clips, gitignored, safe to delete anytime.
