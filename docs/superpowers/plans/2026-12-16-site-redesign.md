# Teacher Zoe Site Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Refresh every page of Teacher Zoe into one polished, responsive, warm design with persistent navigation and new semi-realistic avatars, without changing content or logic.

**Architecture:** Plain HTML/CSS/JS served by Flask from `static/`. A new `js/shell.js` injects the navigation (bottom tab bar < 1024px, right sidebar ≥ 1024px) on student pages. `css/styles.css` is rebuilt around refined design tokens; each page keeps its own markup and every `id` its script uses. UI tests are Node scripts driving installed Edge through `playwright-core`.

**Tech Stack:** HTML, CSS, vanilla JS, Flask (unchanged), Pillow (avatar build), Node + playwright-core (UI tests only).

**Spec:** `docs/superpowers/specs/2026-12-16-site-redesign-design.md`

## Global Constraints

- RTL Hebrew; student copy in feminine form; no content, question or server logic changes.
- Every `id` referenced in `static/js/*.js` stays present with the same role.
- localStorage keys unchanged: `zoe-points-v1`, `zoe-reading-progress-v1`, `zoe-vocab-best-v1`, `zoe-speaking-turns-v1`, `zoe-exam-v2`. One new key: `zoe-last-activity-v1`.
- Breakpoints: mobile-first; tablet ≥ 768px; desktop (sidebar) ≥ 1024px. Test viewports 390×844, 820×1180, 1366×768, 1920×1080.
- Fonts: Fredoka (headings, Hebrew subset) + Rubik (body) from Google Fonts.
- WCAG AA: text contrast ≥ 4.5:1 (large text ≥ 3:1), touch targets ≥ 44×44px, visible `:focus-visible`, `prefers-reduced-motion` honored.
- Avatars: full 1024px WebP q90 plus face crops at native resolution (no upscaling).
- UI tests must stub `POST /api/track` (no test traffic in the parent report) and must never call `/api/speaking/start` or `/api/speaking/reply` (they cost Claude tokens); `/api/tts` is aborted too (no audio in tests).
- Server for tests: `python server.py` on port 5050.

## Review Focus

1. A long Hebrew topic or passage title on a 390px phone: text wraps inside its card, no horizontal scroll. → overflow check on every page in Task 1's harness, run by every task.
2. Fixed bottom bar covering the last content or the mic button on phones (incl. iPhone safe-area). → Task 4 test: last element of `.wrap` is fully above the bar; Task 6 test: mic button fully visible.
3. Existing saved progress on the child's device after the update: stars, points and best scores still show. → Task 5 test seeds the old keys and checks home cards read them.
4. Keyboard-only use: every nav link and card reachable with Tab and has a visible focus ring. → Task 4 test tabs through nav and checks computed outline.
5. Parent reset clears the new `zoe-last-activity-v1` key too. → Task 5 test.

---

### Task 1: UI test harness

**Files:**
- Create: `tests/ui/package.json` (dependency `playwright-core` ^1.66, script `"test": "node run.js"`)
- Create: `tests/ui/run.js`, `tests/ui/helpers.js`, `tests/ui/smoke.test.js`
- Modify: `.gitignore` (add `tests/ui/node_modules/`, `tests/ui/shots/`)

**Interfaces:**
- Produces: `helpers.js` exports `VIEWPORTS` (the 4 sizes, keyed `mobile|tablet|laptop|wide`), `async openPage(browser, name, viewportKey, {seed})` → `{page, errors}` (stubs `/api/track`, aborts `/api/speaking/*` and `/api/tts`, seeds localStorage from `seed` before load, collects console errors and page errors), `async noOverflow(page)` → `{ok, offenders}`, `async shot(page, file)` (saves to `tests/ui/shots/`). `run.js` runs every `*.test.js` (each exports `async function (browser, assert)`), or only the files named in argv, and exits 1 on any failure.

- [ ] **Step 1:** Write `smoke.test.js`: for each of the 6 pages × 4 viewports, `errors.length === 0` and `noOverflow(page).ok === true`; save a screenshot `<page>_<viewport>.png`.
- [ ] **Step 2:** Write `helpers.js` and `run.js` (launch `chromium.launch({channel: 'msedge'})`, `reducedMotion: 'reduce'`, `isMobile/hasTouch` for mobile and tablet).
- [ ] **Step 3:** Run: `cd tests/ui && npm install && npm test`. Expected: PASS on the current site (baseline).
- [ ] **Step 4:** Commit: `test: add Playwright UI harness with smoke and overflow checks`.

### Task 2: New avatars

**Files:**
- Create: `scripts/build_avatars.py`
- Move: `static/img/new/zoe image.jpeg` → `assets-src/avatars/zoe.jpeg`, `static/img/new/daniel image.jpeg` → `assets-src/avatars/student.jpeg`
- Create (generated): `static/img/zoe.webp`, `static/img/zoe-face.webp`, `static/img/student.webp`, `static/img/student-face.webp`
- Delete: `static/img/zoe-avatar.png`, `static/img/daniel-avatar.png`, `static/img/new/`
- Modify: all 5 student pages (`img/zoe-avatar.png` → `img/zoe-face.webp`), `static/js/speaking.js` `avatarHtml()` (zoe → `img/zoe-face.webp`, me → `img/student-face.webp`)
- Test: `tests/ui/avatars.test.js`

**Interfaces:**
- Produces: the 4 WebP paths above. `build_avatars.py` CLI: `python scripts/build_avatars.py` (no args), reads `assets-src/avatars/*.jpeg`.

- [ ] **Step 1:** Write `avatars.test.js`: on index and speaking at `mobile` and `laptop`, every `img` whose `src` contains `zoe` or `student` has `naturalWidth >= 600`; no request to `zoe-avatar.png` or `daniel-avatar.png`.
- [ ] **Step 2:** Run `npm test avatars.test.js`. Expected: FAIL (old PNG still referenced).
- [ ] **Step 3:** Implement `build_avatars.py`: full image saved as WebP q90 at 1024×1024. Face crop: a square of side 640px centred horizontally at x=512, top at y=150 for both sources (faces sit at about y 230–640 in both), saved at 640×640 with no resize. Then move sources, update references, delete the old files.
- [ ] **Step 4:** Run the build, then `npm test avatars.test.js smoke.test.js`. Expected: PASS. Look at both face crops: whole face plus some hair, not cut at the chin.
- [ ] **Step 5:** Commit: `feat: new semi-realistic Zoe and student avatars (WebP, full + face crops)`.

### Task 3: Design tokens and base components

**Files:**
- Modify: `static/css/styles.css` (`:root` tokens, base element styles, `.card`, `.btn*`, `.category-chip`, `.quiz-choice`, `.points-pill`, `.status-line`, focus styles, reduced motion). Section-specific styles stay in place for later tasks.
- Modify: the `<link>` to Google Fonts in all 6 pages → `family=Fredoka:wght@500;600;700&family=Rubik:wght@400;500;600;700`
- Create: `tests/ui/contrast.test.js`

**Interfaces:**
- Produces: CSS custom properties used by later tasks: `--ink`, `--ink-soft`, `--canvas`, `--surface`, `--border`, `--amber`, `--amber-deep`, `--amber-soft`, `--teal`, `--teal-deep`, `--teal-soft`, `--terracotta`, `--terracotta-soft`, `--success`, `--success-soft`, `--danger`, `--danger-soft`, `--focus`, `--radius-sm` (12px), `--radius` (20px), `--radius-lg` (28px), `--space-1…8` (4,8,12,16,24,32,48,64px), `--shadow-sm`, `--shadow`, `--shadow-lift`, `--font-display` (Fredoka), `--font-body` (Rubik), `--nav-h` (68px), `--sidebar-w` (264px). Keep the legacy aliases (`--brown-text`, `--brown-soft`, `--cream`, `--gold`, `--gold-deep`, `--coral`, `--cream-card`) mapped to the new tokens, because inline styles use them.

- [ ] **Step 1:** Write `contrast.test.js`: in the browser, read the computed token values and assert WCAG ratio ≥ 4.5 for `ink/canvas`, `ink/surface`, `ink-soft/canvas`, `ink-soft/surface`, `#fff/teal`, `ink/amber-soft`, `teal-deep/teal-soft`, `danger/danger-soft`, `success/success-soft`, and ≥ 3 for `focus/canvas`.
- [ ] **Step 2:** Run it. Expected: FAIL on `ink-soft` (today #8A7460) and the missing tokens.
- [ ] **Step 3:** Implement the tokens and base components. Clay look: `--radius` cards, a 1.5px `--border`, double soft shadow, buttons min-height 48px with `transform: translateY(1px)` on `:active`, a 3px `--focus` ring with offset on `:focus-visible`. Headings use `--font-display` weight 600.
- [ ] **Step 4:** Run `npm test contrast.test.js smoke.test.js`. Expected: PASS. Review the laptop and mobile screenshots of every page: nothing broken, fonts loaded (Hebrew headings render in Fredoka, not a fallback).
- [ ] **Step 5:** Commit: `style: refined warm design tokens, Fredoka headings, clay base components`.

### Task 4: Shared shell and navigation

**Files:**
- Create: `static/js/shell.js`
- Modify: `static/css/styles.css` (new "Shell" section: `.app`, `.side-nav`, `.tab-bar`, `.page-head`)
- Modify: `index.html`, `speaking.html`, `vocab.html`, `reading.html`, `exam.html`: add `data-page="home|speaking|vocab|reading|exam"` on `<body>`, include `<script src="js/shell.js"></script>` as the first script, remove the `.back-link` pointing to `index.html` (keep `#back-link` in exam and `#back-to-trail` in reading: their scripts use them inside the page), and turn the existing `header.top-bar` into `header.page-head` (title, subtitle with its existing ids, `#points-pill`; the avatar moves into the nav).
- Test: `tests/ui/nav.test.js`

**Interfaces:**
- Produces: `Shell` global with `Shell.recordActivity(page: string)`. It stores `{page, ts}` JSON in `zoe-last-activity-v1` and is called automatically by shell.js for `speaking|vocab|reading|exam`. DOM: `nav.side-nav` (shown ≥ 1024px), `nav.tab-bar` (shown < 1024px). Each contains 5 `a.nav-link[data-nav]` in the order home, speaking, vocab, reading, exam, with labels בית, דיבור, מילים, קריאה, מבדק, and inline SVG icons (Lucide-style: home, mic, book-open, map, clipboard-check). The current page's link has `aria-current="page"`. The sidebar also has Zoe (`img/zoe-face.webp`, 112px circle, "Teacher Zoe" under it) and, at the bottom, `a.parent-link` to `parent.html` ("אזור הורה").
- Layout: shell wraps the existing `.wrap` in `div.app`. ≥ 1024px: a CSS grid with the sidebar on the right and content max-width 1040px. < 1024px: `.wrap` gets `padding-bottom: calc(var(--nav-h) + env(safe-area-inset-bottom) + 16px)`.

- [ ] **Step 1:** Write `nav.test.js`:
  - at mobile and tablet, `.tab-bar` is visible, `.side-nav` is hidden, and there are 5 links;
  - at laptop and wide, the reverse, and `.side-nav` is on the right edge (`rect.right >= innerWidth - 2`);
  - on each page, the link matching `data-page` has `aria-current="page"`;
  - on mobile, after scrolling to the bottom, the last child of `.wrap` ends above the tab bar's top;
  - pressing Tab from the body focuses a nav link whose computed `outline-style` is not `none`;
  - `parent.html` has neither nav.
- [ ] **Step 2:** Run it. Expected: FAIL (no shell).
- [ ] **Step 3:** Implement `shell.js` and the CSS. The tab bar is fixed at the bottom, each item min 48px tall, icon above label, the active item uses `--teal` with a soft pill behind the icon. The sidebar is sticky full height.
- [ ] **Step 4:** Run `npm test nav.test.js smoke.test.js`. Expected: PASS. Review the screenshots at all 4 sizes.
- [ ] **Step 5:** Commit: `feat: persistent navigation (tab bar on phones/tablets, sidebar on desktop)`.

### Task 5: Home page

**Files:**
- Modify: `static/index.html` (markup and inline script), `static/js/progress.js`, `static/css/styles.css` ("Home" section; remove the unused `.hub*` and `.exam-banner*` rules)
- Test: `tests/ui/home.test.js`

**Interfaces:**
- Consumes: `zoe-last-activity-v1` (Task 4), the token set (Task 3).
- Produces: `ZoeProgress.getVocabPlayedCount(): number` (categories with best > 0), `ZoeProgress.getExamDoneCount(): number` (practice sets in `zoe-exam-v2.sets` with `best > 0`), and `resetAll()` also removing `zoe-last-activity-v1`.
- Markup:
  - `section.home-hero`: `img/zoe.webp` with greeting "שלום! אני Teacher Zoe" and "המורה שלך לתרגול אנגלית".
  - `a.continue-card#continue-card`: "להמשיך מאיפה שעצרת" plus the activity name. It links to the last activity's page, or `speaking.html` when there is none.
  - `div.activity-grid` with 4 `a.activity-card[data-activity]` in this order: speaking, vocab, reading, exam. Each has an illustration (`img/icons/speaking_illustration.png`, `vocab_illustration.png`, `reading_illustration.png`, and `📝` in a tinted circle for exam), a title, a one-line description (keep today's lines), and a progress line: speaking "N שיחות", vocab "N נושאים שוחקו", reading "N תחנות הושלמו", exam "N מתוך 30 תרגולים".
  - Grid: 1 column < 768px, 2 columns ≥ 768px.
  - Keep `#points-pill` in the page head.

- [ ] **Step 1:** Write `home.test.js`:
  - with seed `{zoe-points-v1: "40", zoe-reading-progress-v1: {"p1":{"stars":3}}, zoe-vocab-best-v1: {"food":5}, zoe-speaking-turns-v1: "7", zoe-exam-v2: {"sets":{"0:1":{"best":6,"stars":2}}}}`, the cards show 7, 1, 1 and 1, and the pill shows 40;
  - with seed `zoe-last-activity-v1 = {"page":"reading","ts":1}`, `#continue-card` href ends with `reading.html`;
  - with no seed, it ends with `speaking.html`;
  - at laptop, the 4 cards form 2 columns (two distinct `rect.left` values);
  - after `ZoeProgress.resetAll()`, `zoe-last-activity-v1` is null.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3:** Implement the progress helpers, then the markup and CSS. On laptop, the hero shows Zoe at about 220px beside the greeting. On mobile, she shows at about 120px above it.
- [ ] **Step 4:** Run `npm test home.test.js nav.test.js smoke.test.js`. Expected: PASS. Review the screenshots.
- [ ] **Step 5:** Commit: `feat: home dashboard with continue card and per-activity progress`.

### Task 6: Speaking page

**Files:**
- Modify: `static/speaking.html`, `static/js/speaking.js` (chip markup only), `static/css/styles.css` ("Speaking" section)
- Test: `tests/ui/speaking.test.js`

**Interfaces:**
- Consumes: the `.topic-card` style (defined here, reused by Task 7).
- Produces: `.topic-grid` / `.topic-card` classes. A topic card is a `button` with the emoji in a 44px tinted circle and the Hebrew name. Grid: 2 columns < 768px, 3 columns at ≥ 768px, 4 columns ≥ 1280px.
- Layout ≥ 1024px: `div.speaking-layout` is a 2-column grid. One column is `aside.zoe-panel` (`img/zoe.webp` at 100% width up to 320px, rounded `--radius-lg`, plus a "Zoe מדברת…" indicator `#zoe-speaking-ind`, shown while `ZoeTTS` is speaking: toggle a class on `document.body` from the existing speak calls). The other column holds the picker and chat cards. < 1024px: no panel. `#chat-log` scrolls inside the card, and `.speaking-stage` with `#mic-btn` is `position: sticky` at `bottom: calc(var(--nav-h) + env(safe-area-inset-bottom) + 8px)`.

- [ ] **Step 1:** Write `speaking.test.js`. Uses the real `GET /api/vocab` for topics and never sends a chat request: force `#chat-card` visible and `#picker-card` hidden through `page.evaluate`. Then:
  - at mobile, `#mic-btn` is fully inside the viewport and above the tab bar;
  - at laptop, `.zoe-panel` is visible and beside the chat (no vertical overlap);
  - topic cards are ≥ 44px tall;
  - the grid has 2 columns at mobile and 3 at tablet.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3:** Implement. Keep the chip `click` behavior in `speaking.js`; only the class and inner markup change.
- [ ] **Step 4:** Run `npm test speaking.test.js nav.test.js smoke.test.js`. Expected: PASS. Review the screenshots.
- [ ] **Step 5:** Commit: `feat: speaking page with Zoe panel on desktop and sticky mic on phones`.

### Task 7: Vocabulary page

**Files:**
- Modify: `static/vocab.html`, `static/js/vocab.js` (chip markup only), `static/css/styles.css` ("Vocab" section)
- Test: `tests/ui/vocab.test.js`

**Interfaces:**
- Consumes: `.topic-grid` / `.topic-card` (Task 6).
- `.mode-toggle` becomes a segmented control (2 buttons, 48px tall).
- `.flashcard` is centred, max-width 560px, min-height 280px.
- `.quiz-choices` is 1 column < 768px and 2 columns ≥ 768px; each `.quiz-choice` is at least 56px tall.

- [ ] **Step 1:** Write `vocab.test.js` (uses the real `/api/vocab` endpoints, no stub):
  - at mobile, pick the first topic; the flashcard is visible, and `#next-btn` changes `#progress-label`;
  - switch to the game; at tablet, the choices form 2 columns;
  - clicking a choice adds `correct` or `wrong`;
  - no overflow.
- [ ] **Step 2:** Run it. Expected: FAIL on the topic-card and column checks.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `npm test vocab.test.js smoke.test.js`. Expected: PASS. Review the screenshots.
- [ ] **Step 5:** Commit: `feat: vocabulary page with topic cards, larger flashcard, 2-column game`.

### Task 8: Reading page

**Files:**
- Modify: `static/reading.html`, `static/css/styles.css` ("Reading" section)
- Test: `tests/ui/reading.test.js`

**Interfaces:**
- `.trail` gets a max-width of 760px, centred. Station labels never truncate words: `overflow-wrap: anywhere` is off and `hyphens: none`.
- `#passage-view` and `#quiz-view` have a max-width of 720px. `.passage-text` is 1.2rem with line-height 1.8, `direction: ltr`, and `text-align: left`.
- The passage title row wraps on mobile, so the title and the "🔊 הקראה" button stack.

- [ ] **Step 1:** Write `reading.test.js`:
  - the first station is clickable and opens `#passage-view`;
  - at laptop, the passage view is ≤ 720px wide;
  - at mobile, `#speak-passage-btn` is fully visible and ≥ 44px tall;
  - `#start-quiz-btn` opens the quiz;
  - no overflow.
- [ ] **Step 2:** Run it. Expected: FAIL on the width or button checks.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `npm test reading.test.js smoke.test.js`. Expected: PASS. Review the screenshots.
- [ ] **Step 5:** Commit: `feat: reading page readable widths and mobile-friendly passage header`.

### Task 9: Exam page

**Files:**
- Modify: `static/exam.html`, `static/css/styles.css` ("Exam" section; `exam.js` markup classes unchanged unless a test needs one)
- Test: `tests/ui/exam.test.js`

**Interfaces:**
- `.exam-units`: 1 column < 768px, 2 columns ≥ 768px, 3 columns ≥ 1280px.
- `#lesson-view` and `#quiz-view` have a max-width of 760px.
- The practice-set buttons inside a unit wrap into a grid of at least 5 per row ≥ 768px, and 3 per row on mobile, each at least 48px tall.

- [ ] **Step 1:** Write `exam.test.js`:
  - at wide, the unit cards form 3 columns;
  - at tablet, 2;
  - at mobile, 1;
  - opening the first lesson shows `#lesson-view`, and `#back-link` returns to the map;
  - starting practice 1 and answering one question shows `#quiz-feedback`;
  - no overflow.
- [ ] **Step 2:** Run it. Expected: FAIL on the columns.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `npm test exam.test.js smoke.test.js`. Expected: PASS. Review the screenshots.
- [ ] **Step 5:** Commit: `feat: exam page responsive unit grid and readable lesson width`.

### Task 10: Parent page

**Files:**
- Modify: `static/parent.html`, `static/css/styles.css` ("Parent" section)
- Test: `tests/ui/parent.test.js`

**Interfaces:**
- The page head has the title "אזור הורה" and a link "‹ חזרה לאתר" to `index.html`.
- `#report-summary` is a grid: 2 columns < 768px, 4 columns ≥ 768px.
- `#visits-by-day` renders as a full-width table with zebra rows.
- The reset card is visually separated (`--danger-soft` background), and both danger buttons are full width, at least 48px tall.

- [ ] **Step 1:** Write `parent.test.js`:
  - at laptop, the 4 stat tiles share one row;
  - at mobile, 2 per row;
  - the back link goes to `index.html`;
  - no nav;
  - no overflow.

  Stub `/api/parent/report` with fixed numbers so the test does not depend on the real database.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `npm test parent.test.js smoke.test.js`. Expected: PASS. Review the screenshots.
- [ ] **Step 5:** Commit: `feat: cleaner parent report page`.

### Task 11: Final verification and cleanup

**Files:**
- Modify: `README.md` (one short "UI tests" section: how to run `tests/ui`)
- Delete: CSS rules no longer referenced by any page or script (check each selector with a grep across `static/`)

- [ ] **Step 1:** Run the full suite: `cd tests/ui && npm test`. Expected: all PASS.
- [ ] **Step 2:** Review all 24 smoke screenshots by eye for alignment, clipping, consistent spacing and the RTL order.
- [ ] **Step 3:** Remove the dead CSS, re-run the full suite, and expect PASS.
- [ ] **Step 4:** Commit: `chore: remove dead styles, document UI tests`.
