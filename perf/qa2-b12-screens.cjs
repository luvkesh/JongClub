// Touch-device sweep: node perf/qa2-b12-screens.cjs URL OUTDIR [device,...]
// Visits every screen at phone/tablet sizes with touch emulation and lists clipped text, sideways overflow,
// overlapping buttons and elements outside the viewport.
const pw = require('playwright');
const fs = require('fs');
const [url = 'http://localhost:4173', out = '/tmp/b12', only] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const DEV = {
  iphone15: { w: 393, h: 852, m: true }, iphone15L: { w: 852, h: 393, m: true },
  android: { w: 360, h: 740, m: true }, androidL: { w: 740, h: 360, m: true },
  ipadP: { w: 820, h: 1180, m: true }, ipadL: { w: 1180, h: 820, m: true },
  split507: { w: 507, h: 820, m: true }, split678: { w: 678, h: 820, m: true },
};
const SCREENS = ['home', 'play', 'versions', 'learn', 'passport', 'club', 'collection', 'profile', 'daily', 'tournaments', 'atelier', 'seasons', 'minigames', 'store'];
const probe = () => {
  const vis = (e) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && +cs.opacity > 0.05 && !e.closest('[hidden]'); };
  const name = (e) => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + ' "' + (e.textContent || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 30) + '"';
  const res = [];
  const W = innerWidth;
  if (document.documentElement.scrollWidth > W + 1) res.push('PAGE sideways scroll ' + document.documentElement.scrollWidth);
  for (const e of document.querySelectorAll('button, a, [role=button], h1, h2, h3, h4, label, .pill, .chip, input, select')) {
    if (!vis(e)) continue;
    const r = e.getBoundingClientRect();
    // outside viewport sideways, unless inside a horizontally scrolling parent
    let p = e.parentElement, scroller = false;
    while (p) { const cs = getComputedStyle(p); if (/(auto|scroll|hidden)/.test(cs.overflowX) && p.scrollWidth > p.clientWidth + 1) { scroller = true; break; } p = p.parentElement; }
    if (!scroller && (r.left < -1 || r.right > W + 1)) res.push('OFFSCREEN ' + name(e) + ` ${Math.round(r.left)}..${Math.round(r.right)}`);
    const cs = getComputedStyle(e);
    if (e.tagName !== 'INPUT' && e.tagName !== 'SELECT' && (e.scrollWidth > e.clientWidth + 2) && cs.overflow !== 'visible' && e.clientWidth > 0 && cs.textOverflow !== 'ellipsis') res.push('CLIPPED ' + name(e) + ` ${e.scrollWidth}>${e.clientWidth}`);
  }
  const btns = [...document.querySelectorAll('button, a[href], [role=button], input, select')].filter(vis);
  for (let a = 0; a < btns.length; a++) for (let b = a + 1; b < btns.length; b++) {
    const x = btns[a], y = btns[b]; if (x.contains(y) || y.contains(x)) continue;
    if (x.closest('.tabbar') || y.closest('.tabbar')) continue;
    const p = x.getBoundingClientRect(), q = y.getBoundingClientRect();
    const ox = Math.min(p.right, q.right) - Math.max(p.left, q.left), oy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
    if (ox > 4 && oy > 4) {
      // only count when both visible at the same point (top element test)
      const cx = Math.max(p.left, q.left) + ox / 2, cy = Math.max(p.top, q.top) + oy / 2;
      if (cy < 0 || cy > innerHeight) continue;
      const t = document.elementFromPoint(cx, cy);
      res.push('OVERLAP ' + name(x) + ' X ' + name(y) + ` (${Math.round(ox)}x${Math.round(oy)}) top=${t ? name(t) : '-'}`);
    }
  }
  return res;
};
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const [dn, d] of Object.entries(DEV)) {
    if (only && !only.split(',').includes(dn)) continue;
    const ctx = await browser.newContext({ viewport: { width: d.w, height: d.h }, deviceScaleFactor: 1, hasTouch: true, isMobile: d.m, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1' });
    const page = await ctx.newPage();
    await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
    page.on('pageerror', (e) => console.log(dn, 'PAGEERR', e.message));
    await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
    await page.goto(url); await page.waitForFunction(() => window.jongclub, null, { timeout: 240000 }); await page.waitForTimeout(1500);
    for (const s of SCREENS) {
      await page.evaluate((s) => window.jongclub.go(s), s); await page.waitForTimeout(500);
      const r = await page.evaluate(probe);
      const seen = new Set();
      for (const x of r) { const k = x.replace(/\d+/g, '#'); if (seen.has(k)) continue; seen.add(k); console.log(dn, s, x); }
      await page.screenshot({ path: `${out}/${dn}-${s}.png` });
    }
    await ctx.close();
  }
  await browser.close();
})();
