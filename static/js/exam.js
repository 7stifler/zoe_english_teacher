/**
 * Assessment prep track: a map of the 6 parts from the teacher's study
 * guide, a short lesson per part (with Zoe reading every example aloud),
 * practice rounds, a "my mistakes" review and a full mock exam.
 * Progress lives in localStorage (same device), like the rest of the site.
 */
(() => {
  const STORE_KEY = "zoe-exam-v2"; // { sets: {"unit:k": {best, stars}}, mocks: {k: {best}}, mistakes: [ids] }
  const MISTAKES_MAX = 12;
  const POINTS_PER_CORRECT = 10;

  const units = EXAM_DATA.units;
  const itemById = {};
  const unitOfItem = {};
  units.forEach((u) => u.practices.concat(u.mocks).forEach((set) =>
    set.forEach((it) => { itemById[it.id] = it; unitOfItem[it.id] = u; })));

  const $ = (id) => document.getElementById(id);
  const mapView = $("map-view");
  const lessonView = $("lesson-view");
  const quizView = $("quiz-view");
  const finishView = $("finish-view");
  const quizBody = $("quiz-body");
  const feedbackEl = $("quiz-feedback");
  const checkBtn = $("check-btn");
  const nextBtn = $("next-btn");
  const pointsPill = $("points-pill");

  // ---------- storage ----------
  function load() {
    try {
      const s = JSON.parse(localStorage.getItem(STORE_KEY) || "{}");
      return { sets: s.sets || {}, mocks: s.mocks || {}, mistakes: s.mistakes || [] };
    } catch (e) {
      return { sets: {}, mocks: {}, mistakes: [] };
    }
  }
  function save(state) {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { /* ignore */ }
  }
  function addMistake(id) {
    const s = load();
    if (!s.mistakes.includes(id)) s.mistakes.push(id);
    save(s);
  }
  function clearMistake(id) {
    const s = load();
    s.mistakes = s.mistakes.filter((x) => x !== id);
    save(s);
  }

  // ---------- helpers ----------
  function shuffle(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }
  const hasHebrew = (t) => /[֐-׿]/.test(t);
  const stars = (pct) => (pct >= 90 ? 3 : pct >= 70 ? 2 : pct > 0 ? 1 : 0);
  const starStr = (n) => "★".repeat(n) + "☆".repeat(3 - n);

  // Arrows in the Hebrew explanations mean "leads to" and read right-to-left.
  // Each side of an arrow is laid out as its own isolated block, so mixing
  // Hebrew and English never flips the order.
  function arrowize(html) {
    return html.split("<br>").map((line) => {
      if (!line.includes("←")) return line;
      let bullet = "";
      if (line.startsWith("• ")) { bullet = "• "; line = line.slice(2); }
      return bullet + line.split("←")
        .map((seg) => `<span class="seg" dir="auto">${seg.trim()}</span>`)
        .join('<span class="arr">←</span>');
    }).join("<br>");
  }

  // Wrap English runs inside Hebrew text so their punctuation stays put.
  function ltrWrap(text) {
    if (!hasHebrew(text)) return text;
    return text.replace(/[A-Za-z][A-Za-z0-9' ,.?!+=\/-]*[A-Za-z0-9.?!]/g, (m) => `<span dir="ltr">${m}</span>`);
  }
  // Same idea for rendered HTML: every English run inside Hebrew text becomes
  // its own left-to-right island (skips anything already marked dir="ltr").
  const LATIN_RUN = /[A-Za-z][A-Za-z0-9' ,.?!+=\/-]*[A-Za-z0-9.?!]|[A-Za-z]/g;
  function isolateLatin(root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) {
      const n = walker.currentNode;
      const el = n.parentElement;
      if (!el || el.closest('[dir="ltr"], table, button, .speak-btn, script')) continue;
      if (/[A-Za-z]/.test(n.nodeValue)) nodes.push(n);
    }
    nodes.forEach((n) => {
      const frag = document.createDocumentFragment();
      let last = 0;
      n.nodeValue.replace(LATIN_RUN, (m, off) => {
        if (off > last) frag.appendChild(document.createTextNode(n.nodeValue.slice(last, off)));
        const sp = document.createElement("span");
        sp.dir = "ltr";
        sp.textContent = m;
        frag.appendChild(sp);
        last = off + m.length;
      });
      if (last < n.nodeValue.length) frag.appendChild(document.createTextNode(n.nodeValue.slice(last)));
      n.replaceWith(frag);
    });
  }

  const explain = (t) => (t.includes("←") ? arrowize(t) : ltrWrap(t));

  function sayFor(item) {
    if (item.say) return item.say;
    if (item.type === "order") return item.answer;
    const clean = (t) => t.replace(/\s*\([^)]*[֐-׿][^)]*\)/g, "").trim();
    if (item.prompt.includes("___")) return clean(item.prompt.replace("___", item.answer));
    if (hasHebrew(item.answer)) return "";
    if (item.prompt.startsWith("Which")) return item.answer;
    return `${item.prompt} ${item.answer}`;
  }

  function speakBtn(text, label = "🔊") {
    return `<button class="speak-btn" data-say="${text.replace(/"/g, "&quot;")}" title="הקשיבי">${label}</button>`;
  }
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-say]");
    if (b) ZoeTTS.speak(b.dataset.say);
  });

  function renderScene(obj, ref, pos) {
    const refHtml = ref === "table"
      ? `<div class="sc-table"><i class="leg l"></i><i class="leg r"></i></div>`
      : `<div class="sc-box"></div>`;
    return `<div class="scene" dir="ltr"><div class="sc-floor"></div>${refHtml}<span class="sc-obj sc-${ref}-${pos}">${obj}</span></div>`;
  }

  function updatePoints() {
    pointsPill.textContent = `⭐ ${ZoeProgress.getPoints()}`;
  }

  function show(view) {
    [mapView, lessonView, quizView, finishView].forEach((v) => (v.style.display = v === view ? "block" : "none"));
    window.scrollTo({ top: 0, behavior: "smooth" });
    ZoeTTS.stop();
  }

  $("back-link").addEventListener("click", (e) => {
    if (mapView.style.display !== "block") {
      e.preventDefault();
      showMap();
    }
  });

  // ---------- map ----------
  function setResult(s, u, k) { return s.sets[`${u.id}:${k}`]; }

  function showMap() {
    const s = load();
    const totalSets = units.length * units[0].practices.length;
    const doneSets = Object.keys(s.sets).length;
    const mocksDone = Object.keys(s.mocks).length;
    $("exam-overall").innerHTML = `
      <div class="exam-overall-row">
        <div>🎯 <b>${doneSets}</b> מתוך ${totalSets} תרגולים</div>
        <div>📝 <b>${mocksDone}</b> מתוך ${units[0].mocks.length} מבחני דמה</div>
      </div>
      <div class="exam-progress-bar"><i style="width:${(doneSets / totalSets) * 100}%"></i></div>
      <p class="exam-tip">💡 הדרך הכי טובה: בכל נושא קודם לקרוא את השיעור, אחר כך לעשות את התרגולים לפי הסדר, ובסוף מבחני דמה.</p>`;

    $("exam-units").innerHTML = units.map((u) => {
      const done = u.practices.filter((_, k) => setResult(s, u, k)).length;
      const chips = u.practices.map((_, k) => {
        const r = setResult(s, u, k);
        return `<button class="set-chip ${r ? "done" : ""}" data-unit="${u.id}" data-set="${k}" title="${r ? "הציון הכי טוב: " + r.best + "%" : ""}">
          <span>תרגול ${k + 1}</span><small dir="ltr">${r ? starStr(r.stars) : "☆☆☆"}</small></button>`;
      }).join("");
      return `
        <div class="exam-unit card ${done === u.practices.length ? "done" : ""}">
          <div class="exam-unit-head">
            <span class="exam-unit-num">${u.num}</span>
            <span class="exam-unit-icon">${u.icon}</span>
            <div class="exam-unit-titles">
              <div class="exam-unit-he">${u.title_he}</div>
              <div class="exam-unit-en" dir="ltr">PART ${u.num} · ${u.title_en}</div>
            </div>
            <span class="exam-unit-count">${done}/${u.practices.length}</span>
          </div>
          <button class="btn btn-secondary lesson-btn" data-lesson="${u.id}">📖 שיעור: הסבר ודוגמאות</button>
          <div class="set-chips">${chips}</div>
        </div>`;
    }).join("");

    $("exam-mocks").innerHTML = units[0].mocks.map((_, k) => {
      const r = s.mocks[k];
      return `<button class="mock-card ${r ? "done" : ""}" data-mock="${k}">
        <span class="mock-num">📝 מבחן דמה ${k + 1}</span>
        <small>${mockLength()} שאלות מכל הנושאים</small>
        <b>${r ? "הכי טוב: " + r.best + "%" : "עוד לא"}</b>
      </button>`;
    }).join("");

    const mb = $("mistakes-btn");
    mb.textContent = s.mistakes.length ? `🔁 תרגול הטעויות שלי (${s.mistakes.length})` : "🔁 אין טעויות לתרגל 🎉";
    mb.disabled = !s.mistakes.length;
    $("sub-title").textContent = "לומדות כל נושא, ואז מתרגלות";
    updatePoints();
    show(mapView);
  }

  const mockLength = () => units.reduce((n, u) => n + u.mocks[0].length, 0);

  $("exam-units").addEventListener("click", (e) => {
    const l = e.target.closest("[data-lesson]");
    const p = e.target.closest("[data-set]");
    if (l) showLesson(units.find((u) => u.id === l.dataset.lesson));
    if (p) startPractice(units.find((u) => u.id === p.dataset.unit), +p.dataset.set);
  });
  $("exam-mocks").addEventListener("click", (e) => {
    const m = e.target.closest("[data-mock]");
    if (m) startMock(+m.dataset.mock);
  });
  function startMistakes() {
    const ids = load().mistakes.filter((id) => itemById[id]);
    if (!ids.length) return showMap();
    startQuiz(shuffle(ids).slice(0, MISTAKES_MAX).map((id) => itemById[id]), { mode: "mistakes", title: "תרגול טעויות" });
  }
  function startMock(k) {
    // keep the parts in order (like a real test), shuffle within each part
    const items = [];
    units.forEach((u) => items.push(...shuffle(u.mocks[k])));
    startQuiz(items, { mode: "mock", mock: k, title: `מבחן דמה ${k + 1}` });
  }
  $("mistakes-btn").addEventListener("click", startMistakes);

  // ---------- lesson ----------
  function renderBlock(b) {
    let h = `<div class="card lesson-block">`;
    if (b.h) h += `<h3 class="lesson-h">${b.h}</h3>`;
    if (b.html) h += `<div class="lesson-rule">${b.html}</div>`;
    if (b.table) {
      h += `<div class="table-wrap"><table class="lesson-table" dir="ltr">
        <thead><tr>${b.table.head.map((x) => `<th>${x}</th>`).join("")}</tr></thead>
        <tbody>${b.table.rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td dir="auto">${c}</td>`)).join("")}</tr>`).join("")}</tbody>
      </table></div>`;
    }
    if (b.steps) {
      h += `<ol class="lesson-steps">${b.steps.map((s) => `<li>${s}</li>`).join("")}</ol>`;
    }
    if (b.pairs) {
      h += `<p class="lesson-note">לחצי על המילים ושימי לב להבדל בצליל:</p><div class="pair-grid">
        ${b.pairs.map(([x, y]) => `
          <div class="pair">
            <button class="pair-word short" data-say="${x}">${x}<small>קצרה</small></button>
            <button class="pair-word long" data-say="${y}">${y}<small>ארוכה</small></button>
          </div>`).join("")}</div>`;
    }
    if (b.preps) {
      h += `<div class="prep-grid">
        ${b.preps.map((p) => {
          const ref = p.pos === "in" || p.pos === "front" ? "box" : "table";
          return `<div class="prep-card" data-say="The cat is ${p.en} the ${ref}.">
            ${renderScene("🐱", ref, p.pos)}
            <div class="prep-en" dir="ltr">${p.en}</div>
            <div class="prep-he">${p.he}</div>
          </div>`;
        }).join("")}</div>`;
    }
    if (b.vocab) {
      h += `<div class="vocab-chips">
        ${b.vocab.map((v) => `<button class="vocab-chip" data-say="${v.en}"><span>${v.emoji}</span><b dir="ltr">${v.en}</b><small>${v.he}</small></button>`).join("")}
      </div>`;
    }
    if (b.examples) {
      h += b.examples.map((ex) => `
        <div class="example-row">
          ${speakBtn(ex.en)}
          <div><div class="example-en" dir="ltr">${ex.en}</div><div class="example-he">${ltrWrap(ex.he)}</div></div>
        </div>`).join("");
    }
    if (b.mistakes) {
      h += b.mistakes.map(([wrong, right, note]) => `
        <div class="mistake-row">
          <div class="mistake-wrong" dir="auto">❌ ${ltrWrap(wrong)}</div>
          <div class="mistake-right" dir="auto">✅ ${ltrWrap(right)}</div>
          <div class="mistake-note">${explain(note)}</div>
        </div>`).join("");
    }
    if (b.tip) h += `<div class="lesson-tip">💡 ${b.tip}</div>`;
    return h + `</div>`;
  }

  function showLesson(u) {
    let html = `
      <div class="card lesson-head">
        <div class="exam-unit-en" dir="ltr">PART ${u.num} · ${u.title_en}</div>
        <h2>${u.icon} ${u.title_he}</h2>
        <p class="lesson-note" style="margin:0">לחצי על 🔊 כדי לשמוע את Zoe מקריאה כל דוגמה.</p>
      </div>`;
    html += u.lesson.map(renderBlock).join("");
    html += `<div class="lesson-actions">
      <button class="btn btn-primary" id="lesson-practice-btn">🎯 לתרגול ${nextSet(u) + 1}</button>
      <button class="btn btn-secondary" id="lesson-back-btn">חזרה לכל הנושאים</button>
    </div>`;

    lessonView.innerHTML = html;
    lessonView.querySelectorAll(".lesson-rule, .lesson-steps, .lesson-tip, .example-he, .mistake-note, .lesson-note").forEach(isolateLatin);
    $("lesson-practice-btn").onclick = () => startPractice(u, nextSet(u));
    $("lesson-back-btn").onclick = showMap;
    $("sub-title").textContent = `חלק ${u.num}: שיעור`;
    show(lessonView);
    Track.send("exam_lesson_open", { unit: u.title_he });
  }

  // first practice set not done yet (or the first one if all are done)
  function nextSet(u) {
    const s = load();
    const k = u.practices.findIndex((_, i) => !setResult(s, u, i));
    return k === -1 ? 0 : k;
  }

  // ---------- quiz ----------
  let quiz = null;

  function startPractice(u, k) {
    startQuiz(shuffle(u.practices[k]), { mode: "unit", unit: u, set: k, title: `${u.title_he} · תרגול ${k + 1}` });
  }

  function startQuiz(items, opts) {
    quiz = { items, idx: 0, correct: 0, streak: 0, results: [], ...opts };
    $("sub-title").textContent = opts.mode === "unit" ? `חלק ${opts.unit.num}: תרגול ${opts.set + 1} מתוך ${opts.unit.practices.length}` : opts.title;
    show(quizView);
    renderItem();
  }

  function renderItem() {
    const item = quiz.items[quiz.idx];
    quiz.answered = false;
    quiz.placed = [];
    $("quiz-progress").textContent = `שאלה ${quiz.idx + 1} מתוך ${quiz.items.length}`;
    $("quiz-bar").style.width = `${(quiz.idx / quiz.items.length) * 100}%`;
    $("streak-badge").textContent = `🔥 ${quiz.streak}`;
    feedbackEl.style.display = "none";
    nextBtn.style.display = "none";
    checkBtn.style.display = "none";

    const unitTag = quiz.mode !== "unit" ? `<div class="q-unit-tag">${unitOfItem[item.id].icon} ${unitOfItem[item.id].title_he}</div>` : "";
    let html = unitTag;

    if (item.type === "listen") {
      html += `<div class="q-he">הקשיבי ובחרי את המילה ששמעת:</div>
        <div class="q-listen">${speakBtn(item.say, "🔊 הקשיבי")}</div>`;
    } else if (item.type === "scene") {
      html += `<div class="q-he">הסתכלי על התמונה ובחרי:</div>
        ${renderScene(item.obj, item.ref, item.pos)}
        <div class="quiz-prompt q-prompt">${item.prompt} ${speakBtn(item.prompt)}</div>`;
    } else if (item.type === "order") {
      html += `<div class="q-he">${ltrWrap(item.he || "סדרי את המילים:")}</div>
        <div class="order-answer" id="order-answer" dir="ltr"></div>
        <div class="order-bank" id="order-bank" dir="ltr"></div>`;
    } else {
      if (item.he) html += `<div class="q-he">${ltrWrap(item.he)}</div>`;
      const hasBlank = item.prompt.includes("___");
      const promptHtml = hasBlank
        ? item.prompt.replace("___", `<span class="blank" id="blank">____</span>`)
        : item.prompt;
      const canSpeak = !hasBlank && !hasHebrew(item.prompt);
      html += `<div class="quiz-prompt q-prompt" dir="ltr">${promptHtml} ${canSpeak ? speakBtn(item.prompt) : ""}</div>`;
    }

    if (item.type !== "order") {
      const opts = item.fixed ? item.options : shuffle(item.options);
      html += `<div class="quiz-choices">${opts.map((o) =>
        `<button class="quiz-choice exam-choice" dir="auto" data-opt="${o.replace(/"/g, "&quot;")}">${o}</button>`).join("")}</div>`;
    }

    quizBody.innerHTML = html;

    if (item.type === "order") {
      setupOrder(item);
    } else {
      quizBody.querySelectorAll("[data-opt]").forEach((b) => (b.onclick = () => answerChoice(item, b)));
    }
    if (item.type === "listen") setTimeout(() => ZoeTTS.speak(item.say), 250);
  }

  // ---- order (word tiles) ----
  function splitAnswer(answer) {
    const m = answer.match(/^(.*?)([.?!])$/);
    const body = m ? m[1] : answer;
    return { words: body.split(" "), punct: m ? m[2] : "" };
  }

  function setupOrder(item) {
    const { words, punct } = splitAnswer(item.answer);
    quiz.orderWords = words;
    quiz.orderPunct = punct;
    quiz.bank = shuffle(words.concat(item.distractors || []).map((w, i) => ({ w, k: i })));
    // avoid handing over the answer already in order
    if (quiz.bank.map((t) => t.w).join(" ") === words.join(" ")) quiz.bank.reverse();
    drawOrder();
    checkBtn.style.display = "inline-flex";
  }

  function drawOrder() {
    const ans = $("order-answer");
    const bank = $("order-bank");
    ans.innerHTML = quiz.placed.length
      ? quiz.placed.map((t, i) => `<button class="tile placed" data-i="${i}">${t.w}</button>`).join("") + `<span class="order-punct">${quiz.orderPunct}</span>`
      : `<span class="order-placeholder">לחצי על המילים לפי הסדר</span>`;
    bank.innerHTML = quiz.bank.map((t, i) =>
      `<button class="tile ${t.used ? "used" : ""}" data-b="${i}" ${t.used ? "disabled" : ""}>${t.w}</button>`).join("");
    if (quiz.answered) return;
    ans.querySelectorAll("[data-i]").forEach((b) => (b.onclick = () => {
      const t = quiz.placed.splice(+b.dataset.i, 1)[0];
      t.used = false;
      drawOrder();
    }));
    bank.querySelectorAll("[data-b]").forEach((b) => (b.onclick = () => {
      const t = quiz.bank[+b.dataset.b];
      t.used = true;
      quiz.placed.push(t);
      drawOrder();
    }));
  }

  checkBtn.onclick = () => {
    const item = quiz.items[quiz.idx];
    if (quiz.answered || item.type !== "order") return;
    if (!quiz.placed.length) return;
    const ok = quiz.placed.map((t) => t.w).join(" ") === quiz.orderWords.join(" ");
    quiz.answered = true;
    checkBtn.style.display = "none";
    $("order-answer").classList.add(ok ? "correct" : "wrong");
    drawOrder();
    finishItem(item, ok);
  };

  // ---- choice / listen / scene ----
  function answerChoice(item, btn) {
    if (quiz.answered) return;
    quiz.answered = true;
    const ok = btn.dataset.opt === item.answer;
    quizBody.querySelectorAll("[data-opt]").forEach((b) => {
      b.disabled = true;
      if (b.dataset.opt === item.answer) b.classList.add("correct");
    });
    if (!ok) btn.classList.add("wrong");
    const blank = $("blank");
    if (blank) {
      blank.textContent = item.answer;
      blank.classList.add("filled");
    }
    finishItem(item, ok);
  }

  const PRAISE = ["כל הכבוד! 🎉", "מעולה! ⭐", "נכון מאוד! 👏", "יופי! 💪", "בדיוק! 🌟"];

  function finishItem(item, ok) {
    quiz.results.push({ id: item.id, ok });
    if (ok) {
      quiz.correct++;
      quiz.streak++;
      ZoeProgress.addPoints(POINTS_PER_CORRECT);
      clearMistake(item.id);
      updatePoints();
    } else {
      quiz.streak = 0;
      addMistake(item.id);
    }
    $("streak-badge").textContent = `🔥 ${quiz.streak}`;

    const say = sayFor(item);
    feedbackEl.className = `exam-feedback ${ok ? "ok" : "bad"}`;
    feedbackEl.innerHTML = `
      <div class="fb-title">${ok ? PRAISE[Math.floor(Math.random() * PRAISE.length)] : "כמעט! התשובה הנכונה:"}</div>
      ${ok ? "" : `<div class="fb-answer" dir="auto">${item.answer}</div>`}
      <div class="fb-why">${explain(item.why)}</div>
      ${say ? `<div class="fb-say" dir="ltr">${speakBtn(say)} ${say}</div>` : ""}`;
    feedbackEl.querySelectorAll(".fb-why, .fb-title").forEach(isolateLatin);
    feedbackEl.style.display = "block";
    nextBtn.style.display = "inline-flex";
    nextBtn.textContent = quiz.idx + 1 < quiz.items.length ? "הבא ›" : "לתוצאות 🏁";
    nextBtn.focus({ preventScroll: true });
    if (say) ZoeTTS.speak(say);
  }

  nextBtn.onclick = () => {
    ZoeTTS.stop();
    quiz.idx++;
    if (quiz.idx < quiz.items.length) renderItem();
    else finishQuiz();
  };

  // ---------- finish ----------
  function finishQuiz() {
    const total = quiz.items.length;
    const pct = Math.round((quiz.correct / total) * 100);
    const st = stars(pct);
    const s = load();
    let extra = "";

    if (quiz.mode === "unit") {
      const key = `${quiz.unit.id}:${quiz.set}`;
      const prev = s.sets[key];
      if (!prev || pct > prev.best) s.sets[key] = { best: pct, stars: st };
      save(s);
    } else if (quiz.mode === "mock") {
      const prev = s.mocks[quiz.mock];
      if (!prev || pct > prev.best) s.mocks[quiz.mock] = { best: pct };
      save(s);
      // per-part breakdown, so she knows what to go back to
      const per = {};
      quiz.results.forEach((r) => {
        const u = unitOfItem[r.id];
        per[u.id] = per[u.id] || { u, ok: 0, n: 0 };
        per[u.id].n++;
        if (r.ok) per[u.id].ok++;
      });
      const rows = Object.values(per).map((p) =>
        `<tr class="${p.ok === p.n ? "good" : p.ok / p.n < 0.6 ? "weak" : ""}"><td>${p.u.icon} ${p.u.title_he}</td><td>${p.ok}/${p.n}</td></tr>`).join("");
      const weak = Object.values(per).filter((p) => p.ok / p.n < 0.6).map((p) => `${p.u.icon} ${p.u.title_he}`);
      extra = `<table class="mock-table">${rows}</table>
        ${weak.length ? `<div class="exam-tip">💡 כדאי לחזור על השיעור והתרגול של:<ul class="weak-list">${weak.map((w) => `<li>${w}</li>`).join("")}</ul></div>` : `<p class="exam-tip">🌟 את מוכנה למבדק!</p>`}`;
    }

    const msg = pct >= 90 ? "וואו, מצוין! את ממש מוכנה! 🏆"
      : pct >= 70 ? "יפה מאוד! עוד קצת תרגול וזה מושלם 💪"
      : "התחלה טובה! כדאי לעבור שוב על השיעור ולנסות שוב 🌱";

    const nextIdx = quiz.mode === "unit" ? quiz.set + 1 : quiz.mode === "mock" ? quiz.mock + 1 : -1;
    const nextLabel = quiz.mode === "unit" && nextIdx < quiz.unit.practices.length ? `לתרגול ${nextIdx + 1}`
      : quiz.mode === "mock" && nextIdx < units[0].mocks.length ? `למבחן דמה ${nextIdx + 1}` : "";

    finishView.innerHTML = `
      <div style="font-size:3rem;">${pct >= 70 ? "🏆" : "🌱"}</div>
      <h2>${quiz.title}</h2>
      <div class="finish-stars" dir="ltr">${starStr(st)}</div>
      <p class="finish-score"><b>${quiz.correct}</b> מתוך <b>${total}</b> נכון (${pct}%)</p>
      <p>${msg}</p>
      ${extra}
      <div class="lesson-actions">
        ${nextLabel ? `<button class="btn btn-primary" id="next-set-btn">${nextLabel} ›</button>` : ""}
        <button class="btn ${nextLabel ? "btn-secondary" : "btn-primary"}" id="again-btn">🔄 שוב את אותו תרגול</button>
        ${quiz.mode === "unit" ? `<button class="btn btn-secondary" id="relesson-btn">📖 חזרה לשיעור</button>` : ""}
        <button class="btn btn-secondary" id="tomap-btn">לכל הנושאים</button>
      </div>`;
    show(finishView);

    Track.send("exam_practice_complete", {
      unit: quiz.title, correct: quiz.correct, total, points: quiz.correct * POINTS_PER_CORRECT,
    });

    const mode = quiz.mode, unit = quiz.unit, setK = quiz.set, mockK = quiz.mock;
    $("again-btn").onclick = () => {
      if (mode === "unit") startPractice(unit, setK);
      else if (mode === "mock") startMock(mockK);
      else startMistakes();
    };
    if ($("next-set-btn")) $("next-set-btn").onclick = () =>
      (mode === "unit" ? startPractice(unit, nextIdx) : startMock(nextIdx));
    $("tomap-btn").onclick = showMap;
    if ($("relesson-btn")) $("relesson-btn").onclick = () => showLesson(unit);
  }

  Track.pageView("exam");
  showMap();
})();
