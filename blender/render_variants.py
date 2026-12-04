# Render the yard for several seasons and times of day (each in two layers: far + near), and Parker's frames lit for
# each time of day. Rain needs no render of its own: the page lays rain over the spring yard.
# usage: python render_variants.py OUT_DIR [quick] [seasons=winter] [tods=morning,day,dusk,night] [parts=bg,pk]   (one season per run)
#   OUT/{season}_{tod}_far.png, OUT/{season}_{tod}_near.png, OUT/pk_{tod}/pk_*.png + dandy.png, OUT/meta.json
import sys, os, math, json, time, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from lib import *
import yard, parker

OUT = sys.argv[1]; ARGS = dict(a.split('=') for a in sys.argv[2:] if '=' in a); QUICK = 'quick' in sys.argv[2:]
SEASONS = ARGS.get('seasons', 'winter').split(','); TODS = ARGS.get('tods', 'morning,day,dusk,night').split(','); PARTS = ARGS.get('parts', 'bg,pk').split(',')
TEX = os.environ.get('TEX_DIR') or tempfile.mkdtemp()
os.makedirs(OUT, exist_ok=True)
W, H = (780, 844) if QUICK else (1560, 1688)
SPOT = Vector((0.0, -5.2, 0.0))
# how each time of day looks: sky (horizon -> top), its strength, the sun (colour, strength, direction it shines), windows, lamps, exposure
LOOK = {
    'morning': dict(sky=('#fde2c4', '#f7dcd4', '#cfe3f3', '#9dc7ee'), strength=1.25, sun=('#ffe2bf', 3.0, (0.75, 0.55, -0.35)), win=1.5, inside=10, lamp=0, fairy=2.0, exp=-0.55),
    'day': dict(sky=('#e3f2f3', '#c3e2f2', '#a0d0f0', '#6fb2ea'), strength=1.3, sun=('#fff4e0', 3.4, (0.45, 0.55, -0.75)), win=0.5, inside=0, lamp=0, fairy=1.0, exp=-0.6),
    'dusk': dict(sky=('#ffd2a0', '#f5c2c0', '#d2bfdc', '#a3b5e2'), strength=1.35, sun=('#ffc48a', 2.8, (0.55, 0.75, -0.55)), win=11, inside=120, lamp=60, fairy=9, exp=-0.5),
    'night': dict(sky=('#565d98', '#414a88', '#2e376f', '#1c2350'), strength=0.6, sun=('#a9b8ff', 0.9, (-0.35, 0.6, -0.72)), win=14, inside=160, lamp=90, fairy=12, exp=-0.1),
}

reset(); sc = scene()
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.55
ramp = nt.nodes.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements; E[0].position = 0.0; E[1].position = 1.0; E.new(0.3); E.new(0.62)
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.angle = math.radians(18)
so = bpy.data.objects.new('sun', sun); link(so)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); sc.camera = cam
cam.data.lens = 60; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36 * 1688 / 780
cam.location = (0, -11.5, 2.1); cam.rotation_euler = (math.radians(90.5), 0, 0)
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 9.5; cam.data.dof.aperture_fstop = 2.0
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.cycles.max_bounces = 6; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.render.image_settings.file_format = 'PNG'


def look(tod):
    L = LOOK[tod]
    for el, col in zip(sorted(E, key=lambda e: e.position), L['sky']): el.color = lin(col)
    bg.inputs['Strength'].default_value = L['strength']
    sun.color = lin(L['sun'][0])[:3]; sun.energy = L['sun'][1]; so.rotation_euler = Vector(L['sun'][2]).to_track_quat('-Z', 'Y').to_euler()
    for name, k in (('win', 'win'), ('fairy', 'fairy'), ('star', 'fairy')):
        m = bpy.data.materials.get(name)
        if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = L[k] * (0.7 if name == 'star' else 1)
    for o in bpy.data.objects:
        if o.type != 'LIGHT' or o.name == 'sun': continue
        base = o.name.split('.')[0]
        o.data.energy = {'inside': L['inside'], 'lantern': L['inside'] * 0.4, 'lampL': L['lamp'], 'starL': L['lamp'] * 0.1}.get(base, o.data.energy)
    sc.view_settings.exposure = L['exp']


def render(path, samples, w=W, h=H):
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.cycles.samples = samples; sc.render.filepath = path; t = time.time()
    bpy.ops.render.render(write_still=True); print('rendered', os.path.relpath(path, OUT), round(time.time() - t, 1), 's', flush=True)


def px(p):
    v = world_to_camera_view(sc, cam, Vector(p)); return [v.x * W, (1 - v.y) * H]


def far(o):
    if o.type != 'MESH': return False
    c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
    return c.y > 4.6


meta = json.load(open(os.path.join(OUT, 'meta.json'))) if os.path.exists(os.path.join(OUT, 'meta.json')) else {}
season = SEASONS[0]                    # one season per run (each builds its own yard)
M = yard.build_yard(int(ARGS.get('house', 3))); yard.apply_season(M, season)       # house=0: the yard without one (it's its own layer)
yard_objs = set(o.name for o in bpy.data.objects)
bpy.context.view_layer.update()
sc.render.resolution_x, sc.render.resolution_y = W, H
meta.update(size=[W, H], spot=px(SPOT), cam={'y': cam.location.y, 'z': cam.location.z, 'pitch': 0.5, 'f': H * cam.data.lens / cam.data.sensor_height},
            glows=[px(p) for p in ((-2.3, -0.15, 1.24), (0.25, -0.15, 1.24), (-1.2, -0.25, 1.5), (-0.1, -0.4, 1.72), (2.66, -1.3, 1.68), (-5.6, -0.4, 2.12))])
meta.setdefault('variants', [])

if 'bg' in PARTS:
    farset = [o for o in bpy.data.objects if far(o)]; nearset = [o for o in bpy.data.objects if o.type == 'MESH' and not far(o)]
    for tod in TODS:
        look(tod)
        sc.render.film_transparent = False
        for o in nearset: o.visible_camera = False
        render(os.path.join(OUT, f'{season}_{tod}_far.png'), 12 if QUICK else 40, W // 2, H // 2)      # soft-focus anyway: half size is plenty
        for o in nearset: o.visible_camera = True
        for o in farset: o.visible_camera = False
        sc.render.film_transparent = True
        render(os.path.join(OUT, f'{season}_{tod}_near.png'), 16 if QUICK else 64)
        for o in farset: o.visible_camera = True
        if f'{season}_{tod}' not in meta['variants']: meta['variants'].append(f'{season}_{tod}')
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))

if 'pk' in PARTS:
    # Parker, lit for each time of day: the yard out of sight but still lighting him; a small patch catches his shadow
    for o in bpy.data.objects:
        if o.name in yard_objs and o.type == 'MESH': o.visible_camera = False; o.visible_shadow = False
        # anything small lying near his spot (the paw-print trail) would still darken the shadow catcher: take it out completely
        if o.name in yard_objs and o.type == 'MESH' and not o.name.startswith('ground') and (o.matrix_world.translation.xy - SPOT.xy).length < 2.0: o.hide_render = True
    c = prim('cyl', 'catcher', None, (SPOT.x, SPOT.y, 0.001), (1.6, 1.6, 0.001), vertices=48); c.is_shadow_catcher = True
    sc.render.film_transparent = True; bpy.context.view_layer.update()
    def border(lo, hi):
        xs, ys = [], []
        for x in (lo.x, hi.x):
            for y in (lo.y, hi.y):
                for z in (lo.z, hi.z):
                    v = world_to_camera_view(sc, cam, Vector((x, y, z))); xs.append(v.x); ys.append(v.y)
        b = (min(xs), max(xs), min(ys), max(ys))
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b
        return [math.floor(b[0] * W), H - math.ceil(b[3] * H)]
    HEAD = {'side': -122, 'q': -150, 'front': -168, 'sit': -138, 'toward': -178, 'away': 2, 'play': -120}
    Q, PI = math.pi / 2, math.pi
    def cyc(name, n, **kw):          # n frames of a pose; callables get the frame number
        return [(f'{name}{i}' if n > 1 else name, {k: (v(i) if callable(v) else v) for k, v in kw.items()}) for i in range(n)]
    walk = lambda h: dict(walk=1, phase=lambda i: i * PI / 4, wag=lambda i: i * Q, heading=h)
    sets = [('open', 'smile', cyc('walk', 8, **walk(HEAD['side'])) + cyc('walkf', 8, **walk(HEAD['toward'])) + cyc('walkb', 8, **walk(HEAD['away'])) +
                              cyc('look', 2, heading=HEAD['q'], yaw=lambda i: 0.6 if i == 0 else -0.5, pitch=-0.15) +
                              cyc('sniff', 2, heading=-128, pitch=lambda i: 0.7 - 0.1 * i, drop=lambda i: 0.05 - 0.02 * i, lean=0.03) +
                              cyc('bat', 2, heading=-128, paw=lambda i: 1.3 if i == 0 else 0.35, pitch=0.35, lean=-0.03)),
            ('open', 'open', cyc('idle', 4, wag=lambda i: i * Q, heading=HEAD['q'], yaw=-0.25) + cyc('sit', 2, sit=1, wag=lambda i: Q + i * PI, heading=HEAD['sit']) +
                             cyc('turn', 1, heading=-176, wag=Q) + cyc('lie', 2, lie=1, drop=0.06, pitch=-0.05, wag=lambda i: Q + i * PI, heading=HEAD['q'], yaw=-0.2) +
                             cyc('bow', 2, bow=1, pitch=-0.35, wag=lambda i: Q + i * PI, heading=-118)),
            ('sleep', 'open', cyc('blink', 1, heading=HEAD['q'], yaw=-0.25) + cyc('sitblink', 1, sit=1, heading=HEAD['sit'])),
            ('happy', 'open', cyc('happy', 2, wag=lambda i: Q + i * PI, heading=HEAD['front'], yaw=-0.1, ears=0.25) +
                              cyc('sithappy', 2, sit=1, wag=lambda i: Q + i * PI, heading=HEAD['sit'], ears=0.2) +
                              cyc('belly', 2, lie=0.2, roll=-1.85, legup=lambda i: 1.0 if i == 0 else 0.75, spread=0.6, tilt=0.9, yaw=-0.6, wag=lambda i: Q + i * PI, heading=-140)),
            ('sleep', 'smile', cyc('sleep', 2, lie=1, drop=lambda i: 0.24 - 0.02 * i, pitch=0.3, heading=HEAD['q'], yaw=0.25) +
                               cyc('sitcontent', 1, sit=1, tilt=0.12, heading=HEAD['sit']) + cyc('stretch', 1, hindback=1.5, lean=0.08, pitch=-0.25, bow=0.15, heading=-108)),
            ('sleepy', 'smile', cyc('sitsleepy', 1, sit=1, pitch=0.14, heading=HEAD['sit'])),
            ('sleepy', 'open', cyc('flat', 2, lie=1, splay=1, drop=lambda i: 0.24 - 0.015 * i, pitch=0.3, heading=HEAD['q'])),
            ('sleep', 'yawn', cyc('yawn', 1, sit=1, pitch=-0.25, heading=-150)),
            ('squint', 'open', cyc('shake', 2, twist=lambda i: 0.35 if i == 0 else -0.35, tilt=lambda i: 0.3 if i == 0 else -0.3, ears=0.45, heading=HEAD['front'])),
            ('squint', 'smile', cyc('tug', 2, lean=lambda i: -0.08 + 0.03 * i, bow=0.45, pitch=0.2, tilt=lambda i: 0.12 if i == 0 else -0.12, heading=-108)),
            ('happy', 'smile', cyc('nosepush', 2, pitch=lambda i: 0.72 - 0.1 * i, lean=lambda i: 0.06 + 0.03 * i, drop=0.04, wag=lambda i: Q + i * PI, heading=-122))]
    meta['pk'] = {'frames': {}}
    for tod in TODS:
        look(tod); d = os.path.join(OUT, 'pk_' + tod); os.makedirs(d, exist_ok=True)
        meta['pk']['crop'] = border(SPOT + Vector((-0.95, -0.75, 0)), SPOT + Vector((0.95, 0.75, 1.35)))
        for face, mouth, frames in sets:
            if QUICK and face != 'open': continue
            for o in list(bpy.data.objects):
                if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
            P = parker.build(face, mouth, tex_dir=TEX)
            for name, kw in frames:
                if QUICK and name not in ('walk0', 'idle0', 'walkf0', 'belly0'): continue
                kw = dict(kw); kw['heading'] = math.radians(kw['heading']); parker.pose(P, x=SPOT.x, y=SPOT.y, **kw)
                render(os.path.join(d, f'pk_{name}.png'), 8 if QUICK else 64); meta['pk']['frames'][name] = 1
                nose, head = bpy.data.objects['pk_nose'].matrix_world.translation, P['head'].matrix_world.translation
                meta['pk'].setdefault('anchors', {})[name] = {'mouth': px(nose - Vector((0, 0, 0.07))), 'head': px(head + Vector((0, 0, 0.36)))}
        for o in list(bpy.data.objects):
            if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
        meta['dandy'] = {'crop': border(SPOT + Vector((-0.3, -0.3, 0)), SPOT + Vector((0.3, 0.3, 0.55)))}
        yard.dandelion(M, SPOT); render(os.path.join(d, 'dandy.png'), 8 if QUICK else 48)
        for o in list(bpy.data.objects):
            if o.name.startswith('dd_'): bpy.data.objects.remove(o, do_unlink=True)
        meta.setdefault('pk_tods', [])
        if tod not in meta['pk_tods']: meta['pk_tods'].append(tod)
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))
print('done')
