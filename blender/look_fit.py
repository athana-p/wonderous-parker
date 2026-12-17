# quick look at Parker in an outfit (blender/outfits.py): python look_fit.py out.png fit [pose=sit|stand|walk|lie|belly] [heading_deg] [samples]
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import *
import parker, outfits

out = sys.argv[1]; fit = sys.argv[2]; ps = sys.argv[3] if len(sys.argv) > 3 else 'sit'; hd = float(sys.argv[4]) if len(sys.argv) > 4 else -138
spp = int(sys.argv[5]) if len(sys.argv) > 5 else 32
TEX = os.environ.get('TEX_DIR', '/tmp')
reset(); sc = scene()
P = parker.build('open', 'open', tex_dir=TEX)
kw = dict(heading=math.radians(hd))
if ps == 'sit': kw['sit'] = 1
if ps == 'lie': kw.update(lie=1, drop=0.06, pitch=-0.05)
if ps == 'walk': kw.update(walk=1, phase=math.pi / 2)
if ps == 'belly': kw.update(lie=0.2, roll=-1.85, legup=1.0, spread=0.6, tilt=0.9, yaw=-0.6)
parker.pose(P, **kw)
outfits.dress(P, fit, TEX)
parker.pose(P, **kw)
g = prim('plane', 'ground', felt('snow', '#eef2f8', sub=0.3), (0, 0, 0), (6, 6, 1), size=1)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = lin('#cfe0f2'); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
sun = bpy.data.lights.new('sun', 'SUN'); sun.angle = math.radians(18); sun.energy = 3.2; sun.color = lin('#fff4e0')[:3]
so = bpy.data.objects.new('sun', sun); link(so)
from mathutils import Vector
so.rotation_euler = Vector((0.45, 0.55, -0.75)).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); sc.camera = cam; cam.data.lens = float(os.environ.get("LENS", 120))
cam.location = (0, -6.3, 1.45); cam.rotation_euler = (math.radians(82), 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 420; sc.render.filepath = out
t0 = time.time(); bpy.ops.render.render(write_still=True); print('render s', round(time.time() - t0, 1))
