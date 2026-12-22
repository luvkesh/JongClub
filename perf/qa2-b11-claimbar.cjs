// QA round 2 (b11): a claim window with every call at once (three chows, pung, kong) at desktop sizes:
// are all the buttons on screen, unclipped and clickable, and does the picked chow make the right set?
// node perf/qa2-b11-claimbar.cjs URL OUTDIR [variation] [chowIndex]
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [url, out, variation = 'classic', pick = '1'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 })).newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  page.on('console', (m) => /RIGGED/.test(m.text()) && console.log(m.text()));
  page.on('pageerror', (e) => console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')));
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.goto(url, { timeout: 300000, waitUntil: 'commit' });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  await page.evaluate((variation) => {
    const app = window.jongclub; const t = app.table; t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); t.renderer.render = () => {};
    app.settings.autoDraw = true; app.settings.speed = 'minimal';
    app.startMatch({ ...app.lastConfig, variation, houseRules: {}, hints: true, pace: 'untimed', timer: 0, length: 'oneHand' });
    const m = app.match; const left = (m.me + 3) % 4;
    const ai = m.ais[left]; const orig = ai.decideTurn.bind(ai);
    let rigged = false;
    ai.decideTurn = (g) => {
      if (rigged) return orig(g);
      rigged = true; console.log('RIGGED', left, m.me);
      const mine = g.players[m.me].hand.filter((x) => x.kind < 27).slice(0, 7);
      [2, 3, 5, 6, 4, 4, 4].forEach((k, i) => mine[i] && (mine[i].kind = k));
      const theirs = g.players[left].hand.find((x) => x.kind < 27);
      theirs.kind = 4;
      return { action: 'discard', tileId: theirs.id, kind: 4 };
    };
  }, variation);
  const st = () => page.evaluate(() => { const m = window.jongclub.match; const p = m.game.state.phase; return { ph: p.kind, mine: p.kind === 'turn' && p.seat === m.me, opts: p.kind === 'claims' ? (p.options[m.me] || []).map((o) => o.type + (o.using ? ':' + o.using.join('/') : '')) : null, acts: document.querySelector('.actions')?.textContent.trim() }; });
  for (let i = 0; i < 400; i++) {
    const s = await st();
    if (s.opts && s.opts.length) console.log('claims', JSON.stringify(s));
    if (s.opts && s.opts.length && /Pass/.test(s.acts || '')) break;
    if (s.mine) await page.evaluate(() => { const t = window.jongclub.match.table; const id = [...t.interactive].pop(); if (id !== undefined) { t.onTileClick(id); t.onTileClick(id); } });
    else if (s.ph === 'claims') await page.evaluate(() => [...document.querySelectorAll('.actions .pass')][0]?.click());
    await page.waitForTimeout(300);
  }
  console.log('claim', JSON.stringify(await st()));
  for (const [w, hgt] of [[1280, 800], [1024, 640], [900, 700]]) {
    await page.setViewportSize({ width: w, height: hgt });
    await page.waitForTimeout(800);
    const r = await page.evaluate(() => [...document.querySelectorAll('.actions button')].map((b) => {
      const r = b.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2; const top = document.elementFromPoint(x, y);
      return { t: b.textContent.trim(), l: Math.round(r.left), r: Math.round(r.right), top: Math.round(r.top), w: Math.round(r.width), clip: b.scrollWidth > b.clientWidth + 1, off: r.left < 0 || r.right > innerWidth || r.bottom > innerHeight, covered: top && !b.contains(top) ? String(top.className).slice(0, 40) : null };
    }));
    console.log(w + 'x' + hgt, JSON.stringify(r));
    await page.screenshot({ path: `${out}/claimbar-${w}.png` });
  }
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.waitForTimeout(500);
  const chosen = await page.evaluate((n) => { const b = [...document.querySelectorAll('.actions button.claim')].filter((b) => !b.classList.contains('pass'))[+n]; b.click(); return b.textContent.trim(); }, pick);
  await page.waitForTimeout(800);
  await page.evaluate(() => [...document.querySelectorAll('button')].find((b) => /^Call anyway$/.test(b.textContent.trim()))?.click());
  await page.waitForTimeout(1500);
  console.log('picked', chosen, 'melds', JSON.stringify(await page.evaluate(() => { const m = window.jongclub.match; return m.game.players[m.me].melds.map((x) => x.type + ':' + x.tiles.map((t) => t.kind).join('/')); })));
  await page.screenshot({ path: `${out}/claimbar-after.png` });
  await browser.close();
})();
