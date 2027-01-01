// Players at the real table, from places a player's camera never takes:
//   npx vite --port 5311 &  then  node perf/people.cjs OUT WHO[,WHO…] [VIEW;VIEW…] [ROOM,ROOM…]
// Each of WHO (mei, rex, lau, … or a member of the club, rohan-kapoor) takes the seat across in turn and is seen from every
// VIEW in every ROOM:
// OUT-ROOM-WHO-VIEW.jpg. VIEW is a name from the list below, or "name:x,y,z>tx,ty,tz@fov" in the room's units.
// SIZE=640x760, TIER=low|medium|high, PORT. STATE='{"blink":1,"joy":1}' sets a face; LOOK=x,y,z gives them something to look at.
const pw = require('/opt/node-tools/node_modules/playwright'), fs = require('fs');
const VIEWS = {
  front: '0.3,1.7,-1.6>0,0.98,-5.1@36',
  face: '0.32,1.40,-3.3>0,1.18,-5.05@21',
  chest: '0.5,1.5,-3.0>0,0.62,-5.0@28',
  side: '2.6,1.7,-3.4>0,0.85,-5.1@30',
  back: '-3.3,2.3,-7.9>0.1,0,-5.1@40',
  hands: '0,3.4,-3.6>0,0.2,-4.9@34',
  room: '0,3.4,5.4>0,0.5,-3.6@44',
};
const [out, who = 'mei,rex,hiro,lucky,amara', views = 'front;face', rooms = 'private-club'] = process.argv.slice(2);
const [W, H] = (process.env.SIZE || '640x760').split('x').map(Number), env = process.env;
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await (await b.newContext({ viewport: { width: W, height: H } })).newPage();
  page.on('console', (m) => (m.type() === 'error' || /THREE|shader/i.test(m.text())) && !/GPU stall|parallel_shader/.test(m.text()) && console.log('>', m.text().slice(0, 900)));
  page.on('pageerror', (e) => console.log('!!', String(e.stack || e).slice(0, 900)));
  await page.addInitScript((t) => localStorage.setItem('jongclub.quality.v1', t), env.TIER || 'high');
  await page.goto(`http://localhost:${env.PORT || 5311}/`, { waitUntil: 'commit', timeout: 60000 });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 60000 });
  await page.evaluate(() => window.jongclub.table.renderer.setAnimationLoop(null));
  for (const room of rooms.split(',')) {
    await page.evaluate((id) => {
      const t = window.jongclub.table;
      window.was = t.envId === id ? null : t.backdrop.lit;
      t.setEnvironment(id);
    }, room);
    await page.waitForFunction(() => window.jongclub.table.backdrop.lit && window.jongclub.table.backdrop.lit !== window.was, null, { timeout: 60000 }).catch(() => console.log(room, 'did not come'));
    for (const name of who.split(',')) {
      await page.evaluate(async (name) => {
        const { CAST } = await import('/src/cosmetics/cast.ts'), { memberById } = await import('/src/club/roster.ts'), t = window.jongclub.table;
        t.setSeatAvatars([null, null, { ...(memberById(name)?.avatar ?? CAST[Object.keys(CAST).find((k) => k.toLowerCase().endsWith(name))]) }, null]);
        await t.figures[2].ready;
      }, name);
      for (const v of views.split(';')) {
        const [label, place] = v.includes(':') ? v.split(':') : [v, VIEWS[v]];
        const [line, fov] = place.split('@'), [at, to] = line.split('>').map((p) => p.split(',').map(Number));
        const shot = await page.evaluate(
          ({ at, to, fov, W, H, state, look }) => {
            const t = window.jongclub.table, r = t.renderer, c = t.camera, f = t.figures[2], now = 9.3;
            r.setPixelRatio(1);
            r.setSize(W, H, false);
            c.aspect = W / H;
            c.fov = fov;
            c.clearViewOffset();
            c.position.set(...at);
            c.lookAt(...to);
            c.updateProjectionMatrix();
            c.updateMatrixWorld();
            t.room.update(now, 0.016, c, true, false);
            if (t.backdrop.lit) {
              t.backdrop.lit.level.value = 1;
              t.backdrop.lit.update(now);
            }
            f.group.visible = true;
            for (let i = 0; i < 80; i++) {
              if (look) f.glances = [{ at: c.position.clone().set(...look), until: 1e9 }];
              f.update(now - 4 + i * 0.05, 0.05, null);
            }
            // Not in the middle of a blink, unless it is asked for.
            f.u.uBlink.value = state.blink ?? Math.min(0.12, f.u.uBlink.value);
            f.u.uJoy.value = state.joy ?? f.u.uJoy.value;
            r.shadowMap.needsUpdate = true;
            r.render(t.scene, c);
            return [r.domElement.toDataURL('image/jpeg', 0.93), r.info.render.calls, r.info.render.triangles];
          },
          { at, to, fov: +fov, W, H, state: JSON.parse(env.STATE || '{}'), look: env.LOOK?.split(',').map(Number) },
        );
        fs.writeFileSync(`${out}-${room}-${name}-${label}.jpg`, Buffer.from(shot[0].split(',')[1], 'base64'));
        console.log(room, name, label, shot[1], 'draws', shot[2], 'triangles');
      }
    }
  }
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
