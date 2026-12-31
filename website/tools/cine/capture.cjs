// node website/tools/cine/capture.cjs SHOT OUTDIR [ROOM] [W] [H] [FPS] [OVERLAP_S] [FRAMES] [EVERY] [VARIANT] [TABLE] [TILES] [RACK] [SOFT]   (vite dev server on :4437)
// Writes dur*fps + overlap*fps JPEG frames; website/tools/cine/encode.sh dissolves the overlap into the head and encodes.
// FRAMES limits the count; EVERY > 1 keeps only every n-th frame (quick previews of the whole move).
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
(async () => {
  const [shot, out, room = 'private-club', W = '1920', H = '1080', FPS = '30', OV = '1', N = '', EVERY = '1', VAR = '0', TABLE = 'classic-green', TILES = 'classic-ivory', RACK = 'rack-table', SOFT = '0'] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1 });
  p.on('console', (m) => m.type() === 'error' && console.log('console:', m.text().slice(0, 300)));
  p.on('pageerror', (e) => console.log('pageerror:', String(e).slice(0, 300)));
  await p.goto('http://localhost:4437/website/tools/cine/index.html', { timeout: 180000 });
  await p.waitForFunction('window.ready', null, { timeout: 180000 });
  const dur = await p.evaluate((a) => window.setup(...a), [shot, room, +FPS / +EVERY, +VAR, TABLE, RACK, TILES, +SOFT]);
  await p.waitForTimeout(1500);
  // Warm up: the opening wash runs to its end (virtual time), with real pauses for textures that load late.
  // Nobody sees these frames, so they are drawn small.
  await p.evaluate(() => { window.r.pixelRatioFor = () => 0.12; window.r.resize(); });
  for (let i = 0; i < 8; i++) { await p.evaluate(() => window.warm(2)); await p.waitForTimeout(500); }
  // The room must have arrived and its lamps be all the way up: loaded late, it rose out of the dark in the film's first second.
  const lit = () => p.evaluate(() => { const d = window.r.backdrop; return d.lit ? d.rise >= 1 : !!d.baked || d.room.visible; });
  for (let i = 0; !(await lit()); i++) { if (i > 240) throw new Error(`the room never came: ${room}`); await p.evaluate(() => window.warm(1)); await p.waitForTimeout(500); }
  await p.evaluate(() => { window.r.pixelRatioFor = () => 1; window.r.resize(); });
  const info = await p.evaluate(() => ({ w: window.r.renderer.domElement.width, h: window.r.renderer.domElement.height, q: window.r.quality }));
  const n = N ? +N : Math.round(((dur + +OV) * +FPS) / +EVERY);
  console.log(shot, room, JSON.stringify(info), 'frames', n);
  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const d = await p.evaluate(() => window.step());
    fs.writeFileSync(`${out}/f${String(i).padStart(4, '0')}.jpg`, Buffer.from(d.split(',')[1], 'base64'));
    if (i % 30 === 29) console.log(i + 1, ((Date.now() - t0) / (i + 1) / 1000).toFixed(2) + ' s/frame');
  }
  await b.close();
})();
