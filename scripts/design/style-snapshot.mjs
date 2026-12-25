// Computed-style snapshot of the game screens and the website, for refactors that
// must not change the look (moving CSS into shared files, renaming tokens).
// Every visible element's computed style is recorded per screen and size; run it
// before and after a change and compare the two files with --diff.
//   npx vite --port 5311 &   python3 -m http.server 4431 -d website &
//   node scripts/design/style-snapshot.mjs out.json [gameUrl|none] [siteUrl|none]
//   [STRIP='"UI Macron", '] node scripts/design/style-snapshot.mjs --diff before.json after.json
// The game is snapshotted in its dark theme unless THEME=light (the website has only the dark one).
import { createRequire } from 'node:module';
import fs from 'node:fs';

if (process.argv[2] === '--diff') {
  // STRIP="text|text" removes expected changes (such as a font added to a stack) before comparing.
  const strip = (process.env.STRIP || '').split('|').filter(Boolean);
  const read = (f) => JSON.parse(strip.reduce((t, x) => t.split(JSON.stringify(x).slice(1, -1)).join(''), fs.readFileSync(f, 'utf8')));
  const a = read(process.argv[3]);
  const b = read(process.argv[4]);
  let n = 0;
  for (const page of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const x = a[page] || {}, y = b[page] || {};
    for (const el of new Set([...Object.keys(x), ...Object.keys(y)])) {
      if (JSON.stringify(x[el]) === JSON.stringify(y[el])) continue;
      if (n++ < 60) {
        if (!x[el] || !y[el]) console.log(`${page} ${el}: ${x[el] ? 'gone' : 'new'}`);
        else for (const k of Object.keys(x[el])) if (x[el][k] !== y[el][k]) console.log(`${page} ${el} ${k}: ${x[el][k]} -> ${y[el][k]}`);
      }
    }
  }
  console.log(n ? `${n} elements differ` : 'identical');
  process.exit(n ? 1 : 0);
}

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const out = process.argv[2] || 'style-snapshot.json';
const game = process.argv[3] || 'http://127.0.0.1:5311/';
const site = process.argv[4] || 'http://127.0.0.1:4431/';
const SIZES = { desktop: [1440, 900], phone: [390, 844] };
const SCREENS = (process.env.SCREENS || 'home,play,learn,club,collection,atelier,profile,daily,minigames,store,settings').split(',');
const PROPS = ['color', 'background-color', 'background-image', 'font-family', 'font-size', 'font-weight', 'font-style', 'letter-spacing', 'line-height', 'text-transform',
  'border-top-color', 'border-top-width', 'border-radius', 'box-shadow', 'text-shadow', 'opacity', 'width', 'height', 'padding', 'margin', 'display', 'gap', 'filter', 'outline-color'];

const grab = (PROPS) => {
  const res = {};
  const path = (el) => {
    const parts = [];
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      let i = 0; for (let s = e.previousElementSibling; s; s = s.previousElementSibling) i++;
      parts.unshift(`${e.tagName.toLowerCase()}${i}`);
    }
    return parts.join('>');
  };
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('svg') && el.tagName.toLowerCase() !== 'svg') continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden') continue;
    const o = {};
    for (const p of PROPS) o[p] = cs.getPropertyValue(p);
    for (const pseudo of ['::before', '::after']) {
      const ps = getComputedStyle(el, pseudo);
      if (ps.content && ps.content !== 'none') for (const p of ['color', 'background-color', 'background-image', 'font-family', 'box-shadow', 'border-top-color']) o[pseudo + p] = ps.getPropertyValue(p);
    }
    res[path(el)] = o;
  }
  return res;
};

const snap = {};
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
for (const [size, [w, h]] of Object.entries(SIZES)) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, hasTouch: w < 1000, isMobile: w < 500, reducedMotion: 'reduce' });
  await ctx.addInitScript((theme) => { try { localStorage.setItem('jongclub.quality.v1', 'low'); localStorage.setItem('jongclub.onboarded', '1'); localStorage.setItem('jongclub.theme.v1', theme); } catch {} }, process.env.THEME === 'light' ? 'light' : 'dark');
  const pg = await ctx.newPage();
  if (game !== 'none') for (const s of SCREENS) {
    await pg.goto(game + '#' + s, { timeout: 120000 });
    await pg.waitForTimeout(3500);
    snap[`game:${s}:${size}`] = await pg.evaluate(grab, PROPS);
  }
  if (site !== 'none') {
    await pg.goto(site, { timeout: 120000 });
    await pg.waitForTimeout(2500);
    snap[`site:${size}`] = await pg.evaluate(grab, PROPS);
  }
  await ctx.close();
}
await b.close();
fs.writeFileSync(out, JSON.stringify(snap));
console.log('wrote', out, Object.keys(snap).length, 'pages');
