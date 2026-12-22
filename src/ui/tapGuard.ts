/**
 * A short window in which taps on a bar of buttons are ignored. Used on the action bar just after
 * you tap Draw: the buttons of your turn (a kong, a win) appear where Draw was, and the second tap
 * of an impatient double tap must not press one of them.
 */
export interface TapGuard {
  /** Ignore taps for the next `ms` milliseconds. */
  arm(ms: number): void;
  /** Whether a tap now is ignored. */
  blocked(): boolean;
  /** A capture-phase click listener that swallows taps made while armed (by when the tap happened, so a tap a busy page handles late counts too). */
  listener: (e: Pick<Event, 'stopPropagation' | 'preventDefault'> & { timeStamp?: number }) => void;
}

export function tapGuard(now: () => number = () => performance.now()): TapGuard {
  let until = 0;
  const blocked = () => now() < until;
  return {
    arm: (ms) => void (until = now() + ms),
    blocked,
    listener: (e) => {
      const t = now();
      // The tap's own time when the browser gives one on the same clock; else now.
      const at = e.timeStamp && e.timeStamp > 0 && e.timeStamp <= t + 1 ? e.timeStamp : t;
      if (at >= until) return;
      e.stopPropagation();
      e.preventDefault();
    },
  };
}

/** How long the action bar ignores taps after a draw: long enough for a double tap, too short to notice. */
export const AFTER_DRAW_GUARD_MS = 350;
