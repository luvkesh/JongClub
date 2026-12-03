// The game's own tile faces as one sprite sheet for the website's "Try a Hand" demo (node website/tools/faces.mjs, vite on :5311).
import { drawFace, setTileSet, FACE_W, FACE_H } from '../../src/render/tileFaces';
const COLS = 9;
(window as any).sheet = (set: string, scale: number, labels: boolean) => {
  setTileSet(set);
  const w = FACE_W * scale, h = FACE_H * scale;
  const c = document.createElement('canvas'); c.width = w * COLS; c.height = h * 4;
  const g = c.getContext('2d')!;
  for (let k = 0; k < 34; k++) g.drawImage(drawFace(k, labels, false, scale), (k % COLS) * w, Math.floor(k / COLS) * h, w, h);
  return c.toDataURL('image/png');
};
(window as any).ready = true;
