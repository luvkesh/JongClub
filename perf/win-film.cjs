// node win-film.cjs URL OUT W H WINNERSEAT(rel to me: 0 you, 1 right...) SPEED
// Plays a rigged win at the chosen speed and records the camera and the winner's tiles every frame,
// then reports when the camera moved and when the tiles turned (the win shot should glide once, then hold still).
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [url, out, W = '1440', H = '900', WREL = '0', SPEED = 'classic', SLOW = '16'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const HAND = [0, 0, 0, 1, 2, 7, 10, 11, 12, 18, 19, 20, 25], WIN = 18;
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  page.on('pageerror', (e) => console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 3).join(' | ')));
  // Slow motion: window.__setSlow(k) slows the page's clocks and timers k times, so a slow software
  // renderer still draws many frames per second of the animation (switched on once the win is rigged).
  await page.addInitScript(() => {
    const rp = performance.now.bind(performance), rd = Date.now;
    let slow = 1, realBase = rp(), simBase = realBase, dateBase = rd();
    const sim = () => simBase + (rp() - realBase) / slow;
    window.__setSlow = (k) => { const s = sim(); dateBase = dateBase + (s - simBase); realBase = rp(); simBase = s; slow = k; };
    performance.now = sim;
    Date.now = () => dateBase + (sim() - simBase);
    const st = window.setTimeout, si = window.setInterval;
    window.setTimeout = (f, ms, ...a) => st(f, (ms || 0) * slow, ...a);
    window.setInterval = (f, ms, ...a) => si(f, (ms || 0) * slow, ...a);
    const raf = window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame = (cb) => raf(() => cb(sim()));
  });
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.addInitScript((k) => { window.__SLOW = k; }, +SLOW);
  await page.goto(url, { timeout: 300000, waitUntil: 'commit' });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  await page.waitForTimeout(2000);
  await page.evaluate(`(${() => { const app = window.jongclub; app.settings.autoDraw = true; app.settings.speed = SPEED_;
    app.startMatch({ ...app.lastConfig, variation: 'india', houseRules: {}, hints: false, timer: 0, pace: 'untimed', length: 'oneHand' }); }})()`.replace('SPEED_', JSON.stringify(SPEED)));
  let rigged = false, shotN = 0;
  const t0 = Date.now();
  while (Date.now() - t0 < 900000) {
    const st = await page.evaluate(([HAND, WIN, WREL, rigged]) => {
      HAND = HAND.slice();
      const m = window.jongclub.match; if (!m) return { none: true };
      const g = m.game, s = g.state, p = s.phase, n = g.players.length;
      const wseat = (m.me + WREL) % n, before = (wseat + n - 1) % n;
      const vis = (b) => { const r = b.getBoundingClientRect(); return r.width > 0 && !b.disabled; };
      const btns = [...document.querySelectorAll('button')].filter(vis).map((b) => b.textContent.trim());
      if (!rigged && p.kind === 'turn' && p.seat === before && g.players[before].hand.length % 3 === 2) {
        const pl = g.players[wseat];
        const front = s.drawnFromFront;
        // Sources: the live wall (not the back) and the other hands. Each swap keeps every count.
        const srcs = []; for (let i = front + 1; i < s.wall.length - 20; i++) srcs.push([s.wall, i]);
        g.players.forEach((o, k) => { if (k !== wseat) o.hand.forEach((_, i) => srcs.push([o.hand, i])); });
        // Pick the first hand whose tiles can all be found (a kind may be out of reach: discarded, called or in the back wall).
        const avail = (k) => pl.hand.filter((t) => t.kind === k).length + srcs.filter(([arr, i]) => arr[i] && arr[i].kind === k).length;
        const ok = (H, W) => [...new Set([...H, W])].every((k) => avail(k) >= H.filter((x) => x === k).length + (k === W ? 1 : 0));
        const CANDS = [[HAND, WIN], [[1, 1, 1, 3, 4, 5, 9, 10, 11, 21, 22, 23, 15], 15], [[2, 2, 2, 5, 6, 7, 12, 13, 14, 24, 25, 26, 16], 16], [[6, 6, 6, 9, 10, 11, 3, 4, 5, 19, 20, 21, 8], 8]];
        const pick = CANDS.find(([H, W]) => ok(H, W));
        if (!pick) return { fail: 'no candidate hand' };
        HAND = pick[0]; WIN = pick[1];
        const need = HAND.slice(); const keep = [];
        for (const t of pl.hand) { const j = need.indexOf(t.kind); if (j >= 0) { need.splice(j, 1); keep.push(t.id); } }
        for (const k of need) {
          const hi = pl.hand.findIndex((t) => !keep.includes(t.id));
          const src = srcs.find(([arr, i]) => arr[i] && arr[i].kind === k);
          if (!src) return { fail: 'no ' + k };
          const [arr, i] = src; const tmp = arr[i]; arr[i] = pl.hand[hi]; pl.hand[hi] = tmp; keep.push(tmp.id);
        }
        const ws = srcs.find(([arr, i]) => arr[i] && arr[i].kind === WIN && arr !== s.wall || (arr === s.wall && arr[i].kind === WIN));
        if (!ws) return { fail: 'no win tile' };
        { const [arr, i] = ws; const tmp = arr[i]; arr[i] = s.wall[front]; s.wall[front] = tmp; }
        return { rigged: true, wseat };
      }
      return { ph: p.kind, seat: p.seat, me: m.me, btns };
    }, [HAND, WIN, +WREL, rigged]);
    if (st.none) { console.log('ended'); break; }
    if (st.fail) { console.log('FAIL', st.fail); rigged = true; continue; }
    if (st.rigged) {
      rigged = true; console.log('rigged seat', st.wseat);
      await page.evaluate((wseat) => {
        window.__setSlow(+window.__SLOW);
        const film = (window.__film = []);
        const t0 = performance.now();
        const step = () => {
          const m = window.jongclub.match; if (!m) return;
          const t = m.table, c = t.camera.position;
          const p = m.game.players[wseat];
          const ids = [...p.hand].map((x) => x.id);
          // How far the winner's hand tiles have turned: mean angle left to their target (radians).
          let left = 0, n = 0;
          for (const id of ids) { const o = t.tiles.get(id); if (o?.target) { left += o.group.quaternion.angleTo(o.target.quat); n++; } }
          film.push({ t: performance.now() - t0, x: c.x, y: c.y, z: c.z, turn: n ? left / n : 0, over: !!document.querySelector('.hand-result')?.offsetParent, phase: m.game.state.phase.kind });
          requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      }, st.wseat);
      continue;
    }
    if (st.btns.some((b) => /^(Next hand|See results)/i.test(b))) { console.log('summary up'); break; }
    if (st.ph === 'turn' && st.seat === st.me || st.ph === 'claims') {
      const did = await page.evaluate(() => {
        const bs = [...document.querySelectorAll('button')].filter((b) => b.getBoundingClientRect().width > 0 && !b.disabled);
        const w = bs.find((b) => /^(Mahjong|Hu|Declare)/i.test(b.textContent.trim())); if (w) { w.click(); return 'win'; }
        const pass = bs.find((b) => /^Pass$/i.test(b.textContent.trim())); if (pass) { pass.click(); return 'pass'; }
        const t = window.jongclub.match.table; const ids = [...t.interactive];
        if (ids.length) { const id = ids[ids.length - 1]; t.onTileClick?.(id); t.onTileClick?.(id); return 'tile'; }
        const other = bs.find((b) => /^(Discard|Start play|Continue|OK|Done)/.test(b.textContent.trim())); if (other) { other.click(); return 'btn'; }
        return null;
      });
      if (did) console.log('did', did);
    } else {
      // Never press Skip once the win is rigged: that would cut the win sequence short.
      await page.evaluate((rigged) => { const bs = [...document.querySelectorAll('button')].filter((b) => b.getBoundingClientRect().width > 0 && !b.disabled); const o = bs.find((b) => (rigged ? /^(Start play|Continue|OK|Done)$/ : /^(Skip ›|Skip|Start play|Continue|OK|Done|Use JongBot)$/).test(b.textContent.trim())); o?.click(); }, rigged);
    }
    await page.waitForTimeout(rigged ? 700 * +SLOW / 4 : 700);
    if (rigged && process.env.SHOTS) { shotN++; await page.screenshot({ path: `${out}/f${String(shotN).padStart(3, '0')}.png` }).catch(() => {}); }
  }
  await page.waitForTimeout(4000 * +SLOW);
  await page.screenshot({ path: `${out}/summary.png` });
  const film = await page.evaluate(() => window.__film);
  fs.writeFileSync(`${out}/film.json`, JSON.stringify(film));
  // From the frame the game ends: when the camera moves (per-frame step over 0.004) and when the tiles turn.
  const end = film.findIndex((f) => f.phase === 'over' || f.phase === 'ended' || f.turn > 0.05);
  const seg = film.slice(Math.max(0, end - 5));
  const f0 = seg[0]?.t ?? 0;
  let line = '';
  for (let i = 1; i < seg.length; i++) {
    const a = seg[i - 1], b = seg[i];
    const d = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
    line += `${((b.t - f0) / 1000 / 1).toFixed(2)}s cam ${d.toFixed(3)} turn ${b.turn.toFixed(2)}${b.over ? ' SUMMARY' : ''}\n`;
  }
  fs.writeFileSync(`${out}/film.txt`, line);
  console.log(await page.evaluate(() => document.querySelector('.win-hand')?.innerText.replace(/\n/g, ' | ')));
  await page.evaluate(() => document.querySelector('.hide-summary')?.click());
  await page.waitForTimeout(5000);
  await page.screenshot({ path: `${out}/table.png` });
  await browser.close();
})();
