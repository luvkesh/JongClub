# The website

One page, built from the sources in `src/` and the pictures and films beside it. It is a plain static site: what a server
needs is exactly the files that `python3 website/tools/files.py` lists (about 200 files).

The owner's choice (31 December 2026): **no story, just the game**. Eight pictures, each as large as the screen, with a few
words on each: the opening through all thirteen rooms, the tile sets, learn (a hand won in three taps), the rooms, play, the
club, the mini-games, the studio. Long lists open on a tap. Before adding a section or a sentence, ask whether a picture
says it already. The phone comes first: every picture is made upright and wide, never cropped from one into the other.

## Build and check

```
python3 website/src/build.py                # writes index.html, site.css, fonts/, assets/live/, the crest and the marks
npx vitest run test/qa-dec22b-website.test.ts   # numbers, names, rooms, tile sets, translations, files
node website/tools/qa-site.mjs              # in a browser: nothing cut off in six languages on seven screens, each still is
                                            # its film's first frame, the three-tap hand is played and won, the live tiles
                                            # come back when a phone took their memory away, Mei speaks
```

The build prints any file it misses and any sentence without a translation.

| Where | What |
| --- | --- |
| `src/index.template.html` | the page; `{{NAMES}}` are filled in by `build.py` |
| `src/css/site.css` | its look, on top of the style guide in `design/`: phone first, then an iPad held upright, then wide screens, then a phone on its side |
| `src/parts/*.js` | its scripts: films, sound, the live 3D parts, sheets and invite, Mei, languages |
| `src/live/*.ts` | the live 3D parts (the tile on its turntable, the three-tap hand), from the game's own tile code; `tools/live.mjs` bundles them |
| `src/names.json`, `src/stages.json` | what the game calls its rooms and tile sets; how each tile set is shown (face, wall, light) |
| `src/tour.json` | what Mei says about each picture when she is tapped, one breath each; the words are her captions too |
| `src/i18n/*.json` | the five other languages, one file each. The English sentence is the key; `en.json` is written by the build |
| `refs/` | the owner's reference pictures (not published) |

Everything the page loads carries a few letters of its contents in its address (`?v=`), because the live site lets browsers
keep files for hours.

## Pictures and films

Everything on the page is the game itself, filmed in its own 3D room or drawn live from its own tiles. Nothing is painted
or generated. The people at the tables are the game's own figures too (`src/render/people.ts`, `src/render/everyone.ts`).

| What | Made with |
| --- | --- |
| `video/*`, `rooms/up-*` | `tools/cine/films.py` (how to run it stands at its head). `tools/cine/opening.txt` holds the rooms' order, each with its table, its tile set and who sits there; the page takes the order from there. `tools/cine/shot.ts` is the camera and what happens, `tools/cine/people.ts` is who sits down and what they do |
| `assets/sets/*`, `assets/live/lesson.webp` | `tools/pictures.cjs` |
| `minigames/*`, `assets/club/*`, `share/og-1200x630.jpg` | Blender: `tools/scenes/render.py`, then `publish.py` and, for the share picture, `tools/share.cjs` |
| `tour/mei-*.mp3` | `tools/voice.py`: Mei's voice as in the game |
| `assets/live/sounds/*.mp3` | `tools/sounds.mjs`: the game's own tile sounds, one for each material |
| `cast/mei-face.webp` | cut from Mei's portrait in the game |

Rules that were learnt the hard way:

- A film's still is its own first frame. Any other picture jumps when the film comes in.
- Films carry their colour tags (bt709), and every step of `films.py` between RGB and YUV names its colours, or a film is a
  shade off its still. ffmpeg's `fade` in a colour is such a step: it turned the green cloth darker once.
- Rooms change by a hard cut, and so do the friends in the club. Never two pictures through each other.
- No word and no button lies on a face or on a tile that is to be read. Each film is placed by what it shows, not by its edges:
  on a screen less tall than the film, its foot goes below the screen or above it until the tile, or the hand, ends just above
  the words (`--words`, `--film` in `site.css`). `qa-site.mjs languages` knows where faces and tiles are in each film (`CLEAR`).
- The usual iPhone shows a page 390 x 664, not 844: the browser's bars take the rest. Look at that size first.
- Film from a git worktree of its own: an edit to the game's source reloads the page that is being filmed.
- A film is at most 25 MB: Cloudflare Pages takes no larger file.
- Films come in three sizes: one for every screen, `-720` for slow lines, `-1440` for large screens that play it smoothly.
- Nothing on the page makes a sound before a tap.
- A phone takes the 3D parts' drawing memory back while the page is away. three.js restores only what it still holds: the
  studio's light and the tiles' maps are made again by `onRestored` (`src/live/studio.ts`), or the tiles come back blank.
- The page is also shown inside another one (a claude.ai artifact). There an IntersectionObserver without a root ignores its
  margins: use `JC.watch`, and measure what must be exact.

**People in the films.** Three sit at every table of the opening, one is there when the hand is won, seven sit down opposite
you one after another in the club (`FRIENDS` in `shot.ts`), and Mei waits in the last picture. Anybody of the club can play
(`src/cosmetics/cast.ts`, `src/club/looks.ts`); what someone does is a list of moments: from this second on they look at you, at
their own row or at a place, and are this glad. What was learnt:

- From close up a smile of 0.5 to 0.6 is warm and 1 looks forced; lids come down a little with it, or only the mouth smiles.
- Opposite you, a fringe, glasses or strong brows look best. Fine high brows look startled from the front; from the side they do not.
- Amara's eyes are shut, and a shirt's collar pokes through a man's jumper: neither is shown until the game has changed it.
- A beam of light is a box: whoever sits half in it gets a line down the face (`noBeams`).
- The seats and chairs are ours (`company`): the game leaves out chairs, and people, that a narrow picture does not show whole.

When a **room** changes in the game: `films.py WORK opening up ROOM`, `... opening wide ROOM`, `... rooms up ROOM`, then build.
A **new room** also needs a line in `opening.txt`, a name in `names.json` and its translations. A **new tile set** needs a
stage in `stages.json`, a name, `node website/tools/pictures.cjs sets ID` and its translations. The test says what is missing.

## Going live

chacklate.com/jongclub is put up by the owner's separate Chacklate project, which knows the folders `assets`, `cast`, `fonts`,
`minigames`, `rooms`, `share`, `tour` and `video` beside `index.html`, `site.css`, `privacy.html` and `terms.html`: add no new top-level
folder. Never upload `/jongclub` from here, a Pages upload replaces the whole site.
