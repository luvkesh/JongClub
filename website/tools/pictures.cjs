// Stills of the page's own live parts (assets/live/live.js), taken from the built website:
//   node website/tools/pictures.cjs sets [ID ...]     each tile set on its stage, for the row it is chosen from: assets/sets/<id>.webp
//   node website/tools/pictures.cjs lesson            the three-tap hand when it is won, for browsers without 3D: assets/live/lesson*.webp
// Run it again when a tile set changes, comes or goes (src/stages.json), or the lesson does; then build.
const { chromium } = require('playwright');
const fs = require('fs'), http = require('http'), path = require('path');
const SITE = path.join(__dirname, '..'), [what, ...only] = process.argv.slice(2);
const TYPE = { js: 'text/javascript', webp: 'image/webp' };
const PAGE = '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000}canvas{display:block;width:100vw;height:100vh}</style><canvas id="c"></canvas>';
(async () => {
  const s = http.createServer((q, r) => {
    const f = path.join(SITE, path.normalize(q.url.split('?')[0]));
    if (q.url === '/') r.writeHead(200, { 'Content-Type': 'text/html' }).end(PAGE);
    else if (fs.existsSync(f)) { r.writeHead(200, { 'Content-Type': TYPE[f.split('.').pop()] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r); } else r.writeHead(404).end();
  });
  await new Promise((ok) => s.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const open = async (width, height) => {
    const p = await b.newPage({ viewport: { width, height }, deviceScaleFactor: 2 });
    p.on('pageerror', (e) => { console.error(String(e)); process.exitCode = 1; });
    await p.goto(`http://127.0.0.1:${s.address().port}/`);
    return p;
  };
  // (w, h: only the middle of it)
  const keep = async (p, file, q, w, h) => {
    const d = await p.evaluate(([k, w, h]) => {
      const c = document.getElementById('c'), o = document.createElement('canvas'); o.width = w ?? c.width; o.height = h ?? c.height;
      o.getContext('2d').drawImage(c, (o.width - c.width) / 2, (o.height - c.height) / 2);
      return o.toDataURL('image/webp', k);
    }, [q, w, h]);
    fs.writeFileSync(path.join(SITE, file), Buffer.from(d.split(',')[1], 'base64')); console.log(file, Math.round(fs.statSync(path.join(SITE, file)).size / 1024), 'KB');
  };
  if (what === 'sets') {
    const stages = Object.entries(JSON.parse(fs.readFileSync(path.join(SITE, 'src', 'stages.json'), 'utf8')));
    const p = await open(168, 210);
    await p.evaluate(async ([set, look]) => {
      const { turntable } = await import('/assets/live/live.js');
      window.t = await turntable(document.getElementById('c'), { set, ...look }, { still: true, frame: () => ({ x: 0.5, y: 0.5, h: 0.74 }) });
    }, stages[0]);
    for (const [set, look] of stages) if (!only.length || only.includes(set)) {
      await p.evaluate(async ([k, l]) => { await window.t.show({ set: k, ...l }); window.t.still(-0.5); }, [set, look]);
      await keep(p, `assets/sets/${set}.webp`, 0.88, 300, 372);
    }
  } else if (what === 'lesson') {
    for (const [file, w, h] of [['lesson', 390, 664], ['lesson-wide', 960, 600]]) {
      const p = await open(w, h);
      await p.evaluate(async () => { const { lesson } = await import('/assets/live/live.js'); const t = await lesson(document.getElementById('c'), { still: true }); for (const n of [1, 0, 2]) { t.run(3); t.choose(n); } t.run(4); });
      await keep(p, `assets/live/${file}.webp`, 0.84); await p.close();
    }
  } else console.log('sets or lesson?');
  await b.close(); s.close();
})().catch((e) => { console.error(e); process.exit(1); });
