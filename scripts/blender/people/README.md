# The regulars at the table

Mei, Rex, Hiro, Lucky and Amara, shaped after their painted portraits and built entirely here: body, skin, hair, clothes,
hats, glasses and earrings. `src/render/people.ts` seats them in the game.

    pip install bpy==5.3.0 numpy scipy pillow skia-python
    python people.py NAME OUT_DIR             # about 2 minutes: lets the clothes settle, lays the hair, works out the light, paints the skin
    KEEP=1 python people.py NAME OUT_DIR      # 40 s: with the clothes as they settled last time (kept in /tmp/people)
    KEEP=1 python people.py NAME OUT_DIR nopaint     # 20 s: and without painting the skin again
    python hair_art.py OUT_DIR/hair.webp      # the sheet every lock is cut from
    python cloth_art.py OUT_DIR/cloth.webp    # the five weaves

Copy `NAME.person.json`, `NAME-skin.webp`, `hair.webp` and `cloth.webp` to `public/models/people/`, then look at them at the
real table: `node perf/people.cjs` (its first lines say how). `node perf/portraits.cjs OUT_DIR` draws a portrait of each, in
the light and on the green of their painted ones.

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
| `props.py` | hats, glasses, earrings |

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
