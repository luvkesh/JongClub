// HUD overlap sweep: node perf/qa-hud-overlap.cjs URL OUT variation WxH[,WxH...] [steps]
// Plays a hand at minimal speed and, every step, lists visible HUD pieces that cover each other.
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [url, out, variation, sizes, STEPS = '120'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const sz of sizes.split(',')) {
    const [W, H] = sz.split('x').map(Number);
    const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: W < 1000 || H < 600, isMobile: Math.min(W, H) < 600 });
    const page = await ctx.newPage();
    await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
    page.on('pageerror', (e) => console.log(sz, 'PAGEERR', e.message));
    await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
    await page.goto(url); await page.waitForFunction(() => window.jongclub); await page.waitForTimeout(2000);
    await page.evaluate((v) => { const a = window.jongclub; a.settings.autoDraw = true; a.settings.speed = 'brisk'; a.startMatch({ ...a.lastConfig, variation: v, hints: true, timer: 0, pace: 'untimed', length: 'oneHand' }); }, variation);
    await page.waitForTimeout(3000);
    await page.evaluate(() => { const t = window.jongclub.match?.table; if (t) { t.pixelRatioFor = () => 0.3; t.renderer.setPixelRatio(0.3); } });
    const seen = new Map(); let shots = 0;
    for (let i = 0; i < +STEPS; i++) {
      const r = await page.evaluate(() => {
        const m = window.jongclub.match; if (!m) return { done: true };
        const SEL = ['.hud .seat', '.hud .last-discard', '.hud .toast', '.hud .hand-status', '.hud .jongbot', '.hud .mei-guide, .hud .guide', '.hud .action-row button', '.hud .hud-tools > *', '.hud .hud-top', '.hud .opening', '.hud .conn-banner', '.hud .vc-hint', '.hud .status-row > *'];
        const vis = (e) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 4 && r.height > 4 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05 && !e.closest('[hidden]') && r.bottom > 0 && r.top < innerHeight; };
        const els = []; SEL.forEach((s) => document.querySelectorAll(s).forEach((e) => vis(e) && !els.includes(e) && els.push(e)));
        const name = (e) => (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : e.tagName) + (e.textContent ? ' "' + e.textContent.trim().replace(/\s+/g, ' ').slice(0, 24) + '"' : '');
        const out = [];
        for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
          const x = els[a], y = els[b]; if (x.contains(y) || y.contains(x)) continue;
          const p = x.getBoundingClientRect(), q = y.getBoundingClientRect();
          const ox = Math.min(p.right, q.right) - Math.max(p.left, q.left), oy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
          if (ox > 6 && oy > 6) out.push(name(x) + ' X ' + name(y) + ` (${Math.round(ox)}x${Math.round(oy)})`);
        }
        const ph = m.game.state.phase; const mine = ph.kind === 'turn' && ph.seat === m.me;
        if (mine && m.table.interactive.size) { const ids = [...m.table.interactive]; const id = ids[Math.floor(Math.random() * ids.length)]; m.table.onTileClick?.(id); m.table.onTileClick?.(id); }
        const b = [...document.querySelectorAll('.hud button, .overlay button')].find((b) => /^(Pass|Next hand|See results|Continue|Skip|Use JongBot|Start play|Draw a tile)/.test(b.textContent.trim()) && b.getBoundingClientRect().width > 0 && !b.disabled);
        if (ph.kind === 'handOver') return { out, done: true };
        b?.click();
        return { out };
      }).catch((e) => ({ out: [], err: e.message }));
      for (const o of r.out) { const k = o.replace(/\(\d+x\d+\)/, '').replace(/"[^"]*"/g, '""'); if (!seen.has(k)) { seen.set(k, o); if (shots < 6) await page.screenshot({ path: `${out}/${variation}-${sz}-${shots++}.png` }); console.log(sz, 'OVERLAP', o); } }
      if (r.done) break;
      await page.waitForTimeout(700);
    }
    console.log(sz, 'done', seen.size, 'distinct overlaps');
    await ctx.close();
  }
  await browser.close();
})();
