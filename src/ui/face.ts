// A player's picture, in the menus and beside the table: the flat drawing at once, and the portrait of their own figure
// (render/portraits.ts) as soon as it has been drawn. Only pictures that are on the screen are asked for.

import { avatarSvg } from '../cosmetics/avatar';
import type { AvatarSpec, Cosmetic } from '../cosmetics/catalog';
import { portraitNow, portraitOf, type Shot } from '../render/portraits';

interface Want {
  spec: AvatarSpec;
  size: number;
  shot: Shot;
}
const wants = new WeakMap<Element, Want>();

const put = (el: HTMLElement, url: string, want: Want) => {
  const img = el.querySelector<HTMLImageElement>(':scope > img') ?? document.createElement('img');
  img.src = url;
  img.alt = '';
  img.width = img.height = want.size;
  img.onerror = () => flat(el, want);
  img.draggable = false;
  if (!img.parentNode) el.replaceChildren(img);
};
const flat = (el: HTMLElement, { spec, size }: Want) => void (el.innerHTML = avatarSvg(spec, size));

async function draw(el: HTMLElement, want: Want) {
  const mine = () => wants.get(el) === want && el.isConnected;
  const url = await portraitOf(want.spec, want.size, want.shot, mine);
  if (!mine()) return;
  if (url) put(el, url, want);
  else flat(el, want);
}

const seen =
  typeof IntersectionObserver === 'undefined'
    ? null
    : new IntersectionObserver(
        (list, o) => {
          for (const e of list) {
            if (!e.isIntersecting) continue;
            o.unobserve(e.target);
            const want = wants.get(e.target);
            if (want) void draw(e.target as HTMLElement, want);
          }
        },
        // The screens scroll inside the page: where the browser knows a margin for that, a face is there before it comes into view.
        { rootMargin: '100px', scrollMargin: '150px' } as IntersectionObserverInit,
      );

/** Put a player's picture into `el`, `size` wide. One that is already there stays until the new one is ready. */
export function showFace<E extends HTMLElement>(el: E, spec: AvatarSpec, size: number, shot: Shot = 'face'): E {
  const now = portraitNow(spec, size, shot), want = { spec, size, shot };
  wants.set(el, want);
  if (now) put(el, now, want);
  else {
    if (!el.querySelector(':scope > img')) flat(el, want);
    if (seen) seen.observe(el);
    else void draw(el, want);
  }
  return el;
}

type Worn = Pick<Cosmetic, 'category' | 'id'> & { swatch?: Cosmetic['swatch'] };
/** How much of the figure shows what an item is. */
export const shotOf = (c: Worn): Shot => (c.category === 'avatar' || c.id === 'fan' ? 'half' : c.id === 'pearls' ? 'bust' : 'face');

/** What you look like with an item on. An outfit comes in its own colour, which can be changed in the avatar editor. */
export const wearing = (a: AvatarSpec, c: Worn): AvatarSpec =>
  c.category === 'avatar' ? { ...a, outfit: c.id.replace('outfit-', '') as AvatarSpec['outfit'], outfitColor: c.swatch?.[0] ?? a.outfitColor } : c.category === 'accessory' ? { ...a, accessory: c.id as AvatarSpec['accessory'] } : { ...a, frame: c.id };
