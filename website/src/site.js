(() => {
  // The final redesign's page behaviour: the video loops, the device screens' scale,
  // the count-up (the true numbers stay in the page for screen readers) and the Atelier tabs.
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- video loops: the painted still shows first; the loop loads when its band is near,
  // plays only while on screen, and fades in once it is truly running. Phones get the 720p file.
  if (!still && 'IntersectionObserver' in window) {
    const small = innerWidth <= 900 || (navigator.connection && navigator.connection.saveData);
    document.querySelectorAll('.cine').forEach((c) => {
      const v = c.querySelector('video'); if (!v) return;
      v.muted = true; v.loop = true; v.playsInline = true;
      v.addEventListener('playing', () => c.classList.add('live'), { once: true });
      v.addEventListener('error', () => c.classList.remove('live'));
      let near = false;
      new IntersectionObserver(([e]) => { if (e.isIntersecting && !near) { near = true; v.src = (small && v.dataset.sm) || v.dataset.src; v.preload = 'auto'; v.load(); } }, { rootMargin: '120% 0px 120% 0px' }).observe(c);
      new IntersectionObserver(([e]) => { if (e.isIntersecting) { if (near) v.play().catch(() => {}); } else if (!v.paused) v.pause(); }, { threshold: 0.05 }).observe(c);
      v.addEventListener('canplay', () => { const r = c.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) v.play().catch(() => {}); });
    });
    document.addEventListener('visibilitychange', () => document.querySelectorAll('.cine video').forEach((v) => { if (document.hidden) v.pause(); else { const r = v.getBoundingClientRect(); if (v.src && r.bottom > 0 && r.top < innerHeight) v.play().catch(() => {}); } }));
  }

  // ---- the Academy and Club screens are drawn at 1120px wide and scaled to their device
  const screens = [...document.querySelectorAll('.scr-pos')];
  const fit = () => screens.forEach((p) => {
    const sec = p.closest('section'), wide = getComputedStyle(p).position === 'absolute';
    const k = wide ? sec.getBoundingClientRect().height / (sec.id === 'learn' ? 880 : 837) : p.clientWidth / (p.firstElementChild.offsetWidth || 1120);
    if (k > 0) p.style.setProperty('--k', k.toFixed(5));
  });
  if (screens.length) { fit(); addEventListener('resize', fit); addEventListener('load', fit); if ('ResizeObserver' in window) { const ro = new ResizeObserver(fit); screens.forEach((p) => ro.observe(p.closest('section'))); } }

  // ---- the big numbers count up once, as decoration only: the real figure is in the page from
  // the first render (read by assistive technology), and the moving digits are hidden from it.
  document.querySelectorAll('[data-count]').forEach((b) => {
    const to = parseInt(b.textContent, 10); if (!to) return;
    b.setAttribute('aria-label', String(to)); b.setAttribute('role', 'text');
    if (still || !('IntersectionObserver' in window)) return;
    const real = document.createElement('span'); real.className = 'sr-only';
    while (b.firstChild) real.appendChild(b.firstChild);
    const show = document.createElement('span'); show.setAttribute('aria-hidden', 'true'); show.textContent = String(to);
    b.append(real, show);
    const o = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return; o.disconnect(); const t0 = performance.now();
      const step = (t) => { const k = Math.min(1, (t - t0) / 1400); show.textContent = String(Math.max(1, Math.round(to * (1 - Math.pow(1 - k, 3))))); if (k < 1) requestAnimationFrame(step); else show.textContent = String(to); };
      requestAnimationFrame(step);
    }, { threshold: 0.6 });
    o.observe(b);
  });

  // ---- the Atelier's tabs: the selected one is the single Tab stop; arrow keys move between them
  document.querySelectorAll('.car-tabs').forEach((bar) => {
    const tabs = [...bar.querySelectorAll('[role=tab]')];
    const sync = () => tabs.forEach((t) => { t.tabIndex = t.getAttribute('aria-selected') === 'true' ? 0 : -1; });
    sync(); bar.addEventListener('click', () => setTimeout(sync)); bar.addEventListener('keydown', () => setTimeout(sync));
    tabs.forEach((t) => { if (!t.id) t.id = 'tab-' + t.getAttribute('aria-controls'); const p = document.getElementById(t.getAttribute('aria-controls')); if (p) { p.setAttribute('aria-labelledby', t.id); p.removeAttribute('aria-label'); } });
  });
})();
