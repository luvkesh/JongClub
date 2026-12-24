// QA round 2 (b11): play complete hands through the real UI at desktop size, with "chaos" between moves:
// claims, timers left to run out, Auto-draw toggles, More options / sheets during claim windows,
// a hidden tab mid-turn, window resizes, leaving and starting again.
// node perf/qa2-b11-play.cjs URL OUTDIR variation [hands] [pace]
// env: CHAOS=0..1 (how often to poke), SEED, MAXMS, VERBOSE, IDLE=prob to let a timer run out
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [url, out, variation, HANDS = '2', PACE = 'competitive'] = process.argv.slice(2);
const CHAOS = +(process.env.CHAOS ?? 0.25);
const IDLE = +(process.env.IDLE ?? 0.15);
fs.mkdirSync(out, { recursive: true });
let seed = +(process.env.SEED || Date.now() % 100000);
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
console.log('seed', seed);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  const errs = [];
  page.on('pageerror', (e) => { errs.push(e.message); console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 5).join(' | ')); });
  page.on('console', (m) => m.type() === 'error' && !/ERR_TUNNEL|Failed to load resource|ipapi|ipwho|net::/.test(m.text()) && (errs.push(m.text()), console.log('CONSOLE', m.text().slice(0, 300))));
  await page.addInitScript(() => {
    localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1');
    // Controllable document.hidden for visibilitychange tests.
    let hid = false;
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => hid });
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => (hid ? 'hidden' : 'visible') });
    window.__setHidden = (v) => { hid = v; document.dispatchEvent(new Event('visibilitychange')); };
  });
  await page.goto(url, { timeout: 300000, waitUntil: 'commit' });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  await page.waitForTimeout(2000);
  const start = () => page.evaluate(([variation, pace, hands]) => {
    const app = window.jongclub;
    app.settings.autoDraw = false; app.settings.speed = 'minimal';
    app.startMatch({ ...app.lastConfig, variation, houseRules: {}, hints: true, hintDepth: 'advanced', pace, timer: 0, length: hands > 1 ? 'eastRound' : 'oneHand' });
  }, [variation, PACE, +HANDS]);
  await start();
  let shots = 0;
  const shot = async (tag) => { try { await page.screenshot({ path: `${out}/${variation}-${String(shots++).padStart(2, '0')}-${tag}.png`, timeout: 90000 }); } catch (e) { console.log('SHOTFAIL', tag, e.message.split('\n')[0]); } };
  const lowpr = () => page.evaluate(() => { const t = window.jongclub.match?.table ?? window.jongclub.table; if (t && !t.__lowpr) { t.__lowpr = 1; t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); if (!window.__norender) { window.__norender = 1; t.renderer.render = () => {}; } } }).catch(() => {});
  const click = async (re) => page.evaluate((src) => {
    const re = new RegExp(src, 'i');
    const vis = (b) => { const r = b.getBoundingClientRect(); const cs = getComputedStyle(b); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !b.disabled && !b.closest('[inert]') && !b.closest('[hidden]'); };
    const b = [...document.querySelectorAll('button')].filter(vis).find((b) => re.test((b.textContent.trim() || b.getAttribute('aria-label') || '')));
    if (b) { b.click(); return (b.textContent.trim() || b.getAttribute('aria-label')).slice(0, 30); }
    return null;
  }, re.source);
  // Real mouse click at a button's centre (checks it is not covered by something else).
  const realClick = async (re) => {
    const box = await page.evaluate((src) => {
      const re = new RegExp(src, 'i');
      const b = [...document.querySelectorAll('button')].find((b) => { const r = b.getBoundingClientRect(); return r.width > 0 && !b.disabled && !b.closest('[hidden]') && re.test(b.textContent.trim() || b.getAttribute('aria-label') || ''); });
      if (!b) return null;
      b.scrollIntoView({ block: 'nearest' });
      const r = b.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2;
      const top = document.elementFromPoint(x, y);
      return { x, y, covered: top && !b.contains(top) ? (top.className || top.tagName).toString().slice(0, 60) : null, label: b.textContent.trim().slice(0, 30) };
    }, re.source);
    if (!box) return null;
    if (box.covered) console.log('COVERED', box.label, 'under', box.covered);
    await page.mouse.click(box.x, box.y);
    return box.label;
  };
  await page.waitForTimeout(1500);
  await lowpr();
  // (no start shot)
  let done = 0, last = '', still = 0, step = 0, restarted = 0, idleUntil = 0;
  const t0 = Date.now();
  const timerLeft = () => page.evaluate(() => { const r = document.querySelector('.timer-ring, [class*=timer]'); return r && !r.hidden ? r.querySelector('.t-num')?.textContent : null; });
  while (Date.now() - t0 < +(process.env.MAXMS || 900000)) {
    step++;
    if (step % 10 === 1) await lowpr();
    const st = await page.evaluate(() => {
      const app = window.jongclub; const m = app.match;
      const vis = (b) => { const r = b.getBoundingClientRect(); const cs = getComputedStyle(b); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !b.disabled && !b.closest('[inert]') && !b.closest('[hidden]'); };
      const btns = [...document.querySelectorAll('button')].filter(vis).map((b) => b.textContent.trim().replace(/\s+/g, ' ').slice(0, 40));
      if (!m) return { none: true, btns, route: location.hash };
      const p = m.game.state.phase;
      return { ph: p?.kind, seat: p?.seat, me: m.me, mine: p?.kind === 'turn' && p.seat === m.me, myClaim: p?.kind === 'claims' && !!p.options?.[m.me]?.length, inter: m.table.interactive.size, btns, wall: m.game.state.wall?.length, hand: m.game.state.handNumber, act: document.querySelector('.action-row .actions, .actions')?.textContent.trim().slice(0, 80) };
    }).catch((e) => ({ err: e.message }));
    if (st.err) { console.log('EVALERR', st.err); await page.waitForTimeout(1000); continue; }
    const key = JSON.stringify([st.ph, st.seat, st.inter, st.wall, st.btns.slice(0, 6)]);
    if (key === last) still++; else { still = 0; last = key; }
    if (still === 40) { console.log('STALL?', JSON.stringify(st)); await shot('stall'); }
    if (still > 120) { console.log('STUCK', JSON.stringify(st)); await shot('stuck'); break; }
    if (st.none) {
      console.log('no match, route', st.route, st.btns.slice(0, 8));
      if (restarted < 1 && process.env.REENTER) { restarted++; await page.waitForTimeout(1000); await start(); await page.waitForTimeout(2000); continue; }
      await shot('end'); break;
    }
    if (Date.now() < idleUntil) { await page.waitForTimeout(300); continue; }
    let did = null;
    // ---- chaos
    if (rnd() < CHAOS && !st.btns.some((b) => /^(Next hand|See results)/.test(b))) {
      const r = rnd();
      if (r < 0.2) {
        // More options open during whatever is happening; the clock must stop.
        const a = await timerLeft();
        await click(/^More options$/);
        await page.waitForTimeout(2500);
        const b = await timerLeft();
        await shot('more');
        console.log('CHAOS more', st.ph, 'timer', a, '->', b);
        if (a && b && +b < +a - 1) console.log('BUG? timer ran while More options was open', a, b);
        await page.keyboard.press('Escape'); await page.waitForTimeout(300);
        if (await page.evaluate(() => !!document.querySelector('.more-wrap'))) { await page.evaluate(() => document.querySelector('.more-wrap')?.click()); }
        await page.waitForTimeout(300);
        if (await page.evaluate(() => !!document.querySelector('.more-wrap'))) console.log('BUG? More options did not close');
        did = 'more';
      } else if (r < 0.4) {
        const a = await timerLeft();
        await page.evaluate(() => window.__setHidden(true));
        await page.waitForTimeout(3000);
        const b = await timerLeft();
        await page.evaluate(() => window.__setHidden(false));
        console.log('CHAOS hidden', st.ph, 'timer', a, '->', b);
        if (a && b && +b < +a - 1) console.log('BUG? timer ran while tab hidden', a, b);
        did = 'hidden';
      } else if (r < 0.55) {
        const sz = [[1280, 800], [900, 700], [1440, 900], [1024, 640], [1280, 800]][Math.floor(rnd() * 5)];
        await page.setViewportSize({ width: sz[0], height: sz[1] });
        await page.waitForTimeout(800);
        console.log('CHAOS resize', sz.join('x'), st.ph);
        await shot('resize');
        did = 'resize';
      } else if (r < 0.7) {
        did = await click(/^Auto-draw/);
        console.log('CHAOS autodraw', did, st.ph, st.mine);
      } else if (r < 0.85 && (st.myClaim || st.mine)) {
        idleUntil = Date.now() + 16000;
        console.log('CHAOS idle (let timer run out)', st.ph, await timerLeft());
        did = 'idle';
      } else {
        // Rule book / shortcuts sheet with "?" key.
        await page.keyboard.press('?');
        await page.waitForTimeout(1200);
        await shot('keys');
        await page.keyboard.press('Escape');
        await page.waitForTimeout(300);
        did = 'keys';
      }
      if (did) { await page.waitForTimeout(300); continue; }
    }
    if (st.btns.some((b) => /^(Next hand|See results)/.test(b))) {
      await page.waitForTimeout(1500); await shot('summary');
      console.log('HANDRESULT', await page.evaluate(() => { const g = window.jongclub.match.game; const r = g.state.phase.result; return JSON.stringify({ type: r?.type, winner: r?.winner, pts: r?.score?.points, deltas: r?.deltas }); }).catch((e) => e.message));
      const before = await page.evaluate(() => [...document.querySelectorAll('button')].filter((b) => /^(Next hand|See results)/.test(b.textContent.trim())).map((b) => [b.className, b.closest('[hidden]') ? 'H' : '', JSON.stringify(b.getBoundingClientRect())]));
      console.log('SUMMARY layout', JSON.stringify(await page.evaluate(() => { const o = document.querySelector('.overlay:not([hidden])'); const c = o?.querySelector('.card.hand-result'); const sc = (e) => e && { cls: e.className.slice(0, 40), sh: e.scrollHeight, ch: e.clientHeight, ov: getComputedStyle(e).overflowY, r: JSON.stringify(e.getBoundingClientRect()) }; return { o: sc(o), c: sc(c), vh: innerHeight, btnrow: sc(c?.querySelector('.btn-row')) }; })));
      await shot('summary-full');
      did = await realClick(/^(Next hand|See results)/); done++;
      await page.waitForTimeout(3000);
      console.log('NEXT clicked', did, JSON.stringify(before), 'now', JSON.stringify(await page.evaluate(() => [window.jongclub.match?.game.state.phase.kind, window.jongclub.match?.game.state.handNumber, location.hash])));
      if (done >= +HANDS) { await page.waitForTimeout(4000); await shot('after'); console.log('after btns', (await page.evaluate(() => [...document.querySelectorAll('button')].filter((b) => b.offsetParent).map((b) => b.textContent.trim().slice(0, 20)).slice(0, 10)))); break; }
    } else if (st.ph === 'turn' && st.mine) {
      did = await realClick(/^(Mahjong|Mah Jongg|Hu|Tsumo|Ron|Declare)/) || (st.btns.some((b) => /^Draw a tile/.test(b)) ? await realClick(/^Draw a tile/) : null);
      if (!did && rnd() < 0.5) did = await realClick(/^(Riichi|Kong|Kan|Gang)\b/);
      if (!did && st.inter > 0) {
        did = await page.evaluate(() => { const t = window.jongclub.match.table; const ids = [...t.interactive]; const id = ids[Math.floor(Math.random() * ids.length)]; t.onTileClick?.(id); return id; });
        await page.waitForTimeout(200);
        did = (await realClick(/^(Discard|Riichi: discard)/)) || did;
      }
      if (!did) did = await click(/^(Skip|Discard)/);
    } else if (st.ph === 'claims' && st.myClaim) {
      did = await realClick(/^(Mahjong|Mah Jongg|Ron|Hu)\b/);
      if (!did && rnd() < 0.6) did = await realClick(/(Pung|Pong|Pon|Chow|Chi|Kong|Kan|Gang)$/);
      if (did) { await page.waitForTimeout(400); const w = await click(/^(Call anyway)/); if (w) console.log('callwarning ->', w); }
      if (!did) did = await realClick(/^Pass$/);
    } else if (!['turn', 'claims', 'handOver', 'dealing'].includes(st.ph)) {
      did = await click(/^(Use JongBot|Start play|Start the exchanges|Give the tiles|Swap with the wall|Pass three|Pass again|Keep it at one|Play Small Cards|No Tic-Tac-Toe|No wall exchange|Continue|Keep playing|Skip ›|OK|Done)/);
      if (!did && still > 3) did = await click(/^(Pass|Swap|Start|Choose|Keep|Give|Next|Confirm)/);
      if (!did && still > 6) console.log('no action for phase', st.ph, st.btns.slice(0, 10));
    }
    if (did && process.env.VERBOSE) console.log(step, st.ph, '->', did);
    if (step % 80 === 0) console.log('progress', step, JSON.stringify({ ph: st.ph, wall: st.wall, hand: st.hand, done, act: st.act }));
    await page.waitForTimeout(350);
  }
  console.log('RESULT', variation, 'hands', done, 'errors', errs.length, 'secs', Math.round((Date.now() - t0) / 1000));
  await browser.close();
})();
