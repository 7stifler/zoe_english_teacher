// Vocab page: topic cards, a centred flashcard, and a 2-column game from tablet up.
// Uses the real /api/vocab (free, local data).
const { openPage, rect, columns, noOverflow, shot } = require('./helpers');

module.exports = async (browser, assert) => {
  // phone: topic cards -> flashcard -> next changes the counter
  {
    const { page, errors, close } = await openPage(browser, 'vocab', 'mobile');
    await page.waitForSelector('#category-picker .topic-card');
    assert.equal(await columns(page, '#category-picker .topic-card'), 2, 'mobile: 2 topic columns');
    const toggle = await page.$$eval('#mode-toggle button', b => b.map(e => e.getBoundingClientRect().height));
    for (const h of toggle) assert.ok(h >= 48, `mode button height ${h}`);
    await page.click('#category-picker .topic-card');
    const fc = await rect(page, '#flashcard');
    assert.ok(fc.visible && fc.height >= 280, `flashcard height ${fc.height}`);
    const before = await page.textContent('#progress-label');
    await page.click('#next-btn');
    assert.notEqual(await page.textContent('#progress-label'), before, 'next changes progress');
    assert.ok(await noOverflow(page), 'mobile study: no overflow');
    await shot(page, 'vocab_study_mobile.png');
    assert.deepEqual(errors, [], 'mobile: no errors');
    await close();
  }

  // game: 1 column on phones, 2 on tablets; a click marks correct or wrong
  for (const [vp, cols] of [['mobile', 1], ['tablet', 2], ['laptop', 2]]) {
    const { page, errors, close } = await openPage(browser, 'vocab', vp);
    await page.waitForSelector('#category-picker .topic-card');
    await page.click('#mode-game-btn');
    await page.click('#category-picker .topic-card');
    await page.waitForSelector('#quiz-choices .quiz-choice');
    assert.equal(await columns(page, '#quiz-choices .quiz-choice'), cols, `${vp}: game columns`);
    const hs = await page.$$eval('.quiz-choice', b => b.map(e => e.getBoundingClientRect().height));
    for (const h of hs) assert.ok(h >= 56, `${vp}: choice height ${h}`);
    await page.click('#quiz-choices .quiz-choice');
    const marked = await page.$$eval('.quiz-choice', b => b.some(e => e.classList.contains('correct') || e.classList.contains('wrong')));
    assert.ok(marked, `${vp}: choice marked`);
    assert.ok(await noOverflow(page), `${vp} game: no overflow`);
    await shot(page, `vocab_game_${vp}.png`);
    assert.deepEqual(errors, [], `${vp}: no errors`);
    await close();
  }
};
