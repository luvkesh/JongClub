// ---- The evening: a gold thread along the bottom of the header runs from 7 pm to midnight as the page is read.
// One tick per chapter, from each chapter's own time (.kicker .k-t), so it speaks the page's language; a tick jumps there.
(() => {
  const nav = document.getElementById('ev');
  const marks = [...document.querySelectorAll('main section[id] .kicker .k-t')].map((t) => ({ t, sec: t.closest('section[id]') }));
  if (!nav || marks.length < 3) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ol = document.createElement('ol'), now = document.createElement('p');
  now.className = 'ev-now';
  now.setAttribute('aria-hidden', 'true');
  const last = marks.length - 1;
  marks.forEach((m, i) => {
    const li = document.createElement('li'), a = document.createElement('a');
    li.style.setProperty('--x', String(i / last));
    a.href = '#' + m.sec.id;
    m.a = a;
    a.addEventListener('click', (e) => { e.preventDefault(); m.sec.scrollIntoView({ behavior: still ? 'auto' : 'smooth' }); });
    li.append(a); ol.append(li); m.li = li;
  });
  nav.append(ol, now);
  nav.hidden = false;
  // Names and times are read from the page each time its language changes.
  const names = () => {
    marks.forEach((m) => {
      const name = (m.sec.querySelector('.title, .vr-ways, h2') || m.t).textContent.trim();
      m.a.title = `${m.t.textContent.trim()} · ${name}`;
      m.a.setAttribute('aria-label', m.a.title);
    });
    if (cur >= 0) now.textContent = marks[cur].t.textContent.trim();
  };
  new MutationObserver(() => setTimeout(names, 0)).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  const hero = document.getElementById('welcome'), end = document.getElementById('final');
  let cur = -1;
  const update = () => {
    const mid = innerHeight * 0.5;
    // Where the reader is: the chapter crossing the middle of the screen, and how far through it.
    let p = 0, at = -1;
    marks.forEach((m, i) => {
      const r = m.sec.getBoundingClientRect();
      if (r.top < mid) { at = i; p = i + Math.min(1, (mid - r.top) / Math.max(1, r.height)) * (i < last ? 1 : 0); }
    });
    if (at >= 0 && at < last) {
      const next = marks[at + 1].sec.getBoundingClientRect().top;
      const top = marks[at].sec.getBoundingClientRect().top;
      p = at + Math.min(1, Math.max(0, (mid - top) / Math.max(1, next - top)));
    }
    const heroOut = !hero || hero.getBoundingClientRect().bottom < innerHeight * 0.4;
    const endIn = end && end.getBoundingClientRect().top < innerHeight * 0.5;
    nav.classList.toggle('on', heroOut && !endIn && at >= 0);
    nav.style.setProperty('--p', String(Math.max(0, p) / last));
    if (at !== cur) {
      marks.forEach((m, i) => { m.li.classList.toggle('past', i < at); m.li.classList.toggle('now', i === at); });
      nav.style.setProperty('--at', String(Math.max(0, at) / last));
      cur = at;
      if (at >= 0) now.textContent = marks[at].t.textContent.trim();
    }
  };
  // The time shows while the reader moves through the night, and steps aside once they stop to read.
  let raf = 0, rest = 0;
  addEventListener('scroll', () => {
    if (!raf) raf = requestAnimationFrame(() => { raf = 0; update(); });
    nav.classList.add('moving');
    clearTimeout(rest);
    rest = setTimeout(() => nav.classList.remove('moving'), 1400);
  }, { passive: true });
  addEventListener('resize', update, { passive: true });
  update();
  names();
})();
