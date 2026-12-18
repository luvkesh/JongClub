// node seatshot.cjs URL OUT.png : a table view looking across at the seated opponents
const pw = require('/opt/node-tools/node_modules/playwright');
const [url, out] = process.argv.slice(2);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 })).newPage();
  page.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.jongclub, null, { timeout: 300000 });
  await page.evaluate(() => {
    const app = window.jongclub, t = app.table, r = t.renderer, set = r.setPixelRatio.bind(r);
    window.__low = true; r.setPixelRatio = (v) => set(window.__low ? 0.12 : v); t.resize();
    app.settings.autoDraw = true; app.settings.speed = 'minimal';
    app.startMatch({ ...app.lastConfig, variation: 'taiwanese', timer: 3, pace: 'untimed' });
  });
  await page.waitForTimeout(60000);
  const info = await page.evaluate(async () => {
    const t = window.jongclub.table; window.__low = false; t.resize(); t.wake?.(3000);
    await new Promise((r) => setTimeout(r, 20000));
    const figs = t.figures.map((f) => f && { p: f.group.position.toArray(), model: !!f.model, name: f.spec && f.spec.hair });
    return { figs, cam: t.camera.position.toArray() };
  });
  console.log(JSON.stringify(info));
  const shots = await page.evaluate(async () => {
    const t = window.jongclub.table, c = t.camera, out = [];
    window.__low = true; t.renderer.setPixelRatio = () => {}; t.renderer.setDrawingBufferSize(1280, 800, 1);
    c.aspect = 1280 / 800;
    for (const f of t.figures.filter(Boolean)) {
      const p = f.group.position, side = Math.abs(p.x) > Math.abs(p.z);
      for (const [d, h, fov] of [[4.6, 2.2, 30], [2.4, 2.0, 22]]) {
        const dir = side ? [-Math.sign(p.x), 0] : [0, -Math.sign(p.z)];
        c.position.set(p.x + dir[0] * d + (side ? 0 : 0.8), p.y + h, p.z + dir[1] * d + (side ? 0.8 : 0));
        c.fov = fov; c.updateProjectionMatrix(); c.lookAt(p.x, p.y + 1.35, p.z);
        t.renderer.render(t.scene, c); out.push(t.renderer.domElement.toDataURL('image/jpeg', 0.92));
      }
    }
    return out;
  });
  shots.forEach((u, i) => require('fs').writeFileSync(out.replace('.png', `-${i}.jpg`), Buffer.from(u.split(',')[1], 'base64')));
  await browser.close();
})();
