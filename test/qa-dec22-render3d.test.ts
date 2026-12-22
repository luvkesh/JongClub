// QA Dec 22 (render3d): regression tests for the 3D rendering fixes.
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import { afterEach, describe, expect, it, vi } from 'vitest';

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  vi.doUnmock('../src/render/tileFaces');
  vi.doUnmock('../src/render/faceStore');
});

describe('tile set finishes (tileMaterials.ts)', () => {
  it("frees the previous set's body and back textures when another set is equipped", async () => {
    let setId = 'jade';
    vi.doMock('../src/render/tileFaces', () => ({
      currentTileSet: () => ({ id: setId, bodyFinish: 'ivory', backFinish: 'jade', ground: 'ivory', trim: '#c9a56b' }),
      tileFinishCanvas: (part: string) => ({ width: 4, height: 4, part }),
      drawFaceSurface: () => null,
    }));
    const THREE = await import('three');
    const { applyTileFinish } = await import('../src/render/tileMaterials');
    const body = new THREE.MeshPhysicalMaterial();
    const back = new THREE.MeshPhysicalMaterial();
    applyTileFinish([body], back, [], false);
    const jadeBody = body.map!,
      jadeBack = back.map!;
    const freed: string[] = [];
    jadeBody.addEventListener('dispose', () => freed.push('body'));
    jadeBack.addEventListener('dispose', () => freed.push('back'));
    setId = 'obsidian';
    applyTileFinish([body], back, [], false);
    expect(body.map).not.toBe(jadeBody);
    expect(freed.sort()).toEqual(['back', 'body']);
    // The equipped set's textures are reused, not made again.
    const ob = body.map;
    applyTileFinish([body], back, [], false);
    expect(body.map).toBe(ob);
  });
});

describe('faces kept on the device (faceStore.ts / primeFaces)', () => {
  it('skips damaged stored entries instead of failing the whole load', async () => {
    vi.doMock('../src/render/faceStore', () => ({
      FACE_STORE_VERSION: 'test',
      loadFaces: async () =>
        new Map<string, unknown>([
          ['1:', null],
          ['2:', 'garbage'],
          ['3:', { relief: new ArrayBuffer(1) }],
        ]),
      saveFace: async () => {},
      encodePng: async () => null,
      blobCanvas: async () => null,
    }));
    const { primeFaces } = await import('../src/render/tileFaces');
    await expect(primeFaces(true, 200)).resolves.toBe(0);
  });

  it('opens a fresh connection after the browser closes the old one', async () => {
    let opens = 0;
    let lastDb: { onclose?: () => void; transaction: () => never } | null = null;
    vi.stubGlobal('indexedDB', {
      open: () => {
        opens++;
        const req: Record<string, unknown> = {};
        queueMicrotask(() => {
          lastDb = {
            transaction: () => {
              throw new Error('InvalidStateError: closing');
            },
          };
          req.result = lastDb;
          (req.onsuccess as () => void)();
        });
        return req;
      },
    });
    vi.stubGlobal('IDBKeyRange', { bound: () => null });
    const { loadFaces } = await import('../src/render/faceStore');
    expect((await loadFaces('p|')).size).toBe(0);
    await loadFaces('p|');
    expect(opens).toBe(1);
    lastDb!.onclose!();
    await loadFaces('p|');
    expect(opens).toBe(2);
  });
});

describe('table start-up and context loss (table3d.ts)', () => {
  const table = readFileSync(new URL('../src/render/table3d.ts', import.meta.url), 'utf8') as string;
  const app = readFileSync(new URL('../src/ui/app.ts', import.meta.url), 'utf8') as string;

  it("builds the table's faces with the player's labels setting", () => {
    expect(table).toMatch(/constructor\(private container: HTMLElement, labels = true\) \{\s*this\.labels = labels;/);
    expect(app).toContain('new TableRenderer(stage, this.settings.labels)');
  });

  it('draws the room reflections again when the graphics context comes back', () => {
    const restored = table.slice(table.indexOf("'webglcontextrestored'"), table.indexOf("'webglcontextrestored'") + 600);
    expect(restored).toContain('this.scene.environment = clubEnvironment(this.renderer)');
  });
});
