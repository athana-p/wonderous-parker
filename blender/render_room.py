# Render his room (blender/room.py) in layers for the page, or a sample with Parker sitting in it for scale.
# usage: python render_room.py OUT lv=3 [tods=day,night] [parts=sample] [walls=cream,stripe] [floors=honey] [px=1.95] [quick]
#   parts=sample: the whole room in one picture with Parker in the middle row (to look at)
import sys, os, math, json, time, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from lib import *
import room, parker

OUT = sys.argv[1]; ARGS = dict(a.split('=') for a in sys.argv[2:] if '=' in a); QUICK = 'quick' in sys.argv[2:]
LV = int(ARGS.get('lv', 3)); TODS = ARGS.get('tods', 'morning,day,dusk,night').split(','); PARTS = ARGS.get('parts', 'sample').split(',')
room.set_level(LV)                                   # (its floor's depth: the big house's is deeper)
PX = float(ARGS.get('px', 1.0 if QUICK else 1.95))
TEX = os.environ.get('TEX_DIR') or tempfile.mkdtemp(); os.makedirs(OUT, exist_ok=True)
# the light in the room at each time of day: the sky outside (seen through the open front: soft fill), the sun through the
# windows (colour, strength, the way it shines), a soft fill from the front, the hanging lamp, exposure
LOOK = {
    'morning': dict(sky='#f3dccb', sky_k=0.9, sun=('#ffd9a8', 2.6, (0.55, -0.45, -0.7)), fill=('#fff0e0', 160), lamp=0, exp=-0.35),
    'day': dict(sky='#dbe9f2', sky_k=1.0, sun=('#fff4e0', 3.0, (0.35, -0.5, -0.8)), fill=('#fff8ee', 180), lamp=0, exp=-0.4),
    'dusk': dict(sky='#e9c3b8', sky_k=0.6, sun=('#ffb27a', 2.2, (-0.6, -0.4, -0.45)), fill=('#ffd9b8', 90), lamp=90, exp=-0.3),
    'night': dict(sky='#3a4378', sky_k=0.4, sun=('#a9b8ff', 0.5, (-0.3, -0.5, -0.8)), fill=('#a9b0d8', 45), lamp=230, exp=-0.05),
}
reset(); sc = scene()
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.cycles.max_bounces = 6
sc.render.image_settings.file_format = 'PNG'
wo = bpy.data.worlds.new('sky'); sc.world = wo; wo.use_nodes = True; bgn = wo.node_tree.nodes['Background']
sun = bpy.data.lights.new('sun', 'SUN'); sun.angle = math.radians(10); so = bpy.data.objects.new('sun', sun); link(so)
fl = bpy.data.lights.new('fill', 'AREA'); fl.shape = 'RECTANGLE'; fl.size = 8; fl.size_y = 3; fo = bpy.data.objects.new('fill', fl); link(fo)
fo.location = (0, -7, 4.5); fo.rotation_euler = Vector((0, 7, -4.2)).to_track_quat('-Z', 'Y').to_euler()

R = room.build(LV, TEX, ARGS.get('wall'), ARGS.get('floor'))
for o in bpy.data.objects:                 # the hanging lamp's bulb and shade show no reflection in the floor (the big house's deeper floor caught it: a pale blob)
    if o.name.split('.')[0] in ('rm_bulb', 'rm_shade', 'roomLamp'): o.visible_glossy = False
cam, (x0, top, W, H) = room.camera(sc, room.ROOMS[LV]['w'], PX)
MP = os.path.join(OUT, f'room{LV}_meta.json')
meta = json.load(open(MP)) if os.path.exists(MP) else {}                      # (a later run adds to it: furn, then layers)
meta.update({'px': PX, 'x0': x0, 'top': top, 'size': [W, H], 'KB': room.KB, 'rows': [room.row_k(o) for o in room.ROWS]})


def look(tod):
    L = LOOK[tod]
    bgn.inputs['Color'].default_value = lin(L['sky']); bgn.inputs['Strength'].default_value = L['sky_k']
    sun.color = lin(L['sun'][0])[:3]; sun.energy = L['sun'][1]; so.rotation_euler = Vector(L['sun'][2]).to_track_quat('-Z', 'Y').to_euler()
    fl.color = lin(L['fill'][0])[:3]; fl.energy = L['fill'][1]
    R['lights']['lamp'].data.energy = L['lamp']
    R['lights']['bulb'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8.0 if L['lamp'] else 0.0
    for m in bpy.data.materials:                     # the standing lamp: its bulb and shade glow at dusk and night, and it lights the room a little
        if m.name in ('fm_lampBulb', 'fm_lampShade'):
            b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = lin('#ffe2a8'); b.inputs['Emission Strength'].default_value = (6.0 if m.name == 'fm_lampBulb' else 0.8) * (L['lamp'] > 0)
    for o in bpy.data.objects:
        if o.name.startswith('fp_lampLight'): o.data.energy = L['lamp'] * 0.35
    sc.view_settings.exposure = L['exp']


def render(path, samples):
    sc.cycles.samples = samples; sc.render.filepath = path; t = time.time()
    bpy.ops.render.render(write_still=True); print('rendered', os.path.basename(path), round(time.time() - t, 1), 's', flush=True)


WALL_FACE = {'logs': -0.075}


def floor_at(x, row):
    """a point on the floor: room x (scene units) in floor row 0 / 1 / 2"""
    w = room.ROOMS[LV]['w']; off = room.ROWS[row]; return Vector(((x - w / 2) / room.row_k(off), room.row_y(off), 0))


def wall_at(x, yc):
    """a point on the back wall: room x, yc below the ceiling (as js/decor.js)"""
    w = room.ROOMS[LV]['w']; return Vector(((x - w / 2) / room.KB, WALL_FACE.get(ARGS.get('wall') or room.ROOMS[LV]['wall'], -0.035), (300 - yc) / room.KB))


# a furnished room to look at: the house's own arrangement (js/decor.js DECOR_DEFAULT) and some of the shop's things
SAMPLE = {
    3: [('bed', 540, 1), ('shelfL', 100, 'w62'), ('shelfL', 268, 'w62'), ('shelfL', 436, 'w62'), ('shelfS', 572, 'w62'), ('shelfS', 572, 'w150'), ('shelfL', 250, 'w240'),
        ('wardrobe', 410, 0), ('bookcase', 175, 0), ('plant', 345, 0), ('floorlamp', 610, 0), ('rug', 300, 2), ('lowtable', 310, 1), ('catbed', 215, 2),
        ('sqnest', 470, 2), ('cushion', 128, 2), ('clock', 160, 'w118'), ('tapestry', 515, 'w118'), ('frame', 348, 'w150'), ('book', 92, 's62')],
    2: [('bed', 300, 1), ('shelfL', 100, 'w64'), ('shelfL', 280, 'w64'), ('shelfS', 300, 'w150'), ('shelfS', 300, 'w232'), ('shelfS', 170, 'w232'),
        ('wardrobe', 365, 0), ('catbed', 150, 2), ('sqnest', 250, 2), ('plant', 290, 0), ('clock', 300, 'w100'), ('book', 92, 's64')],
}
if 'sample' in PARTS:
    import furniture
    w = room.ROOMS[LV]['w']
    if ARGS.get('furn', '1') == '1':
        for name, x, where in SAMPLE[LV]:
            build, kind, _ = furniture.CATALOG[name]
            if isinstance(where, int): at = floor_at(x, where)
            else:
                at = wall_at(x, int(where[1:]))
                if where[0] == 's': at = at + Vector((0, -0.1, 0))          # standing on the shelf's top
            G = build(at)
            if isinstance(where, int) and kind != 'flat':                    # the further rows a little smaller, as on screen: no — the camera does that
                pass
    for spec in [q for q in ARGS.get('add', '').split(',') if q]:          # add=name@x@where,… : more things to look at (where: a row, or w/s + height)
        name, x, where = spec.split('@'); x = float(x)
        if where[0] in 'ws': at = wall_at(x, int(where[1:])) + (Vector((0, -0.1, 0)) if where[0] == 's' else Vector())
        else: at = floor_at(x, int(where))
        furniture.CATALOG[name][0](at)
    for skip in [q for q in ARGS.get('skip', '').split(',') if q]:
        for o in list(bpy.data.objects):
            if o.name.startswith('fu_' + skip): o.location.z -= 50
    if len(room.ROWS) > 3 and ARGS.get('furn', '1') == '1':                 # a deeper room: a few things in its new front rows too
        for name, x, row in ((('rug', 300, 4), ('lowtable', 300, 4), ('cushion', 440, 4), ('plant', 600, 3)) if LV == 3 else (('rug', 180, 4), ('cushion', 300, 4))):
            furniture.CATALOG[name][0](floor_at(x, row))
    P = parker.build('open', 'open', tex_dir=TEX)
    pp_ = floor_at(w * (0.36 if LV == 3 else 0.55), int(ARGS.get('prow', 1))); kw = dict(sit=1, heading=math.radians(-138))
    if ARGS.get('pose'):                          # trying out a pose at the window: pose=sill_sit | sill_rear (x = the first window, back row)
        win = room.ROOMS[LV]['windows'][0]; pp_ = floor_at(win['x'], 0); kw = dict(heading=math.radians(2))
        kw.update(dict(sit=1, pitch=-0.45) if ARGS['pose'] == 'sill_sit' else dict(rear=1, reach=float(ARGS.get('reach', 1.0)), pitch=-0.35))
    parker.pose(P, x=pp_.x, y=pp_.y, **kw)
    for o in R['door']['open']: o.hide_render = True
    sc.render.film_transparent = False
    for tod in TODS:
        look(tod); render(os.path.join(OUT, f'room{LV}_{tod}_sample.png'), 16 if QUICK else 64)
if 'check' in PARTS:
    # does the picture land where the page puts it? a few points on the back wall and the floor, scene units (y from F1)
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); w = room.ROOMS[LV]['w']
    for name, p_, want in (('wall foot x=14', Vector((room.wx(w, 14), 0, 0)), (14, -room.FRONT)), ('ceiling x=w-14', Vector((room.wx(w, w - 14), 0, room.WALL_H)), (w - 14, -room.FRONT - 292)),
                           ('middle row x=w/2', floor_at(w / 2, 1), (w / 2, 46 - room.FRONT)), ('front edge', Vector((0, -room.FD, 0)), (w / 2, 0))):
        v = world_to_camera_view(sc, cam, p_); got = (v.x * W / PX + x0, (1 - v.y) * H / PX + top)
        print('check', name, 'want', want, 'got', tuple(round(g, 1) for g in got), flush=True)


def crop(xs0, xs1, ys0, ys1):
    """render only a part of the picture, given in scene units (x along the room; y from F1, down is +); returns its top-left in px"""
    w = room.ROOMS[LV]['w']; X0, X1, T, B = -16, w + 16, -(440 + room.FRONT), 118
    u0, u1 = max(0.0, (xs0 - X0) / (X1 - X0)), min(1.0, (xs1 - X0) / (X1 - X0)); v0, v1 = max(0.0, 1 - (ys1 - T) / (B - T)), min(1.0, 1 - (ys0 - T) / (B - T))
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = u0, u1, v0, v1
    return [math.floor(u0 * W), H - math.ceil(v1 * H)]


def only(obs):
    """just these show in the picture; the rest of the room is still there for the light and the shadows"""
    keep = set(o.name for o in obs)
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE'): o.visible_camera = o.name in keep


def mesh_tree(obs):
    out = []
    for o in obs: out.append(o); out += [c for c in o.children_recursive]
    return out


# the walls and floors the page can put on (js/decor.js LOOKS: the house's own, then the shop's), named as the page names them
WALLS = {'base': room.ROOMS[LV]['wall'], 'stripe': 'stripe', 'gingham': 'gingham', 'paw': 'paw', 'daisy': 'daisy', 'starry': 'starry', 'bones': 'bones', 'clouds': 'clouds'}
FLOORS = {'base': room.ROOMS[LV]['floor'], 'herring': 'herring', 'checker': 'checker', 'terra': 'terra', 'oak': 'oak', 'cocoa': 'cocoa', 'hex': 'hex', 'plaid': 'plaid'}
if ARGS.get('walls'): WALLS = {k: v for k, v in WALLS.items() if k == 'base' or k in ARGS['walls'].split(',')}      # walls=daisy,starry: only these (and the house's own)
if ARGS.get('floors'): FLOORS = {k: v for k, v in FLOORS.items() if k == 'base' or k in ARGS['floors'].split(',')}
want = lambda k: k in ARGS.get('layers', 'shell,wall,floor,door').split(',')     # layers=floor: just the floors
if 'layers' in PARTS:
    # the room in layers, each time of day: the shell; each wall; each floor; the door shut and open
    for o in R['door']['open']: o.hide_render = True
    walls = {'base': R['wall']}; floors = {'base': R['floor']}
    for k, st in WALLS.items():
        if k != 'base': walls[k] = room.back_wall(LV, st, R['M'], TEX)
    for k, st in FLOORS.items():
        if k != 'base': floors[k] = [room.make_floor(LV, st, TEX)]
    def show(group, key):
        for k, obs in group.items():
            for o in obs: o.hide_render = k != key
    sc.render.film_transparent = True; w = room.ROOMS[LV]['w']
    m = meta.setdefault('crops', {})
    for tod in TODS:
        look(tod); d = os.path.join(OUT, f'room{LV}_{tod}'); os.makedirs(d, exist_ok=True)
        show(walls, 'base'); show(floors, 'base')
        only(R['shell']); sc.render.use_border = False; m['shell'] = [0, 0]
        if want('shell'): render(os.path.join(d, 'shell.png'), 12 if QUICK else 64)
        for k in (walls if want('wall') else []):
            show(walls, k); only(walls[k]); m['wall'] = crop(0, w, -room.FRONT - 308, -room.FRONT + 6)
            render(os.path.join(d, f'wall_{k}.png'), 12 if QUICK else 64)
        show(walls, 'base')
        for k in (floors if want('floor') else []):
            show(floors, k); only(floors[k]); m['floor'] = crop(-4, w + 4, -room.FRONT - 8, 2)
            render(os.path.join(d, f'floor_{k}.png'), 12 if QUICK else 64)
        show(floors, 'base')
        dd = room.ROOMS[LV]['door']
        for st, obs in ((('door0', R['door']['shut']), ('door1', R['door']['open'])) if want('door') else ()):
            for o in R['door']['shut'] + R['door']['open']: o.hide_render = o not in obs
            only(obs); m['door'] = crop(dd['x'] - dd['w'] / 2 - 14, dd['x'] + dd['w'] / 2 + 14, -room.FRONT - dd['h'] - 12, -room.FRONT + 6)
            render(os.path.join(d, f'{st}.png'), 12 if QUICK else 64)
        for o in R['door']['open']: o.hide_render = True
        for o in R['door']['shut']: o.hide_render = False
        sc.render.use_border = False
        json.dump(meta, open(os.path.join(OUT, f'room{LV}_meta.json'), 'w'))

if 'furn' in PARTS:
    # the furniture, each on its own at one spot, lit like the big house's room: floor things in the middle row in the room's
    # middle, catching their own shadow on the floor; wall things (and the book) on the wall between the windows, their
    # shadow on the wall. The room itself throws no shadow on them (nor the sun through the windows) but its light is there.
    import furniture, souvenirs
    for k, f in souvenirs.CATALOG.items(): furniture.CATALOG['sv_' + k] = (f, 'small', (26, 60, 4))      # his souvenirs: on a shelf, like the book
    for o in R['door']['open']: o.hide_render = True
    w = room.ROOMS[LV]['w']; floor_ob = R['floor'][0]; wall_ob = [o for o in R['wall'] if o.name.startswith(('rw_paper', 'rw_back'))]
    for o in bpy.data.objects:                     # (the room, unseen, would still stand in the way of the sky's light: the floor read that as a grey shadow)
        if o.type in ('MESH', 'CURVE') and o not in (floor_ob, *wall_ob): o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        elif o.type in ('MESH', 'CURVE'): o.visible_shadow = False
    sc.render.film_transparent = True; fm = meta.setdefault('furn', {})
    fl.use_shadow = False          # (the soft front light threw each thing's shadow back across the floor behind it: a dark halo)
    REF_X, REF_ROW, REF_YC = w / 2, 1, 180
    only_ = [n for n in ARGS.get('frames', '').split(',') if n]
    for tod in TODS:
        look(tod); sun.energy = 0; d = os.path.join(OUT, f'room_{tod}'); os.makedirs(d, exist_ok=True)
        for name, (build, kind, (hw, up, dn)) in furniture.CATALOG.items():
            if only_ and name not in only_: continue
            furniture.clear()
            if kind in ('floor', 'flat'): at = floor_at(REF_X, REF_ROW); catch = [floor_ob]; k = room.row_k(room.ROWS[REF_ROW])
            else: at = wall_at(REF_X, REF_YC) + (Vector((0, -0.1, 0)) if kind == 'small' else Vector()); catch = wall_ob; k = room.KB
            G = build(at); bpy.context.view_layer.update()
            obs = mesh_tree(list(furniture.MADE)); only(obs + catch)
            for o in catch: o.is_shadow_catcher = True
            for o in [floor_ob, *wall_ob]: o.hide_render = o not in catch       # (the other one would shade the catcher too)
            for o in obs: o.visible_shadow = True
            # its box on screen: hw either side of it, up above and dn below its point (paper units, scaled like it)
            if kind in ('floor', 'flat'): ax, ay = REF_X, room.ROWS[REF_ROW] - room.FRONT
            else: ax, ay = REF_X, -room.FRONT - (300 - REF_YC)
            
            sk = k / (room.K_MID if kind in ('floor', 'flat') else room.KB)
            mg = 12                                     # room round it for its soft shadow (faded out at the edges afterwards: fade_edges.py)
            c = crop(ax - (hw + mg) * sk, ax + (hw + mg) * sk, ay - (up + mg) * sk, ay + (dn + mg) * sk)
            render(os.path.join(d, f'f_{name}.png'), 8 if QUICK else 48)
            fm[name] = {'crop': c, 'at': [round((ax + 16) * PX, 1), round((ay + 440 + room.FRONT) * PX, 1)], 'kind': kind}
            for o in catch: o.is_shadow_catcher = False
            for o in [floor_ob, *wall_ob]: o.hide_render = False
        furniture.clear(); sc.render.use_border = False
        json.dump(meta, open(os.path.join(OUT, f'room{LV}_meta.json'), 'w'))

json.dump(meta, open(os.path.join(OUT, f'room{LV}_meta.json'), 'w'))
print('done')
