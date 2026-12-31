// Browser checks for the built website (Playwright). Serve website/ first, e.g.
//   python3 -m http.server 4216 -d website   then   node website/tools/qa-site.mjs http://localhost:4216/
// Checks: no failed requests or page errors, no sideways scroll on a 320px phone, and Try a Hand's Skip
// pressed while a discard is flying keeps Mei's winning line (she used to say "The others take their turns."),
// and every film's still is the film's own first frame, colours included (a different one shows through the film as it comes in).
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv[2] || 'http://localhost:4216/';
const fails = [];
const b = await chromium.launch();
try {
  const p = await b.newPage({ viewport: { width: 320, height: 640 }, isMobile: true, hasTouch: true });
  p.on('response', (r) => r.status() >= 400 && fails.push(`${r.status()} ${r.url()}`));
  p.on('pageerror', (e) => fails.push(`page error: ${e.message}`));
  await p.goto(base, { waitUntil: 'load' });
  const sw = await p.evaluate(() => document.documentElement.scrollWidth);
  if (sw > 320) fails.push(`320px phone scrolls sideways (${sw}px wide)`);
  await p.locator('[data-try-hand]').first().click();
  await p.waitForSelector('#th-hand .tt.hint', { timeout: 60000 });
  await p.evaluate(() => { document.querySelector('#th-hand .tt.hint').click(); setTimeout(() => document.querySelector('#th-skip').click(), 60); });
  await p.waitForTimeout(2500);
  const say = await p.textContent('#th-say');
  if (!/5 of Bamboo/.test(say)) fails.push(`Try a Hand after Skip says: ${say}`);
  const d = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await d.goto(base, { waitUntil: 'load' });
  const off = await d.evaluate(async () => {
    const pairs = [];
    document.querySelectorAll('video.cine-video:not(.sc-steam)').forEach((v) => {
      const img = v.parentElement.querySelector('img'), tall = v.parentElement.querySelector('source[media*="max-width"]');
      pairs.push([img.getAttribute('src'), v.dataset.src]);
      if (v.dataset.srcPhone) pairs.push([tall.getAttribute('srcset'), v.dataset.srcPhone]);
    });
    document.querySelectorAll('.ctour').forEach((t) => JSON.parse(t.dataset.clips).forEach((c) => pairs.push([`${c}-poster.jpg`, `${c}.mp4`])));
    document.querySelectorAll('.at-view video.orbit').forEach((v) => pairs.push([v.parentElement.querySelector('img').getAttribute('src'), v.dataset.src]));
    const pixels = async (el) => { const c = document.createElement('canvas'); c.width = 192; c.height = 108; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(await createImageBitmap(el, { resizeWidth: 192, resizeHeight: 108, resizeQuality: 'high' }), 0, 0); return g.getImageData(0, 0, 192, 108).data; };
    const once = (el, ok, src) => new Promise((yes, no) => { el.addEventListener(ok, yes, { once: true }); el.addEventListener('error', () => no(new Error(src)), { once: true }); el.src = src; });
    const out = [];
    for (const [still, film] of pairs) {
      const img = new Image(), v = document.createElement('video'); v.muted = true; v.preload = 'auto';
      await Promise.all([once(img, 'load', still), once(v, 'loadeddata', film)]);
      const x = await pixels(img), y = await pixels(v); let sum = 0; for (let i = 0; i < x.length; i++) sum += Math.abs(x[i] - y[i]);
      v.removeAttribute('src'); v.load();
      out.push([still, film, sum / x.length * 4 / 3]);
    }
    return out;
  });
  if (process.argv.includes('-v')) off.forEach(([a, f, n]) => console.log(n.toFixed(1), f));
  if (off.length < 30) fails.push(`only ${off.length} films with a still were found`);
  for (const [still, film, diff] of off) if (diff > 4) fails.push(`${still} is not the first frame of ${film} (${diff.toFixed(1)} levels apart)`);
} finally { await b.close(); }
console.log(fails.length ? fails.join('\n') : 'website QA: all good');
process.exit(fails.length ? 1 : 0);
