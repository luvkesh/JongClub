// ---- the scenes breathe a little (parts/45-scenes.css): the room lies deeper than the table and drifts as you scroll or
// move the pointer, the plum boughs ride a slow wind, fire and candle flicker, and now and then a petal or two falls
// across the page. Nothing runs on a fixed loop: every motion is smooth noise with its own random start.
// Scenes move only while on screen; people who asked for less motion get them still.
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const phone = Math.min(innerWidth, innerHeight) <= 520;
  const R = Float32Array.from({ length: 512 }, () => Math.random() * 2 - 1);
  const noise = (x) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return R[i & 511] * (1 - u) + R[(i + 1) & 511] * u; };
  const rnd = (a, b) => a + Math.random() * (b - a);

  // ---------- 1. What moves in each scene ----------
  const some = (el, sel) => [...el.querySelectorAll(sel)].map((e) => ({ e, s: Math.random() * 400 }));
  const scenes = [...document.querySelectorAll('.sc')].map((el) => ({
    el, on: false, y: 0, x: 0, fresh: true,
    rooms: some(el, '.sc-room'), boughs: some(el, '.sc-bough'), glows: some(el, '.sc-glow'), flames: some(el, '.sc-flame'),
  }));
  let px = 0;                                               // the pointer, -1 at the left edge, 1 at the right
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) addEventListener('pointermove', (e) => { px = (e.clientX / innerWidth) * 2 - 1; }, { passive: true });

  const move = (s, t) => {
    const r = s.el.getBoundingClientRect();
    const y = Math.max(-1, Math.min(1, (r.top + r.height / 2 - innerHeight / 2) / ((innerHeight + r.height) / 2)));
    const ease = s.fresh ? 1 : 0.1; s.fresh = false;
    s.y += (y - s.y) * ease; s.x += (px - s.x) * ease * 0.5;
    for (const a of s.rooms) a.e.style.transform = `translate3d(${(-s.x * 0.45).toFixed(3)}%, ${(-s.y * 1.3).toFixed(3)}%, 0) scale(1.03)`;
    for (const b of s.boughs) {
      // a slow gust that comes and goes, with quicker flutters riding on it
      const g = noise(t * 0.16 + b.s) * 0.62 + noise(t * 0.47 + b.s * 1.7) * 0.28 + noise(t * 1.35 + b.s * 2.3) * 0.10;
      b.e.style.transform = `translate3d(${(s.x * 0.35).toFixed(3)}%, ${(s.y * 3).toFixed(3)}%, 0) rotate(${(g * 0.75).toFixed(4)}deg) skewX(${(noise(t * 0.38 + b.s * 3.1) * 0.55).toFixed(4)}deg)`;
    }
    for (const f of s.glows) f.e.style.opacity = (0.62 + noise(t * 1.9 + f.s) * 0.2 + noise(t * 5.7 + f.s * 2.1) * 0.12).toFixed(3);
    for (const f of s.flames) {
      const lean = noise(t * 0.9 + f.s) * 3 + noise(t * 3.1 + f.s) * 2.2, tall = 1 + noise(t * 2.3 + f.s * 1.3) * 0.09 + noise(t * 7.3 + f.s) * 0.045;
      f.e.style.transform = `translate(-50%, -100%) skewX(${lean.toFixed(3)}deg) scale(${(2 - tall).toFixed(4)}, ${tall.toFixed(4)})`;
    }
  };

  // One clock for everything, asleep when nothing is on screen or the tab is hidden.
  let running = false, last = 0;
  const loop = (now) => {
    const live = scenes.filter((s) => s.on);
    if ((!live.length && !petals.length) || document.hidden) { running = false; return; }
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    for (const s of live) move(s, now / 1000);
    drift(dt, now);
  };
  const kick = () => { if (!running) { running = true; last = performance.now(); requestAnimationFrame(loop); } };
  const io = new IntersectionObserver((es) => {
    for (const e of es) { const s = scenes.find((q) => q.el === e.target); if (e.isIntersecting && !s.on) s.fresh = true; s.on = e.isIntersecting; }
    kick();
  }, { rootMargin: '80px 0px' });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });

  // ---------- 2. Falling petals: one or two at a time, each on its own path ----------
  const sky = document.createElement('canvas'); sky.className = 'live-sky'; sky.setAttribute('aria-hidden', 'true');
  const g = sky.getContext('2d');
  const petals = [];
  let sw = 0, sh = 0, dpr = 1;
  const fit = () => { dpr = Math.min(devicePixelRatio || 1, 2); sw = innerWidth; sh = innerHeight; sky.width = sw * dpr; sky.height = sh * dpr; };
  const spawn = () => {
    // From a plum bough when one is on screen, otherwise from above the page.
    const from = scenes.filter((s) => s.on).flatMap((s) => s.boughs).map((b) => b.e.getBoundingClientRect()).filter((r) => r.width && r.bottom > 40 && r.top < sh * 0.7 && r.right > 0 && r.left < sw);
    let x = rnd(0.05, 0.95) * sw, y = -20;
    if (from.length && Math.random() < 0.75) {
      const r = from[Math.floor(Math.random() * from.length)];
      x = rnd(Math.max(0, r.left), Math.min(sw, r.right)); y = Math.max(-20, rnd(r.top, r.bottom));
    }
    const leaf = Math.random() < 0.16;
    petals.push({
      x, y, leaf, s: rnd(7, 13) * (phone ? 0.85 : 1) * (leaf ? 1.25 : 1), vy: rnd(26, 46), vx: rnd(-10, 10), life: 0,
      rot: rnd(0, 6.28), vr: rnd(-1.6, 1.6), flip: rnd(0, 6.28), vf: rnd(1.1, 2.6), ph: rnd(0, 6.28), f1: rnd(0.5, 0.9), f2: rnd(1.3, 2.1), amp: rnd(12, 34),
      tint: leaf ? ['#d9c27a', '#8fa45a'] : Math.random() < 0.5 ? ['#ffe9ee', '#f29bb4'] : ['#fff3f0', '#f7b9c6'], a: rnd(0.72, 0.95),
    });
    kick();
  };
  const drift = (dt, now) => {
    if (!petals.length && !sky.dataset.dirty) return;
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, sw, sh); sky.dataset.dirty = petals.length ? '1' : '';
    const wind = 14 * Math.sin(now / 5300) + 9 * Math.sin(now / 1900 + 1.3);
    for (let i = petals.length - 1; i >= 0; i--) {
      const p = petals[i];
      p.life += dt;
      const flutter = Math.sin(p.life * p.f1 + p.ph) * p.amp + Math.sin(p.life * p.f2 + p.ph * 2) * p.amp * 0.35;
      p.x += (p.vx + wind + flutter) * dt;
      // a petal sinks faster when it swings edge-on, slower when it lies flat on the air
      p.y += p.vy * (0.72 + 0.4 * Math.abs(Math.cos(p.life * p.f1 + p.ph))) * dt;
      p.rot += p.vr * dt; p.flip += p.vf * dt;
      if (p.y > sh + 30 || p.x < -60 || p.x > sw + 60) { petals.splice(i, 1); continue; }
      const k = Math.min(1, p.life / 0.8) * Math.min(1, (sh + 30 - p.y) / 120);
      g.save(); g.translate(p.x, p.y); g.rotate(p.rot); g.scale(1, 0.35 + 0.65 * Math.abs(Math.cos(p.flip)));
      g.globalAlpha = p.a * k;
      const gr = g.createLinearGradient(-p.s, -p.s * 0.4, p.s, p.s * 0.4); gr.addColorStop(0, p.tint[0]); gr.addColorStop(1, p.tint[1]);
      g.fillStyle = gr; g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 5; g.shadowOffsetY = 3;
      g.beginPath();
      if (p.leaf) { g.moveTo(-p.s, 0); g.quadraticCurveTo(0, -p.s * 0.62, p.s, 0); g.quadraticCurveTo(0, p.s * 0.62, -p.s, 0); }
      else { g.moveTo(-p.s, 0); g.bezierCurveTo(-p.s * 0.5, -p.s * 0.75, p.s * 0.7, -p.s * 0.7, p.s, -p.s * 0.12); g.lineTo(p.s * 0.78, 0); g.lineTo(p.s, p.s * 0.12); g.bezierCurveTo(p.s * 0.7, p.s * 0.7, -p.s * 0.5, p.s * 0.75, -p.s, 0); }
      g.fill(); g.restore();
    }
  };
  const next = () => {
    // Unequal waits: sometimes two close together, sometimes a long calm.
    setTimeout(() => {
      if (!document.hidden && petals.length < (phone ? 1 : 2)) { spawn(); if (!phone && Math.random() < 0.3) setTimeout(spawn, rnd(500, 1800)); }
      next();
    }, rnd(4200, 13000) * (Math.random() < 0.2 ? 2 : 1));
  };

  const go = () => {
    document.body.append(sky); fit(); addEventListener('resize', fit);
    scenes.forEach((s) => io.observe(s.el));
    setTimeout(spawn, rnd(2500, 5000)); next();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
