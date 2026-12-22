import { describe, expect, it } from 'vitest';
import { tableKeyGate } from '../src/ui/matchControls';

// Browser reproductions: perf/qa2-b11-scen.cjs (keys, leaving, re-entering), perf/qa2-b11-timer.cjs (clock pauses),
// perf/qa2-b11-play.cjs (whole hands with claims, timers, Auto-draw, sheets, hidden tab and resizes).
const none = { modal: false, callWarn: false, more: false, sheet: false, overlay: false };

describe('match table keys (b11): nothing is played behind the More options grid', () => {
  it('D, P, digits and Enter do nothing while More options is open', () => {
    for (const k of ['d', 'p', ' ', '1', 'Enter', 'ArrowLeft']) expect(tableKeyGate(k, { ...none, more: true })).toBe('none');
  });

  it('the table keys work again once it closes', () => {
    for (const k of ['d', 'p', '1', 'Enter']) expect(tableKeyGate(k, none)).toBe('play');
  });

  it('a modal or the call warning holds the keys as before', () => {
    expect(tableKeyGate('p', { ...none, modal: true })).toBe('none');
    expect(tableKeyGate('?', { ...none, callWarn: true })).toBe('none');
  });
});

describe('match table keys (b11): Escape closes the shortcuts card over the hand summary', () => {
  it('closes an open card wherever the focus is, also with the summary open under it', () => {
    expect(tableKeyGate('Escape', { ...none, sheet: true, overlay: true })).toBe('close');
    expect(tableKeyGate('Escape', { ...none, sheet: true })).toBe('close');
  });

  it('never moves the hand summary on (Escape with only the summary open does nothing)', () => {
    expect(tableKeyGate('Escape', { ...none, overlay: true })).toBe('blocked');
  });

  it('? still toggles the list, and other keys stay blocked behind a card or the summary', () => {
    expect(tableKeyGate('?', { ...none, overlay: true })).toBe('keys');
    expect(tableKeyGate('d', { ...none, sheet: true })).toBe('blocked');
    expect(tableKeyGate('p', { ...none, overlay: true })).toBe('blocked');
  });
});
