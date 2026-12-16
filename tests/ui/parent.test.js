// Parent page: clean report with a stat grid, zebra table, separated reset card, no student nav.
// The report endpoint is stubbed so the test never reads the real activity database.
// Never clicks the reset or clear buttons.
const { openPage, rect, columns, noOverflow, shot } = require('./helpers');

const REPORT = {
  total_visits: 12,
  event_counts: { speaking_turn: 5, vocab_game_complete: 3, reading_complete: 2 },
  visits_by_day: [['2026-12-14', 4], ['2026-12-15', 5], ['2026-12-16', 3]],
  recent: [{ event: 'page_view', meta: { page: 'vocab' }, ts: '2026-12-16T10:00:00' }],
};
const routes = [{ url: '**/api/parent/report**', handler: r => r.fulfill({ json: REPORT }) }];

module.exports = async (browser, assert) => {
  for (const [vp, cols] of [['mobile', 2], ['tablet', 4], ['laptop', 4]]) {
    const { page, errors, close } = await openPage(browser, 'parent', vp, { routes });
    await page.waitForSelector('#report-summary .stat-tile');
    assert.equal(await columns(page, '#report-summary .stat-tile'), cols, `${vp}: stat columns`);

    const back = page.locator('.page-head a.parent-back');
    assert.equal(await back.getAttribute('href'), 'index.html', `${vp}: back link target`);
    assert.match(await back.textContent(), /חזרה לאתר/, `${vp}: back link text`);
    assert.equal(await page.$('.tab-bar, .side-nav'), null, `${vp}: no student nav`);

    // table: full width of its card, zebra rows
    const table = await rect(page, '#visits-by-day table');
    const holder = await rect(page, '#visits-by-day');
    assert.ok(Math.abs(table.width - holder.width) < 2, `${vp}: table full width`);
    const bgs = await page.$$eval('#visits-by-day tbody tr', rs => rs.map(r => getComputedStyle(r).backgroundColor));
    assert.equal(bgs.length, 3, `${vp}: stubbed rows shown`);
    assert.notEqual(bgs[0], bgs[1], `${vp}: zebra rows`);

    // reset card: tinted, full-width 48px buttons
    const cardBg = await page.$eval('.reset-card', e => getComputedStyle(e).backgroundColor);
    assert.notEqual(cardBg, 'rgb(255, 255, 255)', `${vp}: reset card tinted`);
    const card = await rect(page, '.reset-card');
    for (const id of ['#reset-progress-btn', '#clear-events-btn']) {
      const b = await rect(page, id);
      assert.ok(b.height >= 48, `${vp}: ${id} height ${b.height}`);
      assert.ok(b.width >= card.width - 80, `${vp}: ${id} full width`);
    }
    assert.ok(await noOverflow(page), `${vp}: no overflow`);
    await shot(page, `parent_report_${vp}.png`);
    assert.deepEqual(errors, [], `${vp}: no errors`);
    await close();
  }
};
