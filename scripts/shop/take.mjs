// Takes The Atelier's pictures of the tables and racks: public/tables/shop/<id>.webp and public/racks/shop/<id>.webp.
//
//   node scripts/shop/take.mjs                   every table and rack (about 10 minutes without a graphics card)
//   node scripts/shop/take.mjs ocean rack-jade   only these
//
// FRAMES (64) says how many frames a picture is the mean of; 12 will do for a look. JOBS (3) is how many are taken at once,
// OUT another folder than public/.

import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { createServer } from 'vite';

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require('playwright'));
} catch {
  ({ chromium } = require('/opt/node-tools/node_modules/playwright'));
}

const { FRAMES = '64', JOBS = '3', OUT = 'public' } = process.env;

// The studio is a page of its own (scripts/shop/index.html). Its server does not follow changes to the files, for a
// page that loads anew halfway loses its picture.
const server = await createServer({ logLevel: 'error', server: { port: 5390, hmr: false, watch: null } });
await server.listen();
const address = `${server.resolvedUrls.local[0]}scripts/shop/index.html`;

async function studio() {
  const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.error(String(e)));
  page.on('console', (m) => m.type() === 'error' && console.error(m.text().slice(0, 600)));
  await page.goto(address);
  await page.waitForFunction(() => window.shop, null, { timeout: 60_000 });
  return { browser, page };
}

const first = await studio();
const { tables, racks } = await first.page.evaluate(() => ({ tables: window.shop.tables, racks: window.shop.racks }));
const asked = process.argv.slice(2);
const list = [...tables.map((id) => ['tables', id]), ...racks.map((id) => ['racks', id])].filter(([, id]) => !asked.length || asked.includes(id));

async function work({ browser, page }) {
  for (let next = list.shift(); next; next = list.shift()) {
    const [what, id] = next;
    const url = await page.evaluate(([w, i, frames]) => window.shop.take(w, i, { frames }), [what, id, +FRAMES]);
    mkdirSync(`${OUT}/${what}/shop`, { recursive: true });
    writeFileSync(`${OUT}/${what}/shop/${id}.webp`, Buffer.from(url.split(',')[1], 'base64'));
    console.log(`${what}/${id}`);
  }
  await browser.close();
}
await Promise.all([work(first), ...Array.from({ length: Math.min(+JOBS, list.length) - 1 }, async () => work(await studio()))]);
await server.close();
