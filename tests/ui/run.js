// Runs every *.test.js in this folder (or only the files named on the command line).
// Each test file exports: async function (browser, assert) { ... }
// Exits 1 if any test throws.
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');

(async () => {
  const named = process.argv.slice(2);
  const files = (named.length ? named : fs.readdirSync(__dirname).filter(f => f.endsWith('.test.js')).sort());
  const browser = await chromium.launch({ channel: 'msedge' });
  let failed = 0;
  for (const f of files) {
    const t0 = Date.now();
    try {
      await require(path.join(__dirname, f))(browser, assert);
      console.log(`PASS ${f} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
    } catch (e) {
      failed++;
      console.log(`FAIL ${f}\n  ${String(e && e.message || e).split('\n').join('\n  ')}`);
    }
  }
  await browser.close();
  console.log(`${files.length - failed}/${files.length} passed`);
  process.exit(failed ? 1 : 0);
})();
