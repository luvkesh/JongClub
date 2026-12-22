import { describe, expect, it, vi } from 'vitest';
import { AFTER_DRAW_GUARD_MS, tapGuard } from '../src/ui/tapGuard';

describe('match flow: a double tap on Draw does not press the turn button that appears under it', () => {
  it('swallows taps on the action bar just after a draw, then lets them through', () => {
    let t = 1000;
    const g = tapGuard(() => t);
    const ev = () => ({ stopPropagation: vi.fn(), preventDefault: vi.fn() });
    const before = ev();
    g.listener(before);
    expect(before.stopPropagation).not.toHaveBeenCalled();
    g.arm(AFTER_DRAW_GUARD_MS);
    t += 120; // the second tap of a double tap
    const second = ev();
    g.listener(second);
    expect(second.stopPropagation).toHaveBeenCalled();
    expect(second.preventDefault).toHaveBeenCalled();
    t += AFTER_DRAW_GUARD_MS;
    const later = ev();
    g.listener(later);
    expect(later.stopPropagation).not.toHaveBeenCalled();
    expect(g.blocked()).toBe(false);
  });

  it('keeps the window short enough not to be noticed', () => {
    expect(AFTER_DRAW_GUARD_MS).toBeGreaterThanOrEqual(250);
    expect(AFTER_DRAW_GUARD_MS).toBeLessThanOrEqual(500);
  });
});

describe('match flow: the draw guard goes by when the tap was made', () => {
  it('drops a tap made inside the window even when a busy page handles it late', () => {
    let t = 0;
    const g = tapGuard(() => t);
    g.arm(AFTER_DRAW_GUARD_MS);
    t = 900; // the page was busy; the tap from t=100 arrives now
    const late = { stopPropagation: vi.fn(), preventDefault: vi.fn(), timeStamp: 100 };
    g.listener(late);
    expect(late.stopPropagation).toHaveBeenCalled();
    const fresh = { stopPropagation: vi.fn(), preventDefault: vi.fn(), timeStamp: 900 };
    g.listener(fresh);
    expect(fresh.stopPropagation).not.toHaveBeenCalled();
  });
});
