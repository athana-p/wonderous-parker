# Parker's yard on a snowy evening, as a felt-and-wood miniature: the cottage (board walls, clay shingles under thick
# snow, glowing windows with flower boxes, an arched door under a little gable, lantern, porch), the wooden mailbox
# with its gold paw, a picket fence, snowy trees with baubles behind, bushes, and a few things on the snow.
# Parker walks on a flat strip of snow in front (y about -4); everything is laid out for the portrait camera in render_sample.py.
import bpy, bmesh, math, random
from mathutils import Vector
from lib import *

R = random.Random(7)


def mats():
    return dict(
        snow=felt('snow', '#fdf9f5', '#f0ebea', sheen=0.7, sub=0.6, bump=0.3, scale=40, var_scale=0.8),
        board=felt('board', '#eee8e1', '#e2dad1', sheen=0.4, sub=0.05, bump=0.2, scale=90),
        trim=felt('trim', '#faf6f0', sheen=0.4, sub=0.05, bump=0.15, scale=90),
        core=plain('core', '#d9d0c6', 0.9, 0.2),
        shingle=felt('shingle', '#d8856d', '#c46f5c', sheen=0.5, sub=0.05, bump=0.25, scale=70, var_scale=3),
        door=wood('door', '#c66d50', '#a9553d', scale=5, axis='X'),
        deck=wood('deck', '#c99d74', '#a67a55', scale=7, axis='X'),
        post=wood('post', '#a77650', '#80573a', scale=9, axis='Z'),
        box=wood('mbox', '#9b6a48', '#7a5034', scale=6, axis='X'),
        win=glow('win', '#ffbd6b', 11.0), winSoft=glow('winSoft', '#ffd9a0', 2.2),
        gold=glossy('gold', '#d9a64e', rough=0.25, coat=0.3), black=plain('black', '#2f2b2a', 0.5, 0.2),
        brick=felt('brick', '#a8705c', '#93604e', sheen=0.4, sub=0.05, bump=0.3, scale=60),
        pine=felt('pine', '#4c8159', '#3d6d4c', sheen=0.6, sub=0.1, bump=0.4, scale=50),
        bush=felt('bush', '#4b7a55', '#5c8d60', sheen=0.6, sub=0.1, bump=0.4, scale=50),
        pink=felt('pinkf', '#e79aa6', '#d9808f', sheen=0.8, sub=0.2), rose=felt('rosef', '#c9566b', sheen=0.8, sub=0.2), leaf=felt('leaf', '#6f8f64', sheen=0.6),
        clay=felt('clay', '#c98a62', '#b9774f', sheen=0.4, sub=0.05, bump=0.2, scale=60), stone=felt('stone', '#d8d2ca', '#cbc4bb', sheen=0.4, bump=0.3, scale=40),
        bow=felt('bow', '#e7a1a8', sheen=0.9, sub=0.2), lightb=glow('fairy', '#ffd27a', 9.0), star=glow('star', '#ffe2a0', 7.0),
        candyR=felt('candyR', '#d8665e', sheen=0.6), candyW=felt('candyW', '#fbf3ea', sheen=0.6),
        coal=glossy('coal', '#2b2522', rough=0.35, coat=0.3), carrot=felt('carrot', '#ee8a3c', sheen=0.6), scarf=felt('scarf', '#d24f55', '#bf434b', sheen=0.8), lamp=felt('lampf', '#3f5650', sheen=0.4))


def shape_prism(name, outline, depth, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, subd=0, holes=None):
    """an outline in the XZ plane pushed back along +Y by depth (door arches, gable ends, stars)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in outline]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, depth, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); me.materials.append(mat)
    if bevel:
        b = ob.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    if subd:
        s = ob.modifiers.new('subd', 'SUBSURF'); s.levels = s.render_levels = subd
    for p in me.polygons: p.use_smooth = True
    if parent: setp(ob, parent)
    ob.location = loc; ob.rotation_euler = rot
    return ob


def arch(w, h, n=14):
    """rectangle w wide, h tall to the spring of a round top"""
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h)]
    for i in range(1, n):
        a = math.pi * i / n; pts.append((w / 2 * math.cos(a), h + w / 2 * math.sin(a)))
    pts.append((-w / 2, h)); return pts


def _rbox(name, mat, loc, size, parent=None, rot=(0, 0, 0), bevel=0.04, subd=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object; ob.name = name
    ob.data.transform(__import__('mathutils').Matrix.Diagonal((size[0], size[1], size[2], 1)))     # real size in the mesh, so bevels stay round
    if bevel:
        b = ob.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'NONE'
    if subd:
        s = ob.modifiers.new('subd', 'SUBSURF'); s.levels = s.render_levels = subd
    for p in ob.data.polygons: p.use_smooth = True
    ob.data.materials.append(mat)
    if parent: setp(ob, parent)
    ob.location = loc; ob.rotation_euler = rot
    return ob


def snow_cap(name, mat, loc, size, parent=None, rot=(0, 0, 0)):
    """a soft pillow of snow"""
    return _rbox(name, mat, loc, size, parent, rot, min(size) * 0.45, 2)


def ball(name, mat, loc, r, parent=None, scale=(1, 1, 1)):
    ob = prim('sphere', name, mat, loc, (r * scale[0], r * scale[1], r * scale[2]), parent=parent, segments=24, ring_count=14)
    return ob


# ---------------- the cottage ----------------
def cottage(M, at=(-0.85, 0, 0)):
    H = empty('house', at)
    W, D, WH, RZ = 4.2, 3.0, 2.25, 3.75            # width, depth, wall height, ridge height
    _rbox('h_core', M['core'], (0, D / 2, WH / 2), (W - 0.06, D - 0.06, WH), H, bevel=0.02)
    _rbox('h_base', M['stone'], (0, D / 2, 0.08), (W + 0.12, D + 0.12, 0.16), H, bevel=0.05)
    # lapped boards on the front and the right side
    nb = 12
    for i in range(nb):
        z = 0.2 + i * (WH - 0.25) / nb
        _rbox('h_bf', M['board'], (0, -0.035, z + 0.09), (W, 0.05, 0.19), H, (-0.1, 0, 0), bevel=0.02)
        _rbox('h_bs', M['board'], (W / 2 + 0.035, D / 2, z + 0.09), (0.05, D, 0.19), H, (0, 0.1, 0), bevel=0.02)
    for x in (-W / 2, W / 2):
        _rbox('h_corner', M['trim'], (x, -0.04, WH / 2 + 0.05), (0.16, 0.16, WH + 0.1), H, bevel=0.04)
    _rbox('h_cornerb', M['trim'], (W / 2, D, WH / 2 + 0.05), (0.16, 0.16, WH + 0.1), H, bevel=0.04)
    _rbox('h_eave', M['trim'], (0, -0.06, WH + 0.02), (W + 0.2, 0.18, 0.14), H, bevel=0.04)
    # roof: front slope toward us, ridge along x; gable end on the right
    run, rise = D / 2 + 0.5, RZ - WH; L = math.hypot(run, rise); sl = math.atan2(rise, run)
    yc, zc = -0.5 + run / 2, WH + rise / 2
    _rbox('h_roofF', M['shingle'], (0, yc, zc + 0.05), (W + 0.7, L, 0.12), H, (sl, 0, 0), bevel=0.04)
    _rbox('h_roofB', M['shingle'], (0, D - yc, zc + 0.05), (W + 0.7, L, 0.12), H, (-sl, 0, 0), bevel=0.04)
    shape_prism('h_gable', [(0, WH), (D, WH), (D / 2, RZ - 0.05)], 0.12, M['trim'], H, (W / 2 + 0.02, 0, 0), (0, 0, math.pi / 2), bevel=0.03)
    # clay shingles peeping out below the snow: rows of round-bottomed tiles along the eave
    tile = prim('cyl', 'tile_src', M['shingle'], (0, 0, -50), (0.15, 0.15, 0.025), vertices=24); tile.modifiers.new('bv', 'BEVEL').width = 0.01
    sdir = Vector((0, math.cos(sl), math.sin(sl)))
    for row in range(11):             # the whole slope (in winter the snow covers all but the bottom rows)
        n = 17; off = 0.5 if row % 2 else 0.0
        for i in range(n):
            x = -W / 2 - 0.3 + (i + off) * (W + 0.6) / (n - 1)
            if x > W / 2 + 0.35: continue
            p = Vector((x, -0.5, WH + 0.1)) + sdir * (0.12 + row * 0.2) + Vector((0, 0, 0.08 + 0.004 * row))
            t = bpy.data.objects.new('tile', tile.data); link(t); setp(t, H); t.location = p; t.rotation_euler = (sl + 0.1, 0, 0)
            t.scale = (0.15 + R.uniform(-0.01, 0.01), 0.15, 0.022); t.modifiers.new('bv', 'BEVEL').width = 0.01
    bpy.data.objects.remove(tile, do_unlink=True)
    # thick snow on the roof with a rounded lip hanging over the tiles
    snow_cap('h_snowF', M['snow'], (0, yc + 0.32, zc + 0.27), (W + 0.85, L * 0.72, 0.34), H, (sl, 0, 0))
    lip = prim('cyl', 'h_lip', M['snow'], (0, yc + 0.32 - math.cos(sl) * L * 0.36, zc + 0.27 - math.sin(sl) * L * 0.36), (0.2, 0.2, (W + 0.85) / 2), (0, math.pi / 2, 0), H, subd=1, vertices=24)
    snow_cap('h_snowRidge', M['snow'], (0, D / 2, RZ + 0.22), (W + 0.8, 0.9, 0.36), H)
    _rbox('h_ridge', M['shingle'], (0, D / 2, RZ + 0.08), (W + 0.75, 0.3, 0.16), H, bevel=0.06)
    # chimney
    _rbox('h_chim', M['brick'], (-1.45, 1.6, RZ + 0.1), (0.42, 0.42, 1.0), H, bevel=0.03)
    snow_cap('h_chimS', M['snow'], (-1.45, 1.6, RZ + 0.65), (0.56, 0.56, 0.2), H)
    # the little front gable over the door, with the paw sign
    gx, gw, gd = -0.35, 1.7, 1.15; ge, gr = 2.05, 2.75
    for sgn in (-1, 1):
        run2 = gw / 2 + 0.15; L2 = math.hypot(run2, gr - ge); a2 = math.atan2(gr - ge, run2)
        _rbox('g_roof', M['shingle'], (gx + sgn * run2 / 2, -gd / 2 + 0.05, (ge + gr) / 2 + 0.07), (L2, gd + 0.25, 0.1), H, (0, sgn * a2, 0), bevel=0.03)
        snow_cap('g_snow', M['snow'], (gx + sgn * run2 / 2 * 0.92, -gd / 2 + 0.03, (ge + gr) / 2 + 0.24), (L2 * 0.95, gd + 0.38, 0.26), H, (0, sgn * a2, 0))
    # the white face follows the underside of the two roof boards (same slope, tucked a little into them) so there is no gap
    t2 = (gr - ge) / (gw / 2 + 0.15); top = gr + 0.07 - 0.05 / math.cos(math.atan(t2)) + 0.02; zs = top - gw / 2 * t2
    shape_prism('g_face', [(-gw / 2, ge), (gw / 2, ge), (gw / 2, zs), (0, top), (-gw / 2, zs)], 0.1, M['trim'], H, (gx, -gd - 0.05, 0), bevel=0.02)
    _rbox('g_sign', M['deck'], (gx, -gd - 0.08, ge + 0.3), (0.42, 0.06, 0.3), H, bevel=0.03)
    paw(M['gold'], H, (gx, -gd - 0.12, ge + 0.3), 0.075)
    for sx in (-1, 1):
        _rbox('g_post', M['trim'], (gx + sx * (gw / 2 - 0.08), -gd + 0.05, ge / 2 + 0.1), (0.12, 0.12, ge - 0.1), H, bevel=0.03)
    # porch: deck + steps
    _rbox('p_deck', M['deck'], (gx, -gd / 2 - 0.05, 0.12), (gw + 0.3, gd + 0.25, 0.14), H, bevel=0.03)
    _rbox('p_step1', M['deck'], (gx, -gd - 0.32, 0.07), (gw - 0.3, 0.36, 0.12), H, bevel=0.03)
    # door: arched, terracotta, round glowing window, gold knob
    dw, dh = 0.86, 1.25
    shape_prism('d_frame', arch(dw + 0.2, dh), 0.08, M['trim'], H, (gx, -0.1, 0.2), bevel=0.03)
    shape_prism('d_door', arch(dw, dh), 0.06, M['door'], H, (gx, -0.15, 0.2), bevel=0.02)
    prim('torus', 'd_ring', M['trim'], (gx, -0.17, 0.2 + dh + 0.05), (1, 1, 1), (math.pi / 2, 0, 0), H, major_radius=0.13, minor_radius=0.03)
    prim('cyl', 'd_glass', M['win'], (gx, -0.15, 0.2 + dh + 0.05), (0.12, 0.12, 0.02), (math.pi / 2, 0, 0), H, vertices=24)
    ball('d_knob', M['gold'], (gx + dw / 2 - 0.12, -0.2, 0.95), 0.04, H)
    doorway(M, H, gx, -0.12, 0.2, dw, dh)
    marks(H, door=(gx, -0.75, 0), peek=(gx, -0.06, 0.2), ridge=((-W / 2 - 0.2, D / 2, RZ + 0.35), (W / 2 + 0.2, D / 2, RZ + 0.35)))
    # lantern beside the door
    lx = gx + gw / 2 + 0.25
    _rbox('l_arm', M['black'], (lx, -0.12, 1.85), (0.05, 0.2, 0.05), H)
    _rbox('l_top', M['black'], (lx, -0.25, 1.86), (0.2, 0.2, 0.06), H, bevel=0.02)
    _rbox('l_glass', M['win'], (lx, -0.25, 1.72), (0.15, 0.15, 0.22), H, bevel=0.02)
    _rbox('l_bot', M['black'], (lx, -0.25, 1.59), (0.18, 0.18, 0.04), H, bevel=0.01)
    pl = bpy.data.lights.new('lantern', 'POINT'); pl.energy = 45; pl.color = lin('#ffc77a')[:3]; pl.shadow_soft_size = 0.15
    lo = bpy.data.objects.new('lantern', pl); link(lo); setp(lo, H); lo.location = (lx, -0.4, 1.72)
    # windows with flower boxes
    for wx in (-1.45, 1.1):
        window(M, H, wx)
    # light inside the house, glowing through the windows
    for wx in (-1.45, 1.1, gx):
        li = bpy.data.lights.new('inside', 'POINT'); li.energy = 120; li.color = lin('#ffc47a')[:3]; li.shadow_soft_size = 0.4
        lo = bpy.data.objects.new('inside', li); link(lo); setp(lo, H); lo.location = (wx, 0.6, 1.3)
    # snow drifts along the foot of the walls
    for x in (-1.9, -1.2, 0.8, 1.6, 2.0):
        ball('drift', M['snow'], (x, -0.25, 0.02), 0.32, H, (1.5, 0.7, 0.45))
    return H


def window(M, H, wx, z0=0.85, w=0.72, h=0.78, box=True, y=-0.11):
    for (dx, dz, sx, sz) in ((0, -h / 2, w + 0.16, 0.1), (0, h / 2, w + 0.16, 0.1), (-w / 2, 0, 0.1, h), (w / 2, 0, 0.1, h)):
        _rbox('w_frame', M['trim'], (wx + dx, y, z0 + h / 2 + dz), (sx, 0.12, sz), H, bevel=0.03)
    _rbox('w_mullV', M['trim'], (wx, y + 0.01, z0 + h / 2), (0.05, 0.06, h), H, bevel=0.01)
    _rbox('w_mullH', M['trim'], (wx, y + 0.01, z0 + h / 2), (w, 0.06, 0.05), H, bevel=0.01)
    _rbox('w_glass', M['win'], (wx, y + 0.03, z0 + h / 2), (w, 0.02, h), H)
    if not box:
        _rbox('w_sillB', M['trim'], (wx, y - 0.05, z0 - 0.06), (w + 0.26, 0.2, 0.07), H, bevel=0.02)
        snow_cap('w_sill', M['snow'], (wx, y - 0.04, z0 + h + 0.1), (w + 0.2, 0.16, 0.08), H); return
    _rbox('w_box', M['deck'], (wx, y - 0.16, z0 - 0.12), (w + 0.25, 0.26, 0.2), H, bevel=0.03)
    for i in range(7):
        fx = wx - w / 2 + 0.05 + i * (w - 0.1) / 6
        ball('w_leaf', M['leaf'], (fx, y - 0.2, z0 + 0.06), 0.065, H, (1.2, 1, 0.8))
        ball('w_fl', M['pink'] if i % 3 else M['rose'], (fx + R.uniform(-0.03, 0.03), y - 0.2 + R.uniform(-0.04, 0.04), z0 + 0.15), 0.07, H)
    snow_cap('w_sill', M['snow'], (wx, y - 0.04, z0 + h + 0.1), (w + 0.2, 0.16, 0.08), H)


def paw(mat, parent, at, s, face=-1):
    """a little paw print emblem facing -Y"""
    x, y, z = at
    ball('paw_pad', mat, (x, y, z - s * 0.25), s * 0.55, parent, (1.1, 0.4, 0.9))
    for i, (dx, dz) in enumerate(((-0.62, 0.32), (-0.22, 0.62), (0.22, 0.62), (0.62, 0.32))):
        ball('paw_toe', mat, (x + dx * s, y, z + dz * s), s * 0.22, parent, (1, 0.45, 1.15))


# ---------------- the two smaller houses (levels 1 and 2), gable end to the front like the paper ones ----------------
def _gable_top(W, WH, RZ, over, th):
    """the height of the underside of two roof boards (ridge front to back) above a wall edge W wide: walls are cut to it"""
    t = (RZ - WH) / (W / 2 + over); a = math.atan(t)
    return t, a, RZ - th / 2 / math.cos(a) + 0.02


def _gable_roof(M, H, name, mat, W, D, WH, RZ, over, th, front=0.25, back=0.2, snow=True):
    """two roof boards meeting at a ridge that runs front to back; a pillow of snow on each (packed away in spring)"""
    run = W / 2 + over; L = math.hypot(run, RZ - WH) + 0.06; a = math.atan2(RZ - WH, run); yc = (D + back - front) / 2
    for sgn in (-1, 1):
        _rbox(name, mat, (sgn * run / 2, yc, (WH + RZ) / 2), (L, D + front + back, th), H, (0, sgn * a, 0), bevel=min(th * 0.4, 0.05))
        if snow:
            snow_cap('hs_roof', M['snow'], (sgn * run / 2 * 0.94, yc - 0.02, (WH + RZ) / 2 + th / 2 + 0.1), (L * 0.95, D + front + back + 0.12, 0.24), H, (0, sgn * a, 0))
    return a


def doghouse(M, at=(-0.6, -0.3, 0)):
    """level 1: a yellow plank doghouse with a red roof, white trim, a paw sign and an arched way in (a blue cushion inside)"""
    H = empty('house', at)
    W, D, WH, RZ, TH = 1.7, 1.6, 1.1, 1.95, 0.11
    t, a, top = _gable_top(W, WH, RZ, 0.16, TH)
    wall = felt('dh_plank', '#f1c87d', '#e7b96a', sheen=0.4, sub=0.05, bump=0.2, scale=90)
    roof = felt('dh_roof', '#e2674f', '#d65a44', sheen=0.5, sub=0.05, bump=0.25, scale=70, var_scale=3)
    dark = plain('dh_dark', '#3b2a28', 0.95, 0.0)
    cush = felt('dh_cush', '#8fb8e6', '#7eaadc', sheen=0.8, sub=0.2)
    zs = top - W / 2 * t
    shape_prism('h_body', [(-W / 2, 0), (W / 2, 0), (W / 2, zs), (0, top), (-W / 2, zs)], D, M['core'], H, (0, 0, 0.1), bevel=0.02)
    _rbox('h_base', M['deck'], (0, D / 2 - 0.05, 0.06), (W + 0.3, D + 0.25, 0.12), H, bevel=0.03)
    # planks across the front, following the gable; the side gets plain long planks
    z = 0.16
    while z < top - 0.12:
        half = W / 2 if z + 0.1 < zs else max(0.05, (top - z - 0.1) / t)
        _rbox('h_plank', wall, (0, -0.03, z + 0.07), (2 * half - 0.04, 0.05, 0.13), H, (-0.08, 0, 0), bevel=0.02)
        z += 0.14
    for k in range(int((WH - 0.06) / 0.14)):
        _rbox('h_plankS', wall, (W / 2 + 0.03, D / 2, 0.23 + k * 0.14), (0.05, D, 0.13), H, (0, 0.08, 0), bevel=0.02)
    for x in (-W / 2, W / 2):
        _rbox('h_corner', M['trim'], (x, -0.05, (WH + 0.12) / 2 + 0.05), (0.12, 0.12, WH + 0.02), H, bevel=0.03)
    # white boards along the gable edges, just under the roof
    for sgn in (-1, 1):
        L = math.hypot(W / 2 + 0.06, (W / 2 + 0.06) * t)
        _rbox('h_barge', M['trim'], (sgn * (W / 4 + 0.03), -0.1, (zs + top) / 2 - 0.04), (L, 0.07, 0.11), H, (0, sgn * a, 0), bevel=0.025)
    _gable_roof(M, H, 'h_roof', roof, W, D, WH + 0.1, RZ + 0.1, 0.16, TH, front=0.3)
    # the way in: dark inside, a white arch around it, the blue cushion at the bottom
    ow, oh = 0.78, 0.62
    shape_prism('h_archF', arch(ow + 0.18, oh), 0.06, M['trim'], H, (0, -0.1, 0.16), bevel=0.025)
    shape_prism('h_in', arch(ow, oh), 0.05, dark, H, (0, -0.12, 0.16))
    _rbox('h_cush', cush, (0, -0.2, 0.22), (ow - 0.1, 0.22, 0.1), H, bevel=0.05, subd=1)
    _rbox('h_sill', M['trim'], (0, -0.17, 0.14), (ow + 0.2, 0.16, 0.05), H, bevel=0.02)
    _rbox('h_sign', M['deck'], (0, -0.08, zs + 0.18), (0.34, 0.05, 0.24), H, bevel=0.025)
    paw(M['clay'], H, (0, -0.12, zs + 0.18), 0.06)
    for x in (-0.55, 0.6):
        ball('drift', M['snow'], (x, -0.22, 0.02), 0.24, H, (1.4, 0.7, 0.45))
    marks(H, door=(0, -0.5, 0), peek=(0, -0.02, 0.24), ridge=((0, -0.25, RZ + 0.2), (0, D + 0.15, RZ + 0.2)))
    H.scale = (1.3, 1.3, 1.3)              # big enough for him to curl up inside
    return H


def cabin(M, at=(-0.7, 0, 0)):
    """level 2: a log cabin with a blue roof, a stone chimney, an arched door with a round window, a window, a paw sign"""
    H = empty('house', at)
    W, D, WH, RZ, TH = 3.0, 2.6, 1.9, 3.05, 0.13
    t, a, top = _gable_top(W, WH, RZ, 0.25, TH)
    log = felt('cb_log', '#cf9358', '#bf8147', sheen=0.45, sub=0.05, bump=0.3, scale=80, var_scale=2)
    end = felt('cb_end', '#efc287', '#e6b276', sheen=0.4, sub=0.05, bump=0.2, scale=60)
    ring = felt('cb_ring', '#c98d55', sheen=0.3)
    roof = felt('cb_roof', '#5877b4', '#4b69a6', sheen=0.55, sub=0.05, bump=0.25, scale=70, var_scale=3)
    zs = top - W / 2 * t
    shape_prism('h_body', [(-W / 2, 0), (W / 2, 0), (W / 2, zs), (0, top), (-W / 2, zs)], D, M['core'], H, (0, 0, 0.18), bevel=0.02)
    _rbox('h_base', M['stone'], (0, D / 2, 0.1), (W + 0.2, D + 0.2, 0.2), H, bevel=0.05)
    # logs: across the front (shorter and shorter up the gable), along the side, with round ends poking out at the corners
    r = 0.11; z = 0.2 + r; k = 0
    while z < top - 0.08:
        half = W / 2 if z < zs else (top - z) / t
        if half > 0.1:
            prim('cyl', 'h_log', log, (0, -0.02, z), (r, r, half + (0.16 if z < zs else 0.02)), (0, math.pi / 2, 0), H, vertices=20)
        if z < zs:
            prim('cyl', 'h_logS', log, (W / 2 + 0.02, D / 2, z), (r, r, D / 2), (math.pi / 2, 0, 0), H, vertices=20)
            for x in (-W / 2 - 0.02, W / 2 + 0.02):
                prim('cyl', 'h_end', end, (x, -0.16, z), (r * 0.98, r * 0.98, 0.012), (math.pi / 2, 0, 0), H, vertices=20)
                prim('torus', 'h_ring', ring, (x, -0.172, z), (1, 1, 1), (math.pi / 2, 0, 0), H, major_radius=r * 0.5, minor_radius=0.008)
        z += 2 * r * 0.93; k += 1
    _gable_roof(M, H, 'h_roof', roof, W, D, WH + 0.1, RZ + 0.1, 0.25, TH, front=0.35)
    for sgn in (-1, 1):
        L = math.hypot(W / 2 + 0.12, (W / 2 + 0.12) * t)
        _rbox('h_barge', M['trim'], (sgn * (W / 4 + 0.06), -0.2, (zs + top) / 2 + 0.02), (L, 0.08, 0.13), H, (0, sgn * a, 0), bevel=0.03)
    # chimney at the back on the right
    _rbox('h_chim', M['stone'], (0.85, D * 0.72, RZ - 0.1), (0.42, 0.42, 1.2), H, bevel=0.04)
    for k2 in range(5):
        _rbox('h_chimB', felt('cb_chimS', '#c9c0b5', sheen=0.3), (0.85, D * 0.72 - 0.215, RZ - 0.55 + k2 * 0.24), (0.43, 0.02, 0.025), H, bevel=0.005)
    snow_cap('hs_chim', M['snow'], (0.85, D * 0.72, RZ + 0.55), (0.56, 0.56, 0.2), H)
    # door: arched, plank wood, round glowing window, gold knob; a white frame and a stone step
    dx, dw, dh = -0.55, 0.78, 0.98
    shape_prism('d_frame', arch(dw + 0.2, dh), 0.1, M['trim'], H, (dx, -0.18, 0.2), bevel=0.03)
    shape_prism('d_door', arch(dw, dh), 0.06, wood('cb_door', '#9a5a3c', '#7d4630', scale=9, axis='Z'), H, (dx, -0.22, 0.2), bevel=0.02)
    prim('torus', 'd_ring', M['trim'], (dx, -0.24, 0.2 + dh + 0.04), (1, 1, 1), (math.pi / 2, 0, 0), H, major_radius=0.12, minor_radius=0.025)
    prim('cyl', 'd_glass', M['win'], (dx, -0.23, 0.2 + dh + 0.04), (0.11, 0.11, 0.02), (math.pi / 2, 0, 0), H, vertices=24)
    ball('d_knob', M['gold'], (dx + dw / 2 - 0.11, -0.27, 0.8), 0.035, H)
    _rbox('d_step', M['stone'], (dx, -0.45, 0.06), (dw + 0.35, 0.4, 0.12), H, bevel=0.05)
    doorway(M, H, dx, -0.19, 0.2, dw, dh)
    marks(H, door=(dx, -0.75, 0), peek=(dx, -0.12, 0.2), ridge=((0, -0.3, RZ + 0.22), (0, D + 0.15, RZ + 0.22)))
    window(M, H, 0.62, z0=0.85, w=0.66, h=0.62, box=False, y=-0.2)
    _rbox('h_sign', M['deck'], (0, -0.16, zs + 0.32), (0.4, 0.05, 0.28), H, bevel=0.03)
    paw(M['clay'], H, (0, -0.2, zs + 0.32), 0.07)
    for wx in (0.62, dx):
        li = bpy.data.lights.new('inside', 'POINT'); li.energy = 120; li.color = lin('#ffc47a')[:3]; li.shadow_soft_size = 0.4
        lo = bpy.data.objects.new('inside', li); link(lo); setp(lo, H); lo.location = (wx, 0.6, 1.1)
    for x in (-1.25, 0.1, 1.2):
        ball('drift', M['snow'], (x, -0.3, 0.02), 0.3, H, (1.5, 0.7, 0.45))
    return H


def doorway(M, H, x, y, z, w, h):
    """the dark inside behind the door, shown (with the door taken away) when he peeks out"""
    d = shape_prism('d_dark', arch(w + 0.02, h), 0.04, plain('dh_dark', '#3b2a28', 0.95, 0.0), H, (x, y, z)); d.hide_render = True


def marks(H, door, peek, ridge):
    """empties the renderer reads: the snow in front of his door, where he lies to peek out, the two ends of the ridge"""
    empty('mk_door', door, H); empty('mk_peek', peek, H); empty('mk_ridgeA', ridge[0], H); empty('mk_ridgeB', ridge[1], H)


def dust_puff(M, at, seed):
    """a soft white felt puff of dust (the house going up): a few overlapping balls"""
    r = random.Random(40 + seed); mat = M.setdefault('dust', felt('dust', '#fbf6ef', '#efe7dc', sheen=0.8, sub=0.5, bump=0.3, scale=40))
    for k in range(6 + seed):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0.1, 0.38)
        ball('dp_ball', mat, (at[0] + math.cos(a) * d, at[1] + math.sin(a) * d * 0.5, at[2] + r.uniform(-0.2, 0.25)), r.uniform(0.22, 0.38), None)


HOUSE_BUILD = {1: doghouse, 2: cabin, 3: lambda M: cottage(M)}


# ---------------- the rest of the yard ----------------
def mailbox(M, at=(2.2, -1.0, 0)):
    G = empty('mailbox', at)
    _rbox('mb_post', M['post'], (0, 0, 0.62), (0.16, 0.16, 1.24), G, bevel=0.03)
    _rbox('mb_box', M['box'], (0, 0, 1.43), (0.78, 0.5, 0.48), G, bevel=0.05)
    _rbox('mb_lid', M['box'], (0, 0, 1.7), (0.9, 0.62, 0.08), G, bevel=0.03)
    for z in (1.26, 1.43, 1.6):
        _rbox('mb_plank', M['post'], (0, -0.255, z), (0.74, 0.02, 0.012), G)
    _rbox('mb_plate', M['deck'], (0, -0.27, 1.45), (0.34, 0.03, 0.28), G, bevel=0.02)
    paw(M['gold'], G, (0, -0.3, 1.45), 0.08)
    snow_cap('mb_snow', M['snow'], (0, 0, 1.82), (1.0, 0.7, 0.2), G)
    star = [(math.cos(math.pi / 2 + i * math.pi / 5) * (0.11 if i % 2 == 0 else 0.045), math.sin(math.pi / 2 + i * math.pi / 5) * (0.11 if i % 2 == 0 else 0.045)) for i in range(10)]
    shape_prism('mb_star', star, 0.03, M['star'], G, (0.46, -0.28, 1.68), bevel=0.01)
    pl = bpy.data.lights.new('star', 'POINT'); pl.energy = 6; pl.color = lin('#ffd98f')[:3]
    lo = bpy.data.objects.new('starL', pl); link(lo); setp(lo, G); lo.location = (0.46, -0.45, 1.68)
    return G


def fence(M, y=3.9, x0=-9.5, x1=9.5):
    G = empty('fence', (0, 0, 0))
    n = int((x1 - x0) / 0.36)
    for i in range(n + 1):
        x = x0 + i * 0.36
        _rbox('f_pk', M['trim'], (x, y, 0.42), (0.16, 0.06, 0.84), G, bevel=0.035)
        snow_cap('f_cap', M['snow'], (x, y, 0.88), (0.2, 0.12, 0.08), G)
    for z in (0.3, 0.62):
        _rbox('f_rail', M['trim'], (0, y + 0.06, z), (x1 - x0, 0.05, 0.08), G, bevel=0.02)
    return G


def pine(M, at, s=1.0, deco=True):
    G = empty('pine', at); G.scale = (s, s, s)
    _rbox('pn_trunk', M['post'], (0, 0, 0.35), (0.25, 0.25, 0.7), G, bevel=0.04)
    for i, (r, h, z) in enumerate(((1.15, 1.5, 0.55), (0.9, 1.3, 1.45), (0.62, 1.1, 2.25))):
        prim('cone', 'pn_t', M['pine'], (0, 0, z + h / 2), (r, r, h / 2), parent=G, subd=1, vertices=20, radius1=1, depth=2)
        prim('cone', 'pn_s', M['snow'], (0, -0.02, z + h / 2 + 0.12), (r * 0.86, r * 0.86, h / 2 * 0.8), parent=G, subd=1, vertices=20, radius1=1, depth=2)
        if deco:
            for k in range(5):
                a = R.uniform(-2.6, -0.5); rr = r * 0.78
                ball('pn_bauble', M['gold'] if k % 2 else M['lightb'], (math.cos(a) * rr, math.sin(a) * rr, z + 0.3 + R.uniform(0, 0.25)), 0.07 if k % 2 else 0.04, G)
    snow_cap('pn_top', M['snow'], (0, 0, 3.4), (0.28, 0.28, 0.3), G)
    return G


def fluffy_tree(M, at, s=1.0):
    """a round snow-covered tree (white felt puffs) with a few pink bows and little lights"""
    G = empty('ftree', at); G.scale = (s, s, s)
    _rbox('ft_trunk', M['post'], (0, 0, 0.6), (0.22, 0.22, 1.2), G, bevel=0.04)
    for (x, y, z, r) in ((0, 0, 1.9, 0.95), (0.7, -0.1, 1.55, 0.6), (-0.7, 0, 1.6, 0.62), (0.2, -0.2, 2.6, 0.6), (-0.35, -0.3, 2.3, 0.5)):
        ball('ft_puff', M['snow'], (x, y, z), r, G)
    for k in range(6):
        a = R.uniform(-2.8, -0.4); ball('ft_l', M['lightb'] if k % 2 else M['bow'], (math.cos(a) * 0.9, math.sin(a) * 0.9 - 0.1, 1.5 + R.uniform(0, 1.1)), 0.05 if k % 2 else 0.08, G)
    return G


def bush(M, at, s=1.0):
    G = empty('bush', at); G.scale = (s, s, s)
    for (x, y, z, r) in ((0, 0, 0.32, 0.42), (0.38, 0.05, 0.25, 0.32), (-0.38, 0.05, 0.26, 0.33)):
        ball('b_puff', M['bush'], (x, y, z), r, G)
    ball('b_snow', M['snow'], (0, -0.02, 0.62), 0.42, G, (1.4, 0.85, 0.35))
    return G


def props(M):
    # a clay food bowl by the porch, a pot of tulips by the mailbox, a candy-striped ball, soft snow mounds
    B = empty('bowl', (-0.1, -2.0, 0))
    prim('torus', 'bw', M['clay'], (0, 0, 0.08), (1, 1, 0.8), parent=B, major_radius=0.26, minor_radius=0.07)
    prim('cyl', 'bw_in', M['clay'], (0, 0, 0.05), (0.26, 0.26, 0.04), parent=B, vertices=24)
    for i in range(5): ball('bw_kib', M['deck'], (R.uniform(-0.12, 0.12), R.uniform(-0.12, 0.12), 0.11), 0.045, B)
    Pt = empty('pot', (2.95, -0.35, 0))
    prim('cyl', 'pot', M['clay'], (0, 0, 0.18), (0.2, 0.2, 0.18), parent=Pt, subd=1, vertices=20)
    _rbox('pot_rim', M['clay'], (0, 0, 0.36), (0.46, 0.46, 0.08), Pt, bevel=0.03)
    for i, (x, y) in enumerate(((-0.08, 0), (0.08, 0.03), (0, -0.08))):
        prim('cyl', 'stem', M['leaf'], (x, y, 0.5), (0.012, 0.012, 0.16), parent=Pt, vertices=8)
        ball('tulip', M['rose'] if i != 1 else M['pink'], (x, y, 0.68), 0.065, Pt, (1, 1, 1.25))
    snow_cap('pot_s', M['snow'], (0, 0, 0.42), (0.36, 0.36, 0.06), Pt)
    cb = ball('candy', M['candyW'], (-2.9, -2.7, 0.17), 0.17)
    for i in range(3):
        prim('torus', 'candy_s', M['candyR'], (-2.9, -2.7, 0.17), (1, 1, 1), (R.uniform(0, 3), R.uniform(0, 3), 0), major_radius=0.16, minor_radius=0.03)
    for (x, y, s) in ((2.9, -3.0, 1.0), (-3.6, -1.8, 0.8), (3.4, -7.2, 1.3), (-3.3, -7.6, 1.1), (1.2, 1.2, 0.6), (-1.6, -3.0, 0.5), (1.5, -2.9, 0.45), (-2.2, -8.6, 1.4), (2.0, -9.0, 1.3), (4.2, -2.0, 0.8),
                    (-5.2, -4.3, 0.9), (5.5, -4.8, 1.0), (-6.4, -2.6, 1.1), (6.6, -2.2, 1.2), (-5.6, -8.2, 1.4), (5.8, -8.4, 1.4)):
        ball('mound', M['snow'], (x, y, -0.05), 0.55 * s, None, (1.5, 1.0, 0.6))
    # a trail of little paw prints across the snow, from the porch out into the yard
    pm = M.setdefault('print', felt('printf', '#ead9cc', sheen=0.3, sub=0.3, bump=0.2, scale=60))
    for i in range(14):
        t = i / 13; x = -1.2 + t * 3.4 + 0.25 * math.sin(t * 5); y = -1.9 - t * 4.2; side = 1 if i % 2 else -1
        ang = math.atan2(-4.2, 3.4 + 1.25 * math.cos(t * 5))
        px, py = x + side * 0.09 * math.cos(ang + math.pi / 2), y + side * 0.09 * math.sin(ang + math.pi / 2)
        G = empty('print', (px, py, 0.004)); G.rotation_euler = (0, 0, ang - math.pi / 2)
        ball('pr_pad', pm, (0, 0, 0), 0.05, G, (1.1, 0.9, 0.08))
        for dx, dy in ((-0.045, 0.055), (-0.015, 0.075), (0.015, 0.075), (0.045, 0.055)):
            ball('pr_toe', pm, (dx, dy, 0), 0.017, G, (1, 1.2, 0.1))


def ground(M):
    g = prim('plane', 'ground', M['snow'], (0, -15.0, 0), (60, 40, 1), size=1)          # y up to 5: the yard
    prim('plane', 'groundFar', M['snow'], (0, 30.0, 0), (90, 50, 1), size=1)             # beyond: under the far trees
    return g


def build_yard(level=3):
    M = mats()
    if level: HOUSE_BUILD[level](M)
    mailbox(M); fence(M); props(M); ground(M)
    bush(M, (3.4, 3.0, 0), 1.1); bush(M, (-4.3, 2.4, 0), 1.2); bush(M, (1.6, 3.3, 0), 0.9); bush(M, (4.4, -0.2, 0), 0.9)
    # the yard goes on to both sides now (the view pans): a snowman and a lamp on the left, a sled and more trees on the right
    lamp_post(M, (-5.6, -0.4, 0)); sled(M, (4.3, -2.7, 0))           # (the snowman is the game's own: Parker builds it on snowy days)
    bush(M, (-6.4, 2.6, 0), 1.2); bush(M, (6.2, 2.9, 0), 1.1); bush(M, (-3.0, 3.1, 0), 0.8)
    pine(M, (-7.6, 1.4, 0), 1.25); fluffy_tree(M, (7.4, 1.0, 0), 1.15)
    for (x, y, s, kind) in ((-4.4, 7.0, 1.6, 'p'), (4.3, 6.5, 1.7, 'f'), (-1.4, 10.5, 2.0, 'f'), (2.0, 11.0, 2.1, 'p'), (6.8, 12.0, 2.3, 'p'), (-6.8, 12.5, 2.3, 'f'),
                              (-3.4, 16, 2.6, 'p'), (4.8, 17, 2.7, 'f'), (0.6, 19, 2.8, 'p'), (-8.5, 18, 2.8, 'p'), (9.0, 19, 2.9, 'f'),
                              (-10.5, 8.5, 1.8, 'f'), (10.8, 9.0, 1.9, 'p'), (-13.5, 14, 2.4, 'p'), (13.5, 13.5, 2.4, 'f'), (-16, 20, 2.9, 'f'), (16.5, 21, 3.0, 'p')):
        (pine if kind == 'p' else fluffy_tree)(M, (x, y, 0), s)
    for (x, y, z, s) in ((-5.5, 40, 14.0, 1.0), (6.0, 42, 17.5, 1.25), (1.0, 45, 11.5, 0.8), (-9.0, 44, 20.0, 1.1), (11.0, 46, 12.5, 0.9),
                         (-20.0, 44, 15.0, 1.1), (19.0, 43, 18.5, 1.0), (-15.0, 48, 24.0, 0.9), (24.0, 50, 13.0, 1.2)):
        cloud(M, (x, y, z), s)
    return M


def cloud(M, at, s=1.0):
    """a felt cloud: a few soft puffs, a little fuzzy, lit warm from below"""
    els = [('ell', (0, 0, 0), (2.4, 1.0, 1.0)), ('ell', (-1.4, 0, -0.15), (1.5, 0.9, 0.8)), ('ell', (1.5, 0, -0.1), (1.6, 0.9, 0.85)), ('ell', (0.3, 0, 0.55), (1.3, 0.8, 0.9))]
    ob = blob('cloud', els, M.setdefault('cloud', felt('cloudf', '#fbeedd', '#f5e2cc', sheen=1.0, sub=0.4, emit=0.25)), res=0.08, loc=at)
    ob.scale = (s, s, s * 0.85)
    fur(ob, 1200, 0.05, children=8, rough=0.02, radius=0.004)
    return ob


def dandelion(M, at):
    """a felt dandelion (dd_*): leaves on the snow, a stem, a puffy yellow head"""
    G = empty('dd_root', tuple(at))
    yel = M.setdefault('dyel', felt('dyel', '#ffd24a', '#f7bf2f', sheen=1.0, sub=0.3, emit=0.15)); grn = M['leaf']
    for i in range(3):
        a = i * 2.1 + 0.3
        ball('dd_leaf', grn, (math.cos(a) * 0.13, math.sin(a) * 0.13, 0.02), 0.13, G, (1.0, 0.35, 0.18)).rotation_euler = (0, 0, a)
    prim('cyl', 'dd_stem', grn, (0, 0, 0.17), (0.018, 0.018, 0.17), parent=G, vertices=10)
    ball('dd_head', yel, (0, 0, 0.36), 0.085, G, (1, 1, 0.75))
    for i in range(14):
        a = i / 14 * math.tau
        p = ball('dd_pet', yel, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.34), 0.05, G, (1.0, 0.45, 0.28)); p.rotation_euler = (0, 0.3, a)
    for o in G.children: o.name = 'dd_' + o.name
    return G


def snowman(M, at):
    """a snowman with a red felt scarf, coal eyes and buttons, a carrot nose and twig arms"""
    G = empty('snowman', at)
    for z, r in ((0.42, 0.44), (1.0, 0.33), (1.47, 0.25)):
        ball('sm_ball', M['snow'], (0, 0, z), r, G)
    for sx in (-1, 1):
        ball('sm_eye', M['coal'], (sx * 0.085, -0.22, 1.53), 0.03, G)
        prim('cyl', 'sm_arm', M['post'], (sx * 0.45, 0, 1.12), (0.018, 0.018, 0.26), (0, sx * 1.0, 0), G, vertices=8)
    for z in (0.95, 1.08): ball('sm_btn', M['coal'], (0, -0.32, z), 0.028, G)
    prim('cone', 'sm_nose', M['carrot'], (0, -0.31, 1.46), (0.045, 0.045, 0.11), (math.pi / 2 + 0.1, 0, 0), G, vertices=16, radius1=1, depth=2)
    prim('torus', 'sm_scarf', M['scarf'], (0, 0, 1.24), (1, 1, 0.9), parent=G, major_radius=0.25, minor_radius=0.06)
    _rbox('sm_tail', M['scarf'], (0.12, -0.24, 1.08), (0.1, 0.05, 0.3), G, (0.2, 0, 0.25), bevel=0.02)
    return G


def lamp_post(M, at):
    """a garden lamp, glowing warm"""
    G = empty('lamp', at)
    prim('cyl', 'lp_pole', M['lamp'], (0, 0, 0.95), (0.06, 0.06, 0.95), parent=G, vertices=16)
    prim('cyl', 'lp_foot', M['lamp'], (0, 0, 0.06), (0.16, 0.16, 0.06), parent=G, vertices=16)
    _rbox('lp_top', M['lamp'], (0, 0, 2.32), (0.34, 0.34, 0.08), G, bevel=0.03)
    _rbox('lp_glass', M['win'], (0, 0, 2.12), (0.24, 0.24, 0.32), G, bevel=0.03)
    _rbox('lp_base', M['lamp'], (0, 0, 1.94), (0.3, 0.3, 0.06), G, bevel=0.02)
    snow_cap('lp_snow', M['snow'], (0, 0, 2.42), (0.38, 0.38, 0.12), G)
    pl = bpy.data.lights.new('lampL', 'POINT'); pl.energy = 60; pl.color = lin('#ffc27a')[:3]; pl.shadow_soft_size = 0.2
    lo = bpy.data.objects.new('lampL', pl); link(lo); setp(lo, G); lo.location = (0, -0.2, 2.1)
    return G


def sled(M, at):
    """a little wooden sled with red runners"""
    G = empty('sled', at); G.rotation_euler = (0, 0, 0.35)
    for i in range(4): _rbox('sl_slat', M['deck'], (-0.27 + i * 0.18, 0, 0.26), (0.14, 0.9, 0.04), G, bevel=0.015)
    for sx in (-1, 1):
        _rbox('sl_run', M['candyR'], (sx * 0.3, 0, 0.1), (0.05, 1.0, 0.05), G, bevel=0.02)
        prim('torus', 'sl_curl', M['candyR'], (sx * 0.3, 0.5, 0.2), (1, 1, 1), (0, math.pi / 2, 0), G, major_radius=0.11, minor_radius=0.025)
        for y in (-0.3, 0.3): _rbox('sl_leg', M['candyR'], (sx * 0.3, y, 0.18), (0.04, 0.04, 0.16), G)
    snow_cap('sl_snow', M['snow'], (0.05, -0.1, 0.32), (0.4, 0.4, 0.06), G)
    return G


# ---------------- seasons ----------------
SNOWY = ('hs_', 'h_snowF', 'h_lip', 'h_snowRidge', 'h_chimS', 'g_snow', 'w_sill', 'mb_snow', 'f_cap', 'pn_s', 'pn_top', 'b_snow', 'lp_snow', 'pot_s',
         'drift', 'mound', 'pr_pad', 'pr_toe', 'sm_', 'sl_')


GRASS = {'spring': ('#9bcd74', '#86c063'), 'summer': ('#86c25c', '#6fad4a'), 'autumn': ('#d6c46a', '#c9ad58')}
TUFT = {'spring': ('#79b45e', '#6aa553'), 'summer': ('#5c9c44', '#4f8d3b'), 'autumn': ('#b9a650', '#a89445')}
DECO = ('pn_bauble', 'ft_l')            # the Christmas baubles and fairy lights on the trees (kept in spring, as the user saw it)


def apply_season(M, season):
    """the same yard in another season: winter is as built; spring swaps the snow for grass and blossom, packs the snow things away;
    summer: deep green, full green crowns, sunflowers by the fence; autumn: golden grass, orange / red / gold crowns, fallen leaves, pumpkins"""
    if season == 'winter': return
    grass = felt('grass', *GRASS[season], sheen=0.6, sub=0.1, bump=0.35, scale=60, var_scale=0.5)
    crowns = {'spring': [felt('blossom', '#f7c6d4', '#f0aec4', sheen=0.9, sub=0.3)],
              'summer': [felt('crownS', '#5d9e55', '#4e8d49', sheen=0.7, sub=0.15, bump=0.4, scale=50), felt('crownS2', '#6aa85a', '#58964d', sheen=0.7, sub=0.15, bump=0.4, scale=50)],
              'autumn': [felt('crownA1', '#e08a3c', '#d27434', sheen=0.8, sub=0.2), felt('crownA2', '#d0603f', '#bf5038', sheen=0.8, sub=0.2),
                         felt('crownA3', '#e8b445', '#dca23a', sheen=0.8, sub=0.2)]}[season]
    bushm = {'autumn': felt('bushA', '#b9813f', '#a66d36', sheen=0.6, sub=0.1, bump=0.4, scale=50)}.get(season)
    trees = sorted({o.parent.name for o in bpy.data.objects if o.name.startswith('ft_puff') and o.parent})
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        if any(o.name.startswith(k) for k in SNOWY) or (season != 'spring' and any(o.name.startswith(k) for k in DECO)): o.hide_render = True
        elif o.name.startswith('ground'): o.data.materials[0] = grass
        elif o.name.startswith('ft_puff'): o.data.materials[0] = crowns[trees.index(o.parent.name) % len(crowns)] if o.parent else crowns[0]
        elif o.name.startswith('b_puff') and bushm: o.data.materials[0] = bushm
    if season != 'spring':              # (spring's own flowers come from M; the other seasons bring theirs)
        F = {'summer': (felt('flW', '#fbf6ec', sheen=0.8, sub=0.2), felt('flY', '#f6cf4e', sheen=0.8, sub=0.2), felt('flB', '#9db8e8', sheen=0.8, sub=0.2), M['pink']),
             'autumn': (felt('flG', '#e8b445', sheen=0.8, sub=0.2), felt('flO', '#e2843a', sheen=0.8, sub=0.2), felt('flM', '#b8566a', sheen=0.8, sub=0.2), felt('flG2', '#f0cf6a', sheen=0.8, sub=0.2))}[season]
        M = dict(M, pink=F[0], candyW=F[1], rose=F[2], dyel=F[3])
    # soft grass tufts dotted over the lawn (linked copies of one little tuft), and a few in flower
    tuft_mat = felt('tuft', *TUFT[season], sheen=0.6, sub=0.1)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.035, depth=0.16); src = bpy.context.object; src.name = 'tuft_src'
    src.data.materials.append(tuft_mat); src.location = (0, 0, -50)
    for i in range(170):
        x, y = R.uniform(-8.5, 8.5), R.uniform(-10.5, 3.2)
        if -1.5 < x < 0.3 and -0.4 < y < 1.4: continue            # not under the smallest house (the bigger ones cover their own)
        for k in range(3):
            t = bpy.data.objects.new('tuft', src.data); link(t)
            t.location = (x + R.uniform(-0.05, 0.05), y + R.uniform(-0.05, 0.05), 0.06); t.rotation_euler = (R.uniform(-0.35, 0.35), R.uniform(-0.35, 0.35), 0)
            t.scale = (1, 1, R.uniform(0.7, 1.3))
    bpy.data.objects.remove(src, do_unlink=True)
    for (x, y) in ((-2.6, -8.0), (2.8, -7.6), (-5.4, -5.6), (5.6, -5.0), (0.6, -9.6), (-4.0, -3.0)):
        for k in range(5):
            fx, fy = x + R.uniform(-0.3, 0.3), y + R.uniform(-0.2, 0.2)
            ball('fl_head', (M['pink'], M['candyW'], M['rose'])[k % 3], (fx, fy, 0.12), 0.05, None)
    # little flower patches along the fence and by the house
    for (x, y) in ((-3.6, 2.9), (-2.2, 3.2), (2.6, 3.0), (4.6, 2.6), (-6.0, 1.6), (6.2, 1.8), (-3.4, -0.4), (3.6, 0.2)):
        for k in range(7):
            fx, fy = x + R.uniform(-0.35, 0.35), y + R.uniform(-0.2, 0.2)
            ball('fl_leaf', M['leaf'], (fx, fy, 0.05), 0.07, None, (1.2, 1, 0.6))
            ball('fl_head', (M['pink'], M['rose'], M['dyel'] if 'dyel' in M else M['pink'], M['candyW'])[k % 4], (fx, fy, 0.13), 0.055, None)
    if season == 'summer': summer_things(M)
    if season == 'autumn': autumn_things(M)


def sunflower(M, at, h=1.15, s=1.0, turn=0.0):
    """a tall sunflower: a green stem, two leaves, a big yellow head with a brown middle, facing the yard"""
    G = empty('sunflower', at); G.scale = (s, s, s); G.rotation_euler = (0, 0, turn)
    st = M.setdefault('sfStem', felt('sfStem', '#5f8f45', sheen=0.6))
    prim('cyl', 'sf_stem', st, (0, 0, h / 2), (0.03, 0.03, h / 2), parent=G, vertices=10)
    for sx, z in ((1, h * 0.45), (-1, h * 0.65)): ball('sf_leaf', st, (sx * 0.12, -0.02, z), 0.11, G, (1.5, 0.35, 0.8))
    H = empty('sf_head', (0, -0.04, h), G, (math.radians(-70), 0, 0))
    pet = M.setdefault('sfPetal', felt('sfPetal', '#f8c63c', '#f0b52e', sheen=0.9, sub=0.25))
    for k in range(14):
        a = k / 14 * math.tau; ball('sf_petal', pet, (math.cos(a) * 0.2, math.sin(a) * 0.2, 0), 0.09, H, (1.0, 0.45, 0.22)).rotation_euler = (0, 0, a)
    ball('sf_mid', M.setdefault('sfMid', felt('sfMid', '#6b4630', '#57372a', sheen=0.5, bump=0.6, scale=90)), (0, 0, 0.02), 0.15, H, (1, 1, 0.45))
    return G


def summer_things(M):
    for (x, y, h, s, t) in ((-2.9, 3.55, 1.15, 1.0, 0.1), (-2.45, 3.62, 1.3, 1.05, -0.1), (-2.05, 3.5, 1.0, 0.95, 0.2), (2.35, 3.55, 1.2, 1.0, -0.15),
                            (2.8, 3.62, 1.05, 0.95, 0.1), (5.3, 3.45, 1.25, 1.05, -0.2), (-5.5, 3.4, 1.2, 1.0, 0.15), (-5.1, 3.5, 1.0, 0.95, -0.1)):
        sunflower(M, (x, y, 0), h, s, t)


def pumpkin(M, at, r=0.24, turn=0.0):
    """a felt pumpkin: ribbed orange lobes, a short brown stem, one curly leaf"""
    pm = M.setdefault('pumpkin', felt('pumpkin', '#e8873a', '#d9752f', sheen=0.8, sub=0.15, bump=0.4, scale=40))
    els = [('ell', (math.cos(k / 7 * math.tau) * r * 0.42, math.sin(k / 7 * math.tau) * r * 0.42, 0), (r * 0.62, r * 0.62, r * 0.78)) for k in range(7)]
    ob = blob('pumpkin', els, pm, res=r * 0.08, loc=(at[0], at[1], r * 0.7)); ob.rotation_euler = (0, 0, turn)
    prim('cyl', 'pm_stem', M['post'], (at[0], at[1], r * 1.45), (0.035, 0.035, 0.08), rot=(0.25, 0, 0), vertices=10)
    ball('pm_leaf', M['leaf'], (at[0] + 0.08, at[1], r * 1.38), 0.08, None, (1.4, 1, 0.25))
    return ob


def autumn_things(M):
    # fallen leaves all over the lawn (flat felt leaves, a few colours), more under the trees and along the fence
    L = [felt('lfO', '#e8822e', sheen=0.5, sub=0.1), felt('lfR', '#d4552e', sheen=0.5, sub=0.1), felt('lfG', '#eeb232', sheen=0.5, sub=0.1), felt('lfB', '#c86a2c', sheen=0.5, sub=0.1)]
    spots = [(R.uniform(-8.5, 8.5), R.uniform(-10.5, 3.4)) for _ in range(150)] + [(R.uniform(-9, 9), R.uniform(2.6, 3.6)) for _ in range(50)]
    for i, (x, y) in enumerate(spots):
        if -1.5 < x < 0.3 and -0.4 < y < 1.4: continue
        lf = ball('leafF', L[i % 4], (x, y, 0.015), 0.1, None, (1.5, 0.85, 0.14)); lf.rotation_euler = (R.uniform(-0.15, 0.15), R.uniform(-0.15, 0.15), R.uniform(0, math.tau))
    for (x, y, r, t) in ((2.75, -1.45, 0.24, 0.3), (3.15, -1.2, 0.17, -0.4), (-5.15, -0.9, 0.22, 0.6), (-4.8, -0.7, 0.15, 0.1)):
        pumpkin(M, (x, y), r, t)
