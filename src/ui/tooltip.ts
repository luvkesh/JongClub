// The club's own tooltip: a small lacquered plaque with a brass rim, used for
// every hint in the game instead of the browser's plain title boxes.
// installTooltips() takes over every element with a title (or data-tip): the
// native title is moved to data-tip so the browser box never appears.
// Tiles can show a plaque with the tile's face and name (showTile), which the
// 3D table uses for tiles under the pointer.

import { tileLabel } from '../i18n/tiles';
import { faceUrl } from '../render/tileFaces';
import './tooltip.css';

let el: HTMLDivElement | null = null;
let owner: Element | null = null;
let timer = 0;
/** The plaque showing now came up under a finger held on its button (a long press). */
let byPress = false;

function plaque() {
  if (!el) {
    el = document.createElement('div');
    el.className = 'mj-tip';
    el.dataset.theme = 'dark';
    el.setAttribute('role', 'tooltip');
    el.hidden = true;
    document.body.append(el);
  }
  return el;
}

/** Puts the plaque by a screen point; false (and hidden) when it has nowhere to go. */
function place(x: number, y: number, below = false): boolean {
  const p = plaque();
  const r = p.getBoundingClientRect();
  const pad = 8;
  let left = x - r.width / 2;
  let top = below ? y + 14 : y - r.height - 14;
  if (top < pad) top = y + 18;
  left = Math.max(pad, Math.min(window.innerWidth - r.width - pad, left));
  top = Math.max(pad, Math.min(window.innerHeight - r.height - pad, top));
  // A plaque never covers a card that holds the one thing to read and press (data-tip-clear: the opening
  // ceremony's Throw for East and Breaking the wall). It moves above or below the card, or waits.
  for (const k of document.querySelectorAll('[data-tip-clear]')) {
    const b = k.getBoundingClientRect();
    if (!b.width || left >= b.right || left + r.width <= b.left || top >= b.bottom || top + r.height <= b.top) continue;
    const up = b.top - r.height - pad;
    const down = b.bottom + pad;
    const fitsUp = up >= pad;
    const fitsDown = down + r.height <= window.innerHeight - pad;
    const preferUp = top + r.height / 2 <= b.top + b.height / 2;
    if (fitsUp && (preferUp || !fitsDown)) top = up;
    else if (fitsDown) top = down;
    else {
      p.classList.remove('on');
      p.hidden = true;
      return false;
    }
  }
  p.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`;
  return true;
}

/** Show a text plaque at a screen point (above it unless there is no room). */
export function showTip(text: string, x: number, y: number) {
  const p = plaque();
  p.className = 'mj-tip';
  p.textContent = text;
  p.hidden = false;
  if (place(x, y)) p.classList.add('on');
}

/** Show a tile's face and name at a screen point. */
export function showTile(kind: number, x: number, y: number, opts: { red?: boolean; note?: string; labels?: boolean } = {}) {
  const p = plaque();
  p.className = 'mj-tip tile';
  p.replaceChildren();
  const img = document.createElement('img');
  img.src = faceUrl(kind, opts.labels ?? true, opts.red);
  img.alt = '';
  const name = document.createElement('b');
  name.textContent = tileLabel(kind, opts.red);
  p.append(img, name);
  if (opts.note) {
    const n = document.createElement('small');
    n.textContent = opts.note;
    p.append(n);
  }
  p.hidden = false;
  if (place(x, y)) p.classList.add('on');
}

export function hideTip() {
  window.clearTimeout(timer);
  owner = null;
  byPress = false;
  if (el) {
    el.classList.remove('on');
    el.hidden = true;
  }
}

function tipOf(t: Element | null): Element | null {
  // Tests and quizzes (data-no-tips): a tile's name would give the answer away.
  const quiet = t?.closest?.('[data-no-tips]');
  if (quiet) {
    // Drop the native title too, or the browser shows its own name box.
    for (let n: Element | null = t; n && n !== quiet.parentElement; n = n.parentElement) n.removeAttribute('title');
    return null;
  }
  for (let n = t; n && n !== document.body; n = n.parentElement) {
    if (n.hasAttribute('title')) {
      const v = n.getAttribute('title')!;
      n.removeAttribute('title');
      if (v) {
        n.setAttribute('data-tip', v);
        if (!n.hasAttribute('aria-label') && !n.textContent?.trim()) n.setAttribute('aria-label', v);
      }
    }
    if (n.hasAttribute('data-tip')) return n;
  }
  return null;
}

function showFor(n: Element) {
  const text = n.getAttribute('data-tip');
  if (!text) return;
  const r = n.getBoundingClientRect();
  const kind = n.getAttribute('data-tile');
  if (kind !== null) showTile(Number(kind), r.left + r.width / 2, r.top, { red: n.hasAttribute('data-red') });
  else showTip(text, r.left + r.width / 2, r.top);
  // Near the top of the screen, sit below instead.
  if (r.top < 60) place(r.left + r.width / 2, r.bottom, true);
}

/** Replace native title tooltips everywhere with the club's plaque. */
export function installTooltips() {
  document.addEventListener('pointerover', (e) => {
    const n = tipOf(e.target as Element);
    if (n === owner) return;
    hideTip();
    if (!n) return;
    owner = n;
    // Touch shows on a long press; mouse after a short pause.
    const touch = e.pointerType === 'touch';
    timer = window.setTimeout(() => {
      if (owner !== n || !n.isConnected) return;
      showFor(n);
      byPress = touch;
    }, touch ? 450 : 260);
  });
  document.addEventListener('pointerout', (e) => {
    // A finger lifting fires pointerout straight after pointerup: that must not take back a tapped tip
    // (it hides on its own timer, the next touch or a scroll).
    if (e.pointerType === 'touch') return;
    if (owner && !owner.contains(e.relatedTarget as Node)) hideTip();
  });
  document.addEventListener('focusin', (e) => {
    const n = tipOf(e.target as Element);
    if (n && (e.target as HTMLElement).matches(':focus-visible')) {
      owner = n;
      showFor(n);
    }
  });
  document.addEventListener('focusout', hideTip);
  // A finger's pointerover comes just before its pointerdown: keep that press's long-press timer running
  // (hiding here cancelled every long-press tip on touch screens).
  document.addEventListener('pointerdown', (e) => (e.pointerType === 'touch' && owner && !el?.classList.contains('on') && tipOf(e.target as Element) === owner ? undefined : hideTip()), true);
  // A held finger that turns into a scroll is no long press.
  document.addEventListener('pointercancel', (e) => e.pointerType === 'touch' && hideTip());
  // Touch has no hover: in settings-like panels ([data-tap-tips]) a tap shows the
  // option's plaque for a few seconds, so choosing it also says what it changes.
  let swallow = 0;
  document.addEventListener('pointerup', (e) => {
    if (e.pointerType !== 'touch') return;
    if (byPress && el?.classList.contains('on')) {
      // A long press was to read the name: the tap that ends it doesn't press the button too,
      // and the plaque goes after a moment (the button may have been rebuilt under it).
      swallow = performance.now() + 700;
      window.clearTimeout(timer);
      timer = window.setTimeout(hideTip, 2500);
      return;
    }
    // A finger lifted before the long press was up: a tap, so no tip later.
    if (!el?.classList.contains('on')) hideTip();
    if (!(e.target as Element)?.closest?.('[data-tap-tips]')) return;
    const n = tipOf(e.target as Element);
    if (!n) return;
    window.clearTimeout(timer);
    owner = n;
    showFor(n);
    timer = window.setTimeout(() => owner === n && hideTip(), 3600);
  });
  document.addEventListener(
    'click',
    (e) => {
      if (performance.now() > swallow) return;
      swallow = 0;
      e.preventDefault();
      e.stopPropagation();
    },
    true,
  );
  document.addEventListener('keydown', (e) => e.key === 'Escape' && hideTip());
  window.addEventListener('scroll', hideTip, true);
  // Titles added later (screens are rebuilt often) are converted lazily on hover.
}
