import { afterEach, describe, expect, it, vi } from 'vitest';

// QA Dec 22 (audio): regression tests for the recorded voices and the sidecar audio packs.

describe('call words map to recorded caller clips', () => {
  it('same-word spellings (Peng, Gong, Kang, Mah-Jong, Zi Mo) play their recorded twin', async () => {
    const { callerClipAsync, CALL_ALIASES } = await import('../src/audio/audioPack');
    for (const [word, twin] of Object.entries(CALL_ALIASES)) {
      const want = await callerClipAsync('mei', twin);
      expect(want, twin).toBeTruthy();
      expect(await callerClipAsync('mei', word), word).toBe(want);
      expect(await callerClipAsync('omar', word), word).toBe(await callerClipAsync('omar', twin));
    }
  }, 60000);

  it('every claim call of every table has a clip in every voice, apart from the known unrecorded words', async () => {
    const { callerClipAsync, CALLERS } = await import('../src/audio/audioPack');
    const { VARIATIONS } = await import('../src/engine/rules');
    // Words with no recording and no same-word twin yet (they fall back to the device voice).
    const UNRECORDED = new Set(['Sheung', 'Wu', 'Sik Wu', 'Bunot', 'Self-drawn', 'Call']);
    const missing = new Set<string>();
    for (const v of VARIATIONS) {
      const n = v.profile?.callNames;
      if (!n) continue;
      for (const word of [n.chow, n.pung, n.kong, n.win, n.selfDraw, n.riichi].filter((w): w is string => !!w)) {
        for (const c of CALLERS) if (!(await callerClipAsync(c.id, word))) missing.add(word);
      }
    }
    expect([...missing].filter((w) => !UNRECORDED.has(w))).toEqual([]);
  }, 60000);
});

describe('sidecar narration pack (Range requests)', () => {
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.unstubAllGlobals();
    vi.resetModules();
  });

  const packJson = (index: Record<string, [number, number, number]>, parts = 1) => new Response(JSON.stringify({ parts, index }), { status: 200 });

  async function sidecar(fetchImpl: (url: string, init?: RequestInit) => Promise<Response>) {
    vi.stubEnv('MODE', 'artifact');
    vi.resetModules();
    const calls: { url: string; range?: string }[] = [];
    vi.stubGlobal('fetch', (url: string, init?: RequestInit) => {
      calls.push({ url, range: (init?.headers as Record<string, string> | undefined)?.Range });
      return fetchImpl(url, init);
    });
    const mod = await import('../src/audio/audioPack');
    return { mod, calls };
  }

  it('a 206 answer that happens to span the whole part still counts as range support', async () => {
    // A small first part: the first clip's look-ahead window covers all of it.
    const bytes = new Uint8Array(3000).fill(7);
    const { mod, calls } = await sidecar(async (url, init) => {
      if (url.endsWith('narration.json')) return packJson({ a: [0, 0, 1000], b: [0, 1000, 2000], c: [1, 0, 3000] }, 2);
      const range = (init?.headers as Record<string, string> | undefined)?.Range;
      if (range) return new Response(bytes, { status: 206 });
      return new Response(bytes, { status: 200 });
    });
    expect(await mod.narrationClip('a')).toMatch(/^blob:/);
    expect(await mod.narrationClip('b')).toMatch(/^blob:/);
    // Only the index and one Range request: no whole-pack download started behind it.
    await new Promise((r) => setTimeout(r, 20));
    expect(calls.filter((c) => c.url.endsWith('.mp3') && !c.range)).toEqual([]);
  });

  it('a failed Range request on a host known to serve ranges does not pull the whole part', async () => {
    vi.useFakeTimers({ toFake: ['setTimeout'] });
    try {
      const part = new Uint8Array(4 * 1024 * 1024).fill(1);
      let online = true;
      const { mod, calls } = await sidecar(async (url, init) => {
        if (url.endsWith('narration.json')) return packJson({ a: [0, 0, 1000], far: [0, 3 * 1024 * 1024, 1000] });
        if (!online) throw new TypeError('Failed to fetch');
        const range = (init?.headers as Record<string, string> | undefined)?.Range;
        const m = /bytes=(\d+)-(\d+)/.exec(range ?? '');
        if (m) return new Response(part.slice(Number(m[1]), Number(m[2]) + 1), { status: 206 });
        return new Response(part, { status: 200 });
      });
      expect(await mod.narrationClip('a')).toMatch(/^blob:/);
      online = false;
      const p = mod.narrationClip('far');
      await vi.runAllTimersAsync();
      expect(await p).toBeUndefined();
      expect(calls.filter((c) => c.url.endsWith('.mp3') && !c.range)).toEqual([]);
    } finally {
      vi.useRealTimers();
    }
  });
});

describe('the Voices slider governs the device voice', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.resetModules();
  });

  function stubSpeech() {
    const spoken: { text: string; volume: number }[] = [];
    class Utterance {
      volume = 1;
      rate = 1;
      pitch = 1;
      voice: unknown = null;
      lang = '';
      onend: (() => void) | null = null;
      onerror: (() => void) | null = null;
      constructor(public text: string) {}
    }
    vi.stubGlobal('window', globalThis);
    vi.stubGlobal('SpeechSynthesisUtterance', Utterance);
    vi.stubGlobal('speechSynthesis', {
      getVoices: () => [{ name: 'Test English', lang: 'en-GB', localService: true }],
      speak: (u: Utterance) => {
        spoken.push({ text: u.text, volume: u.volume });
        u.onend?.();
      },
      cancel: () => {},
      addEventListener: () => {},
    });
    return spoken;
  }

  it("the callers' device-voice fallback follows the Voices slider", async () => {
    const spoken = stubSpeech();
    vi.resetModules();
    const { sound } = await import('../src/audio/sound');
    const { callers } = await import('../src/audio/callers');
    sound.setVolumes({ voices: 0.3 });
    callers.say(1, 'Sheung');
    expect(spoken).toEqual([{ text: 'Sheung', volume: 0.3 }]);
  });

  it("a device voice picked in Settings follows the Voices slider", async () => {
    const spoken = stubSpeech();
    vi.resetModules();
    const { sound } = await import('../src/audio/sound');
    const { narrator } = await import('../src/audio/voice');
    narrator.setVoice('Test English');
    narrator.enabled = true;
    sound.setVolumes({ voices: 0.45 });
    await narrator.say('Hello there.');
    expect(spoken.map((s) => s.volume)).toEqual([0.45]);
  });
});
