// Long-press tips on touch: node perf/qa2-b12-tips.cjs URL
// Presses and holds a header button with a real touch (CDP) and reports whether its name plaque shows;
// then a quick tap must not show it.
const pw = require('playwright');
const [url = 'http://localhost:4173'] = process.argv.slice(2);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: 393, height: 852 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
  await page.addInitScript(() => { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); });
  await page.goto(url + '#collection'); await page.waitForFunction(() => window.jongclub, null, { timeout: 240000 }); await page.waitForTimeout(1500);
  const t = await page.evaluate(() => {
    const e = [...document.querySelectorAll('[title], [data-tip]')].find((e) => { const r = e.getBoundingClientRect(); return r.width > 10 && r.top > 0 && r.bottom < innerHeight - 90 && !e.closest('[data-no-tips]'); });
    if (!e) return null; const r = e.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2, tip: e.getAttribute('title') || e.getAttribute('data-tip'), tag: e.outerHTML.slice(0, 80) };
  });
  console.log('target', JSON.stringify(t));
  const cdp = await ctx.newCDPSession(page);
  const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  const shown = () => page.evaluate(() => { const p = document.querySelector('.mj-tip'); return !!p && !p.hidden && p.classList.contains('on') ? p.textContent : null; });
  await touch('touchStart', t.x, t.y); await page.waitForTimeout(900);
  const hold = await shown();
  await touch('touchEnd'); await page.waitForTimeout(100);
  console.log('long press shows tip:', hold ?? 'NO (bug)');
  await page.evaluate(() => document.querySelector('.mj-tip')?.classList.remove('on'));
  await page.waitForTimeout(4000);
  if (process.env.DEBUG) await page.evaluate(() => { window.__ev = []; for (const t of ['pointerover', 'pointerdown', 'pointerup', 'pointerout', 'click', 'focusin', 'mouseover']) document.addEventListener(t, (e) => window.__ev.push(t + ':' + (e.pointerType || '') + ':' + Math.round(performance.now())), true); });
  await touch('touchStart', t.x, t.y); await page.waitForTimeout(60); await touch('touchEnd'); await page.waitForTimeout(900);
  console.log('quick tap shows tip:', (await shown()) ?? 'no (good)');
  if (process.env.DEBUG) console.log(await page.evaluate(() => window.__ev.join(' ')));
  await ctx.close(); await browser.close();
})();
