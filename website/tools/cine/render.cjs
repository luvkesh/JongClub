// node render.cjs config.json outdir [fps] [frames-only-first-N]
const { chromium } = require('playwright'); const fs = require('fs'); const http = require('http'); const path = require('path');
(async () => {
  const [cfg, out, FPS = '30', N] = process.argv.slice(2); const C = JSON.parse(fs.readFileSync(cfg));
  fs.mkdirSync(out, { recursive: true });
  const srv = http.createServer((q, r) => { const f = path.join(process.cwd(), decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200); r.end(d); } }); }).listen(0);
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: C.w, height: C.h } });
  p.on('console', (m) => m.type() === 'error' && console.log('console:', m.text().slice(0, 2000)));
  await p.goto(`http://127.0.0.1:${port}/cine.html?c=${cfg}`); await p.waitForFunction('window.ready', null, { timeout: 120000 });
  const total = Math.round(C.dur * +FPS), n = N ? +N : total; const stepN = N ? Math.floor(total / n) : 1;
  for (let i = 0; i < n; i++) { const f = i * stepN; await p.evaluate((t) => window.frame(t), f / total); await p.screenshot({ path: `${out}/f${String(i).padStart(4, '0')}.png`, clip: { x: 0, y: 0, width: C.w, height: C.h } }); }
  console.log('frames', n); await b.close(); srv.close();
})();
