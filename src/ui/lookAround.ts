// The room behind the menus is yours to look at: press an empty part of the screen and drag to turn it
// (TableRenderer.orbit). Everything you can press still works, and a finger moving up or down still scrolls.

import type { TableRenderer } from '../render/table3d';
import { h } from './dom';
import { tr } from '../i18n';
import './lookAround.css';

const HINT_KEY = 'jongclub.lookHint.v1';
const PRESSABLE = 'button, a, input, select, textarea, label, summary, [role="button"], [tabindex], .results';
const ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12c0-2.2 3.6-4 8-4s8 1.8 8 4-3.6 4-8 4"/><path d="M14.5 13.2 11.6 16l2.9 2.8"/></svg>';

/** Lets a drag on `el`, wherever nothing there can be pressed, turn the room while `when` holds. */
export function lookAround(el: HTMLElement, table: TableRenderer, when: () => boolean) {
  let at: { id: number; x: number; y: number; t: number; moved: boolean } | null = null;
  el.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 || !e.isPrimary || !when() || (e.target as Element).closest(PRESSABLE)) return;
    at = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp, moved: false };
  });
  el.addEventListener('pointermove', (e) => {
    if (!at || e.pointerId !== at.id) return;
    const dx = e.clientX - at.x,
      dy = e.clientY - at.y;
    const touch = e.pointerType === 'touch';
    if (!at.moved) {
      if (Math.hypot(dx, dy) < 6) return;
      if (touch && Math.abs(dy) > Math.abs(dx)) {
        at = null;
        return;
      }
      at.moved = true;
      el.setPointerCapture(e.pointerId);
      el.classList.add('looking');
      table.orbit.hold(true);
      seen();
    }
    table.orbit.drag(dx / window.innerWidth, touch ? 0 : dy / window.innerHeight, (e.timeStamp - at.t) / 1000);
    Object.assign(at, { x: e.clientX, y: e.clientY, t: e.timeStamp });
  });
  const end = (e: PointerEvent) => {
    if (!at || e.pointerId !== at.id) return;
    if (at.moved) table.orbit.hold(false);
    el.classList.remove('looking');
    at = null;
  };
  el.addEventListener('pointerup', end);
  el.addEventListener('pointercancel', end);
}

function seen() {
  try {
    localStorage.setItem(HINT_KEY, '1');
  } catch {
    /* storage unavailable */
  }
  document.querySelectorAll('.look-hint').forEach((x) => x.classList.add('gone'));
}

/** A line that says so, until the player has done it once. Null when they have. */
export function lookHint(): HTMLElement | null {
  try {
    if (localStorage.getItem(HINT_KEY)) return null;
  } catch {
    return null;
  }
  const el = h('p', { class: 'look-hint', 'data-theme': 'dark', html: ICON });
  el.append(h('span', {}, tr('Drag to look around the room')));
  return el;
}
