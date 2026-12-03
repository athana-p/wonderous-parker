# Render the 3D-look sample: the snowy-evening yard, two screens wide, in two layers (far: sky, clouds, the trees and
# snow beyond the fence; near: the yard itself, transparent above) so the page can pan with a little parallax;
# Parker's animation frames as transparent sprites (with his own soft shadow on the snow), and a dandelion.
# usage: python render_sample.py OUT_DIR [quick]      (quick = small, few samples, no fur: for checking the layout)
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from lib import *
import yard, parker

OUT = sys.argv[1]; QUICK = len(sys.argv) > 2 and sys.argv[2] == 'quick'; ONLY = sys.argv[3] if len(sys.argv) > 3 else 'all'
os.makedirs(OUT, exist_ok=True)
import tempfile; TEX = os.environ.get('TEX_DIR') or tempfile.mkdtemp()      # painted face pictures (working files)
W, H = (780, 844) if QUICK else (1560, 1688)          # two phone screens wide
SPOT = Vector((0.0, -5.2, 0.0))          # where Parker's sprites are rendered (he walks along this line)
reset(); sc = scene()
M = yard.build_yard()
yard_objs = set(o.name for o in bpy.data.objects)

# ---- world: a snowy dusk sky, periwinkle on top, rose in the middle, peach-gold at the horizon ----
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.55
ramp = nt.nodes.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
E[0].position = 0.0; E[0].color = lin('#ffd2a0'); E[1].position = 1.0; E[1].color = lin('#a3b5e2')
e = E.new(0.3); e.color = lin('#f5c2c0'); e2 = E.new(0.62); e2.color = lin('#d2bfdc')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.35

# ---- lights: a low warm sun from the front left, the windows and lantern do the rest ----
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.8; sun.color = lin('#ffc48a')[:3]; sun.angle = math.radians(18)
so = bpy.data.objects.new('sun', sun); link(so); so.rotation_euler = Vector((0.55, 0.75, -0.55)).to_track_quat('-Z', 'Y').to_euler()

# ---- camera: portrait, a gentle telephoto from a little above, soft focus far away ----
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); sc.camera = cam
cam.data.lens = 60; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36 * 1688 / 780     # same height of view as before, twice as wide
cam.location = (0, -11.5, 2.1); cam.rotation_euler = (math.radians(90.5), 0, 0)
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 9.5; cam.data.dof.aperture_fstop = 2.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -0.5
sc.cycles.max_bounces = 6; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.render.image_settings.file_format = 'PNG'
meta = {}
if os.path.exists(os.path.join(OUT, 'meta.json')):       # re-rendering one part keeps what the others wrote
    meta = json.load(open(os.path.join(OUT, 'meta.json')))
meta['size'] = [W, H]
bpy.context.view_layer.update()

def px(p):
    v = world_to_camera_view(sc, cam, Vector(p)); return [v.x * W, (1 - v.y) * H]

def render(path, samples):
    sc.cycles.samples = samples; sc.render.filepath = path; t = time.time()
    bpy.ops.render.render(write_still=True); print('rendered', os.path.basename(path), round(time.time() - t, 1), 's', flush=True)

# where things are on the picture (for the page: Parker's walking line, the mailbox, the windows for glows)
meta['spot'] = px(SPOT); meta['unit'] = px(SPOT + Vector((1, 0, 0)))[0] - px(SPOT)[0]
meta['glows'] = [px(p) for p in ((-2.3, -0.15, 1.24), (0.25, -0.15, 1.24), (-1.2, -0.25, 1.5), (-0.1, -0.4, 1.72), (2.66, -1.3, 1.68), (-5.6, -0.4, 2.12))]
meta['cam'] = {'y': cam.location.y, 'z': cam.location.z, 'pitch': 0.5, 'f': H * cam.data.lens / cam.data.sensor_height}

def far(o):           # beyond the fence: the far layer
    if o.type != 'MESH': return False
    c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
    return c.y > 4.6
if ONLY in ('all', 'bg'):
    farset = [o for o in bpy.data.objects if far(o)]; nearset = [o for o in bpy.data.objects if o.type == 'MESH' and not far(o)]
    for o in nearset: o.visible_camera = False
    render(os.path.join(OUT, 'yard_far.png'), 16 if QUICK else 72)
    for o in nearset: o.visible_camera = True
    for o in farset: o.visible_camera = False
    sc.render.film_transparent = True
    render(os.path.join(OUT, 'yard_near.png'), 24 if QUICK else 128)
    for o in farset: o.visible_camera = True

# ---- Parker: same camera and lights; the yard stays out of sight (but still lights him); only his shadow is caught ----
def yard_hidden(hide):
    for o in bpy.data.objects:
        if o.name in yard_objs and o.type == 'MESH':
            o.visible_camera = not hide; o.visible_shadow = not hide
    if hide:       # only a small patch under him catches his shadow
        c = prim('cyl', 'catcher', None, (SPOT.x, SPOT.y, 0.001), (1.6, 1.6, 0.001), vertices=48); c.is_shadow_catcher = True
    elif 'catcher' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['catcher'], do_unlink=True)
sc.render.film_transparent = True

def border_for(lo, hi):
    xs, ys = [], []
    for x in (lo.x, hi.x):
        for y in (lo.y, hi.y):
            for z in (lo.z, hi.z):
                v = world_to_camera_view(sc, cam, Vector((x, y, z))); xs.append(v.x); ys.append(v.y)
    return min(xs), max(xs), min(ys), max(ys)

def set_border(b):
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b
    x0 = math.floor(b[0] * W); y1 = H - math.ceil(b[3] * H)
    return x0, y1          # the crop's top-left on the full picture

def clear_parker():
    for o in list(bpy.data.objects):
        if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)

PICK = ONLY[7:].split(',') if ONLY.startswith('frames:') else None
if ONLY in ('all', 'parker', 'pktest') or PICK:
    yard_hidden(True)
    b = border_for(SPOT + Vector((-0.95, -0.75, 0)), SPOT + Vector((0.95, 0.75, 1.35)))
    x0, y0 = set_border(b); meta['pk'] = {'crop': [x0, y0], 'frames': (meta.get('pk', {}).get('frames', {}) if PICK else {})}
    HEAD = {'side': -122, 'q': -150, 'front': -168}
    sets = [('open', 'smile', [('walk%d' % i, dict(walk=1, phase=i * math.pi / 4, wag=i * math.pi / 2, heading=HEAD['side'])) for i in range(8)]),
            ('open', 'open', [('idle%d' % i, dict(wag=i * math.pi / 2, heading=HEAD['q'], yaw=-0.25)) for i in range(4)] +
                             [('sit%d' % i, dict(sit=1, wag=math.pi / 2 + i * math.pi, heading=HEAD['front'], yaw=-0.1)) for i in range(2)]),
            ('sleep', 'open', [('blink', dict(heading=HEAD['q'], yaw=-0.25))]),
            ('happy', 'open', [('happy%d' % i, dict(wag=math.pi / 2 + i * math.pi, heading=HEAD['front'], yaw=-0.1, ears=0.25)) for i in range(2)])]
    for face, mouth, frames in sets:
        if PICK and not any(n in PICK for n, _ in frames): continue
        clear_parker(); P = parker.build(face, mouth, tex_dir=TEX)
        for name, kw in frames:
            if (QUICK or ONLY == 'pktest') and name not in ('walk0', 'idle0', 'sit0', 'happy0'): continue
            if ONLY == 'pktest' and name not in ('walk0', 'idle0'): continue
            if PICK and name not in PICK: continue
            kw = dict(kw); kw['heading'] = math.radians(kw['heading']); parker.pose(P, x=SPOT.x, y=SPOT.y, **kw)
            render(os.path.join(OUT, 'pk_%s.png' % name), 16 if QUICK else 72); meta['pk']['frames'][name] = 1
    clear_parker()
    # a dandelion to tap (same spot, its own little crop)
    b = border_for(SPOT + Vector((-0.3, -0.3, 0)), SPOT + Vector((0.3, 0.3, 0.55))); x0, y0 = set_border(b); meta['dandy'] = {'crop': [x0, y0]}
    dd = yard.dandelion(yard.mats() if False else M, SPOT)
    render(os.path.join(OUT, 'dandy.png'), 16 if QUICK else 64)
    for o in list(bpy.data.objects):
        if o.name.startswith('dd_'): bpy.data.objects.remove(o, do_unlink=True)
    yard_hidden(False)

with open(os.path.join(OUT, 'meta.json'), 'w') as f: json.dump(meta, f)
print('done')
