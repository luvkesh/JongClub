// ---- the cinematic sections (parts/30-cine.css): films load when their section nears the screen, play only
// while it is on screen, and stay as posters for anyone who asked for less motion.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Phones and tablets get the 720p films.
  const small = Math.min(innerWidth, innerHeight) <= 820 || (navigator.maxTouchPoints > 1 && innerWidth <= 1100);
  const saver = !!(navigator.connection && navigator.connection.saveData);

  // Looping films: hero, prologue, the close.
  if (!still && !saver) document.querySelectorAll('video.cine-video').forEach((v) => {
    let loaded = false;
    v.addEventListener('playing', () => v.classList.add('on'), { once: true });
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) {
        if (!loaded) { loaded = true; v.src = (small && v.dataset.srcSm) || v.dataset.src; v.load(); }
        v.play().catch(() => {});
      } else if (loaded) v.pause();
    }, { rootMargin: '300px 0px' }).observe(v);
  });

  // World Tour: one film per room; two players take turns so each room dissolves into the next.
  document.querySelectorAll('.ctour').forEach((t) => {
    const clips = JSON.parse(t.dataset.clips || '[]'); if (!clips.length) return;
    const sec = t.closest('section');
    const vs = [...t.querySelectorAll('video')], pic = t.querySelector('.cine-poster');
    const ns = [...sec.querySelectorAll('.ct-n')], dots = [...sec.querySelectorAll('.ct-dot')];
    const FADE = 1.4;
    let i = 0, cur = 0, started = false, busy = 0, seen = false;
    const file = (k) => clips[k] + (small ? '-720.mp4' : '.mp4');
    const mark = (k) => {
      ns.forEach((n, j) => n.classList.toggle('show', j === k));
      dots.forEach((d, j) => { if (j === k) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); d.style.removeProperty('--p'); });
    };
    const load = (v, k) => { if (v.dataset.k !== String(k)) { v.dataset.k = String(k); v.src = file(k); v.preload = 'auto'; v.load(); } };
    const go = (k) => {
      k = (k + clips.length) % clips.length;
      if (still || saver) { i = k; pic.src = clips[k] + '-poster.jpg'; mark(k); return; }
      if (k === i && started) return;
      const a = vs[cur], b = vs[1 - cur], id = ++busy;
      i = k; load(b, k); mark(k);
      try { b.currentTime = 0; } catch {}
      const show = () => {
        if (id !== busy) return;
        b.classList.add('on'); a.classList.remove('on'); cur = 1 - cur;
        setTimeout(() => { if (id !== busy) return; a.pause(); load(a, (i + 1) % clips.length); }, FADE * 1000 + 100);
      };
      if (seen) b.play().then(show, show); else show();
    };
    vs.forEach((v) => v.addEventListener('timeupdate', () => {
      if (v !== vs[cur] || !v.duration) return;
      const d = dots[i]; if (d) d.style.setProperty('--p', Math.min(1, v.currentTime / (v.duration - FADE)).toFixed(3));
      if (v.currentTime > v.duration - FADE - 0.1) go(i + 1);
    }));
    // A clip that ends without handing over (a stalled neighbour) still moves on.
    vs.forEach((v) => v.addEventListener('ended', () => { if (v === vs[cur]) go(i + 1); }));
    dots.forEach((d, k) => d.addEventListener('click', () => go(k)));
    mark(0);
    if (still || saver) return;
    new IntersectionObserver(([e]) => {
      seen = e.isIntersecting;
      const v = vs[cur];
      if (seen) {
        if (!started) { started = true; load(v, 0); v.classList.add('on'); setTimeout(() => load(vs[1 - cur], (i + 1) % clips.length), 2000); }
        v.play().catch(() => {});
      } else vs.forEach((x) => x.pause());
    }, { threshold: 0.2 }).observe(t);
  });
})();
