// Every page at every viewport: no console/page errors, no sideways scroll.
const { VIEWPORTS, PAGES, openPage, noOverflow, shot } = require('./helpers');

module.exports = async (browser, assert) => {
  const problems = [];
  for (const vp of Object.keys(VIEWPORTS)) {
    for (const name of PAGES) {
      const { page, errors, close } = await openPage(browser, name, vp);
      const ov = await noOverflow(page);
      await shot(page, `${name}_${vp}.png`);
      if (errors.length) problems.push(`${name}@${vp} errors: ${errors.join(' | ')}`);
      if (!ov.ok) problems.push(`${name}@${vp} overflow: ${ov.offenders.join(', ')}`);
      await close();
    }
  }
  assert.deepEqual(problems, []);
};
