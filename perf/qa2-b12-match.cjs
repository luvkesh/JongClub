// Touch match walk: node perf/qa2-b12-match.cjs URL OUT WxH[,WxH...] (rotates through the sizes mid-match)
const pw = require('playwright');
const fs = require('fs');
const [url = 'http://localhost:4173', out = '/tmp/b12m', sizes = '393x852,852x393,393x852', variation = 'india'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const SZ = sizes.split(',').map((s) => s.split('x').map(Number));
const overlaps = () => {
  const SEL = ['.hud .seat', '.hud .last-discard', '.hud .toast', '.hud .hand-status', '.hud .jongbot', '.hud .action-row button', '.hud .hud-tools > *', '.hud .hud-top', '.hud .tray', '.hud .status-row > *', '.hud button', '.overlay button', '.sheet button'];
  const vis = (e) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 4 && r.height > 4 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05 && !e.closest('[hidden]') && r.bottom > 0 && r.top < innerHeight; };
  const els = []; SEL.forEach((s) => document.querySelectorAll(s).forEach((e) => vis(e) && !els.includes(e) && els.push(e)));
  const name = (e) => (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : e.tagName) + (e.textContent ? ' "' + e.textContent.trim().replace(/\s+/g, ' ').slice(0, 24) + '"' : '');
  const out = [];
  for (const e of els) { const r = e.getBoundingClientRect(); if (r.left < -2 || r.right > innerWidth + 2 || r.bottom > innerHeight + 2 || r.top < -2) out.push('OFFSCREEN ' + name(e) + ` [${Math.round(r.left)},${Math.round(r.top)},${Math.round(r.right)},${Math.round(r.bottom)}] vp ${innerWidth}x${innerHeight}`); }
  for (let a = 0; a < els.length; a++) for (let b = a + 1; b < els.length; b++) {
    const x = els[a], y = els[b]; if (x.contains(y) || y.contains(x)) continue;
    const p = x.getBoundingClientRect(), q = y.getBoundingClientRect();
    const ox = Math.min(p.right, q.right) - Math.max(p.left, q.left), oy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
    if (ox > 6 && oy > 6) out.push(name(x) + ' X ' + name(y) + ` (${Math.round(ox)}x${Math.round(oy)})`);
  }
  return out;
};
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const [W, H] = SZ[0];
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
  page.on('pageerror', (e) => console.log('PAGEERR', e.message));
  page.on('console', (m) => m.type() === 'error' && console.log('CONSOLE', m.text().slice(0, 200)));
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.goto(url); await page.waitForFunction(() => window.jongclub, null, { timeout: 200000 }).catch(async (e) => { await page.screenshot({ path: out + '/boot.png' }); throw e; }); await page.waitForTimeout(1500);
  await page.evaluate((v) => { const a = window.jongclub; a.settings.speed = 'brisk'; a.startMatch({ ...a.lastConfig, variation: v, hints: true, timer: 0, pace: 'untimed', length: 'oneHand' }); }, variation);
  await page.waitForTimeout(4000);
  await page.evaluate(() => { const t = window.jongclub.match?.table; if (t) { t.pixelRatioFor = () => 0.4; t.renderer.setPixelRatio(0.4); } });
  // skip the opening
  for (let i = 0; i < 40; i++) {
    const st = await page.evaluate(() => { const m = window.jongclub.match; const ph = m.game.state.phase; return { kind: ph.kind, seat: ph.seat, me: m.me }; });
    const clicked = await page.evaluate(() => { const b = [...document.querySelectorAll('.hud button, .overlay button')].find((b) => /^(Skip|Start play|Pass|Continue|Draw a tile)/.test(b.textContent.trim()) && b.getBoundingClientRect().width > 0 && !b.disabled); b?.click(); return b?.textContent.trim() ?? null; });
    console.log('step', st.kind, st.seat, st.me, clicked);
    if (st.kind === 'turn' && st.seat === st.me && !clicked) break;
    await page.waitForTimeout(800);
  }
  let k = 0;
  for (const [w, h] of SZ) {
    await page.setViewportSize({ width: w, height: h });
    await page.waitForTimeout(1500);
    const o = await page.evaluate(overlaps);
    console.log(`--- ${w}x${h}`); o.forEach((x) => console.log(x));
    await page.screenshot({ path: `${out}/${k++}-${w}x${h}.png` });
    for (const label of (process.env.SHEETS || 'More,Your hand').split(',')) {
      const ok = await page.evaluate((l) => { const b = [...document.querySelectorAll('.hud button')].find((b) => b.textContent.trim().startsWith(l) && b.getBoundingClientRect().width > 0); b?.click(); return !!b; }, label);
      if (!ok) { console.log('no button', label); continue; }
      await page.waitForTimeout(900);
      const o2 = await page.evaluate(overlaps);
      console.log(`--- ${w}x${h} after ${label}`); o2.forEach((x) => console.log(x));
      await page.screenshot({ path: `${out}/${k++}-${w}x${h}-${label.replace(/\W/g, '')}.png` });
      await page.keyboard.press('Escape'); await page.waitForTimeout(300);
      await page.evaluate(() => document.querySelectorAll('.sheet:not([hidden]) .close, .sheet:not([hidden]) [aria-label=Close]').forEach((b) => b.click()));
      await page.waitForTimeout(300);
    }
  }
  fs.writeFileSync(`${out}/state.txt`, 'ok');
  await ctx.close(); await browser.close();
})();
