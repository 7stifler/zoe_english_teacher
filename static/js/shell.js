/**
 * Shared app shell for the student pages: persistent navigation.
 *  - < 1024px: fixed bottom tab bar (nav.tab-bar)
 *  - >= 1024px: sticky right sidebar with Zoe (nav.side-nav)
 * Reads <body data-page="home|speaking|vocab|reading|exam">, wraps .wrap in div.app,
 * and records the last activity page for the home "continue" card.
 * Must be the first script on the page (other scripts query elements it leaves untouched).
 */
const Shell = (() => {
  const LAST_KEY = "zoe-last-activity-v1";
  const ACTIVITIES = ["speaking", "vocab", "reading", "exam"];

  // Lucide-style 24px stroke icons (MIT), inline so they render crisp everywhere.
  const svg = (paths) =>
    `<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths}</svg>`;
  const ICONS = {
    home: svg('<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>'),
    speaking: svg('<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><path d="M12 17v4"/><path d="M8 21h8"/>'),
    vocab: svg('<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>'),
    reading: svg('<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14"/><path d="M15 6v14"/>'),
    exam: svg('<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 3h6v3H9z"/><path d="m9 13 2 2 4-4"/>'),
    parent: svg('<circle cx="9" cy="7" r="3"/><path d="M3 21v-2a5 5 0 0 1 5-5h2a5 5 0 0 1 5 5v2"/><path d="M16 4a3 3 0 0 1 0 6"/><path d="M21 21v-2a5 5 0 0 0-3-4.6"/>'),
  };
  const ITEMS = [
    { key: "home", href: "index.html", label: "בית" },
    { key: "speaking", href: "speaking.html", label: "דיבור" },
    { key: "vocab", href: "vocab.html", label: "מילים" },
    { key: "reading", href: "reading.html", label: "קריאה" },
    { key: "exam", href: "exam.html", label: "מבדק" },
  ];

  function links(current) {
    return ITEMS.map((it) =>
      `<a class="nav-link" data-nav="${it.key}" href="${it.href}"${it.key === current ? ' aria-current="page"' : ""}>` +
      `<span class="nav-icon">${ICONS[it.key]}</span><span class="nav-label">${it.label}</span></a>`
    ).join("");
  }

  function recordActivity(page) {
    try { localStorage.setItem(LAST_KEY, JSON.stringify({ page, ts: Date.now() })); } catch (e) { /* ignore */ }
  }

  function getLastActivity() {
    try { return JSON.parse(localStorage.getItem(LAST_KEY) || "null"); } catch (e) { return null; }
  }

  function mount() {
    const current = document.body.dataset.page;
    const wrap = document.querySelector(".wrap");
    if (!current || !wrap) return;

    const app = document.createElement("div");
    app.className = "app";
    wrap.parentNode.insertBefore(app, wrap);

    const side = document.createElement("nav");
    side.className = "side-nav";
    side.setAttribute("aria-label", "ניווט ראשי");
    side.innerHTML =
      `<a class="side-brand" href="index.html"><img src="img/zoe-face.webp" alt="" width="112" height="112"><span>Teacher Zoe</span></a>` +
      `<div class="side-links">${links(current)}</div>` +
      `<a class="parent-link" href="parent.html"><span class="nav-icon">${ICONS.parent}</span>אזור הורה</a>`;

    const main = document.createElement("main");
    main.className = "app-main";
    app.appendChild(side);
    app.appendChild(main);
    main.appendChild(wrap);

    const tab = document.createElement("nav");
    tab.className = "tab-bar";
    tab.setAttribute("aria-label", "ניווט ראשי");
    tab.innerHTML = links(current);
    document.body.appendChild(tab);

    if (ACTIVITIES.includes(current)) recordActivity(current);
  }

  mount();
  return { recordActivity, getLastActivity, LAST_KEY };
})();
