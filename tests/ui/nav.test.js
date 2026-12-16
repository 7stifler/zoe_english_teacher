// Persistent navigation: tab bar on phones/tablets, right sidebar on desktop.
const { openPage, rect } = require('./helpers');

const STUDENT = { index: 'home', speaking: 'speaking', vocab: 'vocab', reading: 'reading', exam: 'exam' };

module.exports = async (browser, assert) => {
  for (const [name, key] of Object.entries(STUDENT)) {
    for (const vp of ['mobile', 'tablet', 'laptop', 'wide']) {
      const { page, close } = await openPage(browser, name, vp);
      const small = vp === 'mobile' || vp === 'tablet';
      const tab = await rect(page, 'nav.tab-bar');
      const side = await rect(page, 'nav.side-nav');
      const where = `${name}@${vp}`;
      assert.ok(tab && side, `${where}: nav missing`);
      assert.equal(tab.visible, small, `${where}: tab-bar visible=${tab.visible}`);
      assert.equal(side.visible, !small, `${where}: side-nav visible=${side.visible}`);
      const navSel = small ? 'nav.tab-bar' : 'nav.side-nav';
      const links = await page.$$eval(`${navSel} a.nav-link`, as => as.map(a => ({ nav: a.dataset.nav, cur: a.getAttribute('aria-current'), h: a.getBoundingClientRect().height })));
      assert.deepEqual(links.map(l => l.nav), ['home', 'speaking', 'vocab', 'reading', 'exam'], `${where}: link order`);
      assert.deepEqual(links.filter(l => l.cur === 'page').map(l => l.nav), [key], `${where}: aria-current`);
      for (const l of links) assert.ok(l.h >= 44, `${where}: nav link ${l.nav} height ${l.h} < 44`);
      if (!small) {
        const w = await page.evaluate(() => innerWidth);
        assert.ok(side.right >= w - 2, `${where}: sidebar not on the right edge`);
        assert.ok(await page.$('nav.side-nav a.parent-link[href="parent.html"]'), `${where}: parent link missing`);
      } else {
        // last content clears the fixed tab bar when scrolled to the bottom
        await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
        await page.waitForTimeout(150);
        const gap = await page.evaluate(() => {
          const wrap = document.querySelector('.wrap');
          const last = [...wrap.children].filter(c => c.getBoundingClientRect().height > 0).pop();
          return document.querySelector('nav.tab-bar').getBoundingClientRect().top - last.getBoundingClientRect().bottom;
        });
        assert.ok(gap >= 0, `${where}: last content hidden under tab bar by ${-gap}px`);
      }
      if (vp === 'laptop') {
        await page.keyboard.press('Tab');
        const f = await page.evaluate(() => { const a = document.activeElement; return { nav: !!a.closest('nav'), outline: getComputedStyle(a).outlineStyle }; });
        assert.ok(f.nav, `${where}: first Tab stop is not in the nav`);
        assert.notEqual(f.outline, 'none', `${where}: no visible focus ring`);
      }
      await close();
    }
  }
  const { page, close } = await openPage(browser, 'parent', 'laptop');
  assert.equal(await page.$('nav.tab-bar, nav.side-nav'), null, 'parent page must not have student nav');
  await close();
};
