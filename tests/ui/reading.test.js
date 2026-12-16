// Reading page: readable widths, a passage header that wraps on phones, stations usable by keyboard.
// Uses the real /api/reading (local data).
const { openPage, rect, noOverflow, shot } = require('./helpers');

module.exports = async (browser, assert) => {
  for (const vp of ['mobile', 'laptop']) {
    const { page, errors, close } = await openPage(browser, 'reading', vp);
    await page.waitForSelector('.station-circle');
    const trail = await rect(page, '#trail');
    assert.ok(trail.width <= 760, `${vp}: trail width ${trail.width}`);
    await shot(page, `reading_trail_${vp}.png`);

    // first station: keyboard-reachable button that opens the passage
    const first = page.locator('.station-circle').first();
    assert.equal(await first.getAttribute('role'), 'button', `${vp}: station has role=button`);
    assert.equal(await first.getAttribute('tabindex'), '0', `${vp}: station is focusable`);
    await first.focus();
    await page.keyboard.press('Enter');
    await page.waitForSelector('#passage-view', { state: 'visible' });

    const pv = await rect(page, '#passage-view');
    assert.ok(pv.width <= 720, `${vp}: passage width ${pv.width}`);
    const fs = await page.$eval('.passage-text', e => parseFloat(getComputedStyle(e).fontSize));
    assert.ok(fs >= 19, `${vp}: passage font ${fs}`);

    const sp = await rect(page, '#speak-passage-btn');
    const vw = page.viewportSize().width;
    assert.ok(sp.height >= 44, `${vp}: speak button height ${sp.height}`);
    assert.ok(sp.left >= 0 && sp.right <= vw, `${vp}: speak button inside the screen`);
    const title = await rect(page, '#passage-title');
    assert.ok(title.right <= vw && title.left >= 0, `${vp}: title inside the screen`);
    assert.ok(await noOverflow(page), `${vp} passage: no overflow`);
    await shot(page, `reading_passage_${vp}.png`);

    await page.click('#start-quiz-btn');
    await page.waitForSelector('#quiz-view', { state: 'visible' });
    const qv = await rect(page, '#quiz-view');
    assert.ok(qv.width <= 720, `${vp}: quiz width ${qv.width}`);
    assert.ok(await noOverflow(page), `${vp} quiz: no overflow`);
    await shot(page, `reading_quiz_${vp}.png`);
    assert.deepEqual(errors, [], `${vp}: no errors`);
    await close();
  }

  // a locked station is not a focusable button
  {
    const { page, close } = await openPage(browser, 'reading', 'mobile');
    await page.waitForSelector('.station-circle.locked');
    const locked = page.locator('.station-circle.locked').first();
    assert.equal(await locked.getAttribute('tabindex'), null, 'locked station is not focusable');
    assert.equal(await locked.getAttribute('aria-disabled'), 'true', 'locked station is aria-disabled');
    await close();
  }
};
