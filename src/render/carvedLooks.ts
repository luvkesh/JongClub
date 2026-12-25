// How each tile set looks in the carved standard: what its blocks are cut from, its inks and how they lie in the
// cut, its frame and its back. The cuts themselves are the same for every set (carvedFaces.ts).

import type { StuffName } from './tileStuff';

/** A stuff and its three colours (what each does is up to the stuff: tileStuff.ts). */
export interface Cut {
  stuff: StuffName;
  c: readonly [string, string, string];
}

export interface CarvedLook {
  /** Inks: characters and winds, red, green, blue. */
  inks: readonly [string, string, string, string];
  /** How much of each ink is metal (gold leaf 1, enamel 0). */
  metal?: readonly [number, number, number, number];
  /**
   * How the symbols lie: `paint` down in a groove; `leaf` metal beaten into the groove; `inlay` cut out and set
   * level with the face; `glaze` painted under a sheet of glaze; `gem` clear colour that glows.
   */
  lay?: 'paint' | 'leaf' | 'inlay' | 'glaze' | 'gem';
  /** A fine wire along the edge of every cut. */
  wire?: string;
  /** The whole block's colour and the back's, for small tiles and the interface. */
  body: string;
  back: string;
  /** The line where the two meet, and how much of it is metal (all of it unless told). */
  seam: string;
  seamMetal?: number;
  /** `dovetail`: the two are joined as a carpenter would. `layers`: the front is built up of these colours, back to front. */
  join?: 'dovetail';
  layers?: readonly string[];
  /** The stuffs. Plain ivory in `body`, and lacquer in `back`, where nothing is said. */
  face?: Cut;
  side?: Cut;
  backCut?: Cut;
  /** A frame of metal round the face, with stones at its corners. */
  frame?: { kind: 'line' | 'beads' | 'bezel'; c: string; gem?: string };
  /** The back's four colours (a plain cut, laid metal, two more) and how much of each is metal. An empty one is the back's own stuff, in shade. */
  backInks?: readonly [string, string, string, string];
  backMetal?: readonly [number, number, number, number];
  /** The back's drawing stands out of it instead of lying in it. */
  raised?: boolean;
  /** The picture on the back runs on from tile to tile (scripts/tiles/backs.py RUNNING). */
  run?: boolean;
  /** The set's own id, which is also the name of its back (filled in below). */
  id?: string;
  /** Light from within the front, against Classic Ivory's (dark stuffs need less of it, metal hardly any). */
  lift?: number;
}

const GOLD = '#e0b45c';
/** How many tiles long a running picture is. */
const RUN = 6;
/** How many tiles the picture on a set's back is long. */
export const backCells = (setId: string) => (CARVED_LOOKS[setId]?.run ? RUN : 1);

export const CARVED_LOOKS: Record<string, CarvedLook> = {
  // True white blocks, brush inks deep enough to read across the table, a fine gold seam.
  'classic-ivory': { inks: ['#122242', '#b0161a', '#0a623c', '#183e84'], body: '#fbf9f6', back: '#0d5039', seam: GOLD },
  jade: {
    inks: ['#0a2f21', '#a01612', '#086a3e', '#0e5480'],
    wire: '#e6bf68',
    body: '#c9e2cc',
    back: '#0f5b3f',
    seam: GOLD,
    face: { stuff: 'jade', c: ['#e2edd8', '#adcfad', '#f8fbf1'] },
    side: { stuff: 'jade', c: ['#c9e0c2', '#86b98e', '#f0f7e8'] },
    backCut: { stuff: 'jade', c: ['#156848', '#093c29', '#4fa982'] },
  },
  obsidian: {
    inks: ['#ffdc8a', '#ffae8c', '#d8f09a', '#cfe2ff'],
    metal: [1, 1, 1, 1],
    lay: 'leaf',
    body: '#121216',
    back: '#0c0c0f',
    seam: '#e7c06a',
    face: { stuff: 'obsidian', c: ['#0b0b0f', '#2e2822', '#ffffff'] },
    backCut: { stuff: 'obsidian', c: ['#08080b', '#3b2d1b', '#ffffff'] },
    run: true,
  },
  pearl: {
    inks: ['#46286c', '#bf2560', '#0f7f6c', '#3646ae'],
    wire: '#cfd0dc',
    body: '#f7f3f7',
    back: '#ab94cc',
    seam: '#dcdae4',
    face: { stuff: 'pearl', c: ['#f6f3f6', '#ffffff', '#5c5c5c'] },
    backCut: { stuff: 'pearl', c: ['#a48cc9', '#cbb9e3', '#424242'] },
    backInks: ['', '#fdf9ff', '', ''],
    backMetal: [0, 0.1, 0, 0],
  },
  crystal: {
    inks: ['#0f2c58', '#cc1840', '#058a4c', '#0e4cc0'],
    lay: 'gem',
    body: '#e2f1f9',
    back: '#7fbfe4',
    seam: '#f2f8fc',
    seamMetal: 0.4,
    face: { stuff: 'glass', c: ['#e6f5fc', '#92c9e8', '#ffffff'] },
    backCut: { stuff: 'glass', c: ['#8accf2', '#2a7bbd', '#eefaff'] },
    backInks: ['', '#f6fcff', '#effaff', '#4f9fd6'],
    backMetal: [0, 0.2, 0, 0],
  },
  'black-marble': {
    inks: ['#121317', '#931417', '#1a5a3c', '#1f447a'],
    body: '#f2f1ef',
    back: '#141418',
    seam: '#d2d5db',
    face: { stuff: 'marble', c: ['#f8f7f5', '#c6cad1', '#838994'] },
    backCut: { stuff: 'nero', c: ['#101013', '#24252b', '#ebe8e1'] },
  },
  'royal-gold': {
    inks: ['#2a1406', '#9c100c', '#0f4f2c', '#123577'],
    body: '#ecd08a',
    back: '#cf9f3c',
    seam: '#fff0c2',
    face: { stuff: 'gold', c: ['#fbeab8', '#e9cb7e', '#ffffff'] },
    side: { stuff: 'gold', c: ['#f6c766', '#d99d42', '#ffffff'] },
    backCut: { stuff: 'gold', c: ['#f2ba52', '#cf8f35', '#ffffff'] },
    backInks: ['', '#ffeaac', '', ''],
    backMetal: [1, 1, 1, 1],
    raised: true,
    frame: { kind: 'line', c: '#c08a2a' },
  },
  champagne: {
    inks: ['#561629', '#bd1f41', '#24704b', '#34508c'],
    wire: '#dfa38d',
    body: '#fbe5dc',
    back: '#cf8f78',
    seam: '#eab9a4',
    face: { stuff: 'pearl', c: ['#fde4da', '#fff4ee', '#404040'] },
    backCut: { stuff: 'gold', c: ['#e2a78f', '#bb7760', '#ffffff'] },
    backInks: ['#6e2536', '#ffe9da', '', ''],
    backMetal: [0, 1, 0, 0],
  },
  sapphire: {
    inks: ['#142f78', '#2456b2', '#2a66bd', '#163c96'],
    lay: 'glaze',
    body: '#f8fbff',
    back: '#1b4192',
    seam: '#f4f7fc',
    seamMetal: 0,
    face: { stuff: 'porcelain', c: ['#fcfdff', '#d3e1f4', '#ffffff'] },
    backCut: { stuff: 'porcelain', c: ['#1e479c', '#0f2b6b', '#ffffff'] },
    backInks: ['', '#fafcff', '#a6c4ee', '#fafcff'],
    backMetal: [0, 0, 0, 0],
  },
  emerald: {
    inks: ['#10231a', '#b0161a', '#0a623c', '#183e84'],
    body: '#fbf8f0',
    back: '#0f6242',
    seam: GOLD,
    face: { stuff: 'ivory', c: ['#fdfbf6', '#fdfbf6', '#fdfbf6'] },
    side: { stuff: 'malachite', c: ['#063d28', '#1f8357', '#7fd0a5'] },
    backCut: { stuff: 'malachite', c: ['#063d28', '#1f8357', '#7fd0a5'] },
    frame: { kind: 'line', c: '#dfae4c' },
  },
  cinnabar: {
    inks: ['#f7d27c', '#ffedd2', '#d3e58e', '#bfe6ee'],
    metal: [1, 0.2, 0.8, 0.2],
    lay: 'leaf',
    body: '#8f170f',
    back: '#931a11',
    seam: '#e2b75a',
    face: { stuff: 'lacquer', c: ['#6c0b06', '#a02016', '#ffffff'] },
    side: { stuff: 'lacquer', c: ['#0d0808', '#291713', '#ffffff'] },
    backCut: { stuff: 'lacquer', c: ['#8f160d', '#bb3322', '#ffffff'] },
    backInks: ['#240301', '#eac270', '', ''],
  },
  walnut: {
    inks: ['#f8ecd2', '#f09a74', '#bfdc92', '#a9cbf2'],
    lay: 'inlay',
    wire: '#dbb365',
    body: '#5d3b22',
    back: '#432816',
    seam: '#dbb05c',
    face: { stuff: 'wood', c: ['#6d4427', '#341d0f', '#160b05'] },
    backCut: { stuff: 'wood', c: ['#5a3822', '#28150b', '#110803'] },
  },
  noyer: {
    inks: ['#151d3c', '#b0161a', '#0a623c', '#173a86'],
    body: '#fbf8f1',
    back: '#5e3d24',
    seam: '#e2b65e',
    face: { stuff: 'ivory', c: ['#fdfaf4', '#fdfaf4', '#fdfaf4'] },
    backCut: { stuff: 'wood', c: ['#875934', '#44280f', '#1f1008'] },
  },
  amethyst: {
    inks: ['#ffe7a2', '#ffc3cf', '#e0f6b0', '#cfe0ff'],
    metal: [1, 0.7, 0.8, 0.7],
    lay: 'leaf',
    body: '#5a2c80',
    back: '#d0a045',
    seam: '#f4dc9c',
    face: { stuff: 'amethyst', c: ['#33104c', '#58247f', '#c998f0'] },
    side: { stuff: 'gold', c: ['#f6c766', '#d99d42', '#ffffff'] },
    backCut: { stuff: 'gold', c: ['#f2ba52', '#cf8f35', '#ffffff'] },
    backInks: ['', '#fff0c4', '#4b1f78', '#9559cc'],
    backMetal: [1, 1, 0, 0],
    frame: { kind: 'bezel', c: '#eec264', gem: '#c8102e' },
  },
  'gilt-porcelain': {
    inks: ['#1c2c27', '#b0351e', '#17664a', '#22447a'],
    body: '#fdfcfa',
    back: '#eebfa1',
    seam: '#dcb263',
    face: { stuff: 'porcelain', c: ['#fffefc', '#e6ebf0', '#ffffff'] },
    layers: ['#f0c4a8', '#fbf8f3', '#1f4a38', '#a9c8b6', '#fdfbf7'],
    backCut: { stuff: 'porcelain', c: ['#f3cbb1', '#dd9f80', '#ffffff'] },
    backInks: ['', '#b9822a', '#fffaf4', ''],
    backMetal: [0, 0.5, 0, 0],
    frame: { kind: 'beads', c: '#e2b659' },
  },
  'bone-bamboo': {
    inks: ['#28180d', '#94211a', '#1e5a30', '#213f6b'],
    body: '#f3e7cc',
    back: '#c79650',
    seam: '#7a5526',
    seamMetal: 0,
    join: 'dovetail',
    face: { stuff: 'bone', c: ['#faf2df', '#e7d5ac', '#96754a'] },
    backCut: { stuff: 'bamboo', c: ['#dfb670', '#bb8841', '#6f4917'] },
    backInks: ['#6b4516', '#4f300d', '#8a5a20', '#4f300d'],
    backMetal: [0, 0, 0, 0],
  },
  'season-hongkong': {
    inks: ['#12274a', '#b3231c', '#0f6349', '#194c90'],
    body: '#fbf8f0',
    back: '#0c3f42',
    seam: GOLD,
    backCut: { stuff: 'lacquer', c: ['#0a383b', '#1a6264', '#ffffff'] },
    backInks: ['', '#e9bf68', '#d8432c', '#f6ecd4'],
    backMetal: [0, 1, 0, 0],
    run: true,
  },
  'season-tokyo': {
    inks: ['#181f47', '#c2341d', '#1b6847', '#1d3d7d'],
    body: '#fcf9f4',
    back: '#182049',
    seam: '#de8a5a',
    face: { stuff: 'porcelain', c: ['#fefbf6', '#e8e1d4', '#ffffff'] },
    backCut: { stuff: 'lacquer', c: ['#151c44', '#2f3b78', '#ffffff'] },
    backInks: ['', '#e4b460', '#de4826', '#f5ecdb'],
    backMetal: [0, 1, 0, 0],
    run: true,
  },
  'season-dubai': {
    inks: ['#3a1b0f', '#a4241b', '#1f6447', '#204676'],
    body: '#fcf1e3',
    back: '#b26d41',
    seam: '#f0c684',
    face: { stuff: 'pearl', c: ['#fcefdf', '#fffaf3', '#404040'] },
    backCut: { stuff: 'gold', c: ['#d08c5c', '#a4633a', '#ffffff'] },
    backInks: ['', '#ffe6ae', '#842a20', '#fff4de'],
    backMetal: [1, 0.4, 0, 0],
    run: true,
  },
  'season-taipei': {
    inks: ['#2a1206', '#b02217', '#215c33', '#203c6d'],
    body: '#f7ecd3',
    back: '#8c1810',
    seam: GOLD,
    face: { stuff: 'bone', c: ['#fbf4e2', '#ecdab2', '#a88553'] },
    backCut: { stuff: 'lacquer', c: ['#86150d', '#c4321f', '#ffffff'] },
    backInks: ['', '#efc36a', '#177f70', '#ffe9b6'],
    backMetal: [0, 1, 0, 0],
    run: true,
  },
  'season-singapore': {
    inks: ['#2a1746', '#be245c', '#0f7758', '#3546ac'],
    body: '#faf7fc',
    back: '#4f2c6e',
    seam: '#e6c78e',
    face: { stuff: 'pearl', c: ['#f6f2fa', '#ffffff', '#545454'] },
    backCut: { stuff: 'lacquer', c: ['#472563', '#73489a', '#ffffff'] },
    backInks: ['', '#ebc88a', '#ef82b2', '#f8effc'],
    backMetal: [0, 1, 0, 0],
    run: true,
  },
  'season-hanoi': {
    inks: ['#1a110a', '#ae241a', '#1f5d3a', '#1b3c6c'],
    body: '#f8f2e4',
    back: '#130d0a',
    seam: '#dca945',
    side: { stuff: 'lacquer', c: ['#0d0806', '#261910', '#ffffff'] },
    backCut: { stuff: 'lacquer', c: ['#0d0806', '#2a1b11', '#ffffff'] },
    backInks: ['', '#e0af4c', '#b02a1e', '#f4ead4'],
    backMetal: [0, 1, 0, 0],
    run: true,
    frame: { kind: 'line', c: '#dca945' },
  },
};
for (const [id, look] of Object.entries(CARVED_LOOKS)) look.id = id;
