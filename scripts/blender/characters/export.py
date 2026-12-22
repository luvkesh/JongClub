"""Exports a built character as a seated bust GLB for the game.
usage: python -I export.py BLEND OUT.glb [cutZ]   (prints the manifest numbers)"""
import sys, bpy, bmesh, json
from mathutils import Vector
a = sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
CUT = float(a[2]) if len(a) > 2 else 0.78
DECIMATE = {'suit': 0.3, 'knit': 1.0, 'glasses': 0.75, 'hairback': 0.5, 'cap': 0.6, 'fedora': 0.6, 'body': 0.75}
rig = bpy.data.objects['rig']
skull = (rig.matrix_world @ rig.pose.bones['head'].head).z
neck0 = (rig.matrix_world @ rig.pose.bones['neck_01'].head).z
neck = skull; bend = neck0 + 0.45 * (skull - neck0)
npos = rig.matrix_world @ rig.pose.bones['neck_01'].tail
NX, NY = npos.x, npos.y
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
top = 0
for ob in meshes:
    bpy.context.view_layer.objects.active = ob
    for o in bpy.data.objects: o.select_set(o is ob)
    for md in list(ob.modifiers):
        if md.type == 'SUBSURF': md.levels = 1
    r = next((v for k, v in DECIMATE.items() if ob.name.startswith(k)), None)
    if r and r < 1:
        md = ob.modifiers.new('dec', 'DECIMATE'); md.ratio = r
    for md in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    bm = bmesh.new(); bm.from_mesh(ob.data)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, CUT), plane_no=(0, 0, -1), clear_inner=False, clear_outer=True)
    bm.to_mesh(ob.data); bm.free()
    if len(ob.data.polygons) == 0:
        bpy.data.objects.remove(ob); continue
    for p in ob.data.polygons: p.use_smooth = True
    # how much of each vertex follows the head, from the skeleton's weights (the game turns the head with it)
    gi = {g.name: g.index for g in ob.vertex_groups}
    cloth = ob.name.startswith(('suit', 'knit')); NECKF = 0.0 if cloth else 0.45
    col = ob.data.color_attributes.new('headw', 'FLOAT_COLOR', 'POINT')
    for v in ob.data.vertices:
        w = sum(g.weight * (1.0 if g.group == gi.get('head') else NECKF if g.group == gi.get('neck_01') else 0.0) for g in v.groups)
        w = 0.0 if cloth else min(1.0, w); col.data[v.index].color = (w, w, w, 1.0)
    ob.data.color_attributes.active_color = col; ob.data.color_attributes.render_color_index = 0
    ob.vertex_groups.clear()
    top = max(top, max((ob.matrix_world @ v.co).z for v in ob.data.vertices))
bpy.data.objects.remove(rig)
LIMIT = {'skin': 1024, 'hair': 512, 'hairback': 512, 'hairbun': 256, 'glasses': 128, 'eyes': 256, 'brows': 256, 'lashes': 256}
for img in bpy.data.images:
    key = img.name.rsplit('.', 1)[0]
    lim = LIMIT.get(key, 1024)
    if img.size[0] > lim: img.scale(lim, lim * img.size[1] // img.size[0])
for o in bpy.data.objects: o.select_set(o.type == 'MESH')
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=88,
                          export_apply=True, export_yup=True, export_animations=False, export_skins=False, export_tangents=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
S = 4.3
xs = [(o.matrix_world @ v.co) for o in bpy.data.objects if o.type == 'MESH' for v in o.data.vertices]
cx = (min(p.x for p in xs) + max(p.x for p in xs)) / 2; cy = (min(p.y for p in xs) + max(p.y for p in xs)) / 2
tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
json.dump({'file': a[1].split('/')[-1], 'neck': round((bend - CUT) / (top - CUT), 3), 'height': round((top - CUT) * S, 3), 'base': round(2.15 - S * (neck + 0.105 - CUT), 3), 'px': round(NX - cx, 4), 'pz': round(-(NY - cy), 4), 'turn': 0}, open(a[1].replace('.glb', '.json'), 'w'))
print('tris', tris)
