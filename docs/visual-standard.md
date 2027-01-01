# The new visual standard: carved tiles and lit rooms

How the new look of the December 2026 upscale is built, for whoever does the next tile set, table or room. It covers
**all 22 tile sets, all 18 tables, all 8 racks**, the small pieces and the dice, and **all 13 rooms** with their floors,
rugs, chairs, side tables and lamps.

![Before on the left, the new standard on the right](pictures/private-club-pilot.jpg)

The idea behind all of it: nothing big on the screen is a picture of itself. A tile face is a map of distances to its
cut edges, jade is worked out from the spot inside the block, a floor is one plank of walnut cut a hundred ways, a rug
is a plan of its knots. The shader does the rest at whatever size it is seen, so it stays sharp close up and asks for
less memory than the pictures it replaces.

## Limits

| | Limit | Now | How to check |
| --- | --- | --- | --- |
| Texture memory at the table | 150 MB iPad and phone, 250 MB desktop | whatever is worn: 95 phone, 131 iPad with three club members at the table, 210 desktop (before: up to 237 and 454) | `WEAR=all node perf/gpu-memory.cjs ipad` |
| Draws in play | 150 | 50 to 70 (before: up to 532) | `node perf/match-shot.cjs out.png ipad` |
| Shading at the seat | about 1.3 times the older look, 1.45 at most | 0.9 as drawn; 1.4 on an iPhone or iPad, whose chips skip hidden things by themselves (Home: 2.5 on those chips at full sharpness, and about 0.9 at the lowest step a slow device falls to by itself: `HOME_GOVERNOR_STEPS` in `table3d.ts`) | `node perf/frame-cost.cjs medium 5312 5311`, the first an older checkout |
| Sharpness at the seat | 1 texel per screen pixel on floor, rug and cloth; 1.5 on tiles | floor 1.4 iPad, 2.3 desktop, 0.9 phone; tiles about 3 | |
| The page itself | 2.1 MB compressed | 2.09 (2.09 before the new look) | `npm run build:artifact`, then `gzip -9 -c dist-artifact/index.html \| wc -c`. Models in the page go through `scripts/blender/pack.mjs`: the table's came down from 175 KB to 42 |
| One room | 4 MB to download, after the page | 2.3 to 3.9 MB, scans included | `du -cb public/scans/* public/rooms/<id>*.webp`, and `cat public/rooms/<id>*.json \| gzip \| wc -c` (hosts send JSON compressed) |
| Frame rate | 60 on the owner's iPad and phone | only a real device can say | open the page with `#speed` at the end |

The three `perf/` checks take `WEAR=jade,calcutta-club,rack-jade`, a tile set, a table and a rack to wear, and the match picture
takes `TIER=low`, a weak device.

Textures are not in a compressed format (KTX2). The limits are met without, and it would add a decoder of its own to
the first download and soften the thin cuts of the tiles.

## Carved tiles

| File | What it does |
| --- | --- |
| `scripts/tiles/art.py`, `faces.py`, `kit.py` | draw the faces: birds, flowers and animals; suits, winds, dragons and corner words |
| `scripts/tiles/masters.py` | cuts them into maps: `public/tilesets/carved/*.webp` and `src/render/carvedCells.gen.ts` |
| `src/render/carvedFaces.ts` | loads the maps and lays out a face: labels, suit marks, red fives, high contrast |
| `src/render/carvedTiles.ts` | the block, the shader that cuts the face and lights the groove, and one draw for all tiles |
| `src/render/carvedLooks.ts` | `CARVED_LOOKS`: what each set is cut from, its inks, its frame and its back |
| `src/render/tileStuff.ts` | the stuffs: ivory, bone, jade, malachite, marble, obsidian, amethyst, glass, pearl, porcelain, lacquer, gold, wood, bamboo |
| `scripts/tiles/backs.py` | draws the back of every set: `public/tilesets/carved/backs/`. Some run on from tile to tile along a wall |
| `scripts/tiles/grounds.cjs` | what a set's flat faces are drawn on in the menus, taken from the same shader: `public/tilesets/carved/grounds/` |
| `src/render/tileFaces.ts` | the same tiles in menus, lessons and mini-games |
| `scripts/blender/carved_tile.py` | the same cut as real geometry, for the Atelier picture |

```bash
# the faces' maps (45 s; numpy, scipy, Pillow), and the backs, all or some
python scripts/tiles/masters.py
python scripts/tiles/backs.py public/tilesets/carved/backs jade walnut
# after a change to a stuff or to a set's face or frame (vite on port 5311)
node scripts/tiles/grounds.cjs jade
# the Atelier pictures, all or some: stage and tiles of each are listed there (6 minutes each on 4 CPUs, far less on
# a graphics card: CYCLES_GPU=METAL; vite on port 5311; BLENDER is a Blender 5 or a python with bpy)
node scripts/blender/atelier.mjs OUT classic-ivory
```

Each face is drawn twice: once for a tile near the camera, once heavier for one that is small on the screen. **Both
must sit on the same spot**, or a letter is cut off where one fades into the other; `masters.py` checks it and says so.
Inks keep their own colour under the lamp (`uInkTop`), and white must measure white: look at the numbers in a picture,
not only at the picture.

The cubes of Mahjong Dimensions are the same material (`cube` in `carvedMaterial`) with a face on each of their six
sides, and the other mini-games lay out the same tiles.

A new set needs an entry in the catalogue and in `CARVED_LOOKS`, a back, a ground if its face is not plain ivory, and
its Atelier picture. Keep a stuff calm on the face (`calm` in its function): the symbols are what a player reads, and
`test/carved-looks.test.ts` holds every ink to a contrast. A tile lying face down is drawn from its place alone
(`placeGrain`), so that no vein in the stone ever tells one tile from another.

## Tables, racks and small pieces

| File | What it does |
| --- | --- |
| `scripts/table/fields.py`, `bands.py`, `pieces.py`, `sheet.py` | draw what is pressed into the cloths, the borders, inlays and engravings, and the small pieces |
| `scripts/table/ornament.py` | packs one sheet of distances for each table, each rack and the pieces: `public/tables/`, `public/racks/` |
| `src/render/tableOrnament.ts` | loads the sheets and reads them in the shader |
| `src/render/tableDress.ts`, `tableCloth.ts`, `joinery.ts` | how each table is dressed; its cloth; its timber, lacquer, marble, leather, gold leaf and metal |
| `src/render/rackDress.ts`, `rackShape.ts`, `moulding.ts` | how each rack is dressed; its shape, planed from a cross-section |
| `src/render/pieces.ts`, `dice.ts` | wind disc, pointer, tokens, chips, sticks, coins; dice cut from the tiles' own stuff |
| `src/render/polish.ts` | what flat polish mirrors, for tables, racks, pieces, dice and tiles |
| `src/render/drawOrder.ts` | what is drawn first: the near things, so that nothing is worked out behind them |
| `src/render/wardrobe.ts` | changes a dress once the new one's pictures are here |
| `src/dev/shopStudio.ts`, `scripts/shop/` | the Atelier's pictures of tables and racks |

```bash
python scripts/table/ornament.py public ocean rack-jade pieces     # sheets, all or some (numpy, scipy, Pillow)
node scripts/shop/take.mjs ocean rack-jade                         # their shop pictures, after any change to their look
```

What Mei says of a table or a rack in the shop is recorded (`src/cosmetics/pitch.ts`), so its look must match her words.
The numbers that the drawing programs and the game share are held together by `test/table-dress.test.ts` and
`test/small-pieces.test.ts`.

## Lit rooms

Blender supplies only light; the game holds the materials. `src/render/litRoom.ts` lists the files of a room.

| File | What it does |
| --- | --- |
| `scripts/blender/scans.py` | tiling materials from ambientCG scans (CC0): `public/scans/` |
| `scripts/blender/lit_kit.py`, `lit_rooms.py`, `lit_parts.py`, `arches.py` | the joiner's kit; panelling, sofas, lamps, plants and books; stonework, pierced screens, glass lamps and soft goods |
| `scripts/blender/lit_club.py`, `lit_haveli.py`, `lit_teahouse.py`, `lit_janso.py`, `lit_fahidi.py`, `lit_tokyo.py`, `lit_taipei.py`, `lit_dubai.py`, `lit_newyork.py`, `lit_shanghai.py`, `lit_penthouse.py`, `lit_kyoto.py`, `lit_imperial.py` | the rooms themselves, one file each (`ROOMS` in `lit_build.py`) |
| `scripts/blender/lit_set.py` and `lit_*_set.py` | what stands on the floor: chair, side table, what is on it, and the lamp over the table (`FILES` in `lit_set.py`) |
| `scripts/blender/lit_gulf.py` | what the two rooms of the Gulf share: coffee pots, plain and pierced lanterns, baskets, a falcon, a dhow, date palms |
| `scripts/blender/dragons.py`, `palace_things.py` | dragons, clouds, pearls and seas as drawings; dragons, cranes, elephants, lions' heads, palace lanterns, bells and fans in the round |
| `scripts/blender/skies.py`, `kyoto_view.py`, `palace_view.py` | skies with lit clouds over a sea and islands; a garden and a palace court modelled and rendered once, to stand outside as a picture |
| `scripts/blender/art_kit.py`, `letters.py` | the draughtsman's kit (pens that swell, leaves, flowers, letters, a sheet of pictures) and the signs' fonts |
| `scripts/blender/room_art.py`, `*_art.py`, `rugs.py` | paintings, inlay, signs, cut-out plants and people, and the view outside; knot plans |
| `scripts/blender/lit_build.py` | the bake: shapes, light map, the fire's own share, the floor's light |
| `src/render/litRoom.ts`, `furniture.ts` | the room and its furniture in the game |
| `src/render/surfaces.ts` | floors (boards, inlaid marble, mosaic, lino, stone slabs, tatami, clay tiles, zellige, planks, sawn stone, polished boards, gold brick), rug, cloth and table timber, worked out in the shader |
| `src/render/airs.ts` | what hangs in the air: haloes, flames, water, steam, sunbeams, rain and wet window panes |
| `src/render/contactShade.ts` | the soft shade under tiles, racks and dice |
| `src/render/roomCamera.ts`, `src/ui/lookAround.ts` | walking in, the room turning behind the results, drag to look around |
| `src/render/clearView.ts` | nothing of a room hangs between you and the table: seen from above, whatever is nearer than the table is not drawn |
| `src/render/thrift.ts` | shading three.js does and nobody sees, left out for every material |

```bash
cd scripts/blender     # Python with bpy, numpy, Pillow and skia-python
python scans.py MATDIR TEX                       # once; MATDIR holds the ambientCG pictures named in it
python letters.py                                # the signs' fonts, cut down to the letters used
for a in room haveli teahouse janso fahidi tokyo taipei dubai newyork shanghai penthouse kyoto imperial; do python ${a}_art.py TEX; done; python rugs.py TEX
VIEW_SIZE=1280x720 python lit_build.py view private-club OUT TEX 24 seat   # look before you bake
THREADS=3 python lit_build.py bake private-club OUT TEX 2048 6             # a draft in ten minutes, to see it in the game
THREADS=3 python lit_build.py bake private-club OUT TEX                    # the real one: about an hour
python lit_build.py finish private-club OUT TEX                            # after a change of colour only: seconds
python lit_set.py make private-club OUT TEX
```

What a room can do besides stand there, all of it in its own file:

- **Paint** (`Room.paint`, the slot `paint`): pictures laid on a wall made with `S.face()`. They take the wall's own
  light, and one colour of the art (`LEAF` in `scans.ts`) shines as gold leaf. Pictures with a soft edge also stand
  by themselves: a cypress or a fall of flowers is a few cut-out cards, not a thousand leaves.
- **Mirror work** (`sheesh`) and **water** (`water`): both give back the room's flames one by one, and still water also
  the sky (`sky` in what the room's function returns; its `view` picture must then hold nothing but the sky). The
  smoother its finish the calmer it lies: 0.06 under a fountain, 0.02 in a long pool.
- **Moving things** (`Room.moving`): a swing, a turning fan, or somebody who passes now and then (`kind='pass'`: a
  tram, a boat, a caravan, a person under an umbrella; `wait` is how long after you arrive). Each is a draw or more of its own, so a room has a few at most.
  `kind='far'` marks what stands outside: it is measured in coarser steps.
- **Far ground** (`heap` and `dune` in `lit_dubai.py`): hills that give off their own colour, worked out corner by corner from
  where the sun stands and how far off they are. They cost no light map, and the haze between two of them is free.
- **Air**: `R.steam` (a veil that takes a colour), `R.shaft` (a sunbeam through a window, barred by its glazing), `R.sun`
  and `R.gel` (sun through coloured glass, baked), `R.rain`, and `R.wet` (a pane with drops that run). Look through them
  from Home: they are drawn after everything else, in the order they were made.
- **A street at night** (slot `street`): asphalt with puddles where it rains, dry granite slabs where it does not. It
  mirrors the room's `signs`, each worked out from its place, size and colour, so it costs one flat face and no second
  picture of the street.
- **Letters**: signs are drawn as lit pictures (`view`) with real type. A picture wound round turned work reads the
  right way round only with `u0` and `u1` of its region swapped.
- **Clear glass** (slot `glass`): panes, bulbs, bottles, wine and sheer curtains. `emit` is how much body it has: 0.02 for
  a window, 0.06 for a flask, 0.2 for an amber bulb, 0.6 for wine, 1 for sheer linen by day. A bulb needs only a faint
  thread of light in it; its halo does the rest.
- **Things outside that stand by themselves** (slot `cut`): a tree, a hedge or a pavilion cut out of the `view` sheet
  (it needs a second file with its outline, `NAME-view-a.webp`) with its own light on it. Make the farthest first. A picture
  that ends in the middle of foliage needs a torn edge (`_torn` in `kyoto_art.py`), or the tree ends in a straight line.
- **Water that mirrors a picture of its own** (`mirror` in what the room's function returns: how far off, how wide, foot,
  top, and where on the `view` sheet): a river gives back its far bank, and a floor its open door (`beyond` in
  `surfaces.ts`). **Light thrown up off water** and the sun's glints on a far sea are the slot `dance`.
- **Leaves, petals or snow on the air** (`R.fall`), a deer scarer that tips (`kind='tip'`).
- **A larger floor**: `ground` in what the function returns is how far the game's floor reaches (20 without it). Whatever
  stands outside within that reach must lie clearly above the floor.
- **A lamp that hangs higher** than the others tells the game where its light sits: `high` in `SAYS` of its set.
- **Fountains** (`R.waters`), **bare flames** that tremble (`lively` in `R.halo`) and a **lamp of its own** over the
  table (`lamp` in its set).
- `balance` gives the lamps' light the white a person sitting under it would see: marble looks white, not amber.
- Its **sound** is one function in `src/audio/ambience.ts`. `node perf/audio/render.cjs OUTDIR` records every room's to
  a file and says how loud it is; keep them within a decibel of each other.

The scans (CC0) can be had in the cloud from the ambientCG copy at huggingface.co/datasets/nyuuzyou/ambientcg. A scan is
as pale as its stuff can be and each piece stains it (`dyed`, or a tint): `timber` is teak, cypress and red lacquer,
`glaze` any wall tile, `gypsum` carved plaster, teak or chased brass. `fine` packs a scan closer. A room loads only what
its own groups use, so its furniture and its floor may wear nothing else (`test/venues.test.ts`): when a floor needs a
scan, some small thing in the room must be made of it too.

Floors: a room without a rug says so by a rug of half width 0. A mosaic or a lino of squares is a small picture, one dot a
tile (`plan`); slabs and tatami need no picture at all. Colours stay darker and quieter than the tiles on the table.

A bake keeps each part it has finished and takes up again where it stopped if you start it with the same command, so a
machine that goes down costs minutes. A room where nothing burns is `cold` and has no fire maps.

Copy the results into `public/rooms/`, add the room to `LIT_ROOMS` (`litRoom.ts`) and take its menu picture with
`perf/room-view.cjs`. If a file is missing the painted room appears, so a bad connection never stops a game.

A room may weigh 4 MB with its scans, cost an iPad no more to draw than the Private Club
(`ROOM=private-club,jaipur node perf/frame-cost.cjs`, which compares them by turns) and stay under 150 draws at the
table. Look at it from all eight sides, at the ceiling, from the door, and up close at everything the camera passes;
then on the Home screen and in a match, on a desktop, and on an iPad and a phone each held both ways
(`WEAR=,,,jaipur node perf/match-shot.cjs`). The camera walks a circle 16 units from the table at heights from 2 to 8:
nothing may stand there. In a match it stands above the lamps and the beams of a low ceiling (10 units up at a desktop, 14 on a
phone): they are left out there (`clearView.ts`), and `test/clear-view.test.ts` looks at every room from thirteen places. Keep
all that hangs over the table higher than 5.5.

## People

The ten regulars are built by `scripts/blender/people/` (its README says how, and where the shape they start from comes
from) and seated by `src/render/people.ts`. A figure is one `NAME.person.json` of 1.1 to 1.4 MB and a skin of 0.2 MB; all
of them share the sheet of hair and the sheet of weaves. Everyone else is put together by `src/render/everyone.ts` from the
parts in `public/models/people/parts/` (a body, an outfit, hair, a skin and what is worn: about half a megabyte over the
wire for one person, and what two people have in common comes once) and then seated by the same code. A chair stays empty until its figure is there.

- One scale and one seat for all: `EDGE`, `EYES` and `FACE` in `pose.py` are where the table and the eyes are.
- At most 50,000 triangles and six draws each (`test/people.test.ts`). Three of them cost a table no more than the figures
  before them did (`PEOPLE=Mei,Amara,Rex node perf/frame-cost.cjs`).
- They are lit by the table's own lamp, worked out in the shader (`TABLE_LIGHT`), with what the hat, the hair and the
  arms keep dark baked into the corners. A new figure needs no light of its own.
- They breathe, blink, glance at a discard and at whoever wins; the winner looks at the player and smiles. `calm` holds them still,
  on a slow device and for people who ask for less motion.
- Eyes that both look the same way squint. `src/render/gaze.ts` finds what the lids leave of each eye, turns the two so that they
  meet on the thing looked at, and lets each iris rest with as much white towards the nose as away from it. The lids lie on the
  eye and go with it. `open` in `LOOKS` says how much of the iris they leave: about 0.8; at 0.6 a face looks sleepy, at 0.9
  startled. Lashes are finer than a dot: a soft shade, dark where they grow. `test/gaze.test.ts` holds every face to this. Look
  at new eyes from straight ahead, not only from your own seat: the camera goes there when somebody wins.
- Portraits come from the same figures (`src/render/portraits.ts`): the table's own renderer draws them between two of its
  frames, one at a time, so there is no second WebGL context. Screens ask for them with `showFace` (`src/ui/face.ts`), which
  shows the flat drawing until the portrait is there and only asks for what is on the screen. The regulars' and the club
  members' are files made beforehand (`brand/cast/`, `public/models/people/`, `perf/members.cjs`; the 64 in one file, because claude.ai keeps
  no more than 512 files for a page).
- three.js gives a render target the screen's tone mapping and colours only if it takes it for a headset's: see `shoot`.
- A member of the club keeps one look everywhere (`src/club/looks.ts`). Add a member, add a look, draw the pictures.
- Look at them with `node perf/people.cjs` (any face, any room) and where players see them: in a match
  (`node perf/match-shot.cjs`) and when somebody wins (`WIN=1|2|3` on the same script). From the chair one mostly sees
  sleeves and hands, so those have to be right before any eyelash.

## Traps

- three.js keeps a compiled shader until its material is disposed: changing `onBeforeCompile` does nothing without it.
  `Material.copy` does not carry `onBeforeCompile` or `customProgramCacheKey` along.
- Two textures share memory on the card only while they come from one source, with the same settings, and one of them
  stays alive. The table keeps a loan of the walnut scan (`useScan`) so that the room and the table share it.
- In GLSL `cast` is a reserved word, and `#if` must start its own line.
- A flat polished top seen steeply mirrors the lamp from end to end, and dark stone, lacquer and glazed inks turn grey:
  `polish.ts`. From the seat held sideways nothing shows, so look at every new stuff on a device held upright
  (`ipadp`, `phone`) as well.
- What costs most is seldom what shows most. Three things made a frame at the table twice as long and none of them could
  be seen: the floor and the room worked out behind the table (`drawOrder.ts`), a material worked out and then painted
  over with another, and round edges cut into strips narrower than a pixel, each of which costs as much as whole pixels
  do (`LEAST` in `moulding.ts`, `CarvedTiles.seen`). After any change to a shader or a shape compare it with the last one.
- `.bin`, `.glb` and `.ktx2` files are not served on public claude.ai pages. Models go into JSON (`packed.ts`).
- A page on claude.ai may fetch only its own files. A `data:` address works everywhere else and fails there, without a
  word on the screen: the models that the regulars had before carried their buffer in one, and never appeared there.
- `alphaToCoverage` leaves its alpha in the picture, and the page behind the game shines through: hair glittered at its edges,
  but not in `toDataURL('image/jpeg')`, only in a screenshot of the page. Blend with `SOLID` (`people.ts`).
- The bake takes every CPU. Give it three of four, and do not run the tests beside it.
- The game's own floor ends at a lit room's walls (`floorHalf`). Before it did, it lay over everything lower outside.
- Everything in a room is drawn from the origin, so three.js cannot sort what is see-through by distance: `renderOrder`
  in `litRoom.ts` does, with walls' paint first and cut-out cards after it.
- A face lit at its corners (`Build('corner')`) needs corners where the light changes; a large flat wall belongs in the
  light map (`Build('map')`).
- Such a face takes its light **only** at its corners, so a corner that is hidden inside another solid is black and drags
  the whole face down with it. Cut a bar *between* its crossings and never at them, a rail just outside its posts, a turned
  column just clear of the hoops round it, a long pole in the middle too. A picture in a frame goes on `S`, or is cut
  into a few cells. The bake's own pictures do not show this fault, only the game does: look there before the final light.
- **Metal is 0 or 1**, nothing between: shares of it come out of the packing as another roughness.
- A floor gives back the room only through the two lines at the end of `shared()` in `surfaces.ts`; three.js adds a mirrored
  room by itself for its own materials alone. Rugs leave them out (`polish = false`).
- `Build.post` is open at its last edge: repeat the first point for a pillar seen from all round. A closed `run` whose corners
  are rounder on the inside than the moulding is deep folds over itself. A panel set exactly edge to edge with its post shows
  the sky between them: run it 3 cm in.
- `glow`, `view` and paper do not hold back the sun in the bake. Put a plain face behind a papered window.
- Dark timber high up needs a wide, weak area light just above the floor that points up, as a pale floor would light it.
- Two faces in one plane bake black, and so does a face level with the floor, or with the sill of an arch cut by
  `reveal()`. Lift one by 5 mm or cover the seam with a moulding.
- Large flat gilding and brass mirror the dark of the room and look brown. Give brass relief (`gypsum`, metal 1), and paint
  broad gold leaf as a warm satin colour.
- Carving finer than a pixel is noise from the chair. Model few, larger cuts.
- `glow`, `view` and `street` shine by themselves and must be built on the room's `P`.

## Before it goes out

- **As claude.ai shows it.** Its viewer has stricter rules than the live site (see the trap about `data:` addresses).
- **In Safari's engine.** `apt-get install webkit2gtk-driver xvfb`, start `WebKitWebDriver --port=4444` under Xvfb with
  `LIBGL_ALWAYS_SOFTWARE=1`, then `node perf/webkit-play.mjs URL`.
- **With files missing**: the painted room and the painted tiles must appear, and the game must go on.

## The older way

Every room is lit now. The room painted in `backdrop.ts` and `interior.ts` appears only when a file of a lit room cannot be
had. Painted tile faces on Blender's plain tile (`tileFaces.ts`, `tileMesh.gen.ts`) are what appears
when a set's maps do not load, and a table or rack without its sheet is dressed without its ornament.
