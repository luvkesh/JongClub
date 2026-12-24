// Browser checks for the built website (Playwright). Serve website/ first, e.g.
//   python3 -m http.server 4216 -d website   then   node website/tools/qa-site.mjs http://localhost:4216/
// Checks: no failed requests or page errors, no sideways scroll on a 320px phone, and Try a Hand's Skip
// pressed while a discard is flying keeps Mei's winning line (she used to say "The others take their turns.").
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
} finally { await b.close(); }
console.log(fails.length ? fails.join('\n') : 'website QA: all good');
process.exit(fails.length ? 1 : 0);
