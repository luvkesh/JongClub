/* Branch D: Variations, Mini-games, the numbers, the Atelier (with Details and Play for It), The House. */
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const smooth = still ? 'auto' : 'smooth';
  const rtl = () => document.documentElement.dir === 'rtl';

  // A tab list: the selected tab is the single Tab stop; Left/Right (mirrored in Arabic), Home and End move and select.
  const tablist = (bar, select) => {
    if (!bar) return null;
    const tabs = [...bar.querySelectorAll('[role="tab"]')];
    const pick = (t, focus) => {
      tabs.forEach((x) => { const on = x === t; x.setAttribute('aria-selected', String(on)); x.tabIndex = on ? 0 : -1; });
      if (focus) t.focus();
      select(t);
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => pick(t, false));
      t.addEventListener('keydown', (e) => {
        const back = rtl() ? 'ArrowRight' : 'ArrowLeft', fwd = rtl() ? 'ArrowLeft' : 'ArrowRight';
        const j = e.key === fwd ? i + 1 : e.key === back ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : null;
        if (j == null) return;
        e.preventDefault();
        pick(tabs[(j + tabs.length) % tabs.length], true);
      });
    });
    return { tabs, pick };
  };

  // ---- Variations: the Featured six by default; region, rule type or A–Z show all thirty-one.
  const vg = document.getElementById('vr-grid');
  if (vg) {
    const cards = [...vg.querySelectorAll('.vr-card')], groups = [...vg.querySelectorAll('.vr-group')];
    const more = document.querySelector('.vr-more .btn');
    const R = ['ea', 'sea', 'in', 'west'], T = ['formal', 'regional', 'house'];
    const show = (mode) => {
      vg.dataset.mode = mode;
      const az = [...cards].sort((a, b) => a.querySelector('b').textContent.localeCompare(b.querySelector('b').textContent, document.documentElement.lang));
      cards.forEach((c, i) => {
        let o = i, on = true;
        if (c.classList.contains('lead')) o = -1;
        else if (mode === 'featured') { on = c.dataset.f != null; o = +c.dataset.f; }
        else if (mode === 'region') o = (R.indexOf(c.dataset.r) + 1) * 100 + i;
        else if (mode === 'type') o = (T.indexOf(c.dataset.t) + 1) * 100 + i;
        else o = az.indexOf(c);
        // India Rules leads the full views on a row of its own, inside its group where there are groups
        if (c.classList.contains('lead') && mode === 'region') o = (R.indexOf(c.dataset.r) + 1) * 100 - 0.5;
        if (c.classList.contains('lead') && mode === 'type') o = (T.indexOf(c.dataset.t) + 1) * 100 - 0.5;
        c.style.order = o; c.hidden = !on;
      });
      groups.forEach((g) => {
        const [k, v] = g.dataset.g.split('-');
        g.hidden = !((mode === 'region' && k === 'r') || (mode === 'type' && k === 't'));
        g.style.order = ((k === 'r' ? R : T).indexOf(v) + 1) * 100 - 1;
      });
      const sel = document.querySelector(`.vr-tabs [data-v="${mode}"]`);
      if (sel) vg.setAttribute('aria-labelledby', sel.id);
      if (more) { more.classList.toggle('open', mode !== 'featured'); more.setAttribute('aria-expanded', String(mode !== 'featured')); }
    };
    const tl = tablist(document.querySelector('.vr-tabs'), (t) => show(t.dataset.v));
    const pick = (v) => tl && tl.pick(tl.tabs.find((t) => t.dataset.v === v), false);
    more && more.addEventListener('click', () => {
      if (vg.dataset.mode === 'featured') pick('region');
      else { pick('featured'); document.querySelector('.vr-bar').scrollIntoView({ block: 'center', behavior: smooth }); }
    });
    show('featured');
    // Each family opens the by-type view at its own group.
    document.querySelectorAll('.vr-fams [data-fam]').forEach((b) => b.addEventListener('click', () => {
      pick('type');
      const g = vg.querySelector(`[data-g="t-${b.dataset.fam}"]`);
      (g || vg).scrollIntoView({ block: 'start', behavior: smooth });
    }));
  }

  // ---- Mini-games: the tabs filter the list by the kind of game.
  const list = document.getElementById('mg-list');
  if (list) {
    const items = [...list.children], panel = document.getElementById('mg-panel');
    const more = document.querySelector('.mg-more .btn');
    // "All" shows the first eight until the reader asks for the rest; a kind shows every game of that kind.
    let open = false;
    const fold = (c) => {
      const short = c === 'all' && !open;
      panel && panel.classList.toggle('short', short);
      if (more) { more.parentElement.hidden = c !== 'all'; more.classList.toggle('open', open); more.setAttribute('aria-expanded', String(open)); }
    };
    more && more.addEventListener('click', () => {
      open = !open;
      fold('all');
      if (!open) document.getElementById('mg-all').scrollIntoView({ block: 'start', behavior: smooth });
    });
    tablist(document.querySelector('.mg-tabs'), (t) => {
      const c = t.dataset.c;
      items.forEach((li) => (li.hidden = c !== 'all' && li.dataset.c !== c));
      fold(c);
      (document.getElementById('mg-panel') || list).setAttribute('aria-labelledby', t.id);
    });
    fold('all');
    // The sprite sheets load once the reader is within two screens of the section.
    const mg = document.getElementById('minigames');
    const near = new IntersectionObserver((es) => {
      if (!es.some((e) => e.isIntersecting)) return;
      near.disconnect();
      mg.querySelectorAll('.gicon').forEach((el) => { const m = /url\(["']?([^"')]+)/.exec(el.style.backgroundImage); if (m) new Image().src = m[1]; });
      mg.querySelectorAll('img[loading=lazy]').forEach((img) => (img.loading = 'eager'));
    }, { rootMargin: '200% 0px 200% 0px' });
    near.observe(mg);
    // No pointer on touch screens: each icon turns while its card is on screen.
    if (matchMedia('(hover: none)').matches && !still) {
      const sway = new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle('sway', e.isIntersecting)), { threshold: 0.6 });
      items.forEach((li) => sway.observe(li));
    }
  }

  // ---- The numbers: the real figures are in the page from the start (and read by screen readers from a
  // hidden copy); the visible ones count up once, as decoration only.
  if (!still && 'IntersectionObserver' in window) {
    document.querySelectorAll('.cn-v').forEach((v) => {
      const to = +v.dataset.n; if (!to) return;
      const o = new IntersectionObserver(([e]) => {
        if (!e.isIntersecting) return;
        o.disconnect();
        const t0 = performance.now();
        const step = (t) => { const k = Math.min(1, (t - t0) / 1300); v.textContent = String(Math.max(1, Math.round(to * (1 - Math.pow(1 - k, 3))))); if (k < 1) requestAnimationFrame(step); else v.textContent = String(to); };
        requestAnimationFrame(step);
      }, { threshold: 0.7 });
      o.observe(v);
    });
  }

  // ---- The Atelier: a category, then one piece at a time.
  const car = document.querySelector('#collect .car');
  if (car) {
    const panels = new Map();
    car.querySelectorAll('.car-panel').forEach((panel) => {
      const views = [...panel.querySelectorAll('.at-view')], infos = [...panel.querySelectorAll('.at-info')], thumbs = [...panel.querySelectorAll('.thumbs button')];
      const strip = panel.querySelector('.thumbs'), count = panel.querySelector('.count b');
      let at = 0;
      const warm = () => [1, 2, -1].forEach((d) => { const img = views[(at + d + views.length) % views.length].querySelector('img'); if (img && img.loading === 'lazy') img.loading = 'eager'; });
      const show = (i, quiet) => {
        at = (i + views.length) % views.length;
        const img = views[at].querySelector('img'); if (img) img.loading = 'eager';
        views.forEach((v, n) => v.classList.toggle('on', n === at));
        infos.forEach((f, n) => { f.classList.toggle('on', n === at); f.hidden = n !== at; });
        thumbs.forEach((b, n) => (n === at ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
        count.textContent = at + 1;
        warm();
        if (!quiet) dispatchEvent(new CustomEvent('jc:item', { detail: infos[at].dataset.voice }));
        const b = thumbs[at];
        const sr = strip.getBoundingClientRect(), br = b.getBoundingClientRect();
        if (br.left < sr.left || br.right > sr.right) strip.scrollBy({ left: br.left - sr.left - (sr.width - br.width) / 2, behavior: smooth });
      };
      panel.querySelector('.prev').addEventListener('click', () => show(at - 1));
      panel.querySelector('.next').addEventListener('click', () => show(at + 1));
      thumbs.forEach((b, n) => b.addEventListener('click', () => show(n)));
      // the tray's arrows show only where there is more to see
      const tl = panel.querySelector('.tarrow.l'), tr = panel.querySelector('.tarrow.r');
      const dir = () => (rtl() ? -1 : 1);
      const ends = () => { const x = Math.abs(strip.scrollLeft), room = strip.scrollWidth - strip.clientWidth; tl.classList.toggle('off', x < 4); tr.classList.toggle('off', x > room - 4); };
      tl.addEventListener('click', () => strip.scrollBy({ left: -strip.clientWidth * 0.8 * dir(), behavior: smooth }));
      tr.addEventListener('click', () => strip.scrollBy({ left: strip.clientWidth * 0.8 * dir(), behavior: smooth }));
      strip.addEventListener('scroll', ends, { passive: true });
      if (window.ResizeObserver) new ResizeObserver(ends).observe(strip);
      ends();
      // a sideways swipe on the picture turns to the next piece
      const stage = panel.querySelector('.at-stage');
      let x0 = null;
      stage.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
      stage.addEventListener('pointerup', (e) => { if (x0 === null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 40) show(at + ((dx < 0) !== rtl() ? 1 : -1)); });
      panels.set(panel.id, { show, warm, cur: () => infos[at] });
    });
    tablist(car.querySelector('.car-tabs'), (t) => {
      const id = t.getAttribute('aria-controls');
      car.querySelectorAll('.car-panel').forEach((p) => (p.hidden = p.id !== id));
      const p = panels.get(id);
      if (p) { p.warm(); dispatchEvent(new CustomEvent('jc:item', { detail: p.cur().dataset.voice })); }
    });
    // thumbnails load once the Atelier is near
    const io = new IntersectionObserver((es) => {
      if (!es[0].isIntersecting) return;
      io.disconnect();
      car.querySelectorAll('.thumbs img').forEach((img) => (img.loading = 'eager'));
      panels.forEach((p) => p.warm());
    }, { rootMargin: '100% 0px 100% 0px' });
    io.observe(car);
  }

  // ---- reveal the lower sections' cards as they arrive (never with reduced motion)
  if (!still && 'IntersectionObserver' in window) {
    const sel = '.vr-head, .mg-head, .lh, .at-head, .hs-story, .vr-fams li, .vr-kit, .vr-tour, .mg-card, .mg-notes li, .cn-row li, .at-vitrine, .dt-card, .er-group, .hs-contact';
    const els = [...document.querySelectorAll(sel)];
    els.forEach((el) => { el.classList.add('lr'); el.style.setProperty('--d', Math.min([...el.parentElement.children].indexOf(el), 6) * 0.07 + 's'); });
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -6% 0px', threshold: 0.08 });
    els.forEach((el) => io.observe(el));
  }
})();
