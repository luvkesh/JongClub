// Browser checks for the built website (Playwright).
//   node website/tools/qa-site.mjs [ADDRESS] [-v] [CHECK ...]      (without an address it serves website/ itself)
// CHECK, to run only some: sections, languages, stills, hand, away, opening, mei.
// 1. Every section on a phone and on a computer: no failed request, no error, each film comes in.
// 2. Every language on a small phone, a phone (upright and on its side), an iPad and a computer: nothing wider than the screen, no word
//    cut off or outside its picture, every picture one screen high, beside a tile or a friend the words keep to their own side, and
//    none of them lies on a face, or on tiles that are to be read, in the film behind it.
// 3. Every film's still is the film's own first frame, colours included (another picture would show as a jump when the film comes in).
// 4. The hand that is won in three taps: a wrong tile changes nothing, the three right ones win it.
// 5. A phone takes the drawing memory back while the page is away: the stills stand in, and the live tiles have their faces and
//    their light again once it is given back.
// 6. The opening names the room it shows; a tap goes on to the next.
// 7. Mei speaks when she is asked to, of the picture on the screen, and stops when she is tapped; her words fit in every language.
//    The same when the page is shown inside another one.
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { createReadStream, existsSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const SITE = join(dirname(fileURLToPath(import.meta.url)), '..'), LINES = JSON.parse(readFileSync(join(SITE, 'src', 'tour.json'), 'utf8')), talk = process.argv.includes('-v');
let base = process.argv.slice(2).find((a) => a.startsWith('http')), server;
if (!base) {
  // (a film can only be wound on from a server that sends parts of a file, as the live site does)
  const TYPE = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', mp4: 'video/mp4', webp: 'image/webp', svg: 'image/svg+xml', jpg: 'image/jpeg', woff2: 'font/woff2', mp3: 'audio/mpeg' };
  server = createServer((q, r) => {
    const f = join(SITE, normalize(decodeURIComponent(q.url.split('?')[0])).replace(/\/$/, '/index.html'));
    if (!f.startsWith(SITE) || !existsSync(f) || statSync(f).isDirectory()) { r.writeHead(404).end(); return; }
    const n = statSync(f).size; if (!n) { r.writeHead(503).end(); return; } // (being written just now)
    const h = { 'Content-Type': TYPE[f.split('.').pop()] ?? 'application/octet-stream', 'Accept-Ranges': 'bytes' }, m = /bytes=(\d+)-(\d*)/.exec(q.headers.range ?? '');
    const a = m ? +m[1] : 0, z = m?.[2] ? Math.min(n - 1, +m[2]) : n - 1;
    r.writeHead(m ? 206 : 200, { ...h, 'Content-Length': z - a + 1, ...(m && { 'Content-Range': `bytes ${a}-${z}/${n}` }) });
    createReadStream(f, { start: a, end: z }).pipe(r);
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  base = `http://127.0.0.1:${server.address().port}/`;
}
const fails = [], note = (s) => talk && console.log(s);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const open = async (name, width, height, more = {}) => {
  const c = await b.newContext({ viewport: { width, height }, isMobile: width < 1100, hasTouch: width < 1100, ...more });
  const p = await c.newPage();
  p.on('response', (r) => r.status() >= 400 && fails.push(`${name}: ${r.status()} ${r.url()}`));
  p.on('pageerror', (e) => fails.push(`${name}: page error: ${e.message}`));
  await p.goto(base, { waitUntil: 'load' });
  return p;
};
const see = (p, id) => p.evaluate((i) => document.getElementById(i).scrollIntoView({ behavior: 'instant', block: 'start' }), id);
const sections = ['opening', 'tiles', 'learn', 'rooms', 'play', 'club', 'minigames', 'about'];

const everySection = async (name, w, h) => {
  const p = await open(name, w, h);
  // a still lies exactly under its film: in another place, or larger, it would jump when the film comes in
  (await p.evaluate(() => [...document.querySelectorAll('.film')].flatMap((f) => {
    const at = (e) => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return [r.left, r.top, r.width, r.height].map(Math.round).join(' ') + `, ${c.objectFit} ${c.objectPosition}`; }, [x, y] = ['img', 'video'].map((t) => at(f.querySelector(t)));
    return x === y ? [] : [`the still of ${f.closest('section').id} does not lie under its film (${x}; ${y})`];
  }))).forEach((x) => fails.push(`${name}: ${x}`));
  for (const id of sections) {
    await see(p, id);
    const film = id === 'rooms' ? '#deck .mid video' : `#${id} video`;
    if (await p.locator(film).count()) await p.waitForFunction((s) => document.querySelector(s)?.classList.contains('on'), film, { timeout: 30000 }).catch(() => fails.push(`${name}: the film of ${id} does not come in`));
  }
  note(`${name}: every section seen`);
  await p.context().close();
};

const LANGS = ['en', 'hi', 'zh-Hans', 'zh-Hant', 'ja', 'ar'];
// Where the faces and the tiles are in each film (tools/cine/shot.ts), as parts of its width and height: left, top, right, bottom.
const CLEAR = {
  opening: { up: [[0.45, 0.33, 0.55, 0.39], [0, 0.62, 1, 0.7]], wide: [[0.14, 0.45, 0.21, 0.56], [0.8, 0.45, 0.87, 0.56], [0.48, 0.41, 0.53, 0.47], [0.17, 0.7, 0.79, 0.85]] },
  play: { up: [[0, 0.6, 1, 0.72]], wide: [[0.17, 0.6, 1, 0.8]] },
  club: { up: [[0.38, 0.19, 0.58, 0.33], [0.36, 0.5, 0.56, 0.65]], wide: [[0.62, 0.27, 0.72, 0.42], [0.61, 0.63, 0.69, 0.82]] },
  about: { up: [[0.43, 0.43, 0.58, 0.52], [0, 0.68, 1, 0.775]], wide: [[0.64, 0.33, 0.71, 0.46]] },
};
const everyLanguage = async (name, w, h) => {
  const p = await open(name, w, h, { reducedMotion: 'reduce' });
  await p.evaluate(() => document.fonts.ready);
  for (const lang of LANGS) {
    await p.evaluate((l) => document.querySelector(`[data-lang="${l}"]`).click(), lang);
    await p.waitForTimeout(250);
    const bad = await p.evaluate(([ids, lines, clear]) => {
      const out = [], W = document.documentElement.clientWidth;
      const bar = document.getElementById('guide-bar'), line = document.getElementById('guide-line');
      for (const t of lines) {
        line.textContent = window.__t(t);
        const r = bar.getBoundingClientRect();
        if (r.left < 0 || r.right > W || r.height > 92 || line.scrollWidth > line.clientWidth + 1) out.push(`Mei's words do not fit: "${line.textContent}" (${Math.round(r.width)} x ${Math.round(r.height)})`);
      }
      if (document.documentElement.scrollWidth > W) out.push(`the page is ${document.documentElement.scrollWidth} wide`);
      const shown = (e) => e.checkVisibility({ visibilityProperty: true }) && e.getBoundingClientRect().width > 0;
      const H = Math.max(innerHeight, 540), side = innerWidth >= 560 && innerWidth >= innerHeight, rtl = document.documentElement.dir === 'rtl';
      for (const id of ids) {
        const sec = document.getElementById(id), s = sec.getBoundingClientRect();
        if (id !== 'about' && s.height > (side ? innerHeight : H) + 2) out.push(`${id} is higher than the screen: ${Math.round(s.height)} of ${innerHeight}`);
        for (const e of side ? sec.querySelectorAll('.tiles .big, .tiles-name, .club .words > *') : []) {
          const g = document.createRange(); g.selectNodeContents(e); const r = g.getBoundingClientRect(), left = id === 'club' || !rtl;
          if (left ? r.right > W * 0.5 : r.left < W * 0.5) out.push(`${id}: "${e.textContent.trim().slice(0, 24)}" reaches into the picture`);
        }
        for (const e of sec.querySelectorAll('.big, .btn, .line, .way, .tiles-name, .mei b, .club-row li, .mini-grid span, figcaption, .opening-room b, .about p, .about a')) {
          if (!shown(e) || e.closest('dialog')) continue;
          const r = e.getBoundingClientRect(), say = `${id}: "${e.textContent.trim().slice(0, 40)}"`;
          if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).display !== 'inline') out.push(`${say} is cut off`);
          if (!e.closest('.rail, .deck') && (r.left < -1 || r.right > W + 1)) out.push(`${say} leaves the screen`);
          if (r.top < s.top - 1 || r.bottom > s.bottom + 1) out.push(`${say} leaves its picture`);
        }
        // the words of a picture do not lie on each other
        const rows = [...sec.querySelectorAll('.big, .words > *, .opening-mark, .head')].filter((e) => shown(e) && !e.querySelector('.big') && !e.closest('dialog')).map((e) => {
          const g = document.createRange(); g.selectNodeContents(e); if (!e.firstChild) return [e, e.getBoundingClientRect()];
          const r = g.getBoundingClientRect(), air = (g.getClientRects()[0].height - parseFloat(getComputedStyle(e).fontSize)) / 2, k = e.matches('.big') ? Math.max(0, air) : 0; // (what a face keeps free above and below its letters)
          return [e, { left: r.left, right: r.right, top: r.top + k, bottom: r.bottom - k }];
        });
        const touch = (a, c, by) => a.left < c.right - 2 && c.left < a.right - 2 && a.top < c.bottom - by && c.top < a.bottom - by;
        // nor on a face, nor on the tiles to be read: where those stand on this screen
        const wide = matchMedia('(min-aspect-ratio: 1/1)').matches, film = clear[id] && sec.querySelector('.film img');
        if (film) {
          const f = film.getBoundingClientRect(), [w, h] = wide ? [16, 9] : [9, 16], k = Math.max(f.width / w, f.height / h), [px, py] = getComputedStyle(film).objectPosition.split(' ').map((v) => parseFloat(v) / 100);
          const x = f.left + (f.width - w * k) * px, y = f.top + (f.height - h * k) * py;
          for (const [l, t, r, u] of clear[id][wide ? 'wide' : 'up']) for (const [e, a] of rows) if (touch(a, { left: x + l * w * k, right: x + r * w * k, top: y + t * h * k, bottom: y + u * h * k }, 2)) out.push(`${id}: "${(e.textContent.trim() || e.className).slice(0, 24)}" lies on a face or a tile of the film`);
        }
        rows.forEach(([x, a], i) => rows.slice(i + 1).forEach(([y, c]) => { if (!x.contains(y) && !y.contains(x) && touch(a, c, 3)) out.push(`${id}: "${x.textContent.trim().slice(0, 24)}" lies on "${y.textContent.trim().slice(0, 24)}"`); }));
      }
      return out;
    }, [sections, Object.values(LINES), CLEAR]);
    bad.forEach((x) => fails.push(`${name}, ${lang}: ${x}`));
  }
  note(`${name}: ${LANGS.length} languages seen`);
  await p.context().close();
};

const stills = async () => {
  const p = await open('stills', 1280, 720);
  const off = await p.evaluate(async () => {
    const pairs = [...document.querySelectorAll('.film')].flatMap((f) => {
      const img = f.querySelector('img'), wide = f.querySelector('source');
      return [['up', img.getAttribute('src')], ...(wide ? [['wide', wide.getAttribute('srcset')]] : [])].flatMap(([k, still]) => [k, k + 'Big'].filter((x) => f.dataset[x]).map((x) => [still, f.dataset[x]]));
    });
    // (both brought to the still's size, then made smaller by halves, so that fine detail is averaged and not left out)
    const pixels = async (el, w, h) => {
      let m = await createImageBitmap(el, { resizeWidth: w, resizeHeight: h, resizeQuality: 'high' }); while (m.width > 320) m = await createImageBitmap(m, { resizeWidth: m.width >> 1, resizeHeight: m.height >> 1, resizeQuality: 'medium' });
      const c = document.createElement('canvas'); c.width = c.height = 160; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(m, 0, 0, 160, 160); return g.getImageData(0, 0, 160, 160).data;
    };
    const once = (el, ok, src) => new Promise((yes, no) => { el.addEventListener(ok, yes, { once: true }); el.addEventListener('error', () => no(new Error(src)), { once: true }); el.src = src; });
    const out = [];
    for (const [still, film] of pairs) {
      const img = new Image(), v = document.createElement('video'); v.muted = true; v.preload = 'auto';
      await Promise.all([once(img, 'load', still), once(v, 'loadeddata', film)]);
      const at = [img.naturalWidth, img.naturalHeight], x = await pixels(img, ...at), y = await pixels(v, ...at), shade = [0, 0, 0]; let sum = 0;
      for (let i = 0; i < x.length; i++) if (i % 4 < 3) { shade[i % 4] += y[i] - x[i]; sum += Math.abs(y[i] - x[i]); }
      v.removeAttribute('src'); v.load();
      out.push([still, film, sum / (x.length * 0.75), Math.max(...shade.map((n) => Math.abs(n))) / (x.length / 4)]);
    }
    return out;
  });
  off.forEach(([, f, n, shade]) => note(`${n.toFixed(1)} apart, shade ${shade.toFixed(1)}: ${f.split('?')[0]}`));
  if (off.length < 4 * 4 + 13) fails.push(`only ${off.length} films with a still were found`);
  for (const [still, film, diff, shade] of off) if (diff > 4 || shade > 3) fails.push(`${still} is not the first frame of ${film} (${diff.toFixed(1)} levels apart, its shade ${shade.toFixed(1)})`);
  await p.context().close();
};

const winning = async () => {
  const p = await open('the hand', 390, 664);
  await see(p, 'learn');
  const taps = p.locator('#taps button'), on = () => p.waitForFunction(() => !document.getElementById('taps').hidden, null, { timeout: 60000 });
  const done = () => p.locator('#pips .done').count();
  await on(); await taps.nth(0).click(); await p.waitForTimeout(600);
  if (await done()) fails.push('the hand: a wrong tile was taken');
  for (const [i, n] of [[0, 1], [1, 0], [2, 2]]) { await on(); await taps.nth(n).click(); await p.waitForFunction((k) => document.querySelectorAll('#pips .done').length === k, i + 1, { timeout: 15000 }).catch(() => fails.push(`the hand: step ${i + 1} was not taken`)); }
  await p.waitForSelector('#learn-won:visible', { timeout: 30000 }).catch(() => fails.push('the hand: three right tiles do not win it'));
  note('the hand is won');
  await p.context().close();
};

const away = async () => {
  const p = await open('the page away', 390, 664, { reducedMotion: 'reduce' }), look = (sel) => p.locator(sel).screenshot().then((x) => x.toString('base64'));
  p.on('console', (m) => /INVALID_/.test(m.text()) && fails.push(`the page away: ${m.text()}`));
  for (const [id, sel] of [['tiles', '#turntable'], ['learn', '#lesson']]) {
    await see(p, id); await p.waitForSelector(`${sel}.on`, { timeout: 60000 });
    if (id === 'learn') await p.waitForFunction(() => !document.getElementById('taps').hidden, null, { timeout: 60000 });
    const before = await look(sel), stands = () => p.evaluate((i) => document.getElementById(i).classList.contains('no-live'), id);
    await p.evaluate((q) => { const g = document.querySelector(q).getContext('webgl2'); window.__memory = g.getExtension('WEBGL_lose_context'); window.__memory.loseContext(); }, sel);
    await p.waitForTimeout(3400); if (!(await stands())) fails.push(`the page away: nothing stands in for ${id}`);
    await p.evaluate(() => window.__memory.restoreContext()); await p.waitForTimeout(2500); if (await stands()) fails.push(`the page away: ${id} does not come back`);
    const apart = id === 'learn' && await p.evaluate(async (two) => {
      const [a, c] = await Promise.all(two.map(async (x) => { const m = await createImageBitmap(await (await fetch('data:image/png;base64,' + x)).blob()), k = Object.assign(document.createElement('canvas'), { width: 80, height: 120 }).getContext('2d'); k.drawImage(m, 0, 0, 80, 120); return k.getImageData(0, 0, 80, 120).data; }));
      return a.reduce((n, v, i) => n + Math.abs(v - c[i]), 0) / (a.length * 0.75);
    }, [before, await look(sel)]);
    if (apart > 8) fails.push(`the page away: the hand does not look as before (${apart.toFixed(1)} levels apart)`);
    note(`the page away: ${id} comes back${apart === false ? '' : `, ${apart.toFixed(1)} levels apart`}`);
  }
  await p.context().close();
};

const opening = async () => {
  const p = await open('the opening', 390, 664);
  await p.waitForFunction(() => document.querySelector('#opening video').classList.contains('on'), null, { timeout: 30000 });
  const room = () => p.textContent('#room-name'), rooms = await p.evaluate(() => [...document.querySelectorAll('#room-ticks i')].map((i) => i.dataset.room));
  const first = await room();
  await p.locator('#room-next').click({ position: { x: 190, y: 300 } });
  const next = rooms[(rooms.indexOf(first) + 1) % rooms.length], after = rooms[(rooms.indexOf(first) + 2) % rooms.length];
  await p.waitForFunction((n) => n.includes(document.getElementById('room-name').textContent), [next, after], { timeout: 5000 }).catch(async () => fails.push(`the opening: a tap in ${first} leads to ${await room()}`));
  note(`the opening: ${first}, then ${await room()}`);
  await p.context().close();
};

// (framed: inside another page, as an artifact is shown, where observers and the window's own measures behave differently)
const guide = async (framed) => {
  const p = await open('Mei', 390, 664), who = framed ? 'Mei, inside another page,' : 'Mei';
  if (framed) {
    // (the other page comes from another address: only then does a browser treat the frame as a stranger)
    await p.goto(new URL('terms.html', base.replace('127.0.0.1', 'localhost')).href);
    await p.evaluate((src) => { document.body.innerHTML = `<iframe src="${src}" allow="autoplay" style="border:0;position:fixed;inset:0;width:100vw;height:100vh"></iframe>`; }, base);
  }
  const f = framed ? await (await p.waitForSelector('iframe')).contentFrame() : p; await f.waitForSelector('#guide'); await f.waitForLoadState();
  const says = (k) => f.waitForFunction((t) => document.querySelector('#guide-bar.on') && document.getElementById('guide-line').textContent === t, LINES[k], { timeout: 15000 }).catch(async () => fails.push(`${who} says nothing about ${k}, but "${await f.textContent('#guide-line')}"`));
  await f.click('#guide'); await says('opening');
  await see(f, 'club'); await says('club');
  await f.click('#guide-bar');
  if (await f.evaluate(() => !!document.querySelector('#guide-bar.on') || document.getElementById('guide').getAttribute('aria-pressed') !== 'false')) fails.push(`${who} does not stop`);
  note(`${who} speaks, and stops`);
  await p.context().close();
};

const only = process.argv.slice(2).filter((a) => !a.startsWith('-') && !a.startsWith('http')), on = (k, f) => (!only.length || only.includes(k) ? f() : null);
try {
  await Promise.all([on('sections', () => everySection('phone', 390, 664)), on('stills', stills)]);
  await Promise.all([on('sections', () => everySection('computer', 1440, 900)), on('hand', winning), on('away', away), on('opening', opening), on('mei', () => guide(false).then(() => guide(true)))]);
  await on('languages', () => Promise.all([everyLanguage('small phone', 320, 568).then(() => everyLanguage('phone', 390, 664)).then(() => everyLanguage('phone on its side', 844, 390)), everyLanguage('iPad', 820, 1106).then(() => everyLanguage('iPad on its side', 1180, 746)), everyLanguage('computer', 1440, 900).then(() => everyLanguage('small phone on its side', 667, 375))]));
} finally { await b.close(); server?.close(); }
const seen = [...new Set(fails)];
console.log(seen.length ? seen.join('\n') : 'website QA: all good');
process.exit(seen.length ? 1 : 0);
