import { tr } from '../i18n';
import { h } from './dom';
import { icon } from './icons';
import './fullscreen.css';

// Full screen on and off, from the top bar and the table. Browsers that can't take a page full
// screen (iPhone Safari has no Fullscreen API for pages) get the Add to Home Screen route instead:
// opened from the home screen, JongClub runs without Safari's bars (the apple-mobile-web-app-capable
// meta in index.html). Where neither works (an embedded preview that blocks full screen) there is no button.

type FsDoc = Document & { webkitFullscreenEnabled?: boolean; webkitFullscreenElement?: Element | null; webkitExitFullscreen?: () => Promise<void> | void };
type FsEl = HTMLElement & { webkitRequestFullscreen?: () => Promise<void> | void };

const doc = () => (typeof document === 'undefined' ? null : (document as FsDoc));

/** The page can go full screen here (desktop browsers, Android, iPad Safari). */
export function canFullscreen(): boolean {
  const d = doc();
  return !!d && !!(d.fullscreenEnabled || d.webkitFullscreenEnabled);
}

export function isFullscreen(): boolean {
  const d = doc();
  return !!d && !!(d.fullscreenElement || d.webkitFullscreenElement);
}

/** Already running from the home screen, without the browser's bars. */
export function isStandalone(): boolean {
  if (typeof window === 'undefined') return false;
  return (navigator as Navigator & { standalone?: boolean }).standalone === true || !!window.matchMedia?.('(display-mode: standalone), (display-mode: fullscreen)').matches;
}

/** iPhone or iPod Safari, opened as JongClub's own page (not inside a frame), where Add to Home Screen is the way to full screen. */
export function homeScreenRoute(): boolean {
  if (typeof window === 'undefined' || canFullscreen() || isStandalone()) return false;
  let top = true;
  try {
    top = window.top === window.self;
  } catch {
    top = false;
  }
  return top && /iPhone|iPod/.test(navigator.userAgent);
}

/** Whether a full-screen control belongs on this device at all. */
export function fullscreenOffered(): boolean {
  return canFullscreen() || homeScreenRoute();
}

export async function toggleFullscreen(): Promise<void> {
  const d = doc();
  if (!d) return;
  if (!canFullscreen()) return void (homeScreenRoute() && showHomeScreenHint());
  try {
    if (isFullscreen()) await (d.exitFullscreen ? d.exitFullscreen() : d.webkitExitFullscreen?.());
    else {
      const el = d.documentElement as FsEl;
      await (el.requestFullscreen ? el.requestFullscreen({ navigationUI: 'hide' }) : el.webkitRequestFullscreen?.());
    }
  } catch {
    // Refused (no user gesture, or a policy): nothing changes and the button keeps its state.
  }
}

/** The label and icon for the current state. */
export function fullscreenLook(): { icon: string; label: string; on: boolean } {
  const on = isFullscreen();
  return on ? { icon: 'minimize', label: tr('Exit full screen'), on } : { icon: 'maximize', label: tr('Full screen'), on };
}

/** A round full-screen button that follows the page's state (Esc, the browser's own controls). Null where there is no way to go full screen. */
export function fullscreenButton(cls = 'icon-btn fs-btn'): HTMLButtonElement | null {
  if (!fullscreenOffered()) return null;
  const b = h('button', { type: 'button', class: cls, onclick: () => void toggleFullscreen() }) as HTMLButtonElement;
  paint(b);
  buttons.add(b);
  listen();
  return b;
}

function paint(b: HTMLButtonElement) {
  const look = fullscreenLook();
  b.innerHTML = icon(look.icon);
  b.setAttribute('aria-pressed', String(look.on));
  b.setAttribute('aria-label', look.label);
  b.title = look.label;
}

const buttons = new Set<HTMLButtonElement>();
let listening = false;
function listen() {
  if (listening || typeof document === 'undefined') return;
  listening = true;
  const repaint = () => {
    for (const b of buttons) {
      if (!b.isConnected) {
        buttons.delete(b);
        continue;
      }
      paint(b);
    }
  };
  document.addEventListener('fullscreenchange', repaint);
  document.addEventListener('webkitfullscreenchange', repaint);
}

/** iPhone: how to play without Safari's bars. */
export function showHomeScreenHint() {
  document.querySelector('.fs-hint')?.remove();
  const close = () => card.remove();
  const card = h(
    'div',
    { class: 'fs-hint card', role: 'dialog', 'aria-label': tr('Full screen on iPhone') },
    h('div', { class: 'fs-hint-head' }, h('span', { class: 'fs-hint-ico', html: icon('maximize') }), h('h3', {}, tr('Full screen on iPhone'))),
    h('p', {}, tr('Safari on iPhone keeps its bars for web pages. Tap Share, then Add to Home Screen, and open JongClub from your home screen to play full screen.')),
    h('button', { type: 'button', class: 'btn sm', onclick: close }, tr('Got it')),
  );
  document.body.append(card);
}
