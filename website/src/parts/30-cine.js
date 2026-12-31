// ---- the films (parts/30-cine.css): hero, prologue, the close, the World Tour band and the Atelier's room orbits.
// Each film sits over its still and fades in only once a real frame has been drawn, so a film that is slow,
// blocked (Low Power Mode, data saver) or refused by the browser leaves the still on show, never a black box.
// A film that leaves the screen gives its decoder back (Safari and iPad keep only a few at once), and loads again
// from the browser cache when it returns. Anyone who asked for less motion keeps the stills.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Phones and tablets get the 720p films.
  const small = Math.min(innerWidth, innerHeight) <= 820 || (navigator.maxTouchPoints > 1 && innerWidth <= 1100);
  const phone = matchMedia('(max-width: 599px)');
  const saver = !!(navigator.connection && navigator.connection.saveData);
  const motion = !still && !saver;

  // Calls back once the film has a frame on screen; a film reloaded before that never calls back.
  const framed = (v, cb) => {
    const gen = (v._gen = (v._gen || 0) + 1);
    const ok = () => { if (v._gen === gen) cb(); };
    if (v.requestVideoFrameCallback) { v.requestVideoFrameCallback(ok); return; }
    const t = () => { if (v.currentTime > 0 && v.readyState >= 2) { v.removeEventListener('timeupdate', t); ok(); } };
    v.addEventListener('timeupdate', t);
  };
  // Load a source and play; `on` runs when its first frame shows.
  const start = (v, src, on) => {
    if (v.dataset.cur !== src) { v.dataset.cur = src; v.src = src; v.load(); framed(v, on); }
    const p = v.play(); if (p) p.catch(() => {});
  };
  // Hand the decoder back: the still underneath shows again.
  const release = (v, cls) => {
    if (!v.dataset.cur) return;
    v._gen = (v._gen || 0) + 1;
    v.pause(); v.classList.remove(cls); delete v.dataset.cur; delete v.dataset.k;
    v.removeAttribute('src'); v.load();
  };
  if (!motion) return;

  // Looping films: hero, prologue, the chapters, the close. A film with data-src-phone has a cut of its own for an
  // upright phone (as its still has, in the page), where the wide one would have to be cropped to fit.
  document.querySelectorAll('video.cine-video').forEach((v) => {
    const src = () => (phone.matches && v.dataset.srcPhone) || (small && v.dataset.srcSm) || v.dataset.src;
    let near = false;
    const show = () => { if (near) start(v, src(), () => v.classList.add('on')); else release(v, 'on'); };
    new IntersectionObserver(([e]) => { near = e.isIntersecting; show(); }, { rootMargin: '300px 0px' }).observe(v);
    if (v.dataset.srcPhone) phone.addEventListener('change', () => { release(v, 'on'); show(); });
  });

  // World Tour: one film per room; two players take turns so each room dissolves into the next.
  document.querySelectorAll('.ctour').forEach((t) => {
    const clips = JSON.parse(t.dataset.clips || '[]'); if (!clips.length) return;
    const sec = t.closest('section');
    const vs = [...t.querySelectorAll('video')], pic = t.querySelector('.cine-poster');
    const ns = [...sec.querySelectorAll('.ct-n')], dots = [...sec.querySelectorAll('.ct-dot')];
    const FADE = 1.4;
    let i = 0, cur = 0, busy = 0, seen = false;
    const file = (k) => clips[k] + (small ? '-720.mp4' : '.mp4');
    const mark = (k) => {
      ns.forEach((n, j) => n.classList.toggle('show', j === k));
      dots.forEach((d, j) => { if (j === k) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); d.style.removeProperty('--p'); });
    };
    // a player primed with the next room, paused on its first frame, ready to dissolve in
    const prime = (v, k) => { if (v.dataset.k === String(k)) return; v.dataset.k = String(k); v.dataset.cur = file(k); v.src = file(k); v.preload = 'auto'; v.load(); };
    const go = (k) => {
      k = (k + clips.length) % clips.length;
      if (k === i && vs[cur].classList.contains('on')) return;
      const a = vs[cur], b = vs[1 - cur], id = ++busy;
      i = k; mark(k);
      // the still under the films follows the room, so a film that cannot play still shows the right place
      const poster = clips[k] + '-poster.jpg'; if (!pic.src.endsWith(poster)) pic.src = poster;
      if (!seen) return;
      prime(b, k);
      try { b.currentTime = 0; } catch {}
      framed(b, () => {
        if (id !== busy) return;
        b.classList.add('on'); a.classList.remove('on'); cur = 1 - cur;
        setTimeout(() => { if (id !== busy) return; a.pause(); prime(a, (i + 1) % clips.length); }, FADE * 1000 + 100);
      });
      const p = b.play(); if (p) p.catch(() => {});
    };
    vs.forEach((v) => v.addEventListener('timeupdate', () => {
      if (v !== vs[cur] || !v.duration || !v.classList.contains('on')) return;
      const d = dots[i]; if (d) d.style.setProperty('--p', Math.min(1, v.currentTime / (v.duration - FADE)).toFixed(3));
      if (v.currentTime > v.duration - FADE - 0.1) go(i + 1);
    }));
    // A clip that ends without handing over (a stalled neighbour) still moves on.
    vs.forEach((v) => v.addEventListener('ended', () => { if (v === vs[cur]) go(i + 1); }));
    dots.forEach((d, k) => d.addEventListener('click', () => go(k)));
    mark(0);
    new IntersectionObserver(([e]) => {
      seen = e.isIntersecting;
      if (seen) {
        const v = vs[cur];
        if (v.classList.contains('on')) { const p = v.play(); if (p) p.catch(() => {}); }
        else {
          // (re)start on the room on show, over its still
          const id = ++busy; prime(v, i); try { v.currentTime = 0; } catch {}
          framed(v, () => { if (id !== busy) return; v.classList.add('on'); setTimeout(() => { if (id === busy) prime(vs[1 - cur], (i + 1) % clips.length); }, 2000); });
          const p = v.play(); if (p) p.catch(() => {});
        }
      } else { busy++; vs.forEach((x) => release(x, 'on')); }
    }, { threshold: 0.2 }).observe(t);
  });

  // The Atelier's rooms: the room on show turns slowly in 3D while the carousel is on screen; only that one film is kept.
  const orbits = [...document.querySelectorAll('video.orbit')];
  const car = document.querySelector('.car');
  if (orbits.length && car) {
    const seen = new Set();
    const sync = () => orbits.forEach((v) => {
      const p = v.closest('.car-panel');
      const on = v.closest('.at-view').classList.contains('on') && !p.hidden && seen.has(p);
      if (on) start(v, v.dataset.src, () => v.classList.add('live'));
      else release(v, 'live');
    });
    const io = new IntersectionObserver((es) => { es.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target))); sync(); }, { threshold: 0.2 });
    new Set(orbits.map((v) => v.closest('.car-panel'))).forEach((p) => io.observe(p));
    new MutationObserver(sync).observe(car, { subtree: true, attributes: true, attributeFilter: ['class', 'hidden'] });
  }
})();
