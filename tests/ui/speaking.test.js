// Speaking page: topic cards, Zoe panel beside the chat on desktop, mic always reachable on phones.
// Never starts a real chat (that calls Claude): the chat card is revealed directly.
const { openPage, rect, columns } = require('./helpers');

async function revealChat(page) {
  await page.evaluate(() => {
    document.getElementById('picker-card').style.display = 'none';
    document.getElementById('chat-card').style.display = 'block';
    const log = document.getElementById('chat-log');
    for (let i = 0; i < 8; i++) log.insertAdjacentHTML('beforeend', `<div class="msg-row msg-row-zoe"><div class="bubble zoe">Line ${i} of a fairly long sentence from Zoe.</div></div>`);
  });
  await page.waitForTimeout(100);
}

module.exports = async (browser, assert) => {
  // topic cards: 2 columns on phones, 3 on tablets, each tall enough to tap
  for (const [vp, cols] of [['mobile', 2], ['tablet', 3]]) {
    const { page, close } = await openPage(browser, 'speaking', vp);
    await page.waitForSelector('.topic-card');
    assert.equal(await columns(page, '.topic-card'), cols, `${vp}: topic columns`);
    const hs = await page.$$eval('.topic-card', b => b.map(e => e.getBoundingClientRect().height));
    for (const h of hs) assert.ok(h >= 44, `${vp}: topic card height ${h}`);
    await close();
  }

  // phone: mic fully visible above the tab bar even with a long chat
  {
    const { page, close } = await openPage(browser, 'speaking', 'mobile');
    await revealChat(page);
    const mic = await rect(page, '#mic-btn');
    const bar = await rect(page, 'nav.tab-bar');
    const vh = await page.evaluate(() => innerHeight);
    assert.ok(mic.visible && mic.top >= 0 && mic.bottom <= vh, `mobile: mic outside viewport ${JSON.stringify(mic)}`);
    assert.ok(mic.bottom <= bar.top, `mobile: mic under tab bar (${mic.bottom} > ${bar.top})`);
    await close();
  }

  // desktop: Zoe panel visible and beside the chat
  {
    const { page, close } = await openPage(browser, 'speaking', 'laptop');
    await revealChat(page);
    const panel = await rect(page, '.zoe-panel');
    const chat = await rect(page, '#chat-card');
    assert.ok(panel && panel.visible, 'laptop: zoe panel hidden');
    const sideBySide = panel.right <= chat.left + 1 || chat.right <= panel.left + 1;
    assert.ok(sideBySide, 'laptop: zoe panel not beside chat');
    await close();
  }
  {
    const { page, close } = await openPage(browser, 'speaking', 'mobile');
    const panel = await rect(page, '.zoe-panel');
    assert.ok(!panel || !panel.visible, 'mobile: zoe panel should be hidden');
    await close();
  }
};
