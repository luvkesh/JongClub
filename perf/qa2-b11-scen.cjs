// QA round 2 (b11): targeted table scenarios at desktop size.
// node perf/qa2-b11-scen.cjs URL [variation]
//  1. keys while More options is open must not play a move behind it
//  2. leave the table mid-turn (More options > Close game > Leave table), then sit down again
//  3. leave from a claim window and from the hand summary
const pw = require('/opt/node-tools/node_modules/playwright');
const [url, variation = 'india'] = process.argv.slice(2);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 })).newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  const errs = [];
  page.on('pageerror', (e) => { errs.push(e.message); console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')); });
  page.on('console', (m) => m.type() === 'error' && !/ERR_TUNNEL|Failed to load resource|ipapi|ipwho|net::/.test(m.text()) && console.log('CONSOLE', m.text().slice(0, 300)));
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.goto(url, { timeout: 300000, waitUntil: 'commit' });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  const start = (pace = 'untimed') => page.evaluate(([variation, pace]) => {
    const app = window.jongclub; const t = app.table; t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); if (!window.__norender) { window.__norender = 1; t.renderer.render = () => {}; }
    app.settings.autoDraw = false; app.settings.speed = 'minimal';
    app.startMatch({ ...app.lastConfig, variation, houseRules: {}, hints: true, pace, timer: 0, length: 'oneHand' });
  }, [variation, pace]);
  const state = () => page.evaluate(() => { const m = window.jongclub.match; if (!m) return { none: true, hash: location.hash }; const p = m.game.state.phase; return { ph: p.kind, mine: p.kind === 'turn' && p.seat === m.me, myClaim: p.kind === 'claims' && !!p.options?.[m.me]?.length && document.querySelector('.actions .pass'), acts: document.querySelector('.actions')?.textContent.trim().slice(0, 60), discards: m.game.state.log.filter((e) => e.type === 'discard' && e.seat === m.me).length, summary: !!document.querySelector('.hand-result') }; });
  const clickText = (re) => page.evaluate((src) => { const b = [...document.querySelectorAll('button')].find((b) => b.offsetParent && !b.disabled && new RegExp(src).test(b.textContent.trim())); b?.click(); return !!b; }, re.source);
  // Play until pred(state) holds; our moves: draw, discard the first tile, pass claims.
  const until = async (pred, label, max = 900) => {
    for (let i = 0; i < max; i++) {
      const s = await state();
      if (pred(s)) return s;
      if (s.none) return s;
      if (s.summary) await clickText(/^(Next hand|See results)$/);
      else if (s.myClaim) await clickText(/^Pass$/);
      else if (s.mine && /Draw a tile/.test(s.acts)) await clickText(/^Draw a tile$/);
      else if (s.mine) await page.evaluate(() => { const t = window.jongclub.match.table; const id = [...t.interactive][0]; if (id !== undefined) { t.onTileClick(id); t.onTileClick(id); } });
      else await clickText(/^(Use JongBot|Start play|Start the exchanges|No Tic-Tac-Toe|No wall exchange|Keep it at one)/);
      await page.waitForTimeout(400);
    }
    console.log('TIMEOUT waiting for', label, JSON.stringify(await state()));
    return null;
  };
  const leave = async () => {
    await page.evaluate(() => document.querySelector('[aria-label="More options"]').click());
    await page.waitForTimeout(300);
    await page.evaluate(() => [...document.querySelectorAll('.more-wrap button')].find((b) => /Close game/.test(b.textContent))?.click());
    await page.waitForTimeout(300);
    await clickText(/^Leave table$/);
    await page.waitForTimeout(1500);
    return page.evaluate(() => { const app = window.jongclub; const t = app.table; return { match: !!app.match, hash: location.hash, inter: t.interactive.size, onTile: !!t.onTileClick, sel: t.selectedIds?.size, split: t.splitPaused, hud: document.querySelector('.hud')?.hidden ?? 'n/a', moreWrap: !!document.querySelector('.more-wrap'), callWarn: !!document.querySelector('.call-warn') }; });
  };

  // 1. keys behind More options
  if (process.env.ONLY4) {
    await start();
    await until((s) => s.summary, 'summary', 3000);
    await page.keyboard.press('?');
    await page.waitForTimeout(500);
    console.log('open?', await page.evaluate(() => [!!document.querySelector('.overlay.table-sheet:not([hidden]) .keys-sheet'), document.activeElement?.className]));
    await page.evaluate(() => { document.activeElement?.blur(); document.querySelector('.hand-result .btn.primary')?.focus(); });
    console.log('focus', await page.evaluate(() => [document.activeElement?.className, document.activeElement?.textContent]));
    await page.keyboard.press('Escape');
    await page.waitForTimeout(500);
    console.log('4. after Esc open?', await page.evaluate(() => !!document.querySelector('.overlay.table-sheet:not([hidden]) .keys-sheet')));
    return browser.close();
  }
  await start();
  let s = await until((s) => s.mine && /Draw a tile/.test(s.acts), 'draw');
  await page.evaluate(() => document.querySelector('[aria-label="More options"]').click());
  await page.waitForTimeout(400);
  await page.keyboard.press('d');
  await page.waitForTimeout(800);
  s = await state();
  console.log('1. D with More options open:', /Draw a tile/.test(s.acts) ? 'OK (not drawn)' : 'BUG drew behind the menu', s.acts);
  await page.evaluate(() => document.querySelector('.more-wrap')?.click());
  s = await until((s) => s.myClaim, 'claim', 400);
  if (s?.myClaim) {
    await page.evaluate(() => document.querySelector('[aria-label="More options"]').click());
    await page.waitForTimeout(400);
    await page.keyboard.press('p');
    await page.waitForTimeout(800);
    const s2 = await state();
    console.log('1b. P with More options open in a claim window:', s2.myClaim ? 'OK (still asked)' : 'BUG passed behind the menu', s2.acts);
    await page.evaluate(() => document.querySelector('.more-wrap')?.click());
    // 3a. leave from the claim window
    const r = await leave();
    console.log('3a. left from a claim window', JSON.stringify(r));
  } else {
    console.log('no claim offered; leaving mid-turn');
    console.log('2. left', JSON.stringify(await leave()));
  }
  // 2. sit down again and leave during the draw wait
  await start('competitive');
  s = await until((s) => s.mine && /Draw a tile/.test(s.acts), 'draw 2');
  console.log('2. back at a table, my draw', JSON.stringify(s));
  const r2 = await leave();
  console.log('2. left during draw', JSON.stringify(r2));
  // A dead match's timers must not act: wait out the old clocks.
  await page.waitForTimeout(15000);
  // 3b. play a whole hand and leave from the summary
  await start();
  s = await until((s) => s.summary, 'summary', 3000);
  console.log('3b. summary', !!s?.summary);
  // 4. the shortcuts list over the summary, the focus elsewhere (the summary takes it as it opens): Esc closes it
  await page.keyboard.press('?');
  await page.waitForTimeout(500);
  await page.evaluate(() => { document.activeElement?.blur(); document.querySelector('.hand-result .btn.primary')?.focus(); });
  await page.keyboard.press('Escape');
  await page.waitForTimeout(500);
  const keysOpen = await page.evaluate(() => !!document.querySelector('.overlay.table-sheet:not([hidden]) .keys-sheet'));
  console.log('4. Esc over the summary:', keysOpen ? 'BUG shortcuts list stays open' : 'OK closed');
  await page.evaluate(() => { const s = document.querySelector('.overlay.table-sheet:not([hidden])'); if (s) s.hidden = true; });
  console.log('3b. left from summary', JSON.stringify(await leave()));
  await start();
  s = await until((s) => s.mine && s.discards >= 2, 'two discards');
  console.log('after re-entering', JSON.stringify(s));
  console.log('errors', errs.length);
  await browser.close();
})();
