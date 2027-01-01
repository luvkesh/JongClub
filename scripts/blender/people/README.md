# The people at the table

The ten regulars (Mei, Rex, Hiro, Lucky, Amara, Professor Lau, Vanessa, Greta, Dominic and Sora), each built here as one whole:
body, skin, hair, clothes, hats, glasses and earrings. `src/render/people.ts` seats them in the game. Everyone else, which is
you, the 64 members of the club and whoever you meet online, is put together on the device from the parts of the
**wardrobe**: two plain bodies and what can be chosen for them in the avatar editor (`src/render/everyone.ts`).

    pip install bpy==5.3.0 numpy scipy pillow skia-python
    python people.py NAME OUT_DIR             # about 2 minutes: lets the clothes settle, lays the hair, works out the light, paints the skin
    KEEP=1 python people.py NAME OUT_DIR      # 40 s: with the clothes as they settled last time (kept in /tmp/people)
    KEEP=1 python people.py NAME OUT_DIR nopaint     # 20 s: and without painting the skin again
    PYTHON=python bash wardrobe.sh [OUT_DIR [she he]]                        # every part of the wardrobe, ten minutes for both bodies
    WORK=/tmp/people/ward KEEP=1 python wardrobe.py OUT_DIR he hair:bob      # one part again, once wardrobe.sh has run with the same WORK
    python hair_art.py OUT_DIR/hair.webp      # the sheet every lock is cut from
    python hair_art.py --curls OUT_DIR/curls.webp                            # and the one for curly hair
    python cloth_art.py OUT_DIR/cloth.webp    # the six weaves

Copy `NAME.person.json`, `NAME-skin.webp` and the sheets to `public/models/people/`, then look at them at the real table:
`node perf/people.cjs` (its first lines say how). `node perf/portraits.cjs OUT_DIR` draws a portrait of each regular, in the
light and on the green of their painted ones (the last five are kept as `NAME-portrait.webp`, 256 dots); `node perf/members.cjs` draws the small pictures of the club's members
(`public/models/people/members.json`), which have to be drawn again whenever a part, a shader or a look in
`src/club/looks.ts` changes.

| File | What it does |
| --- | --- |
| `cast.py` | who they are: the shape of each face, the make-up of each skin. Start here to change a face |
| `people.py` | builds one of them and writes the files; `DRESS` and `cut_hair` say what each wears |
| `human.py`, `human.npz` | the base mesh and its shape targets; `landmarks.py` names corners of the face |
| `body.py`, `skeleton.npz` | a skeleton put through the joint marks, with weights worked out by Blender from the shape alone |
| `pose.py` | how each of them sits, with the wrists on the table's edge |
| `wear.py` | jackets, jumpers and tops: cut as a loose shell, settled by Blender's cloth solver, finished with collars and cuffs |
| `hair.py`, `hair_art.py` | about five hundred ribbons a head, each with a lock's worth of strands drawn on it |
| `skin.py` | paints the face by places on the head, and how high each dot stands |
| `props.py` | hats, glasses, earrings, pearls, the fan, pins |
| `wardrobe.py`, `wardrobe.sh` | the parts for everyone else, and `wardrobe.json`, which lists them |
| `gowns.py` | clothes that only the wardrobe has: the qipao (for the man's body a tang jacket), the kandura, the dinner suit's bow |
| `beards.py` | moustache, goatee and beard |

## Where the shape comes from

Only MakeHuman's **core** data is used, which its makers give to everyone under CC0 (their licence page says "All core
assets are shared under Creative Commons, CC0"): the base mesh, and the shape targets, whose own file says the same.
`human.npz` holds the few that are needed, so nothing has to be downloaded. It was packed once, by `human.py pack`, from
`human_full_size.json` of the npm package `makehuman-data` 0.0.2 and `makehuman/data/targets.npz` of the PyPI package
`makehuman` 1.3.2.

Nothing else of theirs may be used: that npm package's own skeleton and weights are AGPL, and clothes, hair and skins
from the community are each under a licence of their own. No picture or model made by AI, and no real person's face, is in here.

## What took longest to get right

- **Clothes show no body.** Where the base mesh is dense the cloth would follow it: `plain` smooths the trunk, `chest`
  draws the front anew as a thin plate would bend. A redraw that counts corners instead of centimetres bulges there.
- **A weave lies as the cloth was cut**, not as the mesh is numbered: `places` on the trunk, `rows` along the sleeves. The
  armhole is cut clean through the faces that it crosses (`thinner` in `people.py`), or the two meet in a ragged edge. A jumper's
  or jacket's weave repeats 3, 6, 9… times a metre (`fine` in `people.ts`), so that it meets itself where a sleeve closes.
- **Lips meet** (`closed` in `cast.py`) at rest and in a smile; the faces just inside them are kept and are dark.
- **A smile** goes back as much as up (`JOY` in `cast.py`): corners that are only pulled up sneer. And the light has to go with
  it: `smiling` in `people.ts` works out the face's normals again, or the cheeks look painted on.
- **Faces are judged through a long lens**, from three metres away. Close up, every nose and every pair of lips looks too big.
- **Hair keeps together at every size**: strands in clumps, clumps in a lock (`hair_art.py`). A lock of evenly spread strands is a
  strip of paper from the chair, where no single strand can be seen. Blue on the sheet says which way each strand faces, which
  makes the clumps round in the light.
- **Locks keep their order**: one that starts nearer to the crown lies further off the head than those that start lower, and hair
  drawn up to a knot the other way round. Where two change places a hard step runs across them, like the edge of a roof tile.
  Nothing starts in the middle of hair that is drawn back, and a lock that others cover begins hair by hair (`full=False`).
- **Look at a head from behind and from above too**: after a hand the camera goes round the table. Hair that leaves the scalp
  slowly (`rise` in `grow`) lies under the skin at first, and a bare band shows where it starts.
- **Edges of hair** glitter when a strand's colour is read from dots that it only brushes, and when coverage is left in the
  picture's alpha (`SOLID` in `people.ts`). Hair under a hat is pressed flat, hair on a jacket lies on it.
- **A thin double layer** (a rolled collar) must not be thinned out: a corner then finds the wrong layer's place in the weave.

And for the wardrobe:

- **Every part is made for the plain body** and says how each face shape, eye, nose and mouth moves it (`shapes` in the file), so
  that glasses still sit on a broad nose and a beard on a long chin. What a part takes from the skin in light is in its file too.
- **Hair is laid once for each body** and only mirrored for a parting on the other side. It knows how to lie on each outfit's
  collar and how to be pressed by a hat or a visor; anything else would need a build of its own for every pair.
- **Very short hair and beards** are painted on the skin, with only the ends of hairs standing out of it. The painted edge has to be
  measured on the same head as the hair, or a pale band shows between them.
- **Fair hair is not dark hair in another colour.** Light goes through it: hollows, roots and the skin under it are lighter, and
  it shines less (`HAIR` in `people.ts`, `dyed` in `everyone.ts`). White hair with dark hollows looks like straw.
- **Look at every cut in white, from above**: what nobody sees in dark hair shows there. Where locks stand off the crown the head
  and even the room came through between them, so a closed ring of locks lies under those (`bob` in `hair.py`), and the painted
  ground of the hair reaches a little over the seam of the skin's picture.
