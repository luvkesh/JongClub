// The Mini-games section's pictures (website/minigames/feat-*.webp): a game's own board, dealt on the club table and
// played a few moves, photographed in the game's room without the buttons around it.
//   npx vite --port 5311 &  then
//   node website/tools/minishot.cjs GAME OUT.png [w=1440] [h=760] [dpr=2] [set=classic-ivory] [table=classic-green] [rack=rack-table]
//        [room=private-club] [level=medium] [seed=7] [moves=0] [pick=KIND,KIND...] [opt.NAME=VALUE] [view=yaw,pitch,zoom,x,y;yaw,...] [free=off]
// A view is the player's own drag, tilt and pinch, so every picture is one the game really gives; x and y (in hundredths
// of the picture) only slide it. Several views write OUT-1.png, OUT-2.png ...
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [game, out, ...rest] = process.argv.slice(2);
const a = { w: 1440, h: 760, dpr: 2, set: 'classic-ivory', table: 'classic-green', rack: 'rack-table', room: 'private-club', view: '0,50,1,0,0', free: 'off', moves: 0, pick: '', seed: 7, level: 'medium', port: 5311 };
const opts = {};
for (const r of rest) {
  const i = r.indexOf('='), k = r.slice(0, i), v = r.slice(i + 1);
  if (k.startsWith('opt.')) opts[k.slice(4)] = v;
  else a[k] = typeof a[k] === 'number' ? +v : v;
}
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await (await b.newContext({ viewport: { width: a.w, height: a.h }, deviceScaleFactor: a.dpr })).newPage();
  page.on('pageerror', (e) => console.log('page error:', e.message.slice(0, 300)));
  page.on('console', (m) => /no free tile/.test(m.text()) && console.log(m.text()));
  await page.addInitScript((a) => {
    localStorage.setItem('jongclub.quality.v1', 'high');
    localStorage.setItem('jongclub.onboarded', '1');
    localStorage.setItem('jongclub.theme.v1', 'dark');
    // The player's own setting "Highlight free tiles", and no move suggested while the shutter waits.
    localStorage.setItem('jongclub.minigames.v1', JSON.stringify({ best: {}, earned: {}, daily: {}, seen: [a.game], totalEarned: 0, recordsV: 2, highlightFree: a.free !== 'off', suggestAfter: 0 }));
  }, { ...a, game });
  await page.goto(`http://localhost:${a.port}/?mini=${game}`, { waitUntil: 'commit', timeout: 60000 });
  await page.waitForFunction(() => window.jongclub?.table, null, { timeout: 120000 });
  // The pieces worn: the set, the table and the rack on show.
  await page.evaluate((a) => {
    const app = window.jongclub;
    Object.assign(app.profile.loadout, { tileSet: a.set, table: a.table, rack: a.rack, environment: a.room, tableEffect: 'none' });
    app.applyLoadout();
  }, a);
  await page.waitForFunction(() => window.jongclub.table.backdrop.lit || window.jongclub.table.backdrop.baked, null, { timeout: 90000 }).catch(() => console.log('the room did not load: this is the painted one'));
  await page.waitForSelector('.mini-sheet .btn.primary', { timeout: 120000 });
  // Into the game, then our own deal, level and options.
  await page.evaluate(() => document.querySelector('.mini-sheet .btn.primary').click());
  await page.waitForFunction(() => window.jongMini?.debug?.session, null, { timeout: 120000 });
  await page.evaluate(({ a, opts }) => {
    const m = window.jongMini;
    m.app.modal.hidden = true;
    m.start.level = a.level; m.start.options = { ...m.start.options, ...opts };
    m.seed = a.seed;
    m.restart(false);
  }, { a, opts });
  // Frames are drawn by hand from here, a twentieth of a second apart, and the picture is read straight off the table's
  // own canvas: no buttons in it, and any size.
  const data = await page.evaluate(async (a) => {
    const t = window.jongclub.table, R = t.renderer, draw = R.render, wait = (ms) => new Promise((r) => setTimeout(r, ms));
    let now = t.clock.getElapsedTime(), wall = performance.now();
    R.setAnimationLoop(null);
    t.clock.getElapsedTime = () => now;
    performance.now = () => wall;
    const step = (n, last) => {
      for (let i = 1; i <= n; i++) {
        R.render = last && i === n ? draw : (s, c) => { s.onBeforeRender?.(R, s, c); };
        now += 0.05; wall += 50; t.lastRender = 0;
        t.frame();
      }
      R.render = draw;
    };
    const m = window.jongMini, c = m.cam;
    // No buttons to keep clear of: the board is framed in the whole picture.
    m.layoutInsets = () => {};
    c.insets = { top: 0, bottom: 0, left: 0, right: 0 };
    c.spin = 0;
    step(80); await wait(300); step(80);
    // A few moves, the ones the game itself would suggest.
    for (let i = 0; i < a.moves; i++) {
      const ids = m.debug.session.suggest?.();
      if (!ids?.length) break;
      for (const id of ids) { m.debug.session.onPick(id); step(6); }
      step(40); await wait(120);
    }
    // Or tiles of the kinds named, one free tile each (Triple Match's tray half full).
    for (const kind of a.pick ? a.pick.split(',').map(Number) : []) {
      const B = m.debug.board, id = m.debug.session.g.free().find((i) => B.tiles.get(i)?.kind === kind);
      if (id === undefined) { console.warn('no free tile of kind ' + kind); continue; }
      m.debug.session.onPick(id); step(40); await wait(120);
    }
    step(120);
    // Every face at its full detail before the shutter.
    await wait(a.wait ?? 6000);
    const shots = [];
    for (const v of a.view.split(';')) {
      const [yaw, pitch, zoom = 1, x = 0, y = 0] = v.split(',').map(Number);
      c.yaw = yaw; c.pitch = pitch; c.zoom = zoom;
      step(120);
      // Slide the picture, not the camera.
      const apply = c.apply;
      c.apply = (cam, dt, w, h) => {
        const r = apply.call(c, cam, dt, w, h), o = cam.view;
        const ox = (o?.enabled ? o.offsetX : 0) - (x / 100) * w, oy = (o?.enabled ? o.offsetY : 0) - (y / 100) * h;
        cam.setViewOffset(w, h, ox, oy, w, h); cam.updateProjectionMatrix();
        return r;
      };
      R.setPixelRatio(a.dpr); R.setSize(a.w, a.h, false);
      R.shadowMap.needsUpdate = true;
      step(1, true);
      shots.push({ url: R.domElement.toDataURL('image/png'), size: [R.domElement.width, R.domElement.height], fov: t.camera.fov, at: t.camera.position.toArray().map((n) => +n.toFixed(2)) });
      c.apply = apply;
    }
    return shots;
  }, a);
  data.forEach((d, i) => {
    const file = data.length > 1 ? out.replace(/\.png$/, `-${i + 1}.png`) : out;
    fs.writeFileSync(file, Buffer.from(d.url.split(',')[1], 'base64'));
    console.log(file, d.size.join('x'), 'fov', d.fov, 'camera', d.at.join(' '));
  });
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
