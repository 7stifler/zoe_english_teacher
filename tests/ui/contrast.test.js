// Design tokens meet WCAG AA contrast, and headings use the Fredoka display font.
const { openPage } = require('./helpers');

const PAIRS = [
  ['--ink', '--canvas', 4.5], ['--ink', '--surface', 4.5],
  ['--ink-soft', '--canvas', 4.5], ['--ink-soft', '--surface', 4.5],
  ['#ffffff', '--teal', 4.5], ['--ink', '--amber-soft', 4.5],
  ['--teal-deep', '--teal-soft', 4.5], ['--danger', '--danger-soft', 4.5],
  ['--success', '--success-soft', 4.5], ['--focus', '--canvas', 3],
];

module.exports = async (browser, assert) => {
  const { page, close } = await openPage(browser, 'index', 'laptop');
  const res = await page.evaluate(pairs => {
    const cs = getComputedStyle(document.documentElement);
    const val = t => t.startsWith('--') ? cs.getPropertyValue(t).trim() : t;
    const rgb = c => {
      const d = document.createElement('div'); d.style.color = c; document.body.appendChild(d);
      const m = getComputedStyle(d).color.match(/\d+(\.\d+)?/g).map(Number); d.remove(); return m;
    };
    const lum = ([r, g, b]) => [r, g, b].map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
      .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
    return pairs.map(([fg, bg, min]) => {
      const f = val(fg), b = val(bg);
      if (!f || !b) return { pair: `${fg}/${bg}`, missing: true };
      const L1 = lum(rgb(f)), L2 = lum(rgb(b));
      const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
      return { pair: `${fg}/${bg}`, ratio: +ratio.toFixed(2), min };
    });
  }, PAIRS);
  const bad = res.filter(r => r.missing || r.ratio < r.min).map(r => r.missing ? `${r.pair} missing` : `${r.pair} ${r.ratio} < ${r.min}`);
  assert.deepEqual(bad, [], 'contrast failures');

  const font = await page.evaluate(async () => {
    await document.fonts.ready;
    const h = document.querySelector('h1');
    const hebrewFredoka = [...document.fonts].some(f => f.family.includes('Fredoka') && /590/i.test(f.unicodeRange) && f.status === 'loaded');
    return { family: getComputedStyle(h).fontFamily, loaded: hebrewFredoka };
  });
  assert.match(font.family, /Fredoka/, 'h1 does not use Fredoka');
  assert.ok(font.loaded, 'Fredoka with Hebrew glyphs not loaded');
  await close();
};
