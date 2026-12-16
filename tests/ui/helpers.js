// Shared helpers for the Teacher Zoe UI tests.
const path = require('path');
const fs = require('fs');

const BASE = process.env.ZOE_URL || 'http://localhost:5050';
const SHOTS = path.join(__dirname, 'shots');

const VIEWPORTS = {
  mobile: { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  tablet: { width: 820, height: 1180, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  laptop: { width: 1366, height: 768, deviceScaleFactor: 1, isMobile: false, hasTouch: false },
  wide: { width: 1920, height: 1080, deviceScaleFactor: 1, isMobile: false, hasTouch: false },
};

const PAGES = ['index', 'speaking', 'vocab', 'reading', 'exam', 'parent'];

/**
 * Open a page in a fresh context at a viewport.
 * - stubs POST /api/track (keeps test visits out of the parent report)
 * - aborts /api/speaking/* and /api/tts (Claude tokens, audio)
 * - seeds localStorage from `seed` ({key: value}; objects are JSON-encoded)
 * - collects console errors and page errors
 * `routes` lets a test add its own stubs: [{url, handler}].
 */
async function openPage(browser, name, viewportKey, { seed = {}, routes = [], wait = 600 } = {}) {
  const v = VIEWPORTS[viewportKey];
  const ctx = await browser.newContext({
    viewport: { width: v.width, height: v.height },
    deviceScaleFactor: v.deviceScaleFactor, isMobile: v.isMobile, hasTouch: v.hasTouch,
    reducedMotion: 'reduce',
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', m => {
    if (m.type() !== 'error') return;
    // the failed load of a request we abort on purpose (audio, Claude) is expected noise
    if (/\/api\/(tts|speaking\/)/.test(m.location().url || '')) return;
    errors.push(m.text());
  });
  page.on('pageerror', e => errors.push(String(e)));
  await page.route('**/api/track', r => r.fulfill({ status: 204, body: '' }));
  await page.route('**/api/speaking/**', r => r.abort());
  await page.route('**/api/tts', r => r.abort());
  for (const { url, handler } of routes) await page.route(url, handler);
  const entries = Object.entries(seed).map(([k, val]) => [k, typeof val === 'string' ? val : JSON.stringify(val)]);
  await page.addInitScript(e => { try { for (const [k, v] of e) localStorage.setItem(k, v); } catch (x) {} }, entries);
  await page.goto(`${BASE}/${name}.html`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(wait);
  page.__ctx = ctx;
  return { page, errors, close: () => ctx.close() };
}

/** Horizontal overflow check: page must not scroll sideways. */
async function noOverflow(page) {
  return page.evaluate(() => {
    const W = document.documentElement.clientWidth;
    const scrollW = document.documentElement.scrollWidth;
    const offenders = [];
    if (scrollW > W) {
      document.querySelectorAll('body *').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width && (r.right > W + 1 || r.left < -1)) offenders.push(`${el.tagName.toLowerCase()}.${[...el.classList].join('.')}`);
      });
    }
    return { ok: scrollW <= W, offenders: offenders.slice(0, 8) };
  });
}

async function shot(page, file) {
  fs.mkdirSync(SHOTS, { recursive: true });
  await page.screenshot({ path: path.join(SHOTS, file) });
}

/** Bounding rect of the first match, or null. */
async function rect(page, selector) {
  return page.evaluate(s => {
    const el = document.querySelector(s);
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return { left: r.left, right: r.right, top: r.top, bottom: r.bottom, width: r.width, height: r.height,
      visible: r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' };
  }, selector);
}

/** Number of distinct column positions (rounded left edges) among matches. */
async function columns(page, selector) {
  return page.evaluate(s => {
    const lefts = new Set();
    document.querySelectorAll(s).forEach(el => {
      const r = el.getBoundingClientRect();
      if (r.width) lefts.add(Math.round(r.left));
    });
    return lefts.size;
  }, selector);
}

module.exports = { BASE, VIEWPORTS, PAGES, openPage, noOverflow, shot, rect, columns };
