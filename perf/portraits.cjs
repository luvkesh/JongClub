// Portraits of the ten who sit at the table, in the light and on the green of the five painted ones:
//   npx vite --port 5311 &  then  node perf/portraits.cjs OUTFOLDER [WHO,WHO…]
// OUTFOLDER/NAME.png, SIZE dots square (1280), drawn twice as fine and brought down. PORT.
const pw = require('/opt/node-tools/node_modules/playwright'), fs = require('fs');
const [out, who = 'mei,rex,hiro,lucky,amara,lau,vanessa,greta,dominic,sora'] = process.argv.slice(2), env = process.env, N = +(env.SIZE || 1280);
// How far round and how far up the camera stands from straight ahead (degrees), where the face turns (right, up), how glad,
// how high the picture's middle lies above the eyes and how much it shows from top to bottom (metres).
const POSE = {
  mei: { round: 30, up: -6, face: [0.06, 0.06], joy: 0.6, at: -0.006, tall: 0.285, rim: 0.35 },
  rex: { round: 33, up: -8, face: [0.04, 0.08], joy: 0.35, at: -0.001, tall: 0.29, fill: 0.9 },
  hiro: { round: 28, up: -6, face: [0.04, 0.06], joy: 0.5, at: 0.002, tall: 0.29 },
  lucky: { round: 24, up: -5, face: [0.04, 0.02], joy: 0.95, at: 0.004, tall: 0.30, fill: 1.9 },
  amara: { round: 28, up: -7, face: [0.06, 0.10], joy: 0.65, at: 0.006, tall: 0.285, rim: 0.5 },
  lau: { round: 30, up: -4, face: [0.05, 0.0], joy: 0.6, at: 0.006, tall: 0.30, rim: 0.4 },
  vanessa: { round: 30, up: -5, face: [0.07, 0.02], joy: 0.4, at: 0.0, tall: 0.30, rim: 0.6, fill: 0.9 },
  greta: { round: 26, up: -4, face: [0.07, 0.0], joy: 0.6, at: -0.002, tall: 0.295, rim: 0.5 },
  dominic: { round: 27, up: -5, face: [0.05, 0.02], joy: 0.5, at: 0.024, tall: 0.345, fill: 1.6 },
  sora: { round: 30, up: -4, face: [0.07, 0.02], joy: 0.5, at: 0.012, tall: 0.31, rim: 0.5 },
};
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await (await b.newContext({ viewport: { width: 640, height: 640 } })).newPage();
  page.on('console', (m) => m.type() === 'error' && console.log('>', m.text().slice(0, 600)));
  page.on('pageerror', (e) => console.log('!!', String(e.stack || e).slice(0, 900)));
  await page.addInitScript(() => localStorage.setItem('jongclub.quality.v1', 'high'));
  await page.goto(`http://localhost:${env.PORT || 5311}/`, { waitUntil: 'commit', timeout: 60000 });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 60000 });
  await page.evaluate(() => window.jongclub.table.renderer.setAnimationLoop(null));
  await page.waitForFunction(() => window.jongclub.table.backdrop.lit, null, { timeout: 60000 });
  fs.mkdirSync(out, { recursive: true });
  for (const name of who.split(',')) {
    const url = await page.evaluate(async ({ name, N, p }) => {
      const from = (await (await fetch('/src/render/people.ts')).text()).match(/from "(\/node_modules\/\.vite\/deps\/three\.js[^"]*)"/)[1], THREE = await import(from);
      const { CAST } = await import('/src/cosmetics/cast.ts'), { TABLE_LIGHT } = await import('/src/render/people.ts'), t = window.jongclub.table, r = t.renderer;
      t.setSeatAvatars([null, null, { ...CAST[Object.keys(CAST).find((k) => k.toLowerCase().split(' ').pop() === name)] }, null]);
      const f = t.figures[2];
      await f.ready;
      const scene = new THREE.Scene(), g = f.group, rad = Math.PI / 180;
      scene.environment = t.scene.environment; scene.environmentIntensity = 0.75;
      scene.add(g); g.visible = true; g.updateWorldMatrix(true, true);
      const eye = f.body.localToWorld(f.eye.clone()), m = f.body.getWorldScale(new THREE.Vector3()).x, ahead = new THREE.Vector3(0, 0, 1).transformDirection(f.body.matrixWorld), side = new THREE.Vector3(1, 0, 0).transformDirection(f.body.matrixWorld);
      const way = (round, up) => ahead.clone().multiplyScalar(Math.cos(round * rad) * Math.cos(up * rad)).addScaledVector(side, Math.sin(round * rad) * Math.cos(up * rad)).add(new THREE.Vector3(0, Math.sin(up * rad), 0));
      // A long lens, a little below the eyes.
      const far = 3.2 * m, mid = eye.clone().add(new THREE.Vector3(0, p.at * m, 0)).addScaledVector(ahead, -0.05 * m), c = new THREE.PerspectiveCamera(2 * Math.atan(p.tall / 2 / 3.2) / rad, 1, 0.1, 100);
      c.position.copy(mid).addScaledVector(way(p.round, p.up), far); c.lookAt(mid); c.updateMatrixWorld();
      // Warm light from behind on both sides, and a soft one from the camera's side.
      for (const [round, up, k, colour] of [[160, 40, p.rim ?? 1.3, '#ffcf98'], [-128, 34, 3.2, '#ffd3a0'], [16, 14, p.fill ?? 0.7, '#fff0dc']]) { const l = new THREE.DirectionalLight(colour, k); l.position.copy(way(round, up)).multiplyScalar(10); scene.add(l); }
      const lamp = TABLE_LIGHT.uLamp.value.clone(); TABLE_LIGHT.uLamp.value.copy(eye).addScaledVector(way(34, 40), 5.0);
      // The green behind, with a ring of the club's fret.
      const k = document.createElement('canvas'); k.width = k.height = 1024; const x = k.getContext('2d'), glow = x.createRadialGradient(560, 430, 40, 512, 512, 720); glow.addColorStop(0, '#1d4630'); glow.addColorStop(0.45, '#0f2b1c'); glow.addColorStop(1, '#04100a'); x.fillStyle = glow; x.fillRect(0, 0, 1024, 1024);
      x.translate(512, 470); x.strokeStyle = 'rgba(214,178,104,.085)'; x.lineWidth = 5; for (const q of [452, 372]) { x.beginPath(); x.arc(0, 0, q, 0, 7); x.stroke(); }
      for (let i = 0; i < 40; i++) { x.save(); x.rotate((i / 40) * 2 * Math.PI); x.translate(0, -412); x.beginPath(); for (const [a, e] of [[-27, 26], [-27, -24], [22, -24], [22, 14], [-12, 14], [-12, -8], [8, -8]]) x.lineTo(a, e); x.stroke(); x.restore(); }
      const map = new THREE.CanvasTexture(k); map.colorSpace = THREE.SRGBColorSpace; const wall = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map, toneMapped: false })), deep = 1.2 * m, w = (p.tall / 3.2) * (far + deep) * 1.02;
      wall.scale.set(w, w, 1); wall.position.copy(mid).addScaledVector(way(p.round, p.up), -deep); wall.quaternion.copy(c.quaternion); scene.add(wall);
      // Look where the face turns, and hold still.
      const at = eye.clone().addScaledVector(ahead, 8).addScaledVector(side, p.face[0] * 8).add(new THREE.Vector3(0, p.face[1] * 8, 0)); f.now = 5; f.glances = [{ at, until: 1e9 }]; f.cheer(p.joy, 60); f.glances = [{ at, until: 1e9 }]; f.nodT = -1;
      for (let i = 0; i < 90; i++) f.update(5 + i * 0.05, 0.05, null);
      f.u.uBlink.value = Math.min(0.04, f.u.uBlink.value);
      const was = r.toneMappingExposure; r.toneMappingExposure = was * 1.32; r.setPixelRatio(1); r.setSize(N * 2, N * 2, false); r.render(scene, c); r.toneMappingExposure = was;
      const big = r.domElement, half = document.createElement('canvas'); half.width = half.height = N; const y = half.getContext('2d'); y.imageSmoothingQuality = 'high'; y.drawImage(big, 0, 0, N, N);
      TABLE_LIGHT.uLamp.value.copy(lamp); t.scene.add(g); map.dispose();
      return half.toDataURL('image/png');
    }, { name, N, p: POSE[name] });
    fs.writeFileSync(`${out}/${name}.png`, Buffer.from(url.split(',')[1], 'base64')); console.log(name);
  }
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
