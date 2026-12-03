# a model sheet of Parker: several angles and expressions on a warm studio background, for checking the look
# usage: python sheet_parker.py OUT_DIR
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import *
import parker

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
HAIR = len(sys.argv) > 2 and sys.argv[2] == 'fuzz'
SHOTS = [('open', 'open', -165, 'front')] if HAIR else [('open', 'open', -165, 'front'), ('open', 'open', -132, 'q'), ('open', 'smile', -100, 'side'),
         ('happy', 'open', -160, 'happy'), ('open', 'smile', -160, 'smile'), ('sleep', 'smile', -160, 'blink')]
reset(); sc = scene()
g = prim('plane', 'ground', vinyl('floor', '#b7c8e3', rough=0.8, sub=0, coat=0, sheen=0), (0, 0, 0), (8, 8, 1), size=1)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = lin('#c3d2ea'); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
def area(name, loc, size, col, energy):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.color = lin(col)[:3]; l.energy = energy
    o = bpy.data.objects.new(name, l); link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 0.5)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area('key', (-2.4, -3.0, 3.2), 3.0, '#fff1e6', 380); area('fill', (2.6, -2.4, 1.6), 3.0, '#f4f6ff', 170); area('rim', (1.5, 2.6, 2.4), 2.0, '#fff0ea', 160)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); sc.camera = cam; cam.data.lens = 120
cam.location = (0, -6.0, 1.45); cam.rotation_euler = (math.radians(82.5), 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 520; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -1.5
built = None; P = None
for face, mouth, hd, name in SHOTS:
    if built != (face, mouth):
        for o in list(bpy.data.objects):
            if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
        P = parker.build(face, mouth, tex_dir=OUT, hair=HAIR); built = (face, mouth)
    parker.pose(P, heading=math.radians(hd), yaw=0.0, ears=0.25 if face == 'happy' else 0)
    sc.render.filepath = os.path.join(OUT, name + ('_fuzz' if HAIR else '') + '.png'); t = time.time(); bpy.ops.render.render(write_still=True); print('rendered', name, round(time.time() - t, 1), flush=True)
