// How the tile sets look is kept in several places that must agree: the catalogue, their looks (carvedLooks.ts), the
// drawings of their backs and grounds (public/tilesets/carved) and the program that draws them (scripts/tiles).
import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readFileSync } from 'node:fs';
import { CATALOG } from '../src/cosmetics/catalog';
import { groundReady } from '../src/render/carvedFaces';
import { CARVED_LOOKS, backCells } from '../src/render/carvedLooks';
import { CarvedTiles, farGeometry, ownGrain, placeGrain } from '../src/render/carvedTiles';

const at = (path: string) => new URL(`../${path}`, import.meta.url);
const there = (path: string) => expect(existsSync(at(path)), path).toBe(true);

describe('tile set looks', () => {
  const sold = CATALOG.filter((c) => c.category === 'tileSet').map((c) => c.id);
  it('every tile set is carved, with its picture for the Atelier and all it is made of', () => {
    expect(Object.keys(CARVED_LOOKS).sort()).toEqual([...sold].sort());
    for (const id of sold) {
      there(`public/tilesets/${id}.webp`);
      // Classic Ivory's lotus comes with the faces; a plain ivory face needs no picture of its ground.
      if (id !== 'classic-ivory') for (const f of [`${id}.webp`, `${id}-inks.webp`]) there(`public/tilesets/carved/backs/${f}`);
      if (!groundReady(id)) there(`public/tilesets/carved/grounds/${id}.webp`);
    }
  });
  it('the pictures that run on from tile to tile are drawn that long', () => {
    const py: string = readFileSync(at('scripts/tiles/backs.py'), 'utf8');
    const long = Number(/^RUN = (\d+)/m.exec(py)![1]);
    const running = [.../^RUNNING = \((.+)\)/m.exec(py)![1].matchAll(/'([\w-]+)'/g)].map((m) => m[1]);
    expect(sold.filter((id) => backCells(id) > 1).sort()).toEqual(running.sort());
    for (const id of running) expect(backCells(id), id).toBe(long);
  });
  it('symbols stand out from every face, whatever it is made of', () => {
    const light = (c: string) => {
      const { r, g, b } = new THREE.Color(c);
      return 0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05;
    };
    for (const id of sold) {
      const { inks, body } = CARVED_LOOKS[id];
      const [ink, ...colours] = inks.map((c) => Math.max(light(c) / light(body), light(body) / light(c)));
      expect(ink, `${id}: characters and winds`).toBeGreaterThan(6);
      expect(Math.min(...colours), `${id}: colours`).toBeGreaterThan(3.7);
    }
  });
});

describe('where in its stone a tile was cut', () => {
  const lying = (heading: number) => new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, heading, 0, 'YXZ'));
  const spot = new THREE.Vector3(1.2, 0.3, 2.86);
  it('a tile face down is told by its place alone', () => {
    expect(placeGrain(spot, lying(0))).toBe(placeGrain(spot.clone(), lying(0)));
    // The next tile of the wall shows the next part of a running picture.
    expect(placeGrain(spot, lying(0))).not.toBe(placeGrain(spot.clone().setX(1.5), lying(0)));
  });
  it('a tile face up keeps its own piece, never turned round', () => {
    const grains = Array.from({ length: 152 }, (_, id) => ownGrain(id));
    expect(new Set(grains).size).toBe(152);
    expect(Math.min(...grains)).toBeGreaterThan(0);
    expect(Math.max(...grains)).toBeLessThan(1);
  });
});

describe('how finely a tile is cut', () => {
  it('has as wide and as closed a skin far off as near by, with fewer strips to its round edges', () => {
    const tiles = new CarvedTiles(1, new THREE.MeshPhysicalMaterial(), farGeometry());
    const g = tiles.mesh.geometry, pos = g.getAttribute('position');
    const skin = () => {
      const box = new THREE.Box3(), edges = new Map<string, number>(), v = new THREE.Vector3();
      const at = (i: number) => v.fromBufferAttribute(pos, i).toArray().map((x) => Math.round(x * 1e5)).join();
      const ix = g.index!;
      for (let i = 0; i < ix.count; i += 3)
        for (const k of [0, 1, 2]) {
          const [a, b] = [ix.getX(i + k), ix.getX(i + ((k + 1) % 3))];
          box.expandByPoint(v.fromBufferAttribute(pos, a));
          const key = [at(a), at(b)].sort().join('|');
          edges.set(key, (edges.get(key) ?? 0) + 1);
        }
      return { triangles: ix.count / 3, size: box.getSize(new THREE.Vector3()).toArray().map((x) => x.toFixed(4)), open: [...edges.values()].filter((n) => n !== 2).length };
    };
    tiles.seen(30);
    const near = skin();
    tiles.seen(8);
    const far = skin();
    expect([near.triangles, far.triangles]).toEqual([972, 300]);
    expect(far.size).toEqual(near.size);
    expect([near.open, far.open]).toEqual([0, 0]);
    tiles.seen(30);
    expect(skin().triangles).toBe(972);
  });
});
