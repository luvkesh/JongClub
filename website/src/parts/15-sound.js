// ---- Sound: only ever after a tap. A tile set down sounds as it does in the game, each tile set in its own way
// (assets/live/sounds, made by tools/sounds.mjs). On an iPhone the silent switch silences it.
(() => {
  const FILES = {{SOUNDS}}, got = {};
  const AC = window.AudioContext || window.webkitAudioContext;
  let x = null;
  const get = (n) => (got[n] ??= fetch(FILES[n]).then((r) => r.arrayBuffer()).then((b) => new Promise((ok, no) => x.decodeAudioData(b, ok, no))));
  JC.sound = {
    // called by the tap itself: browsers let a page make a sound from then on
    wake(...soon) { if (!AC) return; try { x ??= new AC(); if (x.state !== 'running') x.resume(); soon.forEach((n) => get(n).catch(() => {})); } catch {} },
    play(n, gain = 0.8, rate = 1) {
      if (!x || !FILES[n]) return;
      get(n).then((b) => {
        const s = x.createBufferSource(), g = x.createGain();
        s.buffer = b; s.playbackRate.value = rate * (0.97 + Math.random() * 0.06); g.gain.value = gain;
        s.connect(g).connect(x.destination); s.start();
      }).catch(() => {});
    },
  };
})();
