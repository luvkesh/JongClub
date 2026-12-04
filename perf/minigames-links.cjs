// Deep-link edge cases for mini-games: a fresh visitor, the hash form, an unknown id, refresh, Back.
// node perf/minigames-links.cjs URL OUTDIR
const pw = require('/opt/node-tools/node_modules/playwright');
const [url, out] = process.argv.slice(2);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  const errs = [];
  await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
  page.on('pageerror', (e) => errs.push('PAGEERR ' + e.message));
  const state = () => page.evaluate(() => ({ url: location.pathname + location.search + location.hash, sheet: document.querySelector('.mini-sheet h3')?.textContent ?? null, playing: !!document.querySelector('.mini-hud, .mini-root, .mini-play'), screen: document.body.className.slice(0, 80) }));
  const step = async (name, fn) => {
    try { await fn(); await page.waitForTimeout(3500); console.log(name, JSON.stringify(await state())); } catch (e) { console.log(name, 'FAIL', String(e).split('\n')[0]); }
  };
  await step('fresh ?mini=hex', () => page.goto(url + '?mini=hex', { timeout: 300000 }));
  await page.screenshot({ path: out + '/fresh-hex.png' });
  await step('reload', () => page.reload());
  await step('cancel', () => page.click('.mini-sheet .btn.ghost'));
  await step('hash form #minigames/rush', () => page.goto(url + '#minigames/rush'));
  await step('upper case ?mini=BOSS', () => page.goto(url + '?mini=BOSS'));
  await step('unknown ?mini=nope', () => page.goto(url + '?mini=nope'));
  await step('both ?mini=chain&table=abcde', () => page.goto(url + '?mini=chain'));
  // play then Back
  await step('play', async () => { await page.goto(url + '?mini=memory'); await page.waitForSelector('.mini-sheet .btn.primary'); await page.click('.mini-sheet .btn.primary'); });
  await step('back mid-game', () => page.goBack());
  await page.screenshot({ path: out + '/back.png' });
  for (const e of errs) console.log(e);
  await browser.close();
})();
