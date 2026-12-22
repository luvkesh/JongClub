import { describe, expect, it } from 'vitest';

// A very small stand-in for the page: enough for focus holding, script loading and the fps meter.
const store = new Map<string, string>();
(globalThis as { localStorage?: unknown }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, v),
  removeItem: (k: string) => void store.delete(k),
};

class FakeEl {
  inert = false;
  isConnected = true;
  hidden = false;
  children: FakeEl[] = [];
  parent: FakeEl | null = null;
  style: Record<string, string> = {};
  focusable = false;
  attrs: Record<string, string> = {};
  onload: (() => void) | null = null;
  onerror: (() => void) | null = null;
  src = '';
  textContent = '';
  constructor(public tag = 'div') {}
  append(...els: FakeEl[]) {
    for (const e of els) {
      e.parent = this;
      e.isConnected = true;
      this.children.push(e);
    }
  }
  remove() {
    if (this.parent) this.parent.children = this.parent.children.filter((c) => c !== this);
    this.parent = null;
    this.isConnected = false;
  }
  focus() {
    doc.activeElement = this;
  }
  setAttribute(k: string, v: string) {
    this.attrs[k] = v;
  }
  closest() {
    let e: FakeEl | null = this;
    while (e) {
      if (e.inert || e.hidden) return e;
      e = e.parent;
    }
    return null;
  }
  querySelector(): FakeEl | null {
    const walk = (e: FakeEl): FakeEl | null => {
      for (const c of e.children) {
        if (c.focusable) return c;
        const f = walk(c);
        if (f) return f;
      }
      return null;
    };
    return walk(this);
  }
}
const body = new FakeEl('body');
const head = new FakeEl('head');
const doc = {
  body,
  documentElement: Object.assign(new FakeEl('html'), { style: { setProperty() {} }, classList: { toggle() {}, add() {}, remove() {} } }),
  head,
  activeElement: body as FakeEl,
  createElement: (tag: string) => new FakeEl(tag),
  addEventListener() {},
};
const g = globalThis as Record<string, unknown>;
g.HTMLElement = FakeEl;
g.document = doc;
g.window = Object.assign(globalThis, { setInterval: () => 1, clearInterval() {} });

const { holdFocus } = await import('../src/auth/signin');
const { appleSignIn } = await import('../src/auth/providers');
const { dev, setDevEnabled } = await import('../src/dev/devMode');
const { fpsMeter } = await import('../src/dev/fps');

describe('sign-in screen over another dialog', () => {
  it('keeps Tab inside the sign-in screen and gives focus back when it closes', () => {
    body.children = [];
    const app = new FakeEl();
    const opener = Object.assign(new FakeEl('button'), { focusable: true });
    app.append(opener);
    const already = Object.assign(new FakeEl(), { inert: true });
    const screen = new FakeEl();
    const first = Object.assign(new FakeEl('button'), { focusable: true });
    screen.append(first);
    body.append(app, already, screen);
    opener.focus();

    const release = holdFocus(screen as unknown as HTMLElement);
    expect(app.inert).toBe(true);
    expect(screen.inert).toBe(false);
    expect(doc.activeElement).toBe(first);

    screen.remove();
    release();
    expect(app.inert).toBe(false);
    // Something that was inert before stays inert.
    expect(already.inert).toBe(true);
    expect(doc.activeElement).toBe(opener);
    // A second call changes nothing.
    app.inert = true;
    release();
    expect(app.inert).toBe(true);
  });
});

describe('sign-in provider scripts', () => {
  it('loads the script again after a failed attempt, so "try again" can work', async () => {
    head.children = [];
    const first = appleSignIn();
    expect(head.children).toHaveLength(1);
    head.children[0].onerror!();
    await expect(first).rejects.toThrow(/could not be reached/);
    expect(head.children).toHaveLength(0);

    const second = appleSignIn();
    expect(head.children).toHaveLength(1);
    head.children[0].onerror!();
    await expect(second).rejects.toThrow(/could not be reached/);
  });
});

describe('Labs', () => {
  it('hiding Labs takes the frame-rate meter away too', () => {
    body.children = [];
    setDevEnabled(true);
    dev.fps = true;
    fpsMeter(true);
    expect(body.children).toHaveLength(1);
    setDevEnabled(false);
    expect(dev.fps).toBe(false);
    expect(JSON.parse(store.get('jongclub.dev.v1')!).fps).toBe(false);
    expect(body.children).toHaveLength(0);
  });
});
