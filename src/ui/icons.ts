// Line icons for the table's buttons: one stroke weight, drawn in currentColor,
// so every option reads at a glance (the premium-table reference: an icon on
// every control, nothing overlapping).

// The drawings live once, in the style guide (design/icons/*.svg), shared with the website.
const FILES = import.meta.glob('../../design/icons/*.svg', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
const P: Record<string, string> = {};
for (const [path, svg] of Object.entries(FILES)) {
  P[path.slice(path.lastIndexOf('/') + 1, -4)] = svg.replace(/^[\s\S]*?<svg[^>]*>|<\/svg>\s*$/g, '').replace(/<metadata>[\s\S]*?<\/metadata>/g, '').trim();
}
/** Icon names are kebab-case files; the game's code also calls them in camelCase (chevronDown). */
const fileName = (name: string) => name.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());

/** An inline SVG icon by name, sized by CSS (.ico). */
/** Icons that point the way forward: mirrored in right-to-left languages (i18n/rtl.css). */
const FORWARD = new Set(['arrow-right', 'chevron-right']);

export function icon(name: string, cls = ''): string {
  name = fileName(name);
  if (FORWARD.has(name)) cls = `${cls} ico-fwd`.trim();
  return `<svg class="ico ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${P[name] ?? ''}</svg>`;
}
