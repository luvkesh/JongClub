// How long one frame takes to draw in software, a stand-in for how much shading it asks of a graphics chip.
//   npx vite --port 5311 &  and the same in a checkout of an older version, on another port; then
//   node perf/frame-cost.cjs [low|medium|high] [ports, the one to compare with first]
// Only the comparison means anything, and a machine's speed drifts, so the versions draw by turns. Each frame is counted
// twice: as it is drawn, and with the room drawn last, where nothing is worked out behind the table. The second is what
// an iPhone or iPad does by itself; everything else pays for the first.
// WEAR=jade,calcutta-club,rack-jade puts a tile set, a table and a rack on; W is the canvas's width (an iPad's: 1770).
// ROOM=private-club,jaipur puts each version in a room of its own, so that two rooms of one version can be compared.
// PEOPLE=Mei,Amara,rohan-kapoor seats them on your right, across and on your left (regulars by name, members of the club by
// id), and adds the view of whoever wins.
// VIEW=seat draws only that view: the whole run takes two minutes with people at the table.
const pw = require('/opt/node-tools/node_modules/playwright');
const [tier = 'medium', ...rest] = process.argv.slice(2);
const ports = rest.length ? rest : ['5311'];
const W = +(process.env.W || 1770), H = Math.round((W * 820) / 1180), ROUNDS = 5;
const VIEWS = { home: [[0, 4.4, 14.2], [0, 2.5, -4], 48], seat: [[0, 9.49, 8.4], [0, 0, 0.9], 36] };
const people = (process.env.PEOPLE || '').split(',').filter(Boolean);
if (people.length) VIEWS.win = [[0, 3.4, 3.2], [0, 0.7, -4.6], 38];

async function open(b, port, i) {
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
  const room = (process.env.ROOM || '').split(',')[i];
  if (room) {
    await page.evaluate(async (id) => {
      const t = window.jongclub.table;
      t.setEnvironment(id);
      while ((t.backdrop.lit ?? t.backdrop.baked)?.id !== id) await new Promise((r) => setTimeout(r, 100));
    }, room);
    await page.waitForTimeout(1500);
  }
  if (process.env.WEAR) {
    await page.evaluate(([set, table, rack]) => {
      const t = window.jongclub.table;
      if (set) t.setTileSet(set);
      if (table) t.setTableStyle(table);
      if (rack) t.setRackStyle(rack);
    }, process.env.WEAR.split(','));
    await page.waitForTimeout(1500);
  }
  if (people.length) {
    await page.evaluate(async (names) => {
      const { CAST } = await import('/src/cosmetics/cast.ts'), { memberById } = await import('/src/club/roster.ts'), t = window.jongclub.table;
      t.setSeatAvatars([null, ...names.map((n) => ({ ...(CAST[n] ?? memberById(n).avatar) }))]);
      t.figures.forEach((f) => f && (f.group.visible = true));
    }, people);
    await page.waitForTimeout(5000);
  }
  await page.evaluate(([W, H]) => {
    const t = window.jongclub.table, R = t.renderer, gl = R.getContext(), c = t.camera, px = new Uint8Array(4);
    // The game draws at half size where there is no graphics chip: not here.
    if (t.crawl) t.crawl.on = false;
    t.lowRes = false;
    R.setPixelRatio(1);
    R.setSize(W, H, false);
    R.shadowMap.autoUpdate = false;
    // The room, its floor and its rug, and when each is drawn if it is drawn last.
    const room = [];
    t.scene.traverse((o) => {
      if (!o.isMesh) return;
      const { width, height } = o.geometry.parameters ?? {};
      let p = o;
      while (p && p !== t.backdrop.group) p = p.parent;
      const late = p ? 9 : width === 60 && height === 60 ? 8 : width === 15 && height === 15 ? 7 : 0;
      if (late) room.push([o, o.renderOrder, late]);
    });
    window.__look = ([at, to, fov]) => {
      c.clearViewOffset();
      c.aspect = W / H;
      c.fov = fov;
      c.position.set(...at);
      c.lookAt(...to);
      c.updateProjectionMatrix();
      c.updateMatrixWorld();
      t.room.update?.(0, performance.now(), c, 15);
      R.shadowMap.needsUpdate = true;
      for (const last of [false, true]) window.__draw(last);
      const { calls, triangles } = R.info.render;
      return `${calls} draws, ${triangles} triangles`;
    };
    window.__draw = (last) => {
      for (const [o, own, late] of room) o.renderOrder = last ? late : own;
      const t0 = performance.now();
      R.render(t.scene, c);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); // waits until it is drawn
      return performance.now() - t0;
    };
  }, [W, H]);
  return page;
}

(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pages = await Promise.all(ports.map((p, i) => open(b, p, i)));
  for (const [name, view] of Object.entries(VIEWS)) {
    if (process.env.VIEW && process.env.VIEW !== name) continue;
    const info = [], ms = ports.map(() => [Infinity, Infinity]);
    for (const page of pages) info.push(await page.evaluate((v) => window.__look(v), view));
    for (let i = 0; i < ROUNDS; i++) for (const last of [0, 1]) for (let k = 0; k < pages.length; k++) ms[k][last] = Math.min(ms[k][last], await pages[k].evaluate((l) => window.__draw(!!l), last));
    const say = (k, last) => `${Math.round(ms[k][last])} ms${k ? ` (${(ms[k][last] / ms[0][last]).toFixed(2)} times)` : ''}`;
    ports.forEach((p, k) => console.log(`${tier}, ${name}, ${p}: ${say(k, 0)} as drawn, ${say(k, 1)} with the room last; ${info[k]}`));
  }
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
