"""Cycles studio portrait of a built character. usage: python -I render.py BLEND OUT.png [W H SAMPLES camx camy camz lookz lens]"""
import sys, bpy, math
from mathutils import Vector
a = sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
W, H, S = (int(a[2]), int(a[3]), int(a[4])) if len(a) > 4 else (900, 1100, 48)
cam = [float(x) for x in a[5:8]] if len(a) > 7 else [0.3, -1.3, 0.1]
hz = bpy.data.objects['rig'].get('head_z', 1.4)
hp = bpy.data.objects['rig'].matrix_world @ bpy.data.objects['rig'].pose.bones['head'].head
lookz = hp.z + (float(a[8]) if len(a) > 8 else 0.05)
lens = float(a[9]) if len(a) > 9 else 85
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = S; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'Filmic' if 'Filmic' in [i.identifier for i in type(sc.view_settings).bl_rna.properties['view_transform'].enum_items] else 'AgX'
c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co
c.lens = lens; co.location = (hp.x + cam[0], hp.y + cam[1], hp.z + cam[2])
d = Vector((hp.x, hp.y, lookz)) - co.location; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
c.dof.use_dof = False
def area(name, loc, energy, size, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    dd = Vector((0, 0, 1.3)) - o.location; o.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
area('key', (1.2, -1.6, 2.3), 120, 1.2, (1.0, 0.95, 0.88))
area('fill', (-1.6, -1.2, 1.5), 30, 2.0, (0.85, 0.92, 1.0))
area('rim', (-0.9, 1.6, 2.2), 120, 0.8, (1.0, 0.9, 0.75))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.035, 0.03, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sc.render.filepath = a[1]; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
