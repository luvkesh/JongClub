// Two players meet through Play online on a local relay, play, then one drops and comes back.
// node perf/qa-online.cjs URL RELAY OUTDIR [W H]   (OFF1=15000 OFF2=130000)
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [url, relay, out, W = '1180', H = '820'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const mk = async (name) => {
    const ctx = await browser.newContext({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
    page.on('pageerror', (e) => log(name, 'PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 3).join(' | ')));
    page.on('console', (m) => m.type() === 'error' && !/ERR_TUNNEL|Failed to load resource|ERR_FAILED|ERR_INTERNET_DISCONNECTED|WebSocket/.test(m.text()) && log(name, 'CONSOLE', m.text().slice(0, 200)));
    await page.addInitScript((relay) => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); localStorage.setItem('jongclub.relay.v1', relay); }, relay);
    await page.goto(url, { timeout: 300000 });
    await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
    await page.waitForTimeout(3000);
    return { name, ctx, page, n: 0 };
  };
  const shot = async (p, tag) => { try { await p.page.screenshot({ path: `${out}/${p.name}-${String(p.n++).padStart(2, '0')}-${tag}.png`, timeout: 90000 }); } catch { log('SHOTFAIL', tag); } };
  const btns = (p) => p.page.evaluate(() => [...document.querySelectorAll('button, .lux-card, [role=button]')].filter((b) => { const r = b.getBoundingClientRect(); return r.width > 0 && r.height > 0 && !b.disabled && !b.closest('[inert]') && !b.closest('[hidden]'); }).map((b) => b.textContent.trim().replace(/\s+/g, ' ').slice(0, 40)));
  const click = (p, re) => p.page.evaluate((src) => {
    const re = new RegExp(src, 'i');
    const vis = (b) => { const r = b.getBoundingClientRect(); const cs = getComputedStyle(b); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !b.disabled && !b.closest('[inert]'); };
    const b = [...document.querySelectorAll('button, .lux-card, [role=button]')].filter(vis).find((b) => re.test(b.textContent.trim() || b.getAttribute('aria-label') || ''));
    if (b) { b.click(); return b.textContent.trim().slice(0, 30); }
    return null;
  }, re.source);
  const A = await mk('A'), B = await mk('B');
  log('relay A', await A.page.evaluate(() => !!window.jongclub.club));
  await A.page.evaluate(() => { const s = window.jongclub.settings; s.autoDraw = true; });
  await B.page.evaluate(() => { const s = window.jongclub.settings; s.autoDraw = true; });
  log('A click', await click(A, /^Play Online/));
  await A.page.waitForTimeout(4000); await shot(A, 'waiting');
  log('A btns', (await btns(A)).slice(0, 12));
  log('B click', await click(B, /^Play Online/));
  await B.page.waitForTimeout(4000); await shot(B, 'waiting');
  log('B btns', (await btns(B)).slice(0, 12));
  log('A start', await click(A, /^Start/));
  const step = async (p) => {
    const st = await p.page.evaluate(() => { const m = window.jongclub.match; if (!m) return { none: true }; const ph = m.game.state.phase; return { ph: ph?.kind, mine: ph?.kind === 'turn' && ph.seat === m.me, inter: m.table.interactive.size, hand: m.game.state.handNumber, wall: m.game.state.wall?.length }; }).catch((e) => ({ err: e.message }));
    if (st.none || st.err) return st;
    if (st.mine) {
      const d = await click(p, /^(Mahjong|Hu|Declare)/) || await click(p, /^Draw a tile/);
      if (!d && st.inter) await p.page.evaluate(() => { const t = window.jongclub.match.table; const ids = [...t.interactive]; const id = ids[Math.floor(Math.random() * ids.length)]; t.onTileClick?.(id); t.onTileClick?.(id); });
    } else if (st.ph === 'claims') { await click(p, /^(Mahjong|Hu)\b/) || await click(p, /^Pass\b/); }
    else await click(p, /^(Next hand|See results|Continue|Skip ›|OK|Start play|Use JongBot)/);
    return st;
  };
  const play = async (ms, who = [A, B]) => { const t0 = Date.now(); let last, k = 0; while (Date.now() - t0 < ms) { for (const p of who) last = await step(p); if (++k % 20 === 0) log('watch', JSON.stringify(await step(A)), 'B:', await B.page.evaluate(() => location.hash + ' match:' + !!window.jongclub.match + ' banner:' + (document.querySelector('.conn-banner:not([hidden])')?.textContent || '-') + ' modal:' + (document.querySelector('.modal:not([hidden]), #modal:not([hidden])')?.textContent || '').slice(0, 80))); await A.page.waitForTimeout(500); } return last; };
  await play(40000);
  log('A state', JSON.stringify(await step(A)), 'B state', JSON.stringify(await step(B)));
  await shot(A, 'playing'); await shot(B, 'playing');
  // Short drop.
  log('B offline');
  await B.ctx.setOffline(true);
  await play(+(process.env.OFF1 || 15000), [A]);
  await shot(B, 'offline-short'); await shot(A, 'peer-off');
  log('B banner', await B.page.evaluate(() => { const b = document.querySelector('.conn-banner'); return b && !b.hidden ? b.textContent : null; }));
  await B.ctx.setOffline(false);
  await play(8000);
  log('B banner after', await B.page.evaluate(() => { const b = document.querySelector('.conn-banner'); return b && !b.hidden ? b.textContent : 'hidden'; }), 'toast', await B.page.evaluate(() => document.querySelector('.flash-note, .toast')?.textContent));
  await shot(B, 'back'); await shot(A, 'peer-back');
  await play(20000);
  log('A state', JSON.stringify(await step(A)), 'B state', JSON.stringify(await step(B)));
  // Long drop.
  log('B offline long');
  await B.ctx.setOffline(true);
  await play(+(process.env.OFF2 || 130000), [A]);
  await shot(B, 'gave-up'); await shot(A, 'peer-gone');
  log('B btns', (await btns(B)).slice(0, 12), 'route', await B.page.evaluate(() => location.hash + ' match:' + !!window.jongclub.match));
  await B.ctx.setOffline(false);
  await B.page.waitForTimeout(5000);
  log('B try again', await click(B, /^Try again/));
  await B.page.waitForTimeout(8000); await shot(B, 'try-again');
  log('B btns', (await btns(B)).slice(0, 12), 'match', await B.page.evaluate(() => !!window.jongclub.match));
  await play(40000);
  await shot(B, 'rejoined'); await shot(A, 'end');
  log('A state', JSON.stringify(await step(A)), 'B state', JSON.stringify(await step(B)));
  await browser.close();
})();
