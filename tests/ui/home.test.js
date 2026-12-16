// Home dashboard: activity cards with real saved progress, continue card, reset.
const { openPage, columns } = require('./helpers');

const SEED = {
  'zoe-points-v1': '40',
  'zoe-reading-progress-v1': { p1: { stars: 3 } },
  'zoe-vocab-best-v1': { food: 5 },
  'zoe-speaking-turns-v1': '7',
  'zoe-exam-v2': { sets: { '0:1': { best: 6, stars: 2 } } },
};

const cardText = (page, key) => page.$eval(`a.activity-card[data-activity="${key}"] .activity-progress`, e => e.textContent);

module.exports = async (browser, assert) => {
  // existing progress shows on the cards (keys unchanged from before the redesign)
  let { page, close } = await openPage(browser, 'index', 'laptop', { seed: SEED });
  const keys = await page.$$eval('a.activity-card', as => as.map(a => a.dataset.activity));
  assert.deepEqual(keys, ['speaking', 'vocab', 'reading', 'exam']);
  assert.match(await cardText(page, 'speaking'), /\b7\b/);
  assert.match(await cardText(page, 'vocab'), /\b1\b/);
  assert.match(await cardText(page, 'reading'), /\b1\b/);
  assert.match(await cardText(page, 'exam'), /\b1\b.*30/);
  assert.match(await page.$eval('#points-pill', e => e.textContent), /40/);
  assert.equal(await columns(page, 'a.activity-card'), 2, 'laptop: 2 columns of activity cards');
  // reset also clears the continue key
  await page.evaluate(() => { localStorage.setItem('zoe-last-activity-v1', '{"page":"vocab","ts":1}'); ZoeProgress.resetAll(); });
  assert.equal(await page.evaluate(() => localStorage.getItem('zoe-last-activity-v1')), null, 'resetAll must clear last activity');
  await close();

  // continue card follows the last activity
  ({ page, close } = await openPage(browser, 'index', 'mobile', { seed: { 'zoe-last-activity-v1': { page: 'reading', ts: 1 } } }));
  assert.match(await page.$eval('#continue-card', a => a.getAttribute('href')), /reading\.html$/);
  assert.equal(await columns(page, 'a.activity-card'), 1, 'mobile: 1 column');
  await close();

  ({ page, close } = await openPage(browser, 'index', 'mobile'));
  assert.match(await page.$eval('#continue-card', a => a.getAttribute('href')), /speaking\.html$/);
  await close();
};
