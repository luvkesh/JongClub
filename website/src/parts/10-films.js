// ---- The films. Each lies over its still, which is its own first frame, and comes in only once a real frame has been
// drawn: a film that is slow, blocked (Low Power Mode, data saver) or refused leaves the still on show, never a black box.
// A picture held upright gets the film shot upright, a wide one the wide film; nothing is cropped to fit another shape.
// A film that leaves the screen gives its decoder back (Safari keeps only a few at once) and loads again from the cache.
// Anyone who asked for less motion, or for less data, keeps the stills.
const JC = (window.JC = window.JC || {});
// Tells when a part of the page comes near. (The root is named, because inside another page's frame, such as an artifact's,
// an observer without one takes no notice of its margins.)
JC.watch = (el, see, o) => { let w; try { w = new IntersectionObserver(see, { root: document, ...o }); } catch { w = new IntersectionObserver(see, o); } w.observe(el); };
// Gives a film or a voice its file, and says when it has it: from its address or, where that will not do, from memory. Safari (on iPhone
// and iPad that is every browser) asks for films in pieces and may refuse one from a server that sends only whole files, as
// chacklate.com/jongclub did in January 2027. So there the server is asked once, for two bytes. And from such a server no browser can
// start a film further on (`at`, in seconds).
(() => {
  const picky = 'webkitShowPlaybackTargetPicker' in HTMLVideoElement.prototype, kept = new Map();
  let asked = null;
  const sendsWhole = (src) => (asked ||= (async () => {
    const stop = new AbortController(), late = setTimeout(() => stop.abort(), 4000);
    try { return (await fetch(src, { headers: { Range: 'bytes=0-1' }, cache: 'no-store', signal: stop.signal })).status === 200; } catch { return false; } finally { clearTimeout(late); stop.abort(); }
  })());
  JC.give = async (el, src, at) => {
    JC.leave(el);
    const stop = (el.giving = new AbortController());
    if (!kept.has(src) && (at || (picky && await sendsWhole(src)))) {
      try { const r = await fetch(src, { signal: stop.signal }); if (r.ok) kept.set(src, URL.createObjectURL(await r.blob())); } catch { /* then from its address, as it is */ }
    }
    if (stop.signal.aborted) throw new DOMException('no longer wanted', 'AbortError');
    el.src = (kept.get(src) || src) + (at ? '#t=' + at : '');
  };
  // what is on its way is no longer wanted
  JC.leave = (el) => { el.giving?.abort(); el.giving = null; };
})();
(() => {
  JC.still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const net = navigator.connection || {};
  const motion = !JC.still && !net.saveData;
  const upright = matchMedia('(max-aspect-ratio: 1/1)');
  // One film for every screen, a light one for slow lines, and a sharper one for the large screens that play it smoothly
  // (phones keep the first: on a small screen nobody sees the difference, and it is half the data).
  const light = /(^|-)[23]g$/.test(net.effectiveType || '');
  let big = false;
  const large = () => Math.min(innerWidth, innerHeight) >= 600 && Math.max(innerWidth, innerHeight) * devicePixelRatio >= 2200;
  const framed = (v, cb) => {
    const gen = (v._gen = (v._gen || 0) + 1);
    const ok = () => { if (v._gen === gen) cb(); };
    if (v.requestVideoFrameCallback) { v.requestVideoFrameCallback(ok); return; }
    const t = () => { if (v.currentTime > 0 && v.readyState >= 2) { v.removeEventListener('timeupdate', t); ok(); } };
    v.addEventListener('timeupdate', t);
  };
  const play = (v) => { const p = v.play(); if (p) p.catch((e) => { if (e && e.name === 'NotAllowedError') rest(v.parentElement); }); };
  const start = (v, src) => {
    if (v.dataset.cur === src) { if (v.src) play(v); return; }
    v.dataset.cur = src; framed(v, () => v.classList.add('on'));
    JC.give(v, src).then(() => play(v), () => {});
  };
  // A film that tells its point only later has a picture of that moment for those who see no film.
  const rest = (f) => {
    const d = f.dataset, pic = upright.matches || !d.restWide ? d.rest : d.restWide;
    if (!pic || f.classList.contains('rests')) return;
    f.classList.add('rests');
    f.querySelectorAll('source').forEach((x) => x.remove());
    f.querySelector('img').src = pic;
  };
  const release = (v) => {
    if (!v.dataset.cur) return;
    v._gen = (v._gen || 0) + 1; JC.leave(v);
    v.pause(); v.classList.remove('on'); delete v.dataset.cur;
    v.removeAttribute('src'); v.load();
  };
  JC.films = { motion, start, release };
  const file = (f) => {
    const d = f.dataset, k = upright.matches || !d.wide ? 'up' : 'wide';
    return (light && d[k + 'Light']) || (big && !f.plain && large() && d[k + 'Big']) || d[k];
  };
  if (!motion) { document.querySelectorAll('.film[data-rest]').forEach(rest); return; }
  const begin = () => document.querySelectorAll('.film:not([data-deck])').forEach((f) => {
    const v = f.querySelector('video');
    let near = false;
    const show = () => (near ? start(v, file(f)) : release(v));
    JC.watch(f, ([e]) => { near = e.isIntersecting; show(); }, { rootMargin: '60% 0px' });
    upright.addEventListener('change', () => { release(v); show(); });
    // (a browser that promised too much gets the film for every screen)
    v.addEventListener('error', () => { if (v.dataset.cur && [f.dataset.upBig, f.dataset.wideBig].includes(v.dataset.cur)) { f.plain = true; release(v); show(); } });
  });
  const ask = large() && !light && navigator.mediaCapabilities?.decodingInfo({ type: 'file', video: { contentType: 'video/mp4; codecs="avc1.640033"', width: 2560, height: 1440, framerate: 60, bitrate: 9e6 } });
  if (ask) ask.then((a) => { big = a.supported && a.smooth; }, () => {}).then(begin); else begin();
})();

// ---- The opening goes through the thirteen rooms, two seconds in each: the name and the ticks follow the film,
// and a tap on the picture goes on to the next room.
(() => {
  const sec = document.getElementById('opening'), v = sec.querySelector('video');
  const name = document.getElementById('room-name'), ticks = [...document.getElementById('room-ticks').children];
  const rooms = ticks.map((t) => t.dataset.room), BEAT = 2;
  let at = -1;
  const show = (i, p) => {
    if (i !== at) { at = i; name.textContent = window.__t ? window.__t(rooms[i]) : rooms[i]; ticks.forEach((t, k) => t.style.setProperty('--p', k < i ? 1 : 0)); }
    ticks[i].style.setProperty('--p', p.toFixed(3));
  };
  const follow = () => {
    if (v.classList.contains('on') && !v.paused) { const t = v.currentTime; const i = Math.min(rooms.length - 1, Math.floor(t / BEAT + 0.004)); show(i, Math.min(1, t / BEAT - i)); }
    raf = visible ? requestAnimationFrame(follow) : 0;
  };
  let raf = 0, visible = false;
  JC.watch(sec, ([e]) => { visible = e.isIntersecting; document.documentElement.classList.toggle('at-opening', e.intersectionRatio > 0.5); if (visible && !raf) raf = requestAnimationFrame(follow); }, { threshold: [0, 0.5, 0.51] });
  document.addEventListener('jc:lang', () => { const i = at; at = -1; show(Math.max(0, i), 0); });
  document.getElementById('room-next').addEventListener('click', () => {
    if (!v.classList.contains('on')) { const p = v.play(); if (p) p.catch(() => {}); return; }
    const to = ((Math.floor(v.currentTime / BEAT + 0.004) + 1) % rooms.length) * BEAT + 0.01;
    if (v.seekable.length && v.seekable.end(0) > to) v.currentTime = to; else JC.give(v, v.dataset.cur, to).then(() => v.play()).catch(() => {});
  });
  show(0, 0);
})();

// ---- The rooms: a row of tall pictures. The one in the middle is lit and moves.
(() => {
  const deck = document.getElementById('deck'), cards = [...deck.children];
  let near = false, mid = null, raf = 0;
  const sync = () => {
    raf = 0;
    const at = deck.getBoundingClientRect(), c = at.left + at.width / 2;
    let best = null, least = Infinity;
    cards.forEach((k) => { const r = k.getBoundingClientRect(), d = Math.abs(r.left + r.width / 2 - c); if (d < least) { least = d; best = k; } });
    if (best !== mid) { mid?.classList.remove('mid'); best.classList.add('mid'); mid = best; }
    if (!JC.films.motion) return;
    // its film starts once the card has come to rest there
    cards.forEach((k) => { const f = k.querySelector('.film'), v = f.querySelector('video'); if (k !== mid || !near) JC.films.release(v); else if (f.dataset.up && least < k.offsetWidth * 0.2) JC.films.start(v, f.dataset.up); });
  };
  const soon = () => { raf ||= requestAnimationFrame(sync); };
  deck.classList.add('lit');
  deck.addEventListener('scroll', soon, { passive: true });
  addEventListener('resize', soon);
  JC.watch(deck, ([e]) => { near = e.isIntersecting; soon(); }, { rootMargin: '10% 0px' });
  // arrow keys and, where there is a mouse, a button at either side (d: 1 to the right, -1 to the left)
  const go = (d) => {
    const k = cards[Math.min(cards.length - 1, Math.max(0, cards.indexOf(mid) + (document.documentElement.dir === 'rtl' ? -d : d)))];
    const a = deck.getBoundingClientRect(), b = k.getBoundingClientRect();
    deck.scrollBy({ left: b.left + b.width / 2 - a.left - a.width / 2, behavior: JC.still ? 'auto' : 'smooth' });
  };
  deck.addEventListener('keydown', (e) => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); go(d); } });
  document.querySelectorAll('.deck-go').forEach((b) => b.addEventListener('click', () => go(+b.dataset.go)));
  // The first room stands in the middle, with others looking in from both sides.
  const first = deck.querySelector('[data-first]');
  const home = () => { const a = deck.getBoundingClientRect(), b = first.getBoundingClientRect(); deck.scrollLeft += b.left + b.width / 2 - a.left - a.width / 2; };
  home(); document.addEventListener('jc:lang', home);

})();
