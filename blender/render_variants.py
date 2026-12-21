# Render the yard for several seasons and times of day (each in two layers: far + near), and Parker's frames lit for
# each time of day. Rain needs no render of its own: the page lays rain over the spring yard.
# usage: python render_variants.py OUT_DIR [quick] [seasons=winter] [tods=morning,day,dusk,night] [parts=bg,pk]   (one season per run)
#   Parker's frames: parts=pk house=0 (no house in the scene: its window lights would throw his shadow forward)
#   OUT/{season}_{tod}_far.png, OUT/{season}_{tod}_near.png, OUT/pk_{tod}/pk_*.png + dandy.png, OUT/meta.json
import sys, os, math, json, time, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from lib import *
import yard, parker, outfits

OUT = sys.argv[1]; ARGS = dict(a.split('=') for a in sys.argv[2:] if '=' in a); QUICK = 'quick' in sys.argv[2:]
LAYER = ARGS.get('layer') == '1' and bool(ARGS.get('fit') or ARGS.get('fits'))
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


def border(lo, hi):
    """render only the part of the picture this box covers; returns its top-left corner in the full picture"""
    xs, ys = [], []
    for x in (lo.x, hi.x):
        for y in (lo.y, hi.y):
            for z in (lo.z, hi.z):
                v = world_to_camera_view(sc, cam, Vector((x, y, z))); xs.append(v.x); ys.append(v.y)
    b = (max(0.0, min(xs)), min(1.0, max(xs)), max(0.0, min(ys)), min(1.0, max(ys)))
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b
    return [math.floor(b[0] * W), H - math.ceil(b[3] * H)]
meta = json.load(open(os.path.join(OUT, 'meta.json'))) if os.path.exists(os.path.join(OUT, 'meta.json')) else {}
season = SEASONS[0]                    # one season per run (each builds its own yard)
M = yard.build_yard(int(ARGS.get('house', 3))); yard.apply_season(M, season)       # house=0: the yard without one (it's its own layer)
yard_objs = set(o.name for o in bpy.data.objects)
bpy.context.view_layer.update()
sc.render.resolution_x, sc.render.resolution_y = W, H
meta.update(size=[W, H], spot=px(SPOT), cam={'y': cam.location.y, 'z': cam.location.z, 'pitch': 0.5, 'f': H * cam.data.lens / cam.data.sensor_height},
            glows=[px(p) + [r] for p, r in (((2.66, -1.3, 1.68), 18), ((-5.6, -0.4, 2.12), 34))])         # the mailbox star, the lamp post (each house has its own)
meta.setdefault('variants', [])

if 'bg' in PARTS:
    # far: the trees and ground beyond the fence on a see-through sky (the sky, sun / moon and clouds are parts=sky: the page puts them
    # together, moves them and greys them for the weather); near: the yard. layers=far re-renders only the far one.
    LAYERS = ARGS.get('layers', 'far,near').split(',')
    for o in bpy.data.objects:
        if o.name.startswith('cloud'): o.hide_render = True
    farset = [o for o in bpy.data.objects if far(o)]; nearset = [o for o in bpy.data.objects if o.type == 'MESH' and not far(o)]
    for tod in TODS:
        look(tod)
        sc.render.film_transparent = True
        if 'far' in LAYERS:
            for o in nearset: o.visible_camera = False
            render(os.path.join(OUT, f'{season}_{tod}_far.png'), 12 if QUICK else 40, W // 2, H // 2)      # soft-focus anyway: half size is plenty
            for o in nearset: o.visible_camera = True
        if 'near' in LAYERS:
            for o in farset: o.visible_camera = False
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
            ('flat', 'smile', cyc('stiff', 1, ears=0.5, pitch=0.12, drop=0.03, splay=0.12, heading=HEAD['q'], yaw=-0.2)),     # frozen stiff in new clothes
            # at the window in his room, from behind: up on his hind legs, front paws on the wall, looking up and out (the tail
            # swinging, or the head turned to follow something). User's choice, 2026-12-06 (the sill is too high to reach in 3D)
            ('open', 'open', [(n, dict(rear=1, reach=1.0, pitch=-0.35, heading=HEAD['away'], **kw)) for n, kw in
                              (('sill0', dict(wag=-Q)), ('sill1', dict(wag=Q)), ('sillL', dict(yaw=0.5)), ('sillR', dict(yaw=-0.5)))]),
            ('squint', 'open', cyc('shake', 2, twist=lambda i: 0.35 if i == 0 else -0.35, tilt=lambda i: 0.3 if i == 0 else -0.3, ears=0.45, heading=HEAD['front'])),
            ('squint', 'smile', cyc('tug', 2, lean=lambda i: -0.08 + 0.03 * i, bow=0.45, pitch=0.2, tilt=lambda i: 0.12 if i == 0 else -0.12, heading=-108)),
            # idle batch two (user, 2026-12-08): lying on his side, easy and content (not belly-up like a belly rub), breathing,
            # now and then a dreaming twitch; first his chin on his front paws; scratching his head with a front paw; digging a little with his front paws, nose down, from the side
            ('sleep', 'smile', cyc('side', 2, lie=0.3, roll=-1.45, loose=1, legup=lambda i: 0.2 + 0.05 * i, tilt=1.4, yaw=-0.1, drop=lambda i: 0.3 - 0.01 * i, pitch=0.25, wag=lambda i: Q + i * 0.5, heading=-105) +
                               cyc('sidetwitch', 1, lie=0.3, roll=-1.45, loose=1, legup=0.3, paw=0.5, tilt=1.4, yaw=-0.1, drop=0.3, pitch=0.25, wag=Q, heading=-105)),
            ('squint', 'open', cyc('scratch', 2, sit=1, paw=lambda i: 2.3 if i == 0 else 2.0, tilt=lambda i: 0.35 if i == 0 else 0.42, pitch=0.25, heading=-150)),     # (rubbing his head with a front paw: user, 2026-12-08)
            ('sleep', 'smile', cyc('chin', 2, lie=1, forward=1, spread=0.35, drop=lambda i: 0.14 - 0.01 * i, pitch=0.28, wag=lambda i: Q + i * 0.4, heading=-140)),     # (his chin on his front paws, before he rolls onto his side)
            ('sleep', 'smile', cyc('upside', 2, lie=0.2, roll=-1.85, legup=lambda i: 0.6 - 0.05 * i, spread=0.5, tilt=0.5, yaw=-0.5, drop=0.12, pitch=0.1, wag=lambda i: Q + i * 0.4, heading=-140)),     # (last: belly up, fast asleep, his head on its side on the ground)
            ('open', 'smile', cyc('dig', 2, bow=0.9, pitch=0.85, lean=0.05, paw=lambda i: 1.3 if i == 0 else -0.2, pawL=lambda i: -0.2 if i == 0 else 1.3, wag=lambda i: Q + i * PI, heading=-100)),
            ('happy', 'smile', cyc('nosepush', 2, pitch=lambda i: 0.72 - 0.1 * i, lean=lambda i: 0.06 + 0.03 * i, drop=0.04, wag=lambda i: Q + i * PI, heading=-122))]
    meta['pk'] = {'frames': {}}
    for tod in TODS:
        look(tod); d = os.path.join(OUT, 'pk_' + tod); os.makedirs(d, exist_ok=True)
        if tod == 'night':      # the moon from a little to the side, so his shadow sits under him (from straight ahead it hid behind him)
            so.rotation_euler = Vector((0.35, 0.6, -0.72)).to_track_quat('-Z', 'Y').to_euler()
        # a warm glow on his back from the lit windows behind him, at dusk and at night: a light that throws no shadow
        # (the house's own lights would throw his shadow forward, and each house has its windows somewhere else)
        rim = bpy.data.objects.get('rimL')
        if not rim:
            rl = bpy.data.lights.new('rimL', 'POINT'); rl.color = lin('#ffc47a')[:3]; rl.shadow_soft_size = 0.8; rl.use_shadow = False
            rim = bpy.data.objects.new('rimL', rl); link(rim); rim.location = SPOT + Vector((-0.6, 3.2, 1.5))
        rim.data.energy = {'dusk': 90, 'night': 130}.get(tod, 0)
        meta['pk']['crop'] = border(SPOT + Vector((-0.95, -0.75, 0)), SPOT + Vector((0.95, 0.75, 1.35)))
        for FIT in (ARGS['fits'].split(',') if ARGS.get('fits') else [ARGS.get('fit')]):     # fits=a,b: whole frames in each outfit, OUT/fit_a/pk_{tod}/
            dd = os.path.join(OUT, 'fit_' + FIT, 'pk_' + tod) if ARGS.get('fits') else d; os.makedirs(dd, exist_ok=True)
            for face, mouth, frames in sets:
                if QUICK and face != 'open': continue
                if ARGS.get('frames') and not any(n in ARGS['frames'].split(',') for n, _ in frames): continue
                for o in list(bpy.data.objects):
                    if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
                P = parker.build(face, mouth, tex_dir=TEX); outfits.dress(P, FIT, TEX)        # fit=happi: in one of his outfits
                for name, kw in frames:
                    if QUICK and name not in ('walk0', 'idle0', 'walkf0', 'belly0'): continue
                    if ARGS.get('frames') and name not in ARGS['frames'].split(','): continue          # frames=sit0,lie0: only these
                    kw = dict(kw); kw['heading'] = math.radians(kw['heading']); parker.pose(P, x=SPOT.x, y=SPOT.y, **kw)
                    if LAYER:                    # layer=1 fit=…: only the clothes (and the harness over them), cut where his body hides them
                        for o in bpy.data.objects:
                            if o.name.startswith('pk_') and o.type == 'MESH': o.is_holdout = not outfits.on_top(o.name, FIT)
                        bpy.data.objects['catcher'].hide_render = True
                        fd = os.path.join(d, 'fit_' + FIT); os.makedirs(fd, exist_ok=True)
                        render(os.path.join(fd, f'{name}.png'), 8 if QUICK else 32); meta.setdefault('fits', {}).setdefault(FIT, {})[name] = 1
                        continue
                    render(os.path.join(dd, f'pk_{name}.png'), 8 if QUICK else 64); meta['pk']['frames'][name] = 1
                    nose, head = bpy.data.objects['pk_nose'].matrix_world.translation, P['head'].matrix_world.translation
                    meta['pk'].setdefault('anchors', {})[name] = {'mouth': px(nose - Vector((0, 0, 0.07))), 'head': px(head + Vector((0, 0, 0.36)))}
        for o in list(bpy.data.objects):
            if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
        meta['dandy'] = {'crop': border(SPOT + Vector((-0.3, -0.3, 0)), SPOT + Vector((0.3, 0.3, 0.55)))}
        if not LAYER: yard.dandelion(M, SPOT); render(os.path.join(d, 'dandy.png'), 8 if QUICK else 48)
        for o in list(bpy.data.objects):
            if o.name.startswith('dd_'): bpy.data.objects.remove(o, do_unlink=True)
        meta.setdefault('pk_tods', [])
        if tod not in meta['pk_tods']: meta['pk_tods'].append(tod)
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))
if 'house' in PARTS:
    # the house as a layer of its own: only the house shows; everything else in the yard cuts it where it stands in front
    # (holdout) but neither shades it nor darkens the snow, and the snow catches only the house's own shadow
    LV = int(ARGS.get('house', 3)); HO = bpy.data.objects['house']; hset = set([HO] + list(HO.children_recursive))
    for o in bpy.data.objects:
        if o.type != 'MESH' or o in hset: continue
        if o.name.startswith('ground'): o.is_shadow_catcher = True
        else: o.is_holdout = True; o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    sc.render.film_transparent = True; bpy.context.view_layer.update()
    mk = lambda n: bpy.data.objects[n].matrix_world.translation.copy()
    pts = [o.matrix_world @ Vector(c) for o in hset if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
    lo = Vector((min(p.x for p in pts) - 1.4, min(p.y for p in pts) - 1.6, 0)); hi = Vector((max(p.x for p in pts) + 1.6, max(p.y for p in pts), max(p.z for p in pts) + 0.05))   # room round it for its shadow (faded out at the edges)
    hb = [px(Vector((min(p.x for p in pts), min(p.y for p in pts), 0))), px(Vector((max(p.x for p in pts), min(p.y for p in pts), max(p.z for p in pts))))]
    glass = [o for o in hset if o.type == 'MESH' and o.name.split('.')[0] in ('w_glass', 'd_glass', 'l_glass')]
    hm = meta.setdefault('houses', {}).setdefault(str(LV), {})
    hm.update(door=px(mk('mk_door')), peekAt=px(mk('mk_peek')), ridge=[px(mk('mk_ridgeA')), px(mk('mk_ridgeB'))], box=[hb[0][0], hb[1][1], hb[1][0], hb[0][1]],
              glows=[px(o.matrix_world.translation) + [{'w_glass': 42, 'd_glass': 20, 'l_glass': 26}[o.name.split('.')[0]]] for o in glass])
    door_bits = [o for o in hset if o.name.split('.')[0] in ('d_door', 'd_ring', 'd_glass', 'd_knob')]
    dark = [o for o in hset if o.name.split('.')[0] == 'd_dark']
    for tod in TODS:
        look(tod)
        hm['crop'] = border(lo, hi)
        render(os.path.join(OUT, f'house{LV}_{season}_{tod}.png'), 16 if QUICK else 64)
        if season == SEASONS[0] and ARGS.get('peek', '1') == '1':
            # Parker lying just inside the doorway, his head out: only he and the dark doorway show (the house cuts him)
            d = os.path.join(OUT, f'peek{LV}_{tod}'); os.makedirs(d, exist_ok=True)
            for o in door_bits: o.hide_render = True
            for o in dark: o.hide_render = False
            hold = [o for o in hset if o.type == 'MESH' and o not in dark and not o.name.startswith('h_in')]
            for o in hold: o.is_holdout = True
            grounds = [o for o in bpy.data.objects if o.name.startswith('ground')]
            for o in grounds: o.is_shadow_catcher = False; o.is_holdout = True          # (the house layer already has the house's shadow)
            pk_at = mk('mk_peek')
            hm['peekCrop'] = border(pk_at + Vector((-0.75, -1.1, -pk_at.z)), pk_at + Vector((0.75, 0.2, 1.45)))
            for face in ('sleep', 'open'):
                for o in list(bpy.data.objects):
                    if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
                P = parker.build(face, 'smile', tex_dir=TEX)
                parker.pose(P, lie=1, drop=0.06 if face == 'open' else 0.2, pitch=-0.05 if face == 'open' else 0.25, heading=math.radians(-178), x=pk_at.x, y=pk_at.y, hop=pk_at.z)
                render(os.path.join(d, f'peek_{face}.png'), 8 if QUICK else 64)
            for o in list(bpy.data.objects):
                if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
            for o in hold: o.is_holdout = False
            for o in grounds: o.is_holdout = False; o.is_shadow_catcher = True
            for o in door_bits: o.hide_render = False
            for o in dark: o.hide_render = True
        hm.setdefault('looks', [])
        if f'{season}_{tod}' not in hm['looks']: hm['looks'].append(f'{season}_{tod}')
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))

if 'deco' in PARTS:
    # festival decorations on the house (blender/festive.py house_deco: the Christmas wreath, the Spring Festival couplets,
    # 福 and lanterns), on their own over the house's picture: the same crop as the house layer for this season, everything
    # else (the house too) cuts them where it stands in front. deco=xmas,cny
    import festive
    LV = int(ARGS.get('house', 3)); HO = bpy.data.objects['house']; hset = set([HO] + list(HO.children_recursive))
    pts = [o.matrix_world @ Vector(c) for o in hset if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
    lo = Vector((min(p.x for p in pts) - 1.4, min(p.y for p in pts) - 1.6, 0)); hi = Vector((max(p.x for p in pts) + 1.6, max(p.y for p in pts), max(p.z for p in pts) + 0.05))
    for o in bpy.data.objects:
        if o.type == 'MESH': o.is_holdout = True
    sc.render.film_transparent = True
    hm = meta.setdefault('houses', {}).setdefault(str(LV), {})
    for kind in ARGS.get('deco', 'xmas,cny').split(','):
        made = festive.house_deco(kind, LV, HO, TEX); bpy.context.view_layer.update()
        for o in made:
            if o.type == 'MESH': o.is_holdout = False
        lm = bpy.data.materials.get('fd_lanternM')
        for tod in TODS:
            look(tod)
            glow_k = {'morning': 0.0, 'day': 0.0, 'dusk': 1.2, 'night': 2.2}[tod]        # the lanterns light up at dusk
            if lm: b = lm.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = lin('#ff5a3a'); b.inputs['Emission Strength'].default_value = glow_k
            for o in made:
                if o.type == 'LIGHT': o.data.energy = glow_k * 12
            hm.setdefault('deco', {})[kind] = border(lo, hi)
            render(os.path.join(OUT, f'deco_{kind}{LV}_{season}_{tod}.png'), 16 if QUICK else 64)
        for o in made: bpy.data.objects.remove(o, do_unlink=True)
        sc.render.use_border = False
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))

if 'props' in PARTS:
    # the yard's things (blender/props.py), each on its own at Parker's spot, lit for each time of day; like his frames
    import props, visitors, festive, bits, icons, surprise, warmth
    # only the snow and the light are needed: the rest of the yard is taken away (getting thousands of tiles and tufts ready
    # for every little render took far longer than the render itself)
    for o in list(bpy.data.objects):
        if o.name in yard_objs and o.type == 'MESH':
            if o.name.startswith('ground'): o.visible_camera = False; o.visible_shadow = False
            else: bpy.data.objects.remove(o, do_unlink=True)
    if not bpy.data.objects.get('catcher'):
        c = prim('cyl', 'catcher', None, (SPOT.x, SPOT.y, 0.001), (1.6, 1.6, 0.001), vertices=48); c.is_shadow_catcher = True
    sc.render.film_transparent = True
    CAT = props.catalog(); CAT.update(visitors.catalog()); CAT.update(festive.catalog()); CAT.update(bits.catalog()); CAT.update(icons.catalog()); CAT.update(surprise.catalog()); CAT.update(warmth.catalog()); only = ARGS.get('frames', '').split(',') if ARGS.get('frames') else None
    meta.setdefault('props', {})
    for tod in TODS:
        look(tod); d = os.path.join(OUT, 'pk_' + tod); os.makedirs(d, exist_ok=True)
        if tod == 'night': so.rotation_euler = Vector((0.35, 0.6, -0.72)).to_track_quat('-Z', 'Y').to_euler()
        for name, (build, half, tall, k) in CAT.items():
            if only and name not in only: continue
            props.clear(); G = build(SPOT.copy()); G.scale = (k, k, k)
            bpy.data.objects['catcher'].hide_render = props.shadowless(name) or visitors.shadowless(name) or festive.shadowless(name) or (name in bits.catalog() and bits.shadowless(name)) or name.startswith('ic_') or name in surprise.catalog() or (name in warmth.catalog() and warmth.shadowless(name))      # (floating, flying, held: no shadow on the snow)
            bpy.context.view_layer.update()
            meta['props'][name] = border(SPOT + Vector((-half, -half, 0)), SPOT + Vector((half, half, tall)))
            render(os.path.join(d, f'pp_{name}.png'), 8 if QUICK else 48)
        props.clear()
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))

if 'sky' in PARTS:
    # the sky on its own (a small picture: it's only a gradient), and the things in it, each cut out: a few felt clouds, the felt sun
    # (morning, day, dusk), the moon and a little star (night). The page places them: the sun and moon by the real time, the clouds drifting.
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE'): o.hide_render = True
    import sky
    meta['sky'] = {'clouds': [], 'sun': {}, 'moon': {}, 'star': {}}
    for tod in TODS:
        look(tod)
        sc.render.film_transparent = False; sc.render.use_border = False
        render(os.path.join(OUT, f'sky_{tod}.png'), 4, W // 8, H // 8)
        sc.render.film_transparent = True
        things = [(f'cloud{i}', lambda i=i: sky.cloud(i)) for i in range(sky.N_CLOUDS)] + ([('moon', sky.moon), ('star', sky.star)] if tod == 'night' else [('sun', lambda: sky.sun(tod))])
        for name, make in things:
            G, lo, hi = make(); bpy.context.view_layer.update()
            crop = border(lo, hi); render(os.path.join(OUT, f'{name}_{tod}.png'), 8 if QUICK else 32)
            at = px(sky.AT)
            if name.startswith('cloud'):
                i = int(name[5:]); meta['sky']['clouds'] += [None] * (i + 1 - len(meta['sky']['clouds'])); meta['sky']['clouds'][i] = [round(at[0] - crop[0]), round(at[1] - crop[1])]
            else: meta['sky'][name][tod] = [round(at[0] - crop[0]), round(at[1] - crop[1])]
            sky.clear()
        sc.render.use_border = False
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))

if 'perch' in PARTS:
    # where the sparrow stands on the roof: straight down onto the ridge (or the snow on it in winter) at points along it,
    # no render. meta.houses[LV].perch[season] = [[x, y] ...] from one end of the ridge to the other. Only the houses' own
    # pictures are spring and winter (summer and autumn use spring's), so: seasons=spring and seasons=winter
    LV = int(ARGS.get('house', 3)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    a, b = (bpy.data.objects[n].matrix_world.translation.copy() for n in ('mk_ridgeA', 'mk_ridgeB'))
    line = []
    for k in range(11):
        p = a.lerp(b, k / 10); o = Vector((p.x, p.y, p.z + 3))
        while True:
            hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o, Vector((0, 0, -1)))
            if not hit: break
            src = bpy.data.objects.get(ob.name)
            if src and (src.hide_render or not src.visible_camera): o = loc - Vector((0, 0, 0.001)); continue
            break
        if hit and 'chim' not in ob.name: line.append([round(v, 1) for v in px(loc)])          # (not on the chimney)
    hm = meta.setdefault('houses', {}).setdefault(str(LV), {}); hm.setdefault('perch', {})[season] = line
    # and where this season's picture of the house sits: the snow makes the winter one taller, so its corner is higher up
    # (parts=house keeps only the last season's crop)
    HO = bpy.data.objects['house']; hset = set([HO] + list(HO.children_recursive))
    pts = [o.matrix_world @ Vector(c) for o in hset if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
    lo = Vector((min(p.x for p in pts) - 1.4, min(p.y for p in pts) - 1.6, 0)); hi = Vector((max(p.x for p in pts) + 1.6, max(p.y for p in pts), max(p.z for p in pts) + 0.05))
    hm.setdefault('crops', {})[season] = border(lo, hi); sc.render.use_border = False
    print('perch', LV, season, len(line), line[0], line[-1], hm['crops'][season], flush=True)
    json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))

if 'puff' in PARTS:
    # soft puffs of dust for the house going up, lit for each time of day
    for o in bpy.data.objects:
        if o.type == 'MESH': o.visible_camera = False
    sc.render.film_transparent = True
    meta['puff'] = {'n': 3}
    for tod in TODS:
        look(tod); d = os.path.join(OUT, 'pk_' + tod); os.makedirs(d, exist_ok=True)
        for i in range(3):
            for o in list(bpy.data.objects):
                if o.name.startswith('dp_'): bpy.data.objects.remove(o, do_unlink=True)
            yard.dust_puff(M, SPOT + Vector((0, 0, 0.6)), i)
            meta['puff']['crop'] = border(SPOT + Vector((-0.8, -0.8, 0.0)), SPOT + Vector((0.8, 0.8, 1.3)))
            render(os.path.join(d, f'puff{i}.png'), 8 if QUICK else 48)
        json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))
print('done')
