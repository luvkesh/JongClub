let readable: boolean | undefined;

/** Whether a canvas gives back what was drawn on it. A browser that hides from trackers may answer white or noise. */
export function canRead(): boolean {
  if (readable === undefined) {
    const c = document.createElement('canvas');
    c.width = c.height = 8;
    const g = c.getContext('2d', { willReadFrequently: true });
    if (g) {
      g.fillStyle = '#285aa0';
      g.fillRect(0, 0, 8, 8);
    }
    readable = !!g && g.getImageData(0, 0, 8, 8).data.every((v, i) => Math.abs(v - [40, 90, 160, 255][i & 3]) < 9);
  }
  return readable;
}
