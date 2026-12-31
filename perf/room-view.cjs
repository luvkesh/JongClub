// The menu picture of each room, taken from the game itself (no HUD, no match, table laid):
//   npx vite --port 5311 &  then  node perf/room-view.cjs OUTDIR tokyo,kyoto,...
// writes OUTDIR/<id>-view.png; save them as WebP at quality 84 in public/rooms/<id>-view.webp.
const pw = require('/opt/node-tools/node_modules/playwright');
const [out, ids] = process.argv.slice(2);
// Where to stand and look: the older rooms are drawn to be seen from the player's side only.
const FROM = {
  'private-club': { at: [-6, 3.6, 12.4], to: [1.4, 2.4, -4], fov: 46 },
  jaipur: { at: [-6.5, 3.4, 11.6], to: [2.6, 2.7, -8], fov: 46 },
  'hk-teahouse': { at: [8.6, 3.3, 10.6], to: [-3.6, 2.2, -8], fov: 48 },
  'tokyo-janso': { at: [-7.6, 3.3, 11.4], to: [3.6, 2.2, -8], fov: 48 },
  'al-fahidi-majlis': { at: [7.6, 3.3, 11.4], to: [-3.4, 2.4, -8], fov: 48 },
  tokyo: { at: [6.4, 3.2, 11.6], to: [-2.2, 2.2, -10], fov: 48 },
  taipei: { at: [7.8, 3.2, 11.6], to: [-2.8, 2.9, -9], fov: 50 },
  dubai: { at: [6.6, 3.3, 11.8], to: [-2.0, 2.9, -10], fov: 50 },
  'new-york': { at: [7.8, 3.2, 11.4], to: [-2.6, 2.9, -9], fov: 50 },
  shanghai: { at: [6.8, 3.2, 11.8], to: [-2.0, 2.9, -10], fov: 50 },
  'modern-luxury': { at: [6.8, 3.2, 11.8], to: [-2.0, 2.9, -10], fov: 50 },
};
const USUAL = { at: [0, 4.4, 14.2], to: [0, 2.5, -4], fov: 48 };
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1200, height: 660 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  await page.addInitScript(() => localStorage.setItem('jongclub.quality.v1', 'high'));
  await page.goto('http://localhost:5311/', { timeout: 120000 });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 120000 });
  await page.evaluate(() => {
    const t = window.jongclub.table, r = t.renderer;
    r.setAnimationLoop(null);
    window.__t = t;
  });
  await page.waitForTimeout(4000);
  for (const id of ids.split(',')) {
    await page.evaluate((id) => { __t.setEnvironment(id); }, id);
    await page.waitForFunction(() => !!(__t.backdrop.baked || __t.backdrop.lit), null, { timeout: 60000 });
    await page.waitForTimeout(800);
    const url = await page.evaluate((v) => {
      const t = __t, r = t.renderer, c = t.camera;
      r.setPixelRatio(1); r.setSize(1200, 660, false);
      c.aspect = 1200 / 660; c.fov = v.fov; c.clearViewOffset?.(); c.position.set(...v.at); c.lookAt(...v.to); c.updateProjectionMatrix(); c.updateMatrixWorld();
      t.room.update?.(0, performance.now(), c, 15);
      // Its lamps are still coming up.
      if (t.backdrop.lit) t.backdrop.lit.level.value = 1;
      r.shadowMap.needsUpdate = true;
      r.render(t.scene, c);
      return r.domElement.toDataURL('image/png');
    }, FROM[id] || USUAL);
    require('fs').writeFileSync(`${out}/${id}-view.png`, Buffer.from(url.split(',')[1], 'base64'));
    console.log('ok', id);
  }
  await b.close();
})();
