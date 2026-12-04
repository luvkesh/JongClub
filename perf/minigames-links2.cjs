// History after a deep-linked game: finish, go back to the hub, Back, Cancel, in-app hash link.
const pw = require('/opt/node-tools/node_modules/playwright');
const [url] = process.argv.slice(2);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: 1024, height: 700 } });
  const page = await ctx.newPage();
  const errs = [];
  await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
  page.on('pageerror', (e) => errs.push('PAGEERR ' + e.message));
  await page.addInitScript(() => localStorage.setItem('jongclub.quality.v1', 'low'));
  const st = () => page.evaluate(() => {
    const md = document.querySelector('.mini-sheet')?.closest('[hidden]') ? null : document.querySelector('.mini-sheet h3')?.textContent;
    const modal = [...document.querySelectorAll('.mini-sheet, .results-title')].filter((e) => e.offsetParent || e.getClientRects().length).map((e) => e.textContent.slice(0, 30));
    return { url: location.hash, len: history.length, visible: modal, game: !!window.jongMini && !window.jongMini.disposed };
  });
  const log = async (n) => { await page.waitForTimeout(2500); console.log(n, JSON.stringify(await st())); };
  await page.goto(url + '?mini=memory', { timeout: 300000 });
  await page.waitForSelector('.mini-sheet .btn.primary');
  await log('loaded');
  await page.click('.mini-sheet .btn.primary');
  await log('playing');
  await page.evaluate(async () => {
    const m = window.jongMini; const md = m.app.modal; if (!md.hidden) md.querySelector('.btn.primary')?.click();
    const s = m.debug.session;
    while (!m.finished) { const left = s.kinds.map((k, i) => i).filter((i) => !s.done.has(i) && !s.up.has(i)); if (left.length) { const a = left[0]; s.onPick(a); s.onPick(left.find((j) => j !== a && s.kinds[j] === s.kinds[a])); } await new Promise((r) => setTimeout(r, 300)); }
  });
  await page.waitForTimeout(5000);
  await log('finished');
  await page.evaluate(() => [...window.jongMini.app.modal.querySelectorAll('button')].find((b) => /mini/i.test(b.textContent)).click());
  await log('to hub');
  await page.goBack();
  await log('back');
  await page.goForward();
  await log('forward');
  // In-app link to a game
  await page.evaluate(() => (location.hash = '#minigames/rush'));
  await log('hash link rush');
  await page.evaluate(() => [...document.querySelectorAll('.mini-sheet .btn.ghost')].pop().click());
  await log('cancel');
  await page.reload();
  await log('reload after cancel');
  await page.goBack();
  await log('back after');
  for (const e of errs) console.log(e);
  await browser.close();
})();
