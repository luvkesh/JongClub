# Realistic cast characters (sample: Mei)

Built in headless Blender (`pip install bpy==5.3.0`) from MakeHuman's CC0 human data, read by `mhlib.py` (no MakeHuman code runs).

Data (not committed, about 1.6 GB), under `$MH_ROOT` (default `/home/user/mh`):
- `mpfb2/` : `git clone --depth 1 https://github.com/makehumancommunity/mpfb2` (base mesh, shape targets, rigs)
- `assets/` : unzip these CC0 packs from `https://files.makehumancommunity.org/asset_packs/<pack>/<pack>_cc0.zip`:
  makehuman_system_assets, skins01-03, hair01, suits01-02, shirts01, glasses01, hats01-02, eyebrows01, eyelashes01,
  system_hair_materials01, system_clothes_materials01, pants01, dress01, skirts01. Only CC0 packs are used.

Steps (scripts kept outside the data folder, run with `python -I`):
- `build.py NAME OUT [render]` : shape, skin, hair, clothes, rig and seated pose from `cast.py` -> `OUT/name.blend` (`render` adds skin subsurface for Cycles)
- `render.py BLEND OUT.png [W H SAMPLES camx camy camz lookz lens]` : Cycles portrait
- `export.py BLEND OUT.glb` then `node glb-to-json.mjs OUT.glb public/models/cast/name.gltf.json` : seated bust + the manifest entry for `public/models/cast/manifest.json` (loaded by `src/render/castModel.ts`)
- `seatshot.cjs URL OUT.png` : views across the table at each seated figure (vite running)
