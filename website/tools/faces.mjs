// node website/tools/faces.mjs OUT.png [set=classic-ivory] [scale=2] [labels=1]   (vite on :5311)
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, set = 'classic-ivory', scale = '2', labels = '1'] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage();
p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto('http://127.0.0.1:5311/website/tools/faces.html', { timeout: 180000 });
await p.waitForFunction('window.ready', null, { timeout: 180000 });
await p.waitForTimeout(1500);
const d = await p.evaluate(([s, k, l]) => window.sheet(s, +k, l === '1'), [set, scale, labels]);
fs.writeFileSync(out, Buffer.from(d.split(',')[1], 'base64')); console.log('wrote', out);
await b.close();
