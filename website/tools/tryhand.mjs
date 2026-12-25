// Draws the Try a Hand faces with the game's own tiles (the carved Classic Ivory since Dec 2026).
//   npx vite --port 4437   (in the game folder), then
//   node website/tools/tryhand.mjs [outDir=website/assets/tryhand] [set=classic-ivory]
// Writes t0.webp .. t33.webp at 192 x 256 (three times the 64 px the page shows them at).
import { chromium } from '/opt/node-tools/node_modules/playwright/index.mjs';
import { execFileSync } from 'child_process';
import fs from 'fs';
import os from 'os';
import path from 'path';

const [out = 'website/assets/tryhand', set = 'classic-ivory'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
const p = await b.newPage();
p.setDefaultTimeout(300000);
p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto('http://localhost:4437/website/tools/tryhand.html');
const urls = await p.evaluate(async (set) => (await import('/website/tools/tryhand.ts')).faces(set, 2), set);
await b.close();
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tryhand-'));
urls.forEach((u, k) => {
  const png = path.join(tmp, `t${k}.png`);
  fs.writeFileSync(png, Buffer.from(u.split(',')[1], 'base64'));
  // Halve the 384 x 512 drawing with a good filter, then a sharp WebP.
  execFileSync('python3', ['-c', `from PIL import Image;Image.open(${JSON.stringify(png)}).convert('RGB').resize((192,256),Image.LANCZOS).save(${JSON.stringify(path.join(out, `t${k}.webp`))},quality=90,method=6)`]);
});
console.log('wrote', urls.length, 'faces to', out);
