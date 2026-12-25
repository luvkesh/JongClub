// How long one frame takes to draw in software, a stand-in for how much shading it asks of a weak graphics chip.
//   npx vite --port 5311 &  then  node perf/frame-cost.cjs [low|medium|high] [port]
// Only the comparison means anything: run it for two versions of the game, on an idle machine, one after the other.
// WEAR=jade,calcutta-club,rack-jade puts a tile set, a table and a rack on.
const pw = require('/opt/node-tools/node_modules/playwright');
const [tier = 'medium', port = '5311'] = process.argv.slice(2);
const VIEWS = { home: [[0, 4.4, 14.2], [0, 2.5, -4], 48], seat: [[0, 9.49, 8.4], [0, 0, 0.9], 36] };
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await (await b.newContext({ viewport: { width: 1180, height: 820 }, hasTouch: tier !== 'high' })).newPage();
  await page.addInitScript((t) => {
    localStorage.setItem('jongclub.quality.v1', t);
    localStorage.setItem('jongclub.onboarded', '1');
  }, tier);
  await page.goto(`http://localhost:${port}/`, { waitUntil: 'commit', timeout: 60000 });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 60000 });
  await page.evaluate(() => window.jongclub.table.renderer.setAnimationLoop(null));
  await page.waitForFunction(() => window.jongclub.table.backdrop.lit || window.jongclub.table.backdrop.baked, null, { timeout: 60000 });
  await page.waitForTimeout(1500);
  if (process.env.WEAR) {
    await page.evaluate(([set, table, rack]) => {
      const t = window.jongclub.table;
      if (set) t.setTileSet(set);
      if (table) t.setTableStyle(table);
      if (rack) t.setRackStyle(rack);
    }, process.env.WEAR.split(','));
    await page.waitForTimeout(1500);
  }
  const r = await page.evaluate((views) => {
    const t = window.jongclub.table, R = t.renderer, gl = R.getContext(), c = t.camera, px = new Uint8Array(4), out = {};
    // The game draws at half size where there is no graphics chip: not here.
    if (t.crawl) t.crawl.on = false;
    t.lowRes = false;
    R.setPixelRatio(1);
    R.setSize(1180, 820, false);
    R.shadowMap.autoUpdate = false;
    const draw = (shadows) => {
      R.shadowMap.needsUpdate = shadows;
      const t0 = performance.now();
      R.render(t.scene, c);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); // waits until it is drawn
      return performance.now() - t0;
    };
    for (const [name, [at, to, fov]] of Object.entries(views)) {
      c.clearViewOffset();
      c.aspect = 1180 / 820;
      c.fov = fov;
      c.position.set(...at);
      c.lookAt(...to);
      c.updateProjectionMatrix();
      c.updateMatrixWorld();
      t.room.update?.(0, performance.now(), c, 15);
      draw(true);
      draw(false);
      const ms = [draw(false), draw(false), draw(false)].sort((x, y) => x - y)[1];
      out[name] = `${Math.round(ms)} ms (${Math.round(draw(true))} with shadows), ${R.info.render.calls} draws, ${R.info.render.triangles} triangles`;
    }
    return out;
  }, VIEWS);
  for (const [k, v] of Object.entries(r)) console.log(`${tier}, ${k}: ${v}`);
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
