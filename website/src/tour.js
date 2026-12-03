(() => {
  // Mei's guided tour: she speaks about the section you settle on, 500ms after scrolling stops,
  // and fades out as soon as you move on. Off until you ask; the choice is remembered.
  // She lives in one small floating button on the right edge: drag it anywhere, tap it for a
  // small panel (captions, pause, end), or minimise it to a slim tab on the edge of the screen.
  const LINES = {{TOUR}};
  const KEY = 'jongclub.site.tour.v1';
  const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const btn = document.getElementById('mei-btn'), live = document.getElementById('mei-live'), cap = document.getElementById('mei-caption'), orb = document.getElementById('mei-orb'), panel = document.getElementById('mei-panel'), tab = document.getElementById('mei-tab'), hint = document.getElementById('mei-hint');
  const startBtn = document.getElementById('mei-yes'), pauseBtn = document.getElementById('mei-pause'), stopBtn = document.getElementById('mei-stop'), minBtn = document.getElementById('mei-min'), closeBtn = document.getElementById('mei-close');
  const t = (en) => (window.__t ? window.__t(en) : en);
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const IDLE = 'Let me show you around. I will tell you about each part of the club as you scroll.';
  // The caption keeps its English source, so a language change translates what is showing, even after she has finished.
  let capEn = null;
  const setCap = (en) => { capEn = en; cap.textContent = t(en); };
  document.addEventListener('jc:lang', () => { if (capEn) cap.textContent = t(capEn); });
  // Her captions repeat what she says aloud, so screen readers hear them only while she is silent.
  const quietCaptions = (v) => (v ? cap.setAttribute('aria-live', 'off') : cap.setAttribute('aria-live', 'polite'));
  document.querySelectorAll('.mei-tool img, .mei-orb img, .mei-tab img').forEach((img) => img.addEventListener('error', () => { img.parentElement.classList.add('noimg'); img.remove(); }));
  const sections = Object.keys(LINES).map((k) => document.getElementById(k)).filter(Boolean).sort((a, b) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1));
  // When Mei has finished a section, a cue invites the visitor on to the next; any scroll hides it.
  const nextBtn = document.getElementById('mei-next');
  let nextTo = null, cueAt = 0, pin = null, pinAt = 0;
  const hideCue = () => { if (!nextTo) return; nextTo = null; nextBtn.classList.remove('show'); setTimeout(() => { if (!nextTo) nextBtn.hidden = true; }, 500); };
  const showCue = (key) => {
    const i = sections.findIndex((s) => s.id === key), nx = sections[i + 1];
    if (i < 0 || !nx || current() !== key || live.classList.contains('min')) return;
    nextTo = nx; cueAt = scrollY; nextBtn.hidden = false; requestAnimationFrame(() => nextBtn.classList.add('show'));
  };
  nextBtn.addEventListener('click', () => { const nx = nextTo; hideCue(); if (!nx) return; pin = nx.id; pinAt = performance.now(); nx.scrollIntoView({ behavior: still() ? 'auto' : 'smooth', block: 'start' }); if (!nx.hasAttribute('tabindex')) nx.setAttribute('tabindex', '-1'); nx.focus({ preventScroll: true }); });
  let on = false, paused = false, audio = null, playingKey = null, doneKey = null, lastSection = null, settle = 0, capTimer = 0, itemT = 0;

  // ---- the small panel beside the button
  const openPanel = (v, focus) => {
    panel.hidden = !v; live.classList.toggle('open', v); orb.setAttribute('aria-expanded', String(v)); hint.hidden = true;
    if (v) side(); if (v && focus) (on ? pauseBtn : startBtn).focus({ preventScroll: true });
  };
  // ---- one Web Audio context unlocked by the visitor's tap. iPhone Safari refuses <audio> started
  // from a scroll timer, so every later section would stay silent otherwise.
  let actx = null, voice = null;
  const unlock = () => {
    window.__playback && window.__playback();
    if (!actx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; actx = new C(); voice = actx.createGain(); voice.connect(actx.destination); }
    if (actx.state !== 'running' && !paused) actx.resume().catch(() => {});
    const b = actx.createBuffer(1, 1, 22050), s0 = actx.createBufferSource(); s0.buffer = b; s0.connect(actx.destination); try { s0.start(0); } catch {}
  };
  const buffers = new Map();
  const load = (key) => {
    if (!buffers.has(key)) buffers.set(key, fetch(LINES[key].src).then((r) => r.arrayBuffer()).then((ab) => new Promise((res, rej) => actx.decodeAudioData(ab, res, rej))).catch((e) => { buffers.delete(key); throw e; }));
    return buffers.get(key);
  };
  const label = () => {
    window.__attr(orb, 'aria-label', !on ? 'Mei, your guide. Open her panel.' : paused ? 'Mei is paused. Open her panel.' : 'Mei is guiding you. Open her panel.');
    pauseBtn.querySelector('span:last-child').textContent = t(paused ? 'Resume' : 'Pause'); pauseBtn.dataset.en = paused ? 'Resume' : 'Pause';
    pauseBtn.setAttribute('aria-pressed', String(paused));
  };
  document.addEventListener('jc:lang', () => label());
  const setPaused = (v) => {
    paused = v; live.classList.toggle('paused', v); label();
    if (v) { clearTimeout(settle); if (actx) actx.suspend().catch(() => {}); live.classList.remove('talking'); window.__duck && window.__duck(false); }
    else { unlock(); if (audio && audio.sec !== current()) { fadeOut(); lastSection = null; } if (audio) { live.classList.add('talking'); window.__duck && window.__duck(true); } else onScroll(); }
  };
  // After Continue, the section it scrolled to keeps the floor while it is on screen (also while the smooth scroll is still bringing it up), so short sections
  // (the prologue, World Tour, the interlude) get their own line instead of the next section's.
  const current = () => { const mid = innerHeight / 2; if (pin) { const p = document.getElementById(pin), r = p && p.getBoundingClientRect(); if (r && r.top < innerHeight && r.bottom > 90) return pin; if (performance.now() - pinAt > 4000) pin = null; } let best = null; for (const s of sections) { const r = s.getBoundingClientRect(); if (r.top <= mid && r.bottom > mid) best = s; } return best && best.id; };
  const fadeOut = () => {
    if (!audio) return;
    const a = audio; audio = null; playingKey = null; quietCaptions(false); live.classList.remove('talking'); clearInterval(capTimer);
    if (a.src) { const now = actx.currentTime; a.gain.gain.cancelScheduledValues(now); a.gain.gain.setValueAtTime(a.gain.gain.value, now); a.gain.gain.linearRampToValueAtTime(0, now + 0.35); try { a.src.stop(now + 0.4); } catch {} }
    window.__duck && window.__duck(false);
  };
  const speak = (key) => {
    const L = LINES[key]; if (!L || !actx) return;
    fadeOut(); hideCue();
    const a = { key, sec: key.startsWith('item-') ? 'collect' : key, src: null, gain: actx.createGain(), t0: 0 }; audio = a; playingKey = key;
    if (!key.startsWith('item-')) lastSection = key;
    a.gain.connect(voice);
    const cues = L.cues;
    setCap(cues[0].text);
    load(key).then((buf) => {
      if (audio !== a) return;
      const src = actx.createBufferSource(); src.buffer = buf; src.connect(a.gain); a.src = src; a.t0 = actx.currentTime;
      src.onended = () => { if (audio !== a) return; audio = null; playingKey = null; doneKey = key; quietCaptions(false); live.classList.remove('talking'); clearInterval(capTimer); window.__duck && window.__duck(false); if (!key.startsWith('item-')) showCue(key); };
      src.start(); quietCaptions(true);
      if (!paused) { live.classList.add('talking'); window.__duck && window.__duck(true); }
      const sync = () => { const el = actx.currentTime - a.t0; let c = cues[0]; for (const x of cues) if (el + 0.05 >= x.t) c = x; if (capEn !== c.text) setCap(c.text); };
      clearInterval(capTimer); capTimer = setInterval(sync, 150);
      // Fetch the neighbouring sections so the next one starts at once.
      const ks = Object.keys(LINES), i = ks.indexOf(key); [ks[i + 1], ks[i - 1]].forEach((k) => k && load(k).catch(() => {}));
    }).catch(() => { if (audio === a) { audio = null; playingKey = null; } });
  };
  const onScroll = () => {
    if (nextTo && Math.abs(scrollY - cueAt) > 24) hideCue();
    if (!on || paused) return;
    const k = current();
    if (audio && k !== audio.sec) { fadeOut(); clearTimeout(itemT); }
    clearTimeout(settle);
    settle = setTimeout(() => { const k2 = current(); if (k2 && k2 !== lastSection && (!audio || audio.sec !== k2)) speak(k2); }, 500);
  };
  const setOn = (v) => {
    on = v; store.set(KEY, v ? '1' : '0'); btn.setAttribute('aria-pressed', v); paused = false; live.classList.remove('paused'); live.classList.toggle('on', v); label();
    if (v) { unlock(); doneKey = null; lastSection = null; setCap('Scroll, and I\'ll tell you about each part of the club.'); onScroll(); if (!live.classList.contains('min')) openPanel(true); }
    else { clearTimeout(settle); fadeOut(); hideCue(); setCap(IDLE); }
  };
  addEventListener('scroll', onScroll, { passive: true });
  // A piece in the Atelier gets its own line once it has been on show for half a second.
  addEventListener('jc:item', (e) => {
    if (!on || paused || !LINES[e.detail] || current() !== 'collect') return;
    clearTimeout(itemT); clearTimeout(settle);
    if (audio) fadeOut();
    itemT = setTimeout(() => speak(e.detail), 500);
  });
  btn.addEventListener('click', () => { minimise(false); setOn(!on); if (!on) openPanel(false); });
  startBtn.addEventListener('click', () => { setOn(true); pauseBtn.focus({ preventScroll: true }); });
  stopBtn.addEventListener('click', () => { setOn(false); startBtn.focus({ preventScroll: true }); });
  pauseBtn.addEventListener('click', () => setPaused(!paused));
  closeBtn.addEventListener('click', () => { openPanel(false); orb.focus({ preventScroll: true }); });
  const ccBtn = document.getElementById('mei-cc'), CC_KEY = 'jongclub.site.captions';
  const setCaptions = (v) => { live.classList.toggle('nocap', !v); ccBtn.setAttribute('aria-pressed', String(v)); window.__attr(ccBtn, 'aria-label', v ? 'Hide captions' : 'Show captions'); window.__attr(ccBtn, 'title', v ? 'Hide captions' : 'Show captions'); };
  setCaptions(store.get(CC_KEY) !== '0');
  ccBtn.addEventListener('click', () => { const v = live.classList.contains('nocap'); store.set(CC_KEY, v ? '1' : '0'); setCaptions(v); });

  // ---- the button floats: drag it anywhere (a drag never counts as a tap); it remembers its place
  const POS = 'jongclub.site.mei-pos.v2', MIN = 'jongclub.site.mei-min.v1';
  const bounds = () => { const top = (document.querySelector('.top')?.getBoundingClientRect().bottom || 64) + 10, s = orb.offsetWidth || 64; return { l: 10, t: top, r: innerWidth - s - 10, b: innerHeight - s - 14 }; };
  let pos = null;
  // which side the panel opens on, so it always stays on screen
  const side = () => { const r = orb.getBoundingClientRect(); live.classList.toggle('left', r.left + r.width / 2 < innerWidth / 2); live.classList.toggle('low', r.top + r.height / 2 > innerHeight * 0.55); };
  const place = (x, y, save) => { const b = bounds(); pos = { x: Math.max(b.l, Math.min(b.r, x)), y: Math.max(b.t, Math.min(b.b, y)) }; live.classList.add('placed'); live.style.setProperty('--mx', pos.x + 'px'); live.style.setProperty('--my', pos.y + 'px'); side(); if (save) store.set(POS, JSON.stringify({ fx: pos.x / innerWidth, fy: pos.y / innerHeight })); };
  try { const p = JSON.parse(store.get(POS) || 'null'); if (p) place(p.fx * innerWidth, p.fy * innerHeight); } catch {}
  addEventListener('resize', () => { if (pos) place(pos.x > innerWidth / 2 ? innerWidth : pos.x, pos.y); else side(); });
  let drag = null, dragged = false;
  orb.addEventListener('pointerdown', (e) => { dragged = false; const r = orb.getBoundingClientRect(); drag = { x0: e.clientX, y0: e.clientY, l: r.left, t: r.top, id: e.pointerId }; try { orb.setPointerCapture(e.pointerId); } catch {} });
  orb.addEventListener('pointermove', (e) => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x0, dy = e.clientY - drag.y0;
    if (!dragged && Math.hypot(dx, dy) < 6) return;
    if (!dragged) { dragged = true; live.classList.add('dragging'); hint.hidden = true; }
    place(drag.l + dx, drag.t + dy);
  });
  const release = () => { if (dragged) { live.classList.remove('dragging'); place(pos.x, pos.y, true); } drag = null; };
  orb.addEventListener('pointerup', release); orb.addEventListener('pointercancel', release);
  orb.addEventListener('contextmenu', (e) => e.preventDefault());
  orb.addEventListener('keydown', (e) => { const d = { ArrowUp: [0, -40], ArrowDown: [0, 40], ArrowLeft: [-40, 0], ArrowRight: [40, 0] }[e.key]; if (!d) return; e.preventDefault(); const r = orb.getBoundingClientRect(); place(r.left + d[0], r.top + d[1], true); });
  orb.addEventListener('click', () => { if (dragged) { dragged = false; return; } openPanel(panel.hidden, true); });
  // ---- minimise: Mei tucks into a slim tab on the edge; the tour, if running, carries on
  const minimise = (v) => { live.classList.toggle('min', v); tab.hidden = !v; orb.hidden = v; if (v) { openPanel(false); hideCue(); } store.set(MIN, v ? '1' : '0'); };
  minBtn.addEventListener('click', () => { minimise(true); tab.focus({ preventScroll: true }); });
  tab.addEventListener('click', () => { minimise(false); openPanel(true, true); });
  if (store.get(MIN) === '1') minimise(true);
  // Escape closes the panel first, then ends the tour (unless it was closing the language menu).
  addEventListener('keydown', (e) => { if (e.key !== 'Escape' || window.__langEsc === e || document.body.classList.contains('th-open')) return; if (!panel.hidden) { openPanel(false); if (live.contains(document.activeElement)) orb.focus({ preventScroll: true }); return; } if (on) setOn(false); });
  // A tap outside the panel puts it away while the tour is off, so it never sits over the page.
  addEventListener('pointerdown', (e) => { if (!panel.hidden && !on && !live.contains(e.target)) openPanel(false); });
  document.addEventListener('visibilitychange', () => { if (!actx || paused || !on) return; document.hidden ? actx.suspend().catch(() => {}) : actx.resume().catch(() => {}); });
  setCap(IDLE); label(); side();
  const saved = store.get(KEY);
  if (saved === '1') {
    // Sound needs a tap first, so a returning visitor's tour resumes on their first tap or key.
    btn.setAttribute('aria-pressed', 'true'); live.classList.add('on'); setCap('Tap anywhere and I will carry on the tour.'); if (!live.classList.contains('min')) openPanel(true);
    const first = (e) => { removeEventListener('click', first, true); removeEventListener('touchend', first, true); removeEventListener('keydown', first, true); if (on) return; if (e.target.closest && e.target.closest('#mei-stop, #mei-btn, #mei-min, #mei-close')) return; on = true; label(); unlock(); doneKey = null; lastSection = null; onScroll(); };
    addEventListener('click', first, true); addEventListener('touchend', first, true); addEventListener('keydown', first, true);
  } else if (saved !== '0' && store.get(MIN) !== '1') {
    // A first visit: a quiet word beside the button, once, then it gets out of the way.
    setTimeout(() => { if (!on && panel.hidden) { hint.hidden = false; setTimeout(() => { hint.hidden = true; }, 7000); } }, 2200);
  }
})();
