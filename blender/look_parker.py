# quick look at Parker alone: python look_parker.py out.png [face] [mouth] [pose] [heading_deg] [hair]
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import *
import parker

out = sys.argv[1]; face = sys.argv[2] if len(sys.argv) > 2 else 'open'; mouth = sys.argv[3] if len(sys.argv) > 3 else 'open'
ps = sys.argv[4] if len(sys.argv) > 4 else 'stand'; hd = float(sys.argv[5]) if len(sys.argv) > 5 else -125; hair = (sys.argv[6] if len(sys.argv) > 6 else '1') == '1'
reset(); sc = scene()
t0 = time.time(); P = parker.build(face, mouth, hair=hair); print('build s', round(time.time() - t0, 1))
kw = dict(heading=math.radians(hd))
if ps == 'sit': kw['sit'] = 1
if ps == 'lie': kw.update(lie=1, drop=0.24, pitch=0.3)
if ps == 'walk': kw.update(walk=1, phase=0.8)
parker.pose(P, **kw)
# ground + light: warm cream studio
g = prim('plane', 'ground', felt('snow', '#f7f1ea', sub=0.3), (0, 0, 0), (6, 6, 1), size=1)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = lin('#e9dccd'); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
def area(name, loc, rot, size, col, energy):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.color = lin(col)[:3]; l.energy = energy
    o = bpy.data.objects.new(name, l); link(o); o.location = loc; o.rotation_euler = rot; return o
area('key', (-2.2, -2.6, 3.0), (math.radians(50), 0, math.radians(-40)), 2.5, '#ffe3c2', 260)
area('rim', (1.8, 2.2, 2.0), (math.radians(-60), 0, math.radians(140)), 2.0, '#ffd9c9', 140)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); sc.camera = cam; cam.data.lens = 135
cam.location = (0, -6.2, 1.55); cam.rotation_euler = (math.radians(81.5), 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 480; sc.render.filepath = out; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium Low Contrast'
t0 = time.time(); bpy.ops.render.render(write_still=True); print('render s', round(time.time() - t0, 1))
