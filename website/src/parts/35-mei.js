// ---- Mei shows you round, if you ask her to: one breath for each picture, in her own voice, with her words along the top of the
// screen. She starts on a tap, says each line once, and stops on a tap. The lines: src/tour.json, recorded by tools/voice.py.
(() => {
  const TOUR = {{TOUR}};
  const btn = document.getElementById('guide'), bar = document.getElementById('guide-bar'), line = document.getElementById('guide-line');
  const a = new Audio(); a.preload = 'none';
  let on = false, here = 'opening', now = null, wait = 0, said = new Set();
  const words = () => { if (now) line.textContent = window.__t ? window.__t(TOUR[now][1]) : TOUR[now][1]; };
  const hush = () => { clearTimeout(wait); now = null; JC.leave(a); a.pause(); bar.classList.remove('on'); };
  const turn = (to) => {
    on = to; if (!on) hush();
    btn.classList.toggle('on', on); btn.setAttribute('aria-pressed', String(on));
  };
  const say = (k) => {
    if (!on || !TOUR[k] || said.has(k) || document.hidden) return;
    clearTimeout(wait); said.add(k); now = k; bar.classList.remove('on');
    if (!a.src) a.load(); // (still inside the tap: from then on iPhone lets her speak)
    JC.give(a, TOUR[k][0]).then(() => a.play()).then(() => { if (now === k) { words(); bar.classList.add('on'); } }, () => { if (now === k) turn(false); });
  };
  // (the words stay a moment after the voice)
  a.addEventListener('ended', () => { wait = setTimeout(hush, 900); });
  btn.addEventListener('click', () => { if (on) { turn(false); return; } said = new Set(); turn(true); say(here); });
  bar.addEventListener('click', () => turn(false));
  // The picture on the screen is the one that holds its middle. It has to come to rest before she speaks of it.
  const pictures = [...document.querySelectorAll('main > section')];
  let rest = 0, raf = 0;
  const look = () => {
    raf = 0;
    const s = pictures.find((x) => x.getBoundingClientRect().bottom > innerHeight / 2);
    if (!s || s.id === here) return;
    here = s.id; clearTimeout(rest); rest = setTimeout(() => say(here), 420);
  };
  const soon = () => { raf ||= requestAnimationFrame(look); };
  addEventListener('scroll', soon, { passive: true }); addEventListener('resize', soon); look();
  document.addEventListener('jc:won', () => setTimeout(() => { if (here === 'learn') say('won'); }, 900));
  document.addEventListener('jc:lang', words);
  document.addEventListener('visibilitychange', () => { if (document.hidden) hush(); });
})();
