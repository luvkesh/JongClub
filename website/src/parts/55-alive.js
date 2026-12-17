// ---- the living paintings (parts/55-alive.css). Each painted scene breathes a little: blossom branches sway,
// steam rises from the tea, lanterns flicker, and now and then one or two petals fall across the page.
// Nothing here runs on a fixed loop: every motion is a mix of unequal rhythms with its own random start, so no two
// moments (and no two visits) look the same. Scenes move only while on screen; people who asked for less motion
// get the still paintings.
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const saver = !!(navigator.connection && navigator.connection.saveData);
  const phone = Math.min(innerWidth, innerHeight) <= 520;

  // ---------- 1. Scenes: a small shader redraws the painting with its moving parts ----------
  // data-live on a scene image lists, in the painting's own pixels:
  //   sway  [pivotX, pivotY, reach, degrees]   blossom hinged at its pivot (usually off the edge the branch grows from)
  //   pale  1                                 the blossom is white, not pink
  //   steam [x, y, width, height]              a plume rising from (x, y)
  //   lamp  [x, y, radius]                     a lantern whose glow flickers
  const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;v.y=1.-v.y;gl_Position=vec4(p,0.,1.);}';
  const FS = `precision mediump float;
varying vec2 v;uniform sampler2D T;uniform vec2 R;uniform float t;uniform float seed;
uniform vec4 sway[3];uniform float pale;uniform vec4 steam[2];uniform vec3 lamp[4];
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+17.;a*=.5;}return s;}
float petal(vec3 c){
  float pink=smoothstep(.42,.6,c.r)*smoothstep(1.12,1.3,c.r/max(c.g,.01))*smoothstep(.8,.95,c.b/max(c.g,.01));
  float white=smoothstep(.36,.52,min(c.r,min(c.g,c.b)));
  return max(pink,white*pale);
}
void main(){
  vec2 p=v*R;
  // wind: a slow gust that comes and goes, with quicker flutters riding on it
  float gust=fbm(vec2(t*.11+seed,seed*3.))*1.6-.45;
  for(int i=0;i<3;i++){
    vec4 s=sway[i]; if(s.z<=0.) continue;
    vec2 d=p-s.xy; float r=length(d);
    float w=1.-smoothstep(s.z*.55,s.z,r);
    float ph=r*.011+float(i)*2.1+seed;
    float a=radians(s.w)*w*(gust*.55+.3*sin(t*.83+ph)+.16*sin(t*1.9+ph*2.3+d.x*.02)+.07*sin(t*3.7+d.y*.05));
    float c=cos(a),sn=sin(a);
    p=s.xy+vec2(c*d.x+sn*d.y,-sn*d.x+c*d.y);
  }
  // Only the flowers ride the wind: a moved pixel is used where it, or the pixel it covers, is blossom
  // (pink, or pale for white blossom), so twigs, window frames and the laptop behind them stay still.
  vec3 c0=texture2D(T,v).rgb, c1=texture2D(T,clamp(p/R,0.,1.)).rgb;
  vec3 col=mix(c0,c1,max(petal(c0),petal(c1)));
  for(int i=0;i<4;i++){
    vec3 l=lamp[i]; if(l.z<=0.) continue;
    float f=n(vec2(t*1.7+float(i)*9.+seed,float(i)))*.6+n(vec2(t*5.3+seed,float(i)+4.))*.4;
    float g=exp(-dot(v*R-l.xy,v*R-l.xy)/(l.z*l.z));
    col*=1.+g*(f-.45)*.34;
  }
  for(int i=0;i<2;i++){
    vec4 s=steam[i]; if(s.z<=0.) continue;
    vec2 q=vec2((v.x*R.x-s.x)/s.z,(s.y-v.y*R.y)/s.w);
    if(q.y<0.||q.y>1.||abs(q.x)>1.2) continue;
    float fi=float(i)*31.+seed;
    // the plume leans and curls as it climbs, and thins out toward the top
    float lean=(fbm(vec2(q.y*1.6-t*.16,fi))-.5)*1.5*q.y+(gust*.25)*q.y*q.y;
    float wd=.1+.42*q.y;
    float body=exp(-pow((q.x-lean)/wd,2.));
    float wisp=fbm(vec2((q.x-lean)*3.2+fi,q.y*3.4-t*.42));
    wisp=smoothstep(.34,.78,wisp+.22*fbm(vec2(q.x*9.,q.y*8.-t*.8)+fi));
    float fade=smoothstep(0.,.1,q.y)*(1.-smoothstep(.45,1.,q.y));
    float puff=.75+.25*sin(t*.37+fi)+.2*sin(t*.91+fi*1.7);
    col+=vec3(1.,.96,.88)*body*wisp*fade*puff*.42;
  }
  gl_FragColor=vec4(col,1.);
}`;

  const scenes = [];
  const setup = (img) => {
    let cfg; try { cfg = JSON.parse(img.dataset.live); } catch { return; }
    const cv = document.createElement('canvas');
    const gl = cv.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' });
    if (!gl) return;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const W = +img.getAttribute('width'), H = +img.getAttribute('height');
    const pad = (list, n, size) => { const a = new Float32Array(n * size); (list || []).slice(0, n).forEach((r, i) => a.set(r.slice(0, size), i * size)); return a; };
    gl.uniform2f(gl.getUniformLocation(pr, 'R'), W, H);
    gl.uniform1f(gl.getUniformLocation(pr, 'seed'), Math.random() * 50);
    gl.uniform1f(gl.getUniformLocation(pr, 'pale'), cfg.pale ? 1 : 0);
    gl.uniform4fv(gl.getUniformLocation(pr, 'sway'), pad(cfg.sway, 3, 4));
    gl.uniform4fv(gl.getUniformLocation(pr, 'steam'), pad(saver ? [] : cfg.steam, 2, 4));
    gl.uniform3fv(gl.getUniformLocation(pr, 'lamp'), pad(cfg.lamp, 4, 3));
    const ut = gl.getUniformLocation(pr, 't');
    const tex = gl.createTexture();
    const paint = () => {
      gl.bindTexture(gl.TEXTURE_2D, tex);
      try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); } catch { return false; }
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      return true;
    };
    // The canvas takes the picture's exact place and look (its fit, mask and fade), then the picture steps aside.
    const cs = getComputedStyle(img);
    cv.className = 'live-cv'; cv.setAttribute('aria-hidden', 'true');
    for (const k of ['objectFit', 'objectPosition', 'maskImage', 'webkitMaskImage', 'opacity', 'zIndex', 'borderRadius']) cv.style[k] = cs[k];
    const place = () => {
      cv.style.left = img.offsetLeft + 'px'; cv.style.top = img.offsetTop + 'px';
      cv.style.width = img.offsetWidth + 'px'; cv.style.height = img.offsetHeight + 'px';
      const k = Math.min(1, (img.offsetWidth * Math.min(devicePixelRatio || 1, phone ? 1.5 : 2)) / W);
      const w = Math.max(2, Math.round(W * k)), hh = Math.max(2, Math.round(H * k));
      if (cv.width !== w) { cv.width = w; cv.height = hh; gl.viewport(0, 0, w, hh); }
    };
    // where this scene's blossom hangs (fractions of the picture): falling petals start there
    const sw0 = (cfg.sway || [])[0];
    const bough = sw0 && [Math.max(0, sw0[0] - sw0[2] * 0.8) / W, Math.min(W, sw0[0] + sw0[2] * 0.8) / W, 0, Math.min(H, sw0[2] * 0.3) / H];
    const s = { img, cv, bough, on: false, ready: false, t0: Math.random() * 600, draw(now) { gl.uniform1f(ut, s.t0 + now / 1000); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } };
    const start = () => {
      if (s.ready || !img.complete || !img.naturalWidth || !paint()) return;
      img.after(cv); place(); s.draw(performance.now());
      img.style.opacity = '0'; s.ready = true;
      new ResizeObserver(place).observe(img);
    };
    cv.addEventListener('webglcontextlost', () => { s.ready = false; cv.remove(); img.style.opacity = ''; });
    img.addEventListener('load', start);
    new IntersectionObserver(([e]) => { s.on = e.isIntersecting; if (s.on) { start(); kick(); } }, { rootMargin: '80px 0px' }).observe(img);
    scenes.push(s);
  };
  // One clock for every scene, about 30 pictures a second, asleep when nothing is on screen or the tab is hidden.
  let running = false, last = 0;
  const loop = (now) => {
    const live = scenes.filter((s) => s.on && s.ready);
    if ((!live.length && !petals.length) || document.hidden) { running = false; return; }
    requestAnimationFrame(loop);
    if (now - last < 30) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    for (const s of live) s.draw(now);
    drift(dt, now);
  };
  const kick = () => { if (!running) { running = true; last = performance.now(); requestAnimationFrame(loop); } };
  document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });

  // ---------- 2. Falling petals: one or two at a time, each on its own path ----------
  const sky = document.createElement('canvas'); sky.className = 'live-sky'; sky.setAttribute('aria-hidden', 'true');
  const g = sky.getContext('2d');
  const petals = [];
  let sw = 0, sh2 = 0, dpr = 1;
  const fit = () => { dpr = Math.min(devicePixelRatio || 1, 2); sw = innerWidth; sh2 = innerHeight; sky.width = sw * dpr; sky.height = sh2 * dpr; };
  const rnd = (a, b) => a + Math.random() * (b - a);
  const spawn = () => {
    // From a blossom branch when one is on screen, otherwise from above the page.
    const boughs = scenes.filter((s) => s.on && s.ready && s.bough).map((s) => { const r = s.cv.getBoundingClientRect(), b = s.bough; return { left: r.left + r.width * b[0], right: r.left + r.width * b[1], top: r.top + r.height * b[2], bottom: r.top + r.height * b[3] }; }).filter((r) => r.bottom > 40 && r.top < sh2 * 0.7 && r.right > 0 && r.left < sw);
    let x = rnd(0.05, 0.95) * sw, y = -20;
    if (boughs.length && Math.random() < 0.75) {
      const r = boughs[Math.floor(Math.random() * boughs.length)];
      x = rnd(r.left, r.right); y = Math.max(-20, rnd(r.top, r.bottom));
    }
    const leaf = Math.random() < 0.16;
    petals.push({
      x, y, leaf, s: rnd(7, 13) * (phone ? 0.85 : 1) * (leaf ? 1.25 : 1), vy: rnd(26, 46), vx: rnd(-10, 10), life: 0,
      rot: rnd(0, 6.28), vr: rnd(-1.6, 1.6), flip: rnd(0, 6.28), vf: rnd(1.1, 2.6), ph: rnd(0, 6.28), f1: rnd(0.5, 0.9), f2: rnd(1.3, 2.1), amp: rnd(12, 34),
      tint: leaf ? ['#d9c27a', '#8fa45a'] : Math.random() < 0.5 ? ['#ffe9ee', '#f29bb4'] : ['#fff3f0', '#f7b9c6'], a: rnd(0.72, 0.95),
    });
    kick();
  };
  const drift = (dt, now) => {
    if (!petals.length && !sky.dataset.dirty) return;
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, sw, sh2); sky.dataset.dirty = petals.length ? '1' : '';
    const wind = 14 * Math.sin(now / 5300) + 9 * Math.sin(now / 1900 + 1.3);
    for (let i = petals.length - 1; i >= 0; i--) {
      const p = petals[i];
      p.life += dt;
      const flutter = Math.sin(p.life * p.f1 + p.ph) * p.amp + Math.sin(p.life * p.f2 + p.ph * 2) * p.amp * 0.35;
      p.x += (p.vx + wind + flutter) * dt;
      // a petal sinks faster when it swings edge-on, slower when it lies flat on the air
      p.y += p.vy * (0.72 + 0.4 * Math.abs(Math.cos(p.life * p.f1 + p.ph))) * dt;
      p.rot += p.vr * dt; p.flip += p.vf * dt;
      if (p.y > sh2 + 30 || p.x < -60 || p.x > sw + 60) { petals.splice(i, 1); continue; }
      const k = Math.min(1, p.life / 0.8) * Math.min(1, (sh2 + 30 - p.y) / 120);
      g.save(); g.translate(p.x, p.y); g.rotate(p.rot); g.scale(1, 0.35 + 0.65 * Math.abs(Math.cos(p.flip)));
      g.globalAlpha = p.a * k;
      const gr = g.createLinearGradient(-p.s, -p.s * 0.4, p.s, p.s * 0.4); gr.addColorStop(0, p.tint[0]); gr.addColorStop(1, p.tint[1]);
      g.fillStyle = gr; g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 5; g.shadowOffsetY = 3;
      g.beginPath();
      if (p.leaf) { g.moveTo(-p.s, 0); g.quadraticCurveTo(0, -p.s * 0.62, p.s, 0); g.quadraticCurveTo(0, p.s * 0.62, -p.s, 0); }
      else { g.moveTo(-p.s, 0); g.bezierCurveTo(-p.s * 0.5, -p.s * 0.75, p.s * 0.7, -p.s * 0.7, p.s, -p.s * 0.12); g.lineTo(p.s * 0.78, 0); g.lineTo(p.s, p.s * 0.12); g.bezierCurveTo(p.s * 0.7, p.s * 0.7, -p.s * 0.5, p.s * 0.75, -p.s, 0); }
      g.fill(); g.restore();
    }
  };
  const next = () => {
    // Unequal waits: sometimes two close together, sometimes a long calm.
    setTimeout(() => {
      if (!document.hidden && petals.length < (phone ? 1 : 2)) { spawn(); if (!phone && Math.random() < 0.3) setTimeout(spawn, rnd(500, 1800)); }
      next();
    }, rnd(4200, 13000) * (Math.random() < 0.2 ? 2 : 1));
  };

  const go = () => {
    document.querySelectorAll('img[data-live]').forEach(setup);
    document.body.append(sky); fit(); addEventListener('resize', fit);
    setTimeout(spawn, rnd(2500, 5000)); next();
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
