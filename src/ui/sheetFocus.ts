// Keyboard focus for the table's sheets (the leave question, the card, shortcuts,
// possibilities, the cheat sheet): like the app's dialogs (App.wireModal), focus
// moves into a sheet when it opens, Tab and Shift+Tab stay inside it, and focus
// goes back to where it was when the sheet closes.

const FOCUSABLE = 'button:not(:disabled), [href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex]:not([tabindex="-1"])';

/** The elements Tab can reach inside `root`, in order (hidden ones left out). */
export function focusables(root: HTMLElement): HTMLElement[] {
  return [...root.querySelectorAll<HTMLElement>(FOCUSABLE)].filter((e) => !e.closest('[hidden], [inert]') && (e.offsetParent !== null || e.getClientRects().length > 0));
}

/** Where Tab goes next inside a dialog: wraps from the last control to the first (and back with Shift). */
export function nextInCycle(count: number, index: number, back: boolean): number {
  if (count <= 0) return -1;
  if (index < 0) return back ? count - 1 : 0;
  return (index + (back ? count - 1 : 1)) % count;
}

/**
 * Wires a sheet layer that opens by losing `hidden` and closes by getting it back.
 * `fallback` gives the control to focus when the one that opened the sheet is gone
 * (an item of the More options grid, which closes as the sheet opens).
 */
export function wireSheetFocus(sheet: HTMLElement, fallback: () => HTMLElement | null) {
  sheet.setAttribute('role', 'dialog');
  sheet.setAttribute('aria-modal', 'true');
  let back: Element | null = null;
  let open = false;
  new MutationObserver(() => {
    if (!sheet.hidden) {
      if (!open) {
        open = true;
        const a = document.activeElement;
        if (!back && a && !sheet.contains(a)) back = a;
      }
      queueMicrotask(() => {
        if (sheet.hidden || sheet.contains(document.activeElement)) return;
        (sheet.querySelector<HTMLElement>('.btn.primary:not(:disabled)') ?? focusables(sheet)[0])?.focus({ preventScroll: true });
      });
      return;
    }
    if (!open) return;
    open = false;
    const b = back;
    back = null;
    const a = document.activeElement;
    // Only when focus was in the sheet (or fell to the page); never steal it from something else.
    if (a && a !== document.body && !sheet.contains(a)) return;
    if (!b || b === document.body) return;
    const target = b instanceof HTMLElement && b.isConnected && !b.closest('[inert], [hidden]') ? b : fallback();
    target?.focus({ preventScroll: true });
  }).observe(sheet, { attributes: true, attributeFilter: ['hidden'], childList: true });
  // Most sheets focus their button as they open, before the observer runs: note where focus came from.
  sheet.addEventListener('focusin', (e) => {
    const from = e.relatedTarget;
    if (!back && from instanceof Element && !sheet.contains(from)) back = from;
  });
  sheet.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab' || sheet.hidden) return;
    const list = focusables(sheet);
    if (!list.length) return;
    const i = nextInCycle(list.length, list.indexOf(document.activeElement as HTMLElement), e.shiftKey);
    e.preventDefault();
    list[i]?.focus();
  });
}
