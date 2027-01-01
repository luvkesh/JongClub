// The pictures of the club's 64 members (src/club/looks.ts), which the lists and the seat plates show:
//   npx vite --port 5311 &  then  node perf/members.cjs [OUT.json [ID,ID…]]
// OUT (public/models/people/members.json) has them all by id, 192 dots square: claude.ai keeps no more than 512 files for a
// page, and a list of the club asks for many at once. Also SHEET=FILE.png for all of them in one picture. PORT.
const pw = require('/opt/node-tools/node_modules/playwright'), fs = require('fs'), path = require('path');
const [out = path.join(__dirname, '../public/models/people/members.json'), only] = process.argv.slice(2), env = process.env, HANDS = 2;
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), made = [];
  await Promise.all([...Array(HANDS).keys()].map(async (hand) => {
    const page = await (await b.newContext({ viewport: { width: 480, height: 360 } })).newPage();
    page.on('console', (m) => m.type() === 'error' && console.log('>', m.text().slice(0, 400)));
    page.on('pageerror', (e) => console.log('!!', String(e.stack || e).slice(0, 600)));
    await page.goto(`http://localhost:${env.PORT || 5311}/`, { waitUntil: 'commit', timeout: 60000 });
    await page.waitForFunction(() => window.jongclub, null, { timeout: 60000 });
    const list = await page.evaluate(async () => {
      window.jongclub.table.renderer.setAnimationLoop(null);
      const P = (window.P = await import('/src/render/portraits.ts'));
      P.portraitStudio(window.jongclub.table.renderer);
      return (window.M = (await import('/src/club/roster.ts')).ROSTER).map((m) => m.id);
    });
    for (const id of list.filter((id, i) => i % HANDS === hand && (!only || only.split(',').includes(id)))) {
      const url = await page.evaluate(async (id) => {
        const big = await window.P.fresh(window.M.find((m) => m.id === id).avatar, 'face', 1024), c = document.createElement('canvas'), g = c.getContext('2d');
        c.width = c.height = 192;
        g.imageSmoothingQuality = 'high';
        g.drawImage(big, 0, 0, 192, 192);
        return c.toDataURL('image/webp', 0.86);
      }, id);
      made.push([list.indexOf(id), id, url]);
    }
  }));
  made.sort((a, b) => a[0] - b[0]);
  const all = { ...(only && fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, 'utf8')) : {}), ...Object.fromEntries(made.map(([, id, url]) => [id, url])) };
  fs.writeFileSync(out, `{\n${Object.entries(all).map(([id, url]) => `"${id}": "${url}"`).join(',\n')}\n}\n`);
  if (env.SHEET) {
    const page = await b.newPage({ viewport: { width: 8 * 200, height: Math.ceil(made.length / 8) * 226 } });
    await page.setContent(`<body style="margin:0;display:grid;grid-template-columns:repeat(8,200px);background:#efe9dd;font:13px sans-serif;text-align:center">${made.map(([, id, u]) => `<div style="height:226px"><img src="${u}" style="border-radius:50%;width:192px"><br>${id}</div>`).join('')}`);
    await page.screenshot({ path: env.SHEET });
  }
  console.log(made.length, 'pictures,', Math.round(made.reduce((s, [, , u]) => s + u.length * 0.75, 0) / 1024), 'KB');
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
