// QA round 2 (b11): does the turn/claim clock stop while the tab is hidden / More options is open?
// node perf/qa2-b11-timer.cjs URL variation
const pw = require('/opt/node-tools/node_modules/playwright');
const [url, variation = 'india'] = process.argv.slice(2);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 })).newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  page.on('pageerror', (e) => console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')));
  await page.addInitScript(() => {
    localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1');
    let hid = false;
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => hid });
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => (hid ? 'hidden' : 'visible') });
    window.__setHidden = (v) => { hid = v; document.dispatchEvent(new Event('visibilitychange')); };
  });
  await page.goto(url, { timeout: 300000, waitUntil: 'commit' });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  await page.evaluate((variation) => {
    const app = window.jongclub; const t = app.table; t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); if (!window.__norender) { window.__norender = 1; t.renderer.render = () => {}; }
    app.settings.autoDraw = false; app.settings.speed = 'minimal';
    app.startMatch({ ...app.lastConfig, variation, houseRules: {}, hints: true, pace: 'relaxed', timer: 0, length: 'oneHand' });
  }, variation);
  const num = () => page.evaluate(() => { const r = document.querySelector('.timer'); return r && !r.hidden ? +r.querySelector('.t-num').textContent : null; });
  const waitTimer = async () => { for (let i = 0; i < 400; i++) { if (i % 20 === 0) console.log('wait', i, await page.evaluate(() => [window.jongclub.match?.game.state.phase.kind, document.querySelector('.actions')?.textContent.slice(0, 50)]).catch((e) => e.message)); const n = await num(); if (n !== null) return n; await page.evaluate(() => [...document.querySelectorAll('button')].find((b) => /^(Use JongBot|Start play|Start the exchanges|No Tic-Tac-Toe|No wall exchange|Keep it at one)/.test(b.textContent.trim()) && b.offsetParent)?.click()); await page.waitForTimeout(500); } return null; };
  for (const how of ['hidden', 'more', 'sheet']) {
    const a = await waitTimer();
    const ctx = await page.evaluate(() => ({ ph: window.jongclub.match.game.state.phase.kind, acts: document.querySelector('.actions')?.textContent.slice(0, 60) }));
    const num0 = () => { const r = document.querySelector('.timer'); return r && !r.hidden ? +r.querySelector('.t-num').textContent : null; };
    const a2 = await page.evaluate(([how, src]) => { const n = new Function('return ' + src)()(); if (how === 'hidden') window.__setHidden(true); if (how === 'more') document.querySelector('[aria-label="More options"]').click(); if (how === 'sheet') document.dispatchEvent(new KeyboardEvent('keydown', { key: '?', bubbles: true })); return n; }, [how, num0.toString()]);
    console.log('atomic before', a2);
    const t1 = Date.now();
    await page.waitForTimeout(6000);
    const b = await page.evaluate(([how, src]) => { const n = new Function('return ' + src)()(); if (how === 'hidden') window.__setHidden(false); else { document.querySelector('.more-wrap')?.remove(); const s = document.querySelector('.overlay.table-sheet:not([hidden])'); if (s) s.hidden = true; } return n; }, [how, num0.toString()]);
    await page.evaluate(() => document.querySelector('.more-wrap')?.click());
    await page.waitForTimeout(1500);
    const c = await num();
    console.log(how, JSON.stringify(ctx), 'before', a, 'after', Math.round((Date.now() - t1) / 1000), 's paused:', b, 'resumed:', c, b !== null && a - b <= 1 ? 'OK' : 'BUG?');
    // finish this wait: click Draw / discard
    await page.evaluate(() => { const b = [...document.querySelectorAll('.actions button')].find((b) => /^(Draw a tile|Pass)/.test(b.textContent.trim())); b?.click(); });
    await page.waitForTimeout(800);
  }
  await browser.close();
})();
