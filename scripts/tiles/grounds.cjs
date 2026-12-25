// The ground of every carved set's flat faces, taken from the shader that draws the set on the table:
//   npx vite --port 5311 &
//   node scripts/tiles/grounds.cjs [set ...]
// writes public/tilesets/carved/grounds/<id>.webp (four tiles' worth, two by two; drawn on by drawCarvedFace in
// src/render/carvedFaces.ts). Sets of plain ivory without a frame need none. Run it again when a stuff in
// src/render/tileStuff.ts or a set's `face` or `frame` in src/render/carvedLooks.ts changes.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const fs = require('fs');
const path = require('path');
const out = path.join(__dirname, '../../public/tilesets/carved/grounds');
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage();
  p.on('console', (m) => m.type() === 'error' && console.log(m.text().slice(0, 600)));
  await p.goto('http://localhost:5311/perf/tiles3d/');
  await p.waitForFunction('window.ready');
  const sets = process.argv.length > 2 ? process.argv.slice(2) : await p.evaluate(() => window.grounds);
  for (const id of sets) {
    const url = await p.evaluate((id) => window.ground(id), id);
    const file = path.join(out, `${id}.webp`);
    fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'));
    console.log(id, Math.round(fs.statSync(file).size / 1024) + ' KB');
  }
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
