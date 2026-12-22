// QA round 2 (b11): Riichi through the real buttons, and the turn clock running out in riichi mode.
// node perf/qa2-b11-riichi.cjs URL OUTDIR [variation]
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [url, out, variation = 'riichi'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 })).newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  page.on('pageerror', (e) => console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')));
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.goto(url, { timeout: 300000, waitUntil: 'commit' });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  await page.evaluate((variation) => {
    const app = window.jongclub; const t = app.table; t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); t.renderer.render = () => {};
    app.settings.autoDraw = false; app.settings.speed = 'minimal';
    app.startMatch({ ...app.lastConfig, variation, houseRules: {}, hints: true, pace: 'competitive', timer: 0, length: 'oneHand' });
  }, variation);
  const st = () => page.evaluate(() => { const m = window.jongclub.match; const p = m.game.state.phase; return { ph: p.kind, mine: p.kind === 'turn' && p.seat === m.me, riichi: m.game.players[m.me].riichi, acts: document.querySelector('.actions')?.textContent.trim(), timer: document.querySelector('.timer:not([hidden]) .t-num')?.textContent, disc: m.game.state.log.filter((e) => e.type === 'discard' && e.seat === m.me).length }; });
  let s;
  for (let i = 0; i < 300; i++) {
    s = await st();
    if (s.mine && /Draw a tile/.test(s.acts)) break;
    if (s.ph === 'claims') await page.evaluate(() => document.querySelector('.actions .pass')?.click());
    if (s.mine && s.disc === 0 && /Your turn/.test(s.acts || '')) break; // dealer: no draw on the first turn
    await page.waitForTimeout(300);
  }
  // Rig a ready hand: 123m 456m 789m 123p 4p + 9s (the 14th).
  await page.evaluate(() => { const m = window.jongclub.match; const hand = m.game.players[m.me].hand; [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 26].forEach((k, i) => hand[i] && (hand[i].kind = k)); });
  console.log('before draw', JSON.stringify(s), JSON.stringify(await st()));
  if (/Draw a tile/.test((await st()).acts)) console.log('draw click', await page.evaluate(() => { const b = [...document.querySelectorAll('.actions button')].find((b) => /Draw a tile/.test(b.textContent)); b?.click(); return b ? b.outerHTML.slice(0, 120) : null; }));
  await page.waitForTimeout(1200);
  s = await st();
  console.log('my turn', JSON.stringify(s));
  const rb = await page.evaluate(() => { const b = [...document.querySelectorAll('.actions button')].find((b) => b.classList.contains('riichi-btn')); b?.click(); return !!b; });
  await page.waitForTimeout(500);
  console.log('riichi button', rb, JSON.stringify(await page.evaluate(() => { const m = window.jongclub.match; const t = m.table; return { inter: [...t.interactive].map((id) => m.game.players[m.me].hand.find((x) => x.id === id)?.kind), acts: document.querySelector('.actions')?.textContent.trim() }; })));
  await page.screenshot({ path: `${out}/riichi-mode.png` });
  // Let the clock run out in riichi mode.
  for (let i = 0; i < 80; i++) { s = await st(); if (s.disc > 0 && !s.mine) break; await page.waitForTimeout(500); }
  console.log('after timeout', JSON.stringify(s), JSON.stringify(await page.evaluate(() => { const m = window.jongclub.match; const d = m.game.state.log.filter((e) => e.type === 'discard' && e.seat === m.me).pop(); return { d, toasts: [...document.querySelectorAll('.toast')].map((t) => t.textContent).slice(-3) }; })));
  // Following turns: riichi discards go by themselves; pass on claims.
  for (let i = 0; i < 200; i++) {
    s = await st();
    if (s.ph === 'handOver') break;
    if (s.ph === 'claims') await page.evaluate(() => [...document.querySelectorAll('.actions button')].find((b) => /^(Ron|Pass)/.test(b.textContent.trim()))?.click());
    if (s.mine && /Tsumo|Draw/.test(s.acts)) { console.log('turn in riichi', JSON.stringify(s)); await page.evaluate(() => [...document.querySelectorAll('.actions button')].find((b) => /^(Tsumo|Draw a tile)/.test(b.textContent.trim()))?.click()); }
    await page.waitForTimeout(400);
  }
  console.log('end', JSON.stringify(s), await page.evaluate(() => { const r = window.jongclub.match?.game.state.phase.result; return JSON.stringify(r && { type: r.type, winner: r.winner, from: r.discarder, items: r.score?.items.map((i) => i.name + ' ' + i.value), han: r.score?.points }); }));
  await page.screenshot({ path: `${out}/riichi-end.png` });
  await browser.close();
})();
