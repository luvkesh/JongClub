// node perf/tiles3d/capture.cjs OUTDIR mode set1,set2 [kinds]   (vite on :5311)
// mode: closeup | portrait | sheet (faces and backs together) | backs | flat (the interface's faces) | dump | dump-carved
// (a carved set for scripts/blender/carved_tile.py: its cut maps, and every side of each tile as the shader has it)
// PLAYWRIGHT=path of playwright or playwright-core, CHANNEL=chrome to use the Chrome that is installed.
const { chromium } = require(process.env.PLAYWRIGHT || '/opt/node-tools/node_modules/playwright');
const fs = require('fs');
(async () => {
  const [out, mode, sets, kinds] = [process.argv[2], process.argv[3], process.argv[4].split(','), process.argv[5]];
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(process.env.CHANNEL ? { channel: process.env.CHANNEL } : { args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 800, height: 600 } });
  p.on('console', (m) => m.type() === 'error' && console.log('console:', m.text()));
  await p.goto('http://localhost:5311/perf/tiles3d/?scale=' + (process.env.SCALE || 4), { timeout: 180000 });
  await p.waitForFunction('window.ready', null, { timeout: 180000 });
  const save = (f, d) => fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64'));
  for (const id of sets) {
    if (mode === 'dump-carved') {
      // Kinds, and b0, b1, ... for tiles that show their back and the part of its picture there.
      const tiles = (kinds || '31,b0').split(',');
      const r = await p.evaluate(([id, ks]) => window.dumpCarved(id, ks), [id, tiles]);
      const d = `${out}/${id}`; fs.mkdirSync(d, { recursive: true });
      for (const k of Object.keys(r.maps)) { save(`${d}/cut-${k}.png`, r.maps[k].cut); save(`${d}/ink-${k}.png`, r.maps[k].ink); }
      fs.writeFileSync(`${d}/carved.json`, JSON.stringify(r.look, null, 1));
      fs.writeFileSync(`${d}/style.json`, JSON.stringify({ style: r.style, finish: {} }, null, 1));
      // Each tile from a piece of its own.
      for (const [i, k] of tiles.entries()) {
        const t = await p.evaluate(([id, k, g]) => window.bareTile(id, k, g), [id, k, 0.07 + ((i * 0.618) % 0.9)]);
        for (const n of Object.keys(t)) save(`${d}/${k}-${n}.png`, t[n]);
      }
    } else if (mode === 'dump') {
      const ks = (kinds || '31').split(',').map(Number);
      const r = await p.evaluate(([id, ks]) => window.dump(id, ks), [id, ks]);
      const d = `${out}/${id}`; fs.mkdirSync(d, { recursive: true });
      for (const k of Object.keys(r.faces)) { save(`${d}/face-${k}.png`, r.faces[k].face); save(`${d}/surface-${k}.png`, r.faces[k].surface); }
      save(`${d}/body.png`, r.body); save(`${d}/back.png`, r.back);
      fs.writeFileSync(`${d}/style.json`, JSON.stringify({ style: r.style, finish: r.finish }, null, 1));
    } else {
      const r = await p.evaluate(([m, id, k]) => window[m](id, k ? Number(k) : undefined), [mode, id, kinds]);
      save(`${out}/${id}-${mode}.${r.startsWith('data:image/webp') ? 'webp' : 'png'}`, r);
    }
    console.log('ok', id);
  }
  await b.close();
})();
