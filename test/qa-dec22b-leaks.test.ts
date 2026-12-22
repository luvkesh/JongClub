// QA Dec 22, round 2 (leaks): listeners, timers and observers left behind by screens that are rebuilt often.
// No DOM in vitest here, so a tiny fake document stands in where a screen's element is needed.

import { beforeAll, describe, expect, it, vi } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';

// ------------------------------------------------------------ a very small page

class FakeEl {
  children: FakeEl[] = [];
  parentElement: FakeEl | null = null;
  dataset: Record<string, string> = {};
  hidden = false;
  className = '';
  attrs: Record<string, string> = {};
  style: Record<string, string> = {};
  textContent = '';
  constructor(public tag: string) {}
  get isConnected(): boolean {
    let n: FakeEl | null = this;
    while (n) {
      if (n === fakeBody) return true;
      n = n.parentElement;
    }
    return false;
  }
  append(...c: (FakeEl | string)[]) {
    for (const x of c) {
      if (typeof x === 'string') continue;
      x.remove();
      x.parentElement = this;
      this.children.push(x);
    }
  }
  replaceChildren(...c: FakeEl[]) {
    for (const x of this.children) x.parentElement = null;
    this.children = [];
    this.append(...c);
  }
  remove() {
    const p = this.parentElement;
    if (p) p.children = p.children.filter((x) => x !== this);
    this.parentElement = null;
  }
  setAttribute(k: string, v: string) {
    this.attrs[k] = v;
  }
  addEventListener() {}
  classList = { add() {}, remove() {}, toggle() {}, contains: () => false };
  closest() {
    return null;
  }
  title = '';
  innerHTML = '';
  type = '';
  disabled = false;
}
const fakeBody = new FakeEl('body');
const g = globalThis as unknown as Record<string, unknown>;
g.localStorage ??= { getItem: () => '1', setItem() {}, removeItem() {} };
g.requestAnimationFrame ??= () => 0;
g.window ??= globalThis;
g.document ??= { createElement: (t: string) => new FakeEl(t), body: fakeBody, documentElement: {} };

// The install row's subscriptions, counted.
const subs = new Set<() => void>();
vi.mock('../src/pwa/register', () => ({
  installState: () => 'prompt',
  promptInstall: async () => false,
  onInstallChange: (fn: () => void) => {
    subs.add(fn);
    return () => subs.delete(fn);
  },
}));

describe('Settings: the Install app row', () => {
  // The row's module pulls in the i18n and tile-face modules: slow to load the first time.
  beforeAll(async () => void (await import('../src/pwa/installField')), 60_000);

  it('does not keep one listener (and the whole old Settings page) per opening of Settings', async () => {
    const { installField } = await import('../src/pwa/installField');
    // Settings is opened, closed and opened again many times: each opening builds a new sheet in the dialog.
    const modal = new FakeEl('div');
    fakeBody.append(modal);
    for (let i = 0; i < 25; i++) {
      const sheet = new FakeEl('section');
      const group = new FakeEl('div');
      sheet.append(group);
      group.append(installField() as unknown as FakeEl);
      modal.replaceChildren(sheet);
    }
    expect(subs.size).toBe(1);
    // The old rows are no longer repainted when the install state changes; the one on screen is.
    const shown = modal.children[0].children[0].children[0];
    shown.replaceChildren();
    for (const f of [...subs]) f();
    expect(shown.children.length).toBeGreaterThan(0);
  });

  it('a row left inside a removed Settings page stops listening at the next change', async () => {
    const { installField } = await import('../src/pwa/installField');
    const sheet = new FakeEl('section');
    fakeBody.append(sheet);
    sheet.append(installField() as unknown as FakeEl);
    expect(subs.size).toBe(1);
    // Closed: the page is removed, the row keeps its parent (the removed page).
    sheet.remove();
    for (const f of [...subs]) f();
    expect(subs.size).toBe(0);
  });
});

describe('The table view controls', () => {
  /** A table that only keeps its listener sets, as TableRenderer does. */
  const fakeTable = () => {
    const view = new Set<() => void>();
    const top = new Set<(t: number | null) => void>();
    return {
      view,
      top,
      viewChanged: false,
      tray: false,
      splitView: false,
      addViewListener(fn: () => void) {
        view.add(fn);
        return () => void view.delete(fn);
      },
      addHandTopListener(fn: (t: number | null) => void) {
        top.add(fn);
        fn(null);
        return () => void top.delete(fn);
      },
    };
  };

  it('let go of the table once their game is left, even when the view never moved again', async () => {
    const { viewControls, dropStaleViewControls } = await import('../src/ui/viewControls');
    const table = fakeTable();
    // Fifteen games in a row, each with its HUD's controls and a More menu opened once; none moves the camera.
    for (let i = 0; i < 15; i++) {
      const hud = new FakeEl('div');
      fakeBody.append(hud);
      hud.append(viewControls(table as never) as unknown as FakeEl);
      const menu = new FakeEl('div');
      hud.append(menu);
      menu.append(viewControls(table as never) as unknown as FakeEl);
      menu.remove();
      // The game ends: the HUD is emptied (App.endMatch).
      hud.remove();
      dropStaleViewControls();
    }
    expect(table.view.size).toBe(0);
    expect(table.top.size).toBe(0);
  }, 60_000);

  it('the controls of the table in play keep listening', async () => {
    const { viewControls, dropStaleViewControls } = await import('../src/ui/viewControls');
    const table = fakeTable();
    const hud = new FakeEl('div');
    fakeBody.append(hud);
    hud.append(viewControls(table as never) as unknown as FakeEl);
    // A More menu opened and closed: only its own control lets go.
    const menu = new FakeEl('div');
    hud.append(menu);
    menu.append(viewControls(table as never) as unknown as FakeEl);
    menu.remove();
    dropStaleViewControls();
    expect(table.view.size).toBe(1);
    expect(table.top.size).toBe(1);
    hud.remove();
    dropStaleViewControls();
  }, 60_000);

  it('App drops them when a table is closed', () => {
    const src = readFileSync(new URL('../src/ui/app.ts', import.meta.url), 'utf8');
    expect(src.match(/clear\(this\.hud\);\s*\/\/[^\n]*\n\s*dropStaleViewControls\(\);/g)?.length).toBe(2);
  });
});
