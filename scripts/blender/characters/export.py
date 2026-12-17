"""Exports a built character as a seated bust GLB for the game.
usage: python -I export.py BLEND OUT.glb [cutZ]   (prints the manifest numbers)"""
import sys, bpy, bmesh, json
from mathutils import Vector
a = sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
CUT = float(a[2]) if len(a) > 2 else 0.78
DECIMATE = {'suit': 0.38, 'glasses': 0.5, 'body': 1.0}
rig = bpy.data.objects['rig']
neck = (rig.matrix_world @ rig.pose.bones['head'].head).z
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
    ob.vertex_groups.clear()
    top = max(top, max((ob.matrix_world @ v.co).z for v in ob.data.vertices))
bpy.data.objects.remove(rig)
for o in bpy.data.objects: o.select_set(o.type == 'MESH')
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=88,
                          export_apply=True, export_yup=True, export_animations=False, export_skins=False, export_tangents=False)
S = 4.3
tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)
json.dump({'file': a[1].split('/')[-1], 'neck': round((neck - CUT) / (top - CUT), 3), 'height': round((top - CUT) * S, 3), 'base': round(2.15 - S * (neck + 0.105 - CUT), 3), 'turn': 0}, open(a[1].replace('.glb', '.json'), 'w'))
print('tris', tris)
