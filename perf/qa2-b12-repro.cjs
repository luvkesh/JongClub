// Repro: node perf/qa2-b12-repro.cjs URL OUT
// 1) a JongBot card moved by its grip at Split View 678 wide stays put when the window narrows to 507 (off the screen);
// 2) a finger resting on a tray tile while the tray redraws, then dragging, moves the wrong (detached) tile.
const pw = require('playwright');
const fs = require('fs');
const [url = 'http://localhost:4173', out = '/tmp/b12r'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=512'] });
  const ctx = await browser.newContext({ viewport: { width: 678, height: 820 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
  page.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.goto(url); await page.waitForFunction(() => window.jongclub, null, { timeout: 240000 }); await page.waitForTimeout(1000);
  await page.evaluate(() => { const a = window.jongclub; a.settings.speed = 'brisk'; a.startMatch({ ...a.lastConfig, variation: 'india', hints: true, timer: 0, pace: 'untimed', length: 'oneHand' }); });
  await page.waitForTimeout(3000);
  await page.evaluate(() => { const t = window.jongclub.match?.table; if (t) { t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); } });
  for (let i = 0; i < 30; i++) {
    const c = await page.evaluate(() => { const b = [...document.querySelectorAll('.hud button')].find((b) => /^(Skip|Start play|Draw a tile)/.test(b.textContent.trim()) && b.getBoundingClientRect().width > 0 && !b.disabled); b?.click(); const m = window.jongclub.match; const ph = m.game.state.phase; return { c: b?.textContent.trim(), mine: ph.kind === 'turn' && ph.seat === m.me && !!ph.drawn }; });
    if (c.mine && !c.c) break;
    await page.waitForTimeout(700);
  }
  // Open JongBot from the dock if it is tucked away.
  await page.evaluate(() => document.querySelector('.dock-btn.db-bot')?.click());
  await page.waitForTimeout(800);
  const grip = await page.evaluate(() => { const g = document.querySelector('.hud .jongbot .card-grip'); if (!g) return null; const r = g.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width }; });
  console.log('grip', JSON.stringify(grip));
  if (grip && grip.w) {
    await page.mouse.move(grip.x, grip.y); await page.mouse.down();
    await page.mouse.move(grip.x + 200, grip.y - 150, { steps: 6 }); await page.mouse.move(660, 300, { steps: 6 }); await page.mouse.up();
    await page.waitForTimeout(300);
    const before = await page.evaluate(() => { const r = document.querySelector('.hud .jongbot').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), innerWidth, document.querySelector('.hud .jongbot').className]; });
    console.log('card at 678', JSON.stringify(before));
    await page.screenshot({ path: `${out}/card-678.png` });
    await page.setViewportSize({ width: 507, height: 820 });
    await page.waitForTimeout(1200);
    const after = await page.evaluate(() => { const r = document.querySelector('.hud .jongbot').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), innerWidth]; });
    console.log('card at 507', JSON.stringify(after), after[1] > after[2] + 1 ? 'BUG: card runs off the right edge' : 'ok');
    await page.screenshot({ path: `${out}/card-507.png` });
    await page.evaluate(() => localStorage.removeItem('jongclub.cards.v1'));
  }
  // Tray test at phone size.
  await page.setViewportSize({ width: 393, height: 852 });
  await page.waitForTimeout(1500);
  await page.evaluate(() => document.querySelector('.hud .jongbot .bot-close, .hud .jongbot [aria-label=Close]')?.click());
  const r = await page.evaluate(async () => {
    const m = window.jongclub.match;
    const tray = document.querySelector('.hud .tray');
    const tiles = [...tray.querySelectorAll('.tray-tile')];
    if (tiles.length < 5) return 'no tray ' + tiles.length;
    const order = () => [...tray.querySelectorAll('.tray-tile')].map((t) => t.dataset.id).join(',');
    const before = order();
    const src = tiles[1], dst = tiles[tiles.length - 2];
    const s = src.getBoundingClientRect(), d = dst.getBoundingClientRect();
    const ev = (el, type, x, y) => el.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: x, clientY: y }));
    ev(src.querySelector('img') || src, 'pointerdown', s.left + s.width / 2, s.top + s.height / 2);
    m.renderTray(); // an opponent's discard redraws the tray while the finger rests on the tile
    const el2 = tray.querySelector(`.tray-tile[data-id="${src.dataset.id}"]`);
    ev(tray, 'pointermove', s.left + s.width / 2 + 20, s.top + s.height / 2);
    const moving = el2.classList.contains('dragging');
    ev(tray, 'pointermove', d.right - 2, d.top + d.height / 2);
    ev(tray, 'pointerup', d.right - 2, d.top + d.height / 2);
    await new Promise((r) => setTimeout(r, 50));
    const after = order();
    const ids = after.split(',');
    return { before, after, movedId: src.dataset.id, visibleTileLifted: moving, newIndex: ids.indexOf(src.dataset.id), expectedNear: ids.length - 2 };
  });
  console.log('tray', JSON.stringify(r));
  await page.screenshot({ path: `${out}/tray.png` });
  await ctx.close(); await browser.close();
})();
