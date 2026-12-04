(() => {
  // Mei, the club's host: a floating button at the side of the page (drag it anywhere, it settles on the
  // nearest edge; minimise it to her face) and a small panel with her guided tour, Try a Hand and a
  // preview of Ask Mei, which opens to members with the club.
  // The guided tour: she speaks about the section you settle on, 500ms after scrolling stops,
  // and fades out as soon as you move on. Off until you ask; the choice is remembered.
  const LINES = {{TOUR}};
  const KEY = 'jongclub.site.tour.v1', POS = 'jongclub.site.mei-pos.v2', MIN = 'jongclub.site.mei-min.v1', MUTE = 'jongclub.site.mei-mute.v1', CC_KEY = 'jongclub.site.captions';
  const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const $ = (id) => document.getElementById(id);
  const fl = $('mei-fl'), fab = $('mei-fab'), panel = $('mei-panel'), cap = $('mei-caption'), pcap = $('mei-pcap'), hint = $('mei-hint');
  const tourBtn = $('mei-tour'), stopBtn = $('mei-stop'), nextBtn = $('mei-next'), skipBtn = $('mei-skip'), muteBtn = $('mei-mute'), ccBtn = $('mei-cc');
  if (!fl || !fab || !panel) return;
  const t = (en) => (window.__t ? window.__t(en) : en);
  const attr = (el, a, en) => (window.__attr ? window.__attr(el, a, en) : el.setAttribute(a, en));
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.mei-face img').forEach((img) => img.addEventListener('error', () => { img.parentElement.classList.add('noimg'); img.remove(); }));

  // ---- captions: each keeps its English source, so a language change translates what is showing
  let capEn = null;
  const setCap = (en) => { capEn = en; cap.textContent = t(en); pcap.textContent = t(en); pcap.hidden = !on; };
  document.addEventListener('jc:lang', () => { if (capEn) { cap.textContent = t(capEn); pcap.textContent = t(capEn); } });
  // Her captions repeat what she says aloud, so screen readers hear them only while she is silent.
  const bubble = $('mei-say');
  const quietCaptions = (v) => bubble && (v && !muted ? bubble.setAttribute('aria-live', 'off') : bubble.removeAttribute('aria-live'));

  const sections = Object.keys(LINES).map((k) => document.getElementById(k)).filter(Boolean).sort((a, b) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1));
  let on = false, paused = false, muted = store.get(MUTE) === '1', audio = null, doneKey = null, lastSection = null, settle = 0, capTimer = 0, peekT = 0, itemT = 0;
  let nextTo = null, cueAt = 0, pin = null, pinAt = 0;

  // ---- the panel's tour controls show the tour's state
  const sync = () => {
    const s = on ? (paused ? 'paused' : 'on') : 'off';
    $('mei-status').querySelectorAll('[data-s]').forEach((x) => (x.hidden = x.dataset.s !== s));
    const l = on ? (paused ? 'resume' : 'pause') : 'start';
    tourBtn.querySelectorAll('[data-l]').forEach((x) => (x.hidden = x.dataset.l !== l));
    tourBtn.querySelector('.i-play').hidden = l === 'pause'; tourBtn.querySelector('.i-pause').hidden = l !== 'pause';
    stopBtn.hidden = !on; pcap.hidden = !on || !capEn || fl.classList.contains('nocap');
    fl.classList.toggle('touring', on); fl.classList.toggle('paused', on && paused);
    attr(fab, 'aria-label', on ? (paused ? 'Mei, your host. The tour is paused.' : 'Mei, your host. Guiding you now.') : 'Mei, your host');
  };
  // The bubble beside the button shows her words for a moment; hovering or focusing the button keeps it up.
  const peek = (ms = 3500) => { fl.classList.add('show'); clearTimeout(peekT); if (ms) peekT = setTimeout(() => { if (!fl.matches(':hover') && !fl.contains(document.activeElement)) fl.classList.remove('show'); }, ms); };

  // When Mei has finished a section, a cue invites the visitor on to the next; any scroll hides it.
  const hideCue = () => { if (!nextTo) return; nextTo = null; nextBtn.hidden = true; };
  const showCue = (key) => {
    const i = sections.findIndex((s) => s.id === key), nx = sections[i + 1];
    if (i < 0 || !nx || current() !== key) return;
    nextTo = nx; cueAt = scrollY; nextBtn.hidden = false; peek(6000);
  };
  const goNext = () => {
    let nx = nextTo;
    if (!nx) { const k = current(), i = sections.findIndex((s) => s.id === k); nx = sections[i + 1] || (i < 0 ? sections.find((s) => s.getBoundingClientRect().top > 80) : null); }
    hideCue(); if (!nx) return;
    pin = nx.id; pinAt = performance.now();
    nx.scrollIntoView({ behavior: still() ? 'auto' : 'smooth', block: 'start' });
  };
  nextBtn.addEventListener('click', goNext);
  skipBtn.addEventListener('click', goNext);

  // Mei plays through one Web Audio context unlocked by the visitor's tap. iPhone Safari refuses
  // <audio> started from a scroll timer, so every later section would stay silent otherwise.
  let actx = null, voice = null;
  const unlock = () => {
    window.__playback && window.__playback();
    if (!actx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; actx = new C(); voice = actx.createGain(); voice.gain.value = muted ? 0 : 1; voice.connect(actx.destination); }
    if (actx.state !== 'running' && !paused) actx.resume().catch(() => {});
    const b = actx.createBuffer(1, 1, 22050), s0 = actx.createBufferSource(); s0.buffer = b; s0.connect(actx.destination); try { s0.start(0); } catch {}
  };
  const buffers = new Map();
  const load = (key) => {
    if (!buffers.has(key)) buffers.set(key, fetch(LINES[key].src).then((r) => r.arrayBuffer()).then((ab) => new Promise((res, rej) => actx.decodeAudioData(ab, res, rej))).catch((e) => { buffers.delete(key); throw e; }));
    return buffers.get(key);
  };
  const duck = (d) => window.__duck && window.__duck(d && !muted);
  const setPaused = (v) => {
    paused = v; sync();
    if (v) { clearTimeout(settle); if (actx) actx.suspend().catch(() => {}); fl.classList.remove('talking'); duck(false); }
    else { unlock(); if (audio && audio.sec !== current()) { fadeOut(); lastSection = null; } if (audio) { fl.classList.add('talking'); duck(true); } else onScroll(); }
  };
  // After Continue, the section it scrolled to keeps the floor while it is on screen (also while the smooth scroll is still
  // bringing it up), so short sections (the prologue, World Tour, the interlude) get their own line instead of the next section's.
  const current = () => { const mid = innerHeight / 2; if (pin) { const p = document.getElementById(pin), r = p && p.getBoundingClientRect(); if (r && r.top < innerHeight && r.bottom > 90) return pin; if (performance.now() - pinAt > 4000) pin = null; } let best = null; for (const s of sections) { const r = s.getBoundingClientRect(); if (r.top <= mid && r.bottom > mid) best = s; } return best && best.id; };
  const fadeOut = () => {
    if (!audio) return;
    const a = audio; audio = null; quietCaptions(false); fl.classList.remove('talking'); clearInterval(capTimer);
    if (a.src) { const now = actx.currentTime; a.gain.gain.cancelScheduledValues(now); a.gain.gain.setValueAtTime(a.gain.gain.value, now); a.gain.gain.linearRampToValueAtTime(0, now + 0.35); try { a.src.stop(now + 0.4); } catch {} }
    duck(false);
  };
  const speak = (key) => {
    const L = LINES[key]; if (!L || !actx) return;
    fadeOut(); hideCue();
    const a = { key, sec: key.startsWith('item-') ? 'collect' : key, src: null, gain: actx.createGain(), t0: 0 }; audio = a;
    if (!key.startsWith('item-')) lastSection = key;
    a.gain.connect(voice);
    const cues = L.cues;
    setCap(cues[0].text); peek(0);
    load(key).then((buf) => {
      if (audio !== a) return;
      const src = actx.createBufferSource(); src.buffer = buf; src.connect(a.gain); a.src = src; a.t0 = actx.currentTime;
      src.onended = () => { if (audio !== a) return; audio = null; doneKey = key; quietCaptions(false); fl.classList.remove('talking'); clearInterval(capTimer); duck(false); peek(2500); if (!key.startsWith('item-')) showCue(key); };
      src.start(); quietCaptions(true);
      if (!paused) { fl.classList.add('talking'); duck(true); }
      const step = () => { const el = actx.currentTime - a.t0; let c = cues[0]; for (const x of cues) if (el + 0.05 >= x.t) c = x; if (capEn !== c.text) setCap(c.text); };
      clearInterval(capTimer); capTimer = setInterval(step, 150);
      // Fetch the neighbouring sections so the next one starts at once.
      const ks = Object.keys(LINES), i = ks.indexOf(key); [ks[i + 1], ks[i - 1]].forEach((k) => k && load(k).catch(() => {}));
    }).catch(() => { if (audio === a) audio = null; });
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
    on = v; paused = false; store.set(KEY, v ? '1' : '0'); hint.hidden = true;
    if (v) { unlock(); doneKey = null; lastSection = null; setCap("Scroll, and I'll tell you about each part of the club."); onScroll(); peek(4000); }
    else { clearTimeout(settle); fadeOut(); hideCue(); fl.classList.remove('show'); }
    sync();
  };
  addEventListener('scroll', onScroll, { passive: true });
  // A piece in the Atelier gets its own line once it has been on show for half a second.
  addEventListener('jc:item', (e) => {
    if (!on || paused || !LINES[e.detail] || current() !== 'collect') return;
    clearTimeout(itemT); clearTimeout(settle);
    if (audio) fadeOut();
    itemT = setTimeout(() => speak(e.detail), 500);
  });
  tourBtn.addEventListener('click', () => { if (!on) setOn(true); else setPaused(!paused); });
  stopBtn.addEventListener('click', () => { setOn(false); tourBtn.focus(); });
  $('mei-hint-go').addEventListener('click', () => setOn(true));
  $('mei-hint-x').addEventListener('click', () => { hint.hidden = true; store.set(KEY, '0'); fab.focus(); });
  // Mute keeps the tour going in captions only.
  const setMute = (v) => { muted = v; store.set(MUTE, v ? '1' : '0'); muteBtn.setAttribute('aria-pressed', String(v)); attr(muteBtn, 'aria-label', v ? 'Unmute Mei' : 'Mute Mei'); attr(muteBtn, 'title', v ? 'Unmute Mei' : 'Mute Mei'); if (voice) voice.gain.setTargetAtTime(v ? 0 : 1, actx.currentTime, 0.05); duck(!!audio); };
  setMute(muted);
  muteBtn.addEventListener('click', () => setMute(!muted));
  const setCaptions = (v) => { fl.classList.toggle('nocap', !v); ccBtn.setAttribute('aria-pressed', String(v)); attr(ccBtn, 'aria-label', v ? 'Hide captions' : 'Show captions'); attr(ccBtn, 'title', v ? 'Hide captions' : 'Show captions'); sync(); };
  setCaptions(store.get(CC_KEY) !== '0');
  ccBtn.addEventListener('click', () => { const v = fl.classList.contains('nocap'); store.set(CC_KEY, v ? '1' : '0'); setCaptions(v); });
  document.addEventListener('visibilitychange', () => { if (!actx || paused || !on) return; document.hidden ? actx.suspend().catch(() => {}) : actx.resume().catch(() => {}); });

  // ---- the button: drag it anywhere (it settles on the nearer side edge), tap to open the panel
  const edge = 14;
  const topLimit = () => (document.querySelector('.top')?.getBoundingClientRect().bottom || 60) + 10;
  const clampY = (y) => Math.max(topLimit(), Math.min(innerHeight - fl.offsetHeight - edge, y));
  let side = 'right', yFrac = null;
  const place = () => {
    fl.dataset.side = side; panel.dataset.side = side;
    if (yFrac == null) { fl.classList.remove('placed'); return; }
    fl.classList.add('placed'); fl.style.setProperty('--mei-y', clampY(yFrac * innerHeight) + 'px');
  };
  const savePos = () => store.set(POS, JSON.stringify({ side, y: yFrac }));
  try { const p = JSON.parse(store.get(POS) || 'null'); if (p && (p.side === 'left' || p.side === 'right')) { side = p.side; yFrac = typeof p.y === 'number' && p.y >= 0 && p.y <= 1 ? p.y : null; } } catch {}
  place();
  addEventListener('resize', () => { place(); if (!panel.hidden) anchor(); }, { passive: true });
  let drag = null, dragged = false;
  fab.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    const r = fl.getBoundingClientRect();
    drag = { x0: e.clientX, y0: e.clientY, left: r.left, top: r.top, id: e.pointerId }; dragged = false;
    try { fab.setPointerCapture(e.pointerId); } catch {}
  });
  fab.addEventListener('pointermove', (e) => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x0, dy = e.clientY - drag.y0;
    if (!dragged && Math.hypot(dx, dy) < 7) return;
    if (!dragged) { dragged = true; hint.hidden = true; fl.classList.add('dragging'); fl.classList.remove('show'); }
    const w = fl.offsetWidth, h = fl.offsetHeight;
    fl.style.setProperty('--mei-x', Math.max(edge, Math.min(innerWidth - w - edge, drag.left + dx)) + 'px');
    fl.style.setProperty('--mei-y', Math.max(topLimit(), Math.min(innerHeight - h - edge, drag.top + dy)) + 'px');
  });
  const release = (e) => {
    if (!drag || (e && e.pointerId !== drag.id)) return;
    if (dragged) {
      const r = fl.getBoundingClientRect();
      side = r.left + r.width / 2 < innerWidth / 2 ? 'left' : 'right';
      yFrac = Math.max(0, Math.min(1, r.top / innerHeight));
      fl.classList.remove('dragging'); fl.style.removeProperty('--mei-x');
      place(); savePos(); if (!panel.hidden) anchor();
    }
    drag = null;
  };
  fab.addEventListener('pointerup', release); fab.addEventListener('pointercancel', release);
  fab.addEventListener('contextmenu', (e) => { if (e.pointerType !== 'mouse') e.preventDefault(); });
  // Keyboard: arrow keys move the button (up and down along the edge, left and right between the edges).
  fab.addEventListener('keydown', (e) => {
    const k = e.key;
    if (k !== 'ArrowUp' && k !== 'ArrowDown' && k !== 'ArrowLeft' && k !== 'ArrowRight') return;
    e.preventDefault();
    if (k === 'ArrowLeft') side = 'left'; else if (k === 'ArrowRight') side = 'right';
    else { const y = clampY(fl.getBoundingClientRect().top + (k === 'ArrowUp' ? -48 : 48)); yFrac = y / innerHeight; }
    place(); savePos(); if (!panel.hidden) anchor();
  });

  // ---- the panel: beside the button on wide screens, a sheet along the bottom on phones
  const anchor = () => {
    const r = fab.getBoundingClientRect(), gap = 12;
    panel.style.removeProperty('--mp-t'); panel.style.removeProperty('--mp-b'); panel.style.removeProperty('--mp-h');
    if (innerWidth <= 560) return;
    const below = innerHeight - r.bottom > r.top - topLimit();
    if (below) { panel.style.setProperty('--mp-t', r.bottom + gap + 'px'); panel.style.setProperty('--mp-b', 'auto'); panel.style.setProperty('--mp-h', innerHeight - r.bottom - gap - edge + 'px'); }
    else { panel.style.setProperty('--mp-b', innerHeight - r.top + gap + 'px'); panel.style.setProperty('--mp-h', r.top - gap - topLimit() + 'px'); }
  };
  let returnTo = null, openAt = 0;
  const open = (focusIn = true) => {
    if (!panel.hidden) return;
    hint.hidden = true; panel.hidden = false; openAt = 0; anchor(); fl.classList.add('open'); fab.setAttribute('aria-expanded', 'true'); sync();
    returnTo = fab; if (focusIn) panel.querySelector('#mei-close').focus();
  };
  const close = (refocus = true) => {
    if (panel.hidden) return;
    const inside = panel.contains(document.activeElement);
    panel.hidden = true; fl.classList.remove('open'); fab.setAttribute('aria-expanded', 'false');
    if (refocus || inside) (returnTo || fab).focus({ preventScroll: true });
  };
  fab.addEventListener('click', (e) => { if (dragged) { dragged = false; e.preventDefault(); return; } panel.hidden ? open() : close(); });
  $('mei-close').addEventListener('click', () => close());
  const setMin = (v) => { fl.classList.toggle('min', v); store.set(MIN, v ? '1' : '0'); };
  setMin(store.get(MIN) === '1');
  $('mei-min').addEventListener('click', () => { setMin(true); close(); place(); });
  panel.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); close(); } });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !panel.hidden && window.__langEsc !== e && !document.querySelector('.th:not([hidden])')) close(); });
  // A click on the page outside the panel leaves it open (it never blocks browsing). On phones the sheet
  // closes once the visitor scrolls the page a long way.
  addEventListener('scroll', () => { if (panel.hidden || innerWidth > 560) return; if (!openAt) openAt = scrollY; if (Math.abs(scrollY - openAt) > innerHeight * 0.6) { openAt = 0; close(false); } }, { passive: true });
  fab.addEventListener('focus', () => on && capEn && peek(0)); fab.addEventListener('blur', () => on && peek(1200));
  fl.addEventListener('mouseenter', () => on && peek(0)); fl.addEventListener('mouseleave', () => on && peek(1200));

  // Try a Hand asks Mei to be quiet while it plays.
  window.JCMei = { pause() { if (on && !paused) setPaused(true); }, close() { close(false); } };

  sync();
  const saved = store.get(KEY);
  if (saved === '1') {
    // Sound needs a tap first, so a returning visitor's tour resumes on their first tap or key.
    on = true; paused = true; setCap('Tap anywhere and I will carry on the tour.'); sync(); peek(6000);
    const first = (e) => {
      removeEventListener('click', first, true); removeEventListener('touchend', first, true); removeEventListener('keydown', first, true);
      if (!on || !paused) return;
      if (e.target.closest && e.target.closest('#mei-panel, #mei-fab, [data-try-hand]')) return;
      paused = false; unlock(); doneKey = null; lastSection = null; sync(); onScroll();
    };
    addEventListener('click', first, true); addEventListener('touchend', first, true); addEventListener('keydown', first, true);
  } else if (saved !== '0') setTimeout(() => {
    if (on || !panel.hidden) return;
    hint.hidden = false;
    // the invitation steps aside on its own: after a short while, or once the visitor scrolls past the opening
    const away = () => { hint.hidden = true; removeEventListener('scroll', onScroll); };
    const onScroll = () => { if (scrollY > innerHeight * 0.6) away(); };
    addEventListener('scroll', onScroll, { passive: true });
    setTimeout(away, 12000);
  }, 2200);
})();
