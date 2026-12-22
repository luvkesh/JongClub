// QA round 2 (b11): leave the table at awkward moments (opening, deal, first turns), straight after sitting down,
// then sit down again; checks page errors and that the new table plays.
// node perf/qa2-b11-leave.cjs URL [variation]
const pw = require('/opt/node-tools/node_modules/playwright');
const [url, variation = 'india'] = process.argv.slice(2);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 })).newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  let errs = 0;
  page.on('pageerror', (e) => { errs++; console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')); });
  page.on('console', (m) => m.type() === 'error' && !/ERR_TUNNEL|Failed to load resource|ipapi|ipwho|net::/.test(m.text()) && console.log('CONSOLE', m.text().slice(0, 300)));
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.goto(url, { timeout: 300000, waitUntil: 'commit' });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  const start = (speed) => page.evaluate(([variation, speed]) => {
    const app = window.jongclub; const t = app.table; t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); t.renderer.render = () => {};
    app.settings.autoDraw = false; app.settings.speed = speed;
    app.startMatch({ ...app.lastConfig, variation, houseRules: {}, hints: true, pace: 'standard', timer: 0, length: 'oneHand' });
  }, [variation, speed]);
  const leave = () => page.evaluate(() => { const app = window.jongclub; if (!app.match) return 'no match'; app.match.abort(); return 'left'; });
  for (const [ms, speed] of [[0, 'normal'], [300, 'normal'], [1500, 'cinematic'], [4000, 'normal'], [8000, 'minimal']]) {
    await start(speed);
    await page.waitForTimeout(ms);
    const ph = await page.evaluate(() => window.jongclub.match?.game.state.phase.kind);
    console.log('leave at', ms, speed, ph, await leave());
    await page.waitForTimeout(500);
  }
  // A last table must play normally: no old match drives it.
  await start('minimal');
  await page.waitForTimeout(20000);
  console.log('final', JSON.stringify(await page.evaluate(() => { const m = window.jongclub.match; return { ph: m.game.state.phase.kind, acts: document.querySelector('.actions')?.textContent.trim(), timer: document.querySelector('.timer')?.hidden === false, toasts: [...document.querySelectorAll('.toast')].map((t) => t.textContent).slice(-3), seatsDom: document.querySelectorAll('.hud .seat').length, overlays: document.querySelectorAll('.overlay:not([hidden])').length }; })));
  console.log('errors', errs);
  await browser.close();
})();
