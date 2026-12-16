// Exam page: responsive unit grid, readable lesson width, set chips big enough to tap,
// lesson open + back, one practice answer shows feedback. All data is local (js/exam-data.js).
const { openPage, rect, columns, noOverflow, shot } = require('./helpers');

async function answerOne(page) {
  if (await page.$('#quiz-body [data-opt]')) {
    await page.click('#quiz-body [data-opt]');
  } else {
    // sentence-order item: place every tile, then check
    while (await page.$('#quiz-body [data-b]:not([disabled])')) await page.click('#quiz-body [data-b]:not([disabled])');
    if (await page.isVisible('#check-btn')) await page.click('#check-btn');
  }
}

module.exports = async (browser, assert) => {
  for (const [vp, cols, chipsPerRow] of [['mobile', 1, 3], ['tablet', 2, 5], ['wide', 3, 5]]) {
    const { page, errors, close } = await openPage(browser, 'exam', vp);
    await page.waitForSelector('.exam-unit');
    assert.equal(await columns(page, '.exam-unit'), cols, `${vp}: unit columns`);
    const chips = await page.$$eval('.exam-unit:first-child .set-chip', b => b.map(e => {
      const r = e.getBoundingClientRect(); return { top: Math.round(r.top), h: r.height };
    }));
    const firstRow = chips.filter(c => c.top === chips[0].top).length;
    assert.equal(firstRow, Math.min(chipsPerRow, chips.length), `${vp}: set chips in the first row`);
    for (const c of chips) assert.ok(c.h >= 48, `${vp}: set chip height ${c.h}`);
    assert.ok(await noOverflow(page), `${vp} map: no overflow`);
    await shot(page, `exam_map_${vp}.png`);
    assert.deepEqual(errors, [], `${vp}: no errors`);
    await close();
  }

  for (const vp of ['mobile', 'laptop']) {
    const { page, errors, close } = await openPage(browser, 'exam', vp);
    await page.waitForSelector('.lesson-btn');
    await page.click('.lesson-btn');
    await page.waitForSelector('#lesson-view', { state: 'visible' });
    assert.ok((await rect(page, '#lesson-view')).width <= 760, `${vp}: lesson width`);
    assert.ok(await noOverflow(page), `${vp} lesson: no overflow`);
    await shot(page, `exam_lesson_${vp}.png`);
    await page.click('#back-link');
    await page.waitForSelector('#map-view', { state: 'visible' });
    assert.ok(!(await page.isVisible('#lesson-view')), `${vp}: back returns to the map`);

    await page.click('.exam-unit:first-child .set-chip');
    await page.waitForSelector('#quiz-view', { state: 'visible' });
    assert.ok((await rect(page, '#quiz-view')).width <= 760, `${vp}: quiz width`);
    await answerOne(page);
    await page.waitForSelector('#quiz-feedback', { state: 'visible' });
    assert.ok(await noOverflow(page), `${vp} quiz: no overflow`);
    await shot(page, `exam_quiz_${vp}.png`);
    assert.deepEqual(errors, [], `${vp}: no errors`);
    await close();
  }
};
