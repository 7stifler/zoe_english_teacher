// New avatars load at high resolution; the old PNG avatars are never requested.
const { openPage } = require('./helpers');

module.exports = async (browser, assert) => {
  for (const vp of ['mobile', 'laptop']) {
    for (const name of ['index', 'speaking']) {
      const requested = [];
      const { page, close } = await openPage(browser, name, vp, {
        routes: [{ url: '**/img/**', handler: r => { requested.push(r.request().url()); r.continue(); } }],
      });
      // speaking: chat avatars are built by speaking.js only during a (paid) chat,
      // so check the script points at the new student/Zoe files and they load big.
      if (name === 'speaking') {
        const res = await page.evaluate(async () => {
          const src = await (await fetch('js/speaking.js')).text();
          const size = u => new Promise(ok => { const i = new Image(); i.onload = () => ok(i.naturalWidth); i.onerror = () => ok(0); i.src = u; });
          return { usesNew: src.includes('img/student-face.webp') && src.includes('img/zoe-face.webp'),
            usesOld: /zoe-avatar\.png|daniel-avatar\.png/.test(src),
            student: await size('img/student-face.webp') };
        });
        assert.ok(res.usesNew && !res.usesOld, 'speaking.js still uses old avatar files');
        assert.ok(res.student >= 600, `student-face.webp width ${res.student} < 600`);
      }
      const imgs = await page.evaluate(() => [...document.images]
        .filter(i => /zoe|student/.test(i.getAttribute('src') || ''))
        .map(i => ({ src: i.getAttribute('src'), w: i.naturalWidth })));
      assert.ok(imgs.length > 0, `${name}@${vp}: no avatar images found`);
      for (const i of imgs) assert.ok(i.w >= 600, `${name}@${vp}: ${i.src} naturalWidth ${i.w} < 600`);
      const old = requested.filter(u => /zoe-avatar\.png|daniel-avatar\.png/.test(u));
      assert.deepEqual(old, [], `${name}@${vp}: old avatar requested`);
      await close();
    }
  }
};
