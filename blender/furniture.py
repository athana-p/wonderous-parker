# The things in his room (js/decor.js DECOR, the paper ones in js/furn.js, js/room.js, js/homes.js, js/book.js), as felt and
# wood miniatures for the 3D room (blender/room.py). Each is built at a point and sized from its paper picture:
#   floor things: at a point on the floor under their middle; paper units are metres × room.K_MID (the middle row)
#   wall things: at the nail / the middle of a shelf's top, on the back wall; paper units are metres × room.KB
# Every one faces the camera (-Y) and is rendered on its own (render_room.py parts=furn).
import bpy, math, os, random
from mathutils import Vector
from lib import *
from lib import _mat
from yard import _rbox, ball, shape_prism
import room

U = 1 / room.K_MID          # a paper unit on the floor (middle row), in metres
UW = 1 / room.KB            # a paper unit on the back wall
MADE = []


def _g(name, at):
    G = empty('fu_' + name, tuple(at)); MADE.append(G); return G


def clear():
    for o in list(bpy.data.objects):
        if o.name.startswith(('fu_', 'fp_', 'pp_')): bpy.data.objects.remove(o, do_unlink=True)
    MADE.clear()


_M = {}
def mat(name, fn, *a, **k):
    if name not in _M or _M[name].name not in bpy.data.materials: _M[name] = fn('fm_' + name, *a, **k)
    return _M[name]


def F(name, col, col2=None, **k): return mat(name, felt, col, col2, **k)
def Wd(name, col, dark, scale=6, axis='X'): return mat(name, wood, col, dark, scale=scale, axis=axis)


def box(name, m, c, size, G, rot=(0, 0, 0), bevel=0.01):
    return _rbox('fp_' + name, m, c, size, G, rot, bevel=bevel)


def blobs(name, m, els, G, res=0.02):
    return blob('fp_' + name, els, m, res=res, parent=G)


def pawprint(m, G, at, s, plane='XZ'):
    """a little paw print emblem: on a face looking at -Y (XZ), or lying on a top (XY)"""
    x, y, z = at
    pts = [(0, -0.25, 0.55, 0.42)] + [(dx, dz, 0.22, 0.26) for dx, dz in ((-0.62, 0.32), (-0.22, 0.62), (0.22, 0.62), (0.62, 0.32))]
    for dx, dz, rx, rz in pts:
        if plane == 'XZ': ball('fp_paw', m, (x + dx * s, y, z + dz * s), 1, G, (rx * s, 0.006, rz * s))
        else: ball('fp_paw', m, (x + dx * s, y + dz * s, z), 1, G, (rx * s, rz * s, 0.004))


def pil_mat(name, size, paint, sheen=0.6, rough=0.85):
    """a picture painted with PIL, mapped onto a flat face (the object's X, Z from -0.5 … 0.5 of its size)"""
    from PIL import Image, ImageDraw
    path = os.path.join(os.environ.get('TEX_DIR', '/tmp'), f'furn_{name}.png')
    im = Image.new('RGBA', size, (0, 0, 0, 0)); paint(im, ImageDraw.Draw(im)); im.save(path)
    m, nt, b = _mat('fm_' + name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); im_ = nt.nodes.new('ShaderNodeTexImage'); im_.image = bpy.data.images.load(path, check_existing=False)
    im_.extension = 'CLIP'; nt.links.new(tc.outputs['UV'], im_.inputs['Vector']); nt.links.new(im_.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen
    return m


# ================= floor things =================
def bed(at):
    """his round cushion bed: a blue base, a fat rim, a softer cushion, white stitches, a paw on the front"""
    G = _g('bed', at); s = U
    blobs('bedBase', F('bedB', '#5b8ed1', '#5287ca', sheen=0.8), [('ell', (0, 0, 14 * s), (70 * s, 0.42, 14 * s))], G)
    rim = prim('torus', 'fp_bedRim', F('bedR', '#4f80c2', '#4878ba', sheen=0.9), (0, 0, 22 * s), (1, 0.62, 1), parent=G, major_radius=58 * s, minor_radius=14 * s, major_segments=48, minor_segments=16)
    blobs('bedCush', F('bedC', '#7aaad6', '#86b3dc', sheen=1.0, sub=0.2), [('ell', (0, 0.02, 20 * s), (52 * s, 0.32, 9 * s)), ('ell', (-6 * s, 0.0, 25 * s), (40 * s, 0.22, 6 * s))], G)
    for k in range(-3, 4): ball('fp_bedDot', F('bedDot', '#f6efe2', sheen=0.5), (k * 16 * s, -0.43, 9 * s), 2.2 * s, G, (1, 0.5, 1))
    pawprint(F('bedPaw', '#3f6fb0'), G, (0, -0.435, 15 * s), 9 * s)
    return G


def cushion(at):
    """a square mustard floor cushion: stitched edge, a button, red tassels at the corners"""
    G = _g('cushion', at); s = U
    blobs('cush', F('cush', '#f2b452', '#e8a744', sheen=1.0, sub=0.2), [('ell', (0, 0, 11 * s), (32 * s, 0.3, 11 * s)), ('ell', (0, 0, 14 * s), (26 * s, 0.25, 9 * s))], G, res=0.015)
    ball('fp_cushBtn', F('cushBtn', '#c9773a'), (0, -0.05, 22 * s), 2.6 * s, G, (1, 1, 0.5))
    for sx in (-1, 1):
        for sy in (-1, 1): ball('fp_tassel', F('tassel', '#e8604c', sheen=0.8), (sx * 33 * s, sy * 0.27, 7 * s), 3.5 * s, G, (1.4, 1, 0.8))
    return G


def rug(at):
    """an oval rug lying flat: coral border, a cream band, a blue band, a cream middle, little diamonds, fringe at the ends"""
    G = _g('rug', at); s = U; D = 0.33 / 80 / s       # depth over width (the paper one is 160 × 24 seen at a slant)
    for r, col, z in ((80, '#e58a6e', 0.006), (70, '#f6d6a8', 0.009), (54, '#8fb9e2', 0.012), (36, '#fdf3e0', 0.015)):
        prim('cyl', 'fp_rug', F('rug' + col, col, sheen=0.7, bump=0.4), (0, 0, z), (r * s, r * s * D, 0.006), parent=G, vertices=64)
    for k in range(12):
        a = k / 12 * math.tau
        box('rugDia', F('rugDia', '#e58a6e'), (math.cos(a) * 62 * s, math.sin(a) * 62 * s * D, 0.013), (6 * s, 6 * s, 0.004), G, (0, 0, math.pi / 4), bevel=0.003)
    pawprint(F('rugPaw', '#e9a59c'), G, (0, 0, 0.022), 7 * s, plane='XY')
    for sx in (-1, 1):
        for k in range(-3, 4): box('rugFr', F('rugFr', '#f3e3c8'), (sx * 83 * s, k * 0.05, 0.005), (8 * s, 0.008, 0.004), G, bevel=0.002)
    return G


def plant(at):
    """a monstera in a terracotta pot"""
    G = _g('plant', at); s = U
    pot = prim('cone', 'fp_pot', F('pot', '#d9774f', '#cf6c45', sheen=0.4), (0, 0, 16 * s), (1, 1, 1), parent=G, radius1=13 * s, radius2=17 * s, depth=32 * s, vertices=32)
    prim('torus', 'fp_potRim', F('potRim', '#e58a62', sheen=0.4), (0, 0, 33 * s), (1, 1, 1), parent=G, major_radius=17.5 * s, minor_radius=3.4 * s, major_segments=32, minor_segments=10)
    prim('cyl', 'fp_soil', F('soil', '#6b4a33'), (0, 0, 31 * s), (16 * s, 16 * s, 0.01), parent=G, vertices=32)
    L = [(-26, -50, -2.7, 0.05), (24, -56, -0.45, -0.06), (-20, -74, -2.1, 0.1), (16, -82, -1.05, -0.08), (-2, -96, -1.6, 0.0), (6, -64, -1.3, 0.14)]
    leafm = (F('leafA', '#4f9a52', '#5ea35a', sheen=0.8), F('leafB', '#5ea35a', '#4f9a52', sheen=0.8))
    for i, (x, y, a, dy) in enumerate(L):
        tip = Vector((x * s, dy, -y * s)); tube('fp_stem', [(0, 0, 32 * s), (x * 0.4 * s, dy * 0.5, (32 + (-y - 32) * 0.6) * s), tuple(tip)], 0.006, F('stem', '#3f7a46'), G)
        lf = blobs('leaf', leafm[i % 2], [('ell', (0, 0, 0), (18 * s, 0.02, 11 * s))], G); lf.location = tip
        lf.rotation_euler = (0.25 * (1 if dy < 0 else -1), a, 0)
        for t in (-0.5, 0, 0.5):                   # the monstera's slits: pale little notches
            for sd in (-1, 1):
                n = box('leafCut', F('leafCut', '#cfe3b8'), (t * 22 * s, -0.022, sd * 7 * s), (1.4 * s, 0.004, 6 * s), lf, bevel=0.0015)
        box('leafRib', F('leafRib', '#8cc47a'), (0, -0.022, 0), (30 * s, 0.004, 1.2 * s), lf, bevel=0.0015)
    return G


def floorlamp(at):
    """a standing lamp: a round dark foot, a thin pole, a cream shade with red bands (it glows at dusk and night)"""
    G = _g('floorlamp', at); s = U
    prim('cyl', 'fp_lampFoot', F('lampFoot', '#5b4a40', sheen=0.4), (0, 0, 2 * s), (16 * s, 16 * s, 2.5 * s), parent=G, vertices=32, bevel=0.004)
    prim('cyl', 'fp_lampPole', Wd('lampPole', '#7a5a46', '#634838', 14, 'Z'), (0, 0, 61 * s), (1.8 * s, 1.8 * s, 60 * s), parent=G, vertices=12)
    sh = prim('cone', 'fp_lampShade', mat('lampShade', felt, '#f6d79a', '#efcd88', sheen=0.8, sub=0.6), (0, 0, 132 * s), (1, 1, 1), parent=G, radius1=22 * s, radius2=14 * s, depth=28 * s, vertices=40)
    sh.modifiers.new('sol', 'SOLIDIFY').thickness = 0.006
    for z, r in ((119.5, 21.6), (145, 14.2)): prim('torus', 'fp_lampBand', F('lampBand', '#e8604c', sheen=0.8), (0, 0, z * s), (1, 1, 1), parent=G, major_radius=r * s, minor_radius=1.4 * s, major_segments=40, minor_segments=8)
    ball('fp_lampBulb', mat('lampBulb', glow, '#fff1c2', 0.0), (0, 0, 122 * s), 5 * s, G)
    L = bpy.data.lights.new('fp_lampLight', 'POINT'); L.color = lin('#ffcf8a')[:3]; L.shadow_soft_size = 0.15; L.energy = 0
    lo = bpy.data.objects.new('fp_lampLight', L); link(lo); setp(lo, G); lo.location = (0, 0, 118 * s)
    return G


def lowtable(at):
    """a low wooden table; small things stand on it (its top is 33 units up, like the paper one)"""
    G = _g('lowtable', at); s = U; tw = Wd('table', '#c98a52', '#b57a46', 7, 'X')
    box('tableTop', tw, (0, 0, 30 * s), (88 * s, 0.4, 6 * s), G, bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1): box('tableLeg', Wd('tableLeg', '#9a6242', '#87553a', 9, 'Z'), (sx * 34 * s, sy * 0.15, 13.5 * s), (5 * s, 5 * s, 27 * s), G, bevel=0.006)
    box('tableApron', Wd('tableAp', '#8a5a3c', '#7a4e33', 7, 'X'), (0, -0.16, 24.5 * s), (74 * s, 0.02, 5 * s), G, bevel=0.004)
    return G


def bookcase(at):
    """a bookcase full of little books in bright cloth covers (things can stand on top: 112 units up)"""
    G = _g('bookcase', at); s = U; cw = Wd('case', '#a8703f', '#96643a', 7, 'Z'); D = 0.3
    for sx in (-1, 1): box('caseSide', cw, (sx * 30 * s, 0, 56 * s), (4 * s, D, 112 * s), G, bevel=0.006)
    box('caseTop', Wd('caseTop', '#c98f58', '#b57e4c', 7, 'X'), (0, 0, 110 * s), (64 * s, D + 0.01, 4 * s), G, bevel=0.006)
    box('caseBack', F('caseBack', '#6e4426', sheen=0.2), (0, D / 2 - 0.01, 56 * s), (56 * s, 0.01, 110 * s), G, bevel=0.0)
    cols = ['#e8604c', '#5b8ed1', '#f5c04a', '#7fb86a', '#f3b9b0', '#9a6fb0', '#fdf3e0', '#7fa8c9']; r = random.Random(57)
    for (y0, y1) in ((-106, -74), (-70, -40), (-36, -6)):
        box('caseShelf', Wd('caseSh', '#b57a4a', '#a06a40', 7, 'X'), (0, 0, (-y1 - 2) * s), (56 * s, D, 4 * s), G, bevel=0.004)
        x = -26
        while x < 22:
            w = 4 + r.random() * 4; h = (y1 - y0) * (0.66 + r.random() * 0.3)
            if x + w > 26: break
            col = cols[int(r.random() * len(cols))]
            bk = box('caseBook', F('book' + col, col, sheen=0.6), ((x + w / 2) * s, -0.02, (-y1 + h / 2) * s), (w * s, D * 0.75, h * s), G, bevel=0.003)
            box('caseBookL', F('bookLbl', '#fff6e6'), ((x + w / 2) * s, -0.02 - D * 0.375 - 0.001, (-y1 + h - 3.5) * s), (w * s * 0.9, 0.002, 1.4 * s), G, bevel=0.0)
            x += w + 0.6
    box('caseBase', cw, (0, 0, 2 * s), (64 * s, D + 0.01, 4 * s), G, bevel=0.006)
    return G


def wardrobe(at):
    """his little painted wooden wardrobe: two doors with a paw on each, gold knobs, a crest with a red heart, little feet"""
    G = _g('wardrobe', at); s = U; D = 0.42
    body = F('wardB', '#c98b55', '#bf8049', sheen=0.4); door = F('wardD', '#e0a868', '#d69d5c', sheen=0.4); panel = F('wardP', '#d49a5a', sheen=0.3); dark = F('wardK', '#a8703f', sheen=0.3)
    for x in (-23, 25): box('wardFoot', F('wardFoot', '#7a4a2a'), (x * s, 0, 4 * s), (6 * s, 0.3, 8 * s), G, bevel=0.005)
    box('wardBody', body, (0, 0, 67 * s), (68 * s, D, 118 * s), G, bevel=0.01)
    box('wardPlinth', dark, (0, -0.01, 11 * s), (72 * s, D + 0.02, 6 * s), G, bevel=0.006)
    box('wardCornice', dark, (0, -0.01, 128 * s), (76 * s, D + 0.04, 8 * s), G, bevel=0.008)
    crest = shape_prism('fp_wardCrest', [(-30 * s, 0), (30 * s, 0), (18 * s, 10 * s), (-18 * s, 10 * s)], 0.06, body, G, (0, -D / 2 - 0.01, 132 * s), bevel=0.006)
    blobs('wardHeart', F('wardHeart', '#e2574a', sheen=0.8), [('ball', (-2.6 * s, 0, 3 * s), 3.6 * s), ('ball', (2.6 * s, 0, 3 * s), 3.6 * s), ('ell', (0, 0, -0.5 * s), (3.4 * s, 2.5 * s, 4.4 * s))], G, res=0.004).location = (0, -D / 2 - 0.02, 138 * s)
    for d in (-1, 1):
        cx = (-15.5 if d < 0 else 15.5) * s
        box('wardDoor', door, (cx, -D / 2 - 0.006, 66 * s), (29 * s, 0.02, 100 * s), G, bevel=0.006)
        box('wardPanel', panel, (cx, -D / 2 - 0.017, 66 * s), (21 * s, 0.006, 88 * s), G, bevel=0.004)
        pawprint(F('wardPaw', '#a8703f'), G, (cx, -D / 2 - 0.022, 82 * s), 9 * s)
        ball('fp_wardKnob', mat('gold', glossy, '#e2b04a', rough=0.25, coat=0.3), ((-3 if d < 0 else 3) * s, -D / 2 - 0.025, 66 * s), 2.6 * s, G)
    return G


def stump(at):
    """the squirrel's hollow stump: bark, roots, a round dark door, a cut top with rings, moss, a little sign with a nut"""
    G = _g('stump', at); s = U; R = 0.27
    bark = F('bark', '#a8703f', '#93602f', sheen=0.4, bump=0.6, scale=60)
    st = prim('cone', 'fp_stump', bark, (0, 0, 20 * s), (1, 1, 1), parent=G, radius1=26 * s, radius2=23 * s, depth=40 * s, vertices=40)
    r = random.Random(12)
    for k in range(14):                                   # bark ridges
        a = k / 14 * math.tau + r.uniform(-0.1, 0.1)
        box('barkRidge', F('barkD', '#8a5a30', sheen=0.3), (math.cos(a) * 24.6 * s, math.sin(a) * 24.6 * s, 20 * s), (2.4 * s, 2.4 * s, 38 * s), G, (0, 0, a), bevel=0.004)
    for a in (0.3, 2.2, 3.4, 4.6):                       # roots at its feet
        blobs('root', bark, [('ell', (math.cos(a) * 26 * s, math.sin(a) * 26 * s, 2 * s), (9 * s, 5 * s, 4 * s))], G, res=0.008)
    prim('cyl', 'fp_stumpTop', F('stumpTop', '#e3b98a', '#d9ac7a', sheen=0.3), (0, 0, 40 * s), (22.8 * s, 22.8 * s, 0.006), parent=G, vertices=40)
    for rr in (16, 10, 4.5): prim('torus', 'fp_ring', F('ring', '#c9965f'), (0, 0, 40.6 * s), (1, 1, 1), parent=G, major_radius=rr * s, minor_radius=0.6 * s, major_segments=40, minor_segments=6)
    blobs('moss', F('moss', '#7fb86a', '#a8d690', sheen=1.0, bump=0.6, scale=90), [('ell', (-12 * s, -0.03, 42 * s), (10 * s, 7 * s, 3 * s)), ('ell', (-3 * s, -0.05, 43 * s), (8 * s, 6 * s, 2.5 * s))], G, res=0.006)
    prim('cyl', 'fp_stumpDoor', F('stumpDoorR', '#7a4c2a'), (2 * s, -24.5 * s, 22 * s), (11.5 * s, 11.5 * s, 0.012), (math.pi / 2, 0, 0), G, vertices=32)
    prim('cyl', 'fp_stumpHole', F('stumpHole', '#3f2716', sheen=0.0), (2 * s, -25.6 * s, 22 * s), (9.5 * s, 9.5 * s, 0.006), (math.pi / 2, 0, 0), G, vertices=32)
    box('stumpSill', F('stumpDoorR', '#7a4c2a'), (2 * s, -26 * s, 12.6 * s), (20 * s, 0.03, 2 * s), G, bevel=0.003)
    box('stumpSign', F('sign', '#f3e3c0'), (16.5 * s, -25.5 * s, 7.5 * s), (13 * s, 0.012, 9 * s), G, bevel=0.003)
    nut = mat('nut', felt, '#b9814a'); ball('fp_signNut', nut, (16.5 * s, -26.4 * s, 7 * s), 2.6 * s, G, (1, 0.6, 1.2))
    ball('fp_signNutC', F('nutCap', '#7a4c2a'), (16.5 * s, -26.6 * s, 9.2 * s), 2.8 * s, G, (1, 0.6, 0.6))
    return G


def catbed(at):
    """the cat's bed: a round cushion with a soft blue gingham rim and a paw on the front"""
    G = _g('catbed', at); s = U
    def ging(im, dr):
        dr.rectangle((0, 0, 256, 64), fill=(143, 185, 226, 255))
        for x in range(0, 256, 16): dr.rectangle((x, 0, x + 8, 64), fill=(181, 210, 238, 255))
        for y in range(0, 64, 16): dr.rectangle((0, y, 256, y + 8), fill=(181, 210, 238, 120))
    gm = pil_mat('catbedG', (256, 64), ging, sheen=0.9)
    rim = prim('torus', 'fp_catRim', gm, (0, 0, 13 * s), (1, 0.75, 1), parent=G, major_radius=33 * s, minor_radius=11 * s, major_segments=48, minor_segments=16)
    blobs('catBase', F('catBase', '#7aa6d8', sheen=0.8), [('ell', (0, 0, 5 * s), (44 * s, 0.3, 5 * s))], G)
    blobs('catCush', F('catCush', '#fdf3e0', '#f3e3c8', sheen=1.0, sub=0.2), [('ell', (0, 0, 12 * s), (31 * s, 0.22, 6 * s))], G)
    pawprint(F('catPaw', '#fdf3e0'), G, (0, -0.33, 8 * s), 6 * s)
    return G


# ================= wall things (at = on the back wall: the nail, or the middle of a shelf's top) =================
def shelf(at, half):
    """a wall shelf: a board and two brackets; at = the middle of its top"""
    G = _g('shelf', at); s = UW
    box('shelfB', Wd('shelf', '#b57a4a', '#a06a40', 8, 'X'), (0, -0.1, -3 * s), (2 * half * s, 0.2, 6 * s), G, bevel=0.006)
    for x in (-half + 10, half - 10):
        shape_prism('fp_bracket', [(0, 0), (0, -12 * s), (-0.16, 0)], 0.035, Wd('bracket', '#9a6e45', '#86603c', 10, 'Z'), G, (x * s + 0.0175, -0.0, -6 * s), (0, 0, math.pi / 2), bevel=0.004)
    return G


def clock(at):
    """a round wall clock on a nail (its hands are drawn by the page, showing the real time)"""
    G = _g('clock', at); s = UW; cz = -24 * s
    prim('cyl', 'fp_clockRim', Wd('clockRim', '#b57a4a', '#9a6242', 10, 'X'), (0, -0.03, cz), (19 * s, 19 * s, 0.03), (math.pi / 2, 0, 0), G, vertices=48, bevel=0.008)
    prim('cyl', 'fp_clockFace', F('clockFace', '#fdf3e0', sheen=0.4), (0, -0.062, cz), (15 * s, 15 * s, 0.004), (math.pi / 2, 0, 0), G, vertices=48)
    for k in range(12):
        a = k / 12 * math.tau; r0 = 12.5 if k % 3 else 11.0
        box('clockTick', F('tick' + str(k % 3 == 0), '#5b4a40' if k % 3 == 0 else '#c9b49a'), (math.sin(a) * (r0 + 13.8) / 2 * s, -0.067, cz + math.cos(a) * (r0 + 13.8) / 2 * s), ((1.8 if k % 3 == 0 else 1.0) * s, 0.003, (13.8 - r0) * s), G, (0, a, 0), bevel=0.0)
    pawprint(F('clockPaw', '#f0b9ae'), G, (0, -0.067, cz - 7.5 * s), 2.6 * s)
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, -3 * s), 2.2 * s, G, (1, 1, 1))
    return G


def tapestry(at):
    """a small woven hanging on a rod: sky, a sun, blue mountains, a green hill, fringe"""
    G = _g('tapestry', at); s = UW
    def paint(im, dr):
        W, H = 200, 280; k = W / 50
        dr.polygon([(0, 0), (W, 0), (W, H - 16), (W / 2, H), (0, H - 16)], fill=(248, 220, 214, 255))
        dr.rectangle((0, 0, W, 16 * k), fill=(251, 233, 196, 255))
        dr.ellipse(((35 - 7) * k, (20 - 7) * k, (35 + 7) * k, (20 + 7) * k), fill=(245, 192, 74, 255))
        m = [(-26, 52), (-10, 26), (4, 44), (14, 32), (26, 50), (26, 72), (-26, 72)]; dr.polygon([((x + 25) * k, y * k) for x, y in m], fill=(127, 168, 201, 255))
        dr.polygon([((x + 25) * k, y * k) for x, y in [(-10, 26), (-6, 32), (-12, 33)]], fill=(253, 243, 224, 255))
        dr.polygon([((x + 25) * k, y * k) for x, y in [(-26, 58), (-4, 50), (26, 58), (26, 72), (-26, 72)]], fill=(127, 184, 106, 255))
        for y in range(6, 70, 6): dr.line((0, y * k, W, y * k), fill=(255, 255, 255, 70), width=2)
        dr.polygon([(W, H - 16), (W / 2, H), (0, H - 16), (0, H), (W, H)], fill=(0, 0, 0, 0))
    cm = pil_mat('tapestry', (200, 280), paint, sheen=0.8)
    bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.name = 'fp_tapCloth'
    pl.data.materials.append(cm); pl.rotation_euler = (math.pi / 2, 0, 0); pl.scale = (50 * s, 70 * s, 1); setp(pl, G); pl.location = (0, -0.025, -37 * s)
    sub = pl.modifiers.new('sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 4
    sol = pl.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.006
    # (the cloth's own transparency: the cut corners at the bottom)
    nt = cm.node_tree; b = nt.nodes['Principled BSDF']; im_ = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]; nt.links.new(im_.outputs['Alpha'], b.inputs['Alpha'])
    box('tapRod', Wd('tapRod', '#9a6e45', '#86603c', 10, 'X'), (0, -0.03, 1 * s), (60 * s, 0.03, 4 * s), G, bevel=0.008)
    for sx in (-1, 1): ball('fp_tapKnob', F('tapKnob', '#b57a4a'), (sx * 31 * s, -0.03, 1 * s), 3 * s, G)
    for x in range(-22, 23, 4):
        box('tapFringe', F('tapFr', '#f3e3c8'), (x * s, -0.026, -(70 + (1 - abs(x) / 25) * 4 + 4) * s), (1.3 * s, 0.004, 8 * s), G, bevel=0.0)
    tube('fp_tapString', [(-26 * s, -0.02, 0), (0, -0.02, 9 * s), (26 * s, -0.02, 0)], 0.0025, F('string', '#5b4a40'), G)
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, 9 * s), 2 * s, G)
    return G


FRAME_WIN = (-27, 13, 54, 36)            # the window for the postcard (paper units, y down from the nail)
def frame(at):
    """a postcard frame on a string: wood, a cream mount, an empty window (the page draws the postcard behind it)"""
    G = _g('frame', at); s = UW; x, y, w, h = FRAME_WIN
    outer = [(-36 * s, -56 * s), (36 * s, -56 * s), (36 * s, -6 * s), (-36 * s, -6 * s)]
    fr = shape_prism('fp_frame', outer, 0.03, Wd('frame', '#b57a4a', '#a06a40', 10, 'X'), G, (0, -0.035, 0), bevel=0.006)
    mount = shape_prism('fp_mount', [(-31 * s, -51 * s), (31 * s, -51 * s), (31 * s, -11 * s), (-31 * s, -11 * s)], 0.01, F('mount', '#fdf3e0', sheen=0.3), G, (0, -0.04, 0))
    for ob in (fr, mount):
        cut = _rbox('fp_frameCut', None, ((x + w / 2) * s, -0.03, -(y + h / 2) * s), (w * s, 0.2, h * s), G, bevel=0.0); cut.hide_render = True
        m_ = ob.modifiers.new('win', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = cut; m_.solver = 'EXACT'
    tube('fp_frameString', [(-22 * s, -0.02, -8 * s), (0, -0.02, 1 * s), (22 * s, -0.02, -8 * s)], 0.0025, F('string', '#5b4a40'), G)
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, 1 * s), 1.8 * s, G)
    return G


def book(at):
    """'Parker Sees the World' standing: a blue cloth cover, a little window with a hill and the sun, a title label"""
    G = _g('book', at); s = UW
    box('bookCover', F('bookCover', '#4f7fb8', '#4a78ae', sheen=0.6), (0, 0, 19 * s), (26 * s, 0.07, 38 * s), G, bevel=0.006)
    box('bookPages', F('bookPages', '#fbf3e4'), (1 * s, 0.0, 19 * s), (25 * s, 0.062, 36.5 * s), G, bevel=0.002)
    box('bookSpine', F('bookSpine', '#3b6597', sheen=0.5), (-11.5 * s, -0.001, 19 * s), (4 * s, 0.072, 38.2 * s), G, bevel=0.004)
    def paint(im, dr):
        dr.rectangle((0, 0, 160, 130), fill=(255, 246, 230, 255)); dr.rectangle((8, 8, 152, 122), fill=(191, 226, 244, 255))
        dr.ellipse((-20, 80, 200, 190), fill=(140, 192, 106, 255)); dr.ellipse((100, 22, 128, 50), fill=(255, 240, 176, 255))
    win = pil_mat('bookWin', (160, 130), paint)
    bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.name = 'fp_bookWin'; pl.data.materials.append(win)
    pl.rotation_euler = (math.pi / 2, 0, 0); pl.scale = (18 * s, 15 * s, 1); setp(pl, G); pl.location = (2 * s, -0.037, 26.5 * s)
    box('bookLabel', F('bookLabel', '#fffaf0'), (2 * s, -0.037, 13.5 * s), (16 * s, 0.003, 5 * s), G, bevel=0.001)
    box('bookLabelL', F('bookLabelL', '#b9705f'), (2 * s, -0.039, 13.6 * s), (12 * s, 0.002, 1.2 * s), G, bevel=0.0)
    box('bookRibbon', F('ribbon', '#e2574a', sheen=0.7), (6 * s, -0.01, -1.5 * s), (2 * s, 0.006, 5 * s), G, bevel=0.0)
    return G


# ================= who lives in them (js/homes.js): the cat asleep in her bed, the squirrel looking out =================
# drawn over (and instead of) the bed / the stump, at the same point, so each is the whole thing again with them in it
def catbed_cat(at, state):
    import visitors
    G = catbed(at); C = visitors.cat_curl(Vector(at) + Vector((0, 0.0, 0.1)), state); C.scale = (1.15, 1.15, 1.15); MADE.append(C)
    return G


def stump_peek(at, k):
    import visitors
    G = stump(at); s = U
    P_ = visitors.sq_peek(Vector(at) + Vector((2 * s, -24.5 * s - (0.07 if k else 0.012), 22 * s)), k); P_.scale = (1.25, 1.25, 1.25); MADE.append(P_)
    return G


def stash_nuts(at, n):
    import visitors
    S_ = visitors.stash(Vector(at), n); S_.scale = (1.25, 1.25, 1.25); MADE.append(S_); return S_



# ================= made from his friends' gifts (js/craft.js, the user 2026-12-17): flowers and pine cones, 20 and 40 =================
DRY = ['#d9a0a6', '#a98ad8', '#e8c77a', '#f3e6cc', '#e0b08a']
def _flower(G, at, r, col, i):
    """a little dried flower head facing the camera a bit: five petals round a golden middle"""
    x, y, z = at
    for k in range(5):
        a = k / 5 * 2 * math.pi + i
        ball('fp_dfPetal', F('dfP' + col, col, sheen=0.7, bump=0.3), (x + math.cos(a) * r, y - 0.004, z + math.sin(a) * r), r * 0.75, G, (1, 0.45, 1))
    ball('fp_dfMid', F('dfMid', '#e9b949', sheen=0.5), (x, y - 0.012, z), r * 0.55, G)
def _bouquet(G, base, n, spread, h, s, seed):
    """dried flowers and a few wheat-like sprigs fanning up out of a pot at `base` (paper units s)"""
    rnd = random.Random(seed); bx, by, bz = base
    for i in range(n):
        a = (i / max(1, n - 1) - 0.5) * spread + rnd.uniform(-0.12, 0.12); L = h * rnd.uniform(0.78, 1.0)
        tip = (bx + math.sin(a) * L * 0.62, by + rnd.uniform(-0.03, 0.02), bz + math.cos(a) * L)
        mid = (bx + math.sin(a) * L * 0.25, by, bz + math.cos(a) * L * 0.5)
        tube('fp_dfStem', [(bx, by, bz), mid, tip], 0.0035, F('dfStem', '#8f9a5e', sheen=0.4), G)
        if i % 4 == 3:                             # a sprig: little seed heads up the top of the stem
            for k in range(5):
                t = 0.72 + k * 0.06; p = (bx + math.sin(a) * L * 0.62 * t, by, bz + math.cos(a) * L * t)
                ball('fp_dfSeed', F('dfSeed', '#dcbf7e', sheen=0.5), p, 2.2 * s, G, (0.7, 0.7, 1.3))
        else: _flower(G, tip, rnd.uniform(3.2, 4.4) * s, DRY[(i * 3 + seed) % len(DRY)], i)
        if i % 3 == 1: ball('fp_dfLeaf', F('dfLeaf', '#9aa56a', sheen=0.4), mid, 3 * s, G, (1.6, 0.4, 0.7))


def driedflowers(at):
    """20 flowers: a little cream jug with a blue band, full of dried flowers (stands on a shelf, like his souvenirs)"""
    G = _g('driedflowers', at); s = UW; jm = F('jug', '#f4ead8', '#efe2cc', sheen=0.5, bump=0.15)
    blobs('jug', jm, [('ell', (0, 0, 9 * s), (9 * s, 7 * s, 9 * s)), ('ell', (0, 0, 18 * s), (5.5 * s, 4.5 * s, 4 * s))], G, res=0.008)
    prim('torus', 'fp_jugRim', jm, (0, 0, 21.5 * s), (1, 0.85, 1), parent=G, major_radius=5.5 * s, minor_radius=1.3 * s, major_segments=24, minor_segments=8)
    prim('torus', 'fp_jugBand', F('jugBand', '#6f9ccf', sheen=0.6), (0, 0, 10 * s), (1, 0.8, 1), parent=G, major_radius=9.1 * s, minor_radius=0.9 * s, major_segments=32, minor_segments=6)
    _bouquet(G, (0, 0, 20 * s), 9, 1.3, 30 * s, s, 2)
    return G


def flowerbasket(at):
    """40 flowers: a round wicker basket on the floor brimming with dried flowers"""
    G = _g('flowerbasket', at); s = U; wk = F('wicker', '#c9955a', '#b88448', sheen=0.4, bump=0.6, scale=90)
    prim('cone', 'fp_bask', wk, (0, 0, 12 * s), (1, 0.8, 1), parent=G, radius1=17 * s, radius2=21 * s, depth=24 * s, vertices=40)
    for k in range(5):                              # the weave: rings round it
        z = 3 * s + k * 5 * s; r = 17 * s + (21 - 17) * s * (z / (24 * s))
        prim('torus', 'fp_baskRing', F('wicker2', '#b07a42', sheen=0.4, bump=0.5), (0, 0, z), (1, 0.8, 1), parent=G, major_radius=r + 0.004, minor_radius=1.3 * s, major_segments=48, minor_segments=8)
    prim('torus', 'fp_baskRim', wk, (0, 0, 24 * s), (1, 0.8, 1), parent=G, major_radius=21 * s, minor_radius=2.2 * s, major_segments=48, minor_segments=10)
    _bouquet(G, (0, 0.03, 16 * s), 15, 2.0, 40 * s, s, 5)
    _bouquet(G, (0, -0.06, 18 * s), 7, 1.4, 26 * s, s, 8)
    return G


def _pinecone(G, at, s, tilt=0.0, k=1.0):
    """a felt pine cone hanging tip down from its stem at `at`"""
    C = empty('fp_pc', tuple(at), G, (0, tilt, 0)); pc = F('pine', '#9a643a', '#7f512e', sheen=0.4, bump=0.5); pc2 = F('pine2', '#b27a48', sheen=0.4, bump=0.5)
    n = 6
    for i in range(n):
        z = -(1.5 + i * 2.1) * s * k; rr = (3.6 * math.sin(math.pi * (n - i - 0.3) / (n + 0.4)) + 0.8) * s * k
        prim('cone', 'fp_pcRing', pc if i % 2 else pc2, (0, 0, z), (1, 0.85, 1), (0, 0, i * 0.5), C, radius1=rr, radius2=rr * 0.3, depth=2.6 * s * k, vertices=8)
    tube('fp_pcStem', [(0, 0, 0), (0, 0, 1.2 * s * k)], 0.0045, F('twig', '#7a5236'), C)
    return C


def pinestring(at):
    """20 pine cones: a string of them across the wall, hung from two nails, the cones at different lengths"""
    G = _g('pinestring', at); s = UW; tw = F('twine', '#c9a77a', sheen=0.5)
    pts = [(x * s, -0.02, -(4 + 9 * (1 - (x / 38) ** 2)) * s) for x in range(-38, 39, 4)]
    tube('fp_twine', pts, 0.0025, tw, G)
    for sx in (-1, 1): ball('fp_nail', F('nail', '#5b4a40'), (sx * 38 * s, -0.01, -4 * s), 1.8 * s, G)
    for j, x in enumerate((-28, -18, -8, 2, 12, 22, 31)):
        top = -(4 + 9 * (1 - (x / 38) ** 2)) * s; drop = (5, 10, 7, 12, 6, 9, 5)[j] * s
        tube('fp_pcDrop', [(x * s, -0.02, top), (x * s, -0.022, top - drop)], 0.0018, tw, G)
        _pinecone(G, (x * s, -0.026, top - drop), s, tilt=(j % 3 - 1) * 0.12, k=1.05 + 0.12 * (j % 2))
    return G


def pinewreath(at):
    """40 pine cones: a round wreath of them with a few dried flowers and a red felt bow, on a ribbon from a nail"""
    G = _g('pinewreath', at); s = UW; R = 20 * s; cz = -34 * s
    prim('torus', 'fp_wrBase', F('wrBase', '#7a8a52', '#6f7f48', sheen=0.4, bump=0.6), (0, -0.02, cz), (1, 1, 1), (math.pi / 2, 0, 0), G, major_radius=R, minor_radius=4 * s, major_segments=48, minor_segments=12)
    for i in range(14):                         # lying round the ring, one after another, a little in and out
        a = i / 14 * 2 * math.pi + 0.15; rr = R + (1.5 if i % 2 else -1.5) * s
        p = (math.cos(a) * rr, -0.09 - (i % 2) * 0.012, cz + math.sin(a) * rr)
        C = _pinecone(G, p, s, k=0.85); C.rotation_euler = (0, -a + (0.35 if i % 2 else -0.2), 0)
    rnd = random.Random(4)
    for i in range(4):                          # a few dried flowers among them (fewer than the cones: it's the cones' wreath)
        a = i / 4 * 2 * math.pi + 0.9; p = (math.cos(a) * (R - 3 * s), -0.125, cz + math.sin(a) * (R - 3 * s))
        _flower(G, p, 3.0 * s, DRY[i % len(DRY)], i)
    bm = F('bow', '#d9483a', sheen=0.9)
    top = (0, -0.12, cz + R + 2 * s)
    for sx in (-1, 1):
        ball('fp_bowLoop', bm, (top[0] + sx * 5 * s, top[1], top[2] + 1 * s), 4.5 * s, G, (1.2, 0.5, 0.8))
        tube('fp_bowTail', [top, (sx * 4 * s, -0.12, top[2] - 7 * s), (sx * 7 * s, -0.118, top[2] - 12 * s)], 0.0055, bm, G)
    ball('fp_bowKnot', bm, top, 2.6 * s, G, (1, 0.7, 1))
    tube('fp_wrRibbon', [(0, -0.02, 0), (0, -0.03, cz + R)], 0.004, bm, G)
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, 0), 1.8 * s, G)
    return G


# ---- smooth pebbles (the sparrow's, the cat's, the squirrel's): 20 → three painted as the friends who brought them, 40 → a pebble picture ----
def _paint(name, col): return mat('pt' + name, felt, col, sheen=0.35, bump=0.06, scale=260)
def _on_stone(c, r, x, z, lift=0.0015):
    """a point on the front of an upright stone (centre c, radii r): where a dab of paint goes"""
    u, w = (x - c[0]) / r[0], (z - c[2]) / r[2]; k = max(0.0, 1 - u * u - w * w)
    return (x, c[1] - r[1] * math.sqrt(k) - lift, z)
def _dab(G, name, col, c, r, x, z, rx, rz, rot=0.0, lift=0.0015):
    p = _on_stone(c, r, x, z, lift); ob = ball('fp_dab', _paint(name, col), p, 1.0, G, (rx, 0.0016, rz)); ob.rotation_euler = (0, rot, 0); return ob


def paintedpebbles(at):
    """20 pebbles: three smooth stones standing in a row, painted as the friends who brought them — the sparrow, the squirrel, the cat"""
    G = _g('paintedpebbles', at); s = UW; INKc = '#3a2c28'
    # the sparrow: a tan stone, a brown cap, white cheeks, an orange beak, a wing
    c, r = (-17 * s, 0, 7 * s), (7.5 * s, 4.5 * s, 7 * s)
    ball('fp_pebS', _paint('sp', '#d9b48a'), c, 1.0, G, r)
    _dab(G, 'spCap', '#8a5a3a', c, r, -16 * s, 11.5 * s, 4.5 * s, 2.2 * s)
    for sx in (-1, 1): _dab(G, 'spCheek', '#fbf3e4', c, r, (-17 + sx * 3.4) * s, 7 * s, 1.8 * s, 1.5 * s, lift=0.002)
    for sx in (-1, 1): _dab(G, 'ink', INKc, c, r, (-17 + sx * 2.1) * s, 8.5 * s, 0.75 * s, 0.85 * s, lift=0.0025)
    _dab(G, 'spBeak', '#f0913a', c, r, -17 * s, 6.3 * s, 1.3 * s, 0.9 * s, lift=0.0025)
    _dab(G, 'spWing', '#a8764c', c, r, -21.5 * s, 3.4 * s, 2.4 * s, 1.6 * s, 0.5)
    # the squirrel: an orange stone, cream tummy, round ears, a painted tail curling up one side
    c, r = (0, 0.002, 8.5 * s), (7 * s, 4.6 * s, 8.5 * s)
    ball('fp_pebQ', _paint('sq', '#d98a4a'), c, 1.0, G, r)
    _dab(G, 'sqTum', '#f6e2c2', c, r, 0.5 * s, 4.5 * s, 3.3 * s, 3.4 * s)
    for sx in (-1, 1): _dab(G, 'sqEar', '#a8582a', c, r, sx * 3.6 * s, 15 * s, 1.3 * s, 1.5 * s, lift=0.002)
    for sx in (-1, 1): _dab(G, 'ink', INKc, c, r, sx * 2.1 * s, 10.8 * s, 0.75 * s, 0.85 * s, lift=0.0025)
    _dab(G, 'ink', INKc, c, r, 0, 9.2 * s, 0.7 * s, 0.5 * s, lift=0.0025)
    for k, (x, z, rr) in enumerate(((5.2, 4, 1.4), (5.8, 7, 1.5), (5.4, 10.2, 1.4), (4.2, 12.6, 1.1))): _dab(G, 'sqTail', '#a8582a', c, r, x * s, z * s, rr * s, rr * s, lift=0.002)
    # the cat: a ginger stone, stripes, white muzzle, pointed ears, a blue collar with a gold bell
    c, r = (17 * s, 0, 7.5 * s), (7.5 * s, 4.5 * s, 7.5 * s)
    ball('fp_pebC', _paint('ca', '#f0a35a'), c, 1.0, G, r)
    for sx in (-1, 1): _dab(G, 'caEar', '#d27b38', c, r, (17 + sx * 3.8) * s, 13.2 * s, 1.5 * s, 1.9 * s, -sx * 0.35, lift=0.002)
    for k in (-1, 0, 1): _dab(G, 'caStripe', '#d27b38', c, r, (17 + k * 1.8) * s, 13.0 * s, 0.6 * s, 1.4 * s, k * 0.2, lift=0.002)
    _dab(G, 'caMuz', '#fdebd2', c, r, 17 * s, 7.2 * s, 2.8 * s, 1.9 * s, lift=0.002)
    for sx in (-1, 1): _dab(G, 'ink', INKc, c, r, (17 + sx * 2.4) * s, 9.4 * s, 0.75 * s, 0.85 * s, lift=0.0025)
    _dab(G, 'caNose', '#e98a8a', c, r, 17 * s, 7.9 * s, 0.7 * s, 0.5 * s, lift=0.003)
    _dab(G, 'caCollar', '#4f8fd6', c, r, 17 * s, 4.4 * s, 4.6 * s, 0.7 * s, lift=0.002)
    _dab(G, 'caBell', '#f5c04a', c, r, 17 * s, 3.4 * s, 0.9 * s, 0.9 * s, lift=0.003)
    return G


# the pebble picture: pebbles glued on a linen board in a wooden frame. (u, v) on the board, v up from its middle, paper units
PEB_COL = {'ink': '#3a2c28', 'sp': '#c89a6c', 'spD': '#8a5a3a', 'spW': '#fbf3e4', 'beak': '#f0913a', 'sq': '#d98a4a', 'sqD': '#a8582a', 'sqT': '#f6e2c2',
           'ca': '#f0a35a', 'caD': '#d27b38', 'caW': '#fdebd2', 'blue': '#4f8fd6', 'gold': '#f5c04a', 'grass': '#8fb26a', 'pk': '#fbf8f2', 'pk2': '#f1ece2', 'pkTail': '#f3eee4', 'pkEar': '#f2cfb4', 'pkCheek': '#f4a7a7', 'pkHar': '#e0594f', 'grass2': '#7aa35a',
           'wall': '#c2bcb2', 'wall2': '#b0a99e', 'roof': '#d9774f', 'roof2': '#c9663f', 'door': '#8a5a3a', 'win': '#f6d98a', 'sun': '#f5c04a', 'sun2': '#f2b23a'}
def _figure(who, k, ox, oy):
    """one of them in pebbles — the sparrow, the squirrel, the cat, or Parker — centred at ox, standing at oy, size k"""
    P = []
    def a(col, u, v, ru, rv, rot=0.0): P.append((col, ox + u * k, oy + v * k, ru * k, rv * k, rot))
    if who == 'sp':
        a('sp', -3, 6, 6.5, 5, 0.15); a('spD', -5, 7, 3.8, 2.8, 0.4); a('sp', 2.5, 12.5, 4, 3.8); a('spD', 2.5, 15.4, 3, 1.4)
        a('spW', 3.5, 11.6, 1.6, 1.3); a('ink', 4, 13, 0.8, 0.8); a('beak', 6.6, 12.2, 1.6, 0.9); a('spD', -9.5, 8.5, 3, 1.4, -0.5)
        a('beak', -3, 0.6, 0.5, 1.2); a('beak', -0.5, 0.6, 0.5, 1.2)
    elif who == 'sq':
        a('sq', 0, 7, 5.4, 6.6); a('sqT', 1.2, 6, 3, 4.4); a('sq', 1.5, 16, 4.4, 4); a('sqD', -0.6, 20.4, 1.3, 1.9); a('sqD', 3.6, 20.4, 1.3, 1.9)
        a('ink', 3.2, 16.6, 0.8, 0.8); a('ink', 5.6, 15.4, 0.6, 0.5)
        for u, v, r in ((-6.5, 4, 3.2), (-8.4, 9.5, 3.4), (-7.8, 15, 3.2), (-5.2, 19.2, 2.6), (-2.6, 21.6, 1.8)): a('sqD' if v > 14 else 'sq', u, v, r, r)
    elif who == 'ca':
        a('ca', 0, 6.5, 6.4, 5.8); a('ca', 0.5, 15.5, 4.8, 4.4); a('caD', -2.4, 20.2, 1.5, 2.2, 0.35); a('caD', 3.4, 20.2, 1.5, 2.2, -0.35)
        a('caW', 0.8, 13.8, 2.1, 1.4); a('ink', -1, 16.2, 0.75, 0.8); a('ink', 2.4, 16.2, 0.75, 0.8); a('blue', 0.5, 11.4, 3.6, 0.8); a('gold', 0.5, 10.4, 0.9, 0.9)
        for u, v in ((6.5, 3.5), (8.2, 6.5), (8.6, 9.8), (7.6, 12.6)): a('caD', u, v, 1.6, 1.6)
        a('caD', -2, 7.5, 0.6, 2.4); a('caD', 1.5, 7.5, 0.6, 2.4)
    elif who == 'pk':                               # Parker, sitting, facing us: white pebbles, cream inside his ears, pink cheeks, his harness
        a('pkTail', 7.2, 7.5, 3.4, 3.2); a('pk', 0, 7.5, 7.2, 7.6); a('pk2', -3, 1.2, 2.6, 1.6); a('pk2', 3, 1.2, 2.6, 1.6)
        a('pkHar', 0, 12.6, 5.6, 1.0); a('blue', -2.6, 8.6, 0.9, 3.4, 0.35); a('gold', 2.6, 8.6, 0.9, 3.4, -0.35)
        a('pk2', -5.4, 24.4, 2.9, 2.4, 0.3); a('pk2', 5.4, 24.4, 2.9, 2.4, -0.3); a('pk2', -6.1, 26.6, 1.5, 1.7, 0.4); a('pk2', 6.1, 26.6, 1.5, 1.7, -0.4)
        a('pk', 0, 19, 8.4, 6.8)
        a('pkEar', -5.6, 25.0, 1.2, 1.5, 0.3); a('pkEar', 5.6, 25.0, 1.2, 1.5, -0.3); a('pkEar', -2.6, 22.6, 1.1, 0.7); a('pkEar', 2.6, 22.6, 1.1, 0.7)
        a('ink', -3.2, 19.4, 0.95, 1.05); a('ink', 3.2, 19.4, 0.95, 1.05); a('ink', 0, 17.2, 1.0, 0.7)
        a('pkCheek', -5.4, 16.8, 1.5, 1.0); a('pkCheek', 5.4, 16.8, 1.5, 1.0)
    return P


def pebbleart(at, scene='friends'):
    """40 pebbles: a picture made of pebbles in a wooden frame — the three friends (and, in the other version, the little house and the sun)"""
    G = _g('pebbleart', at); s = UW
    outer = [(-38 * s, -62 * s), (38 * s, -62 * s), (38 * s, -6 * s), (-38 * s, -6 * s)]
    fr = shape_prism('fp_paFrame', outer, 0.03, Wd('frame', '#b57a4a', '#a06a40', 10, 'X'), G, (0, -0.035, 0), bevel=0.006)
    cut = _rbox('fp_paCut', None, (0, -0.03, -34 * s), (68 * s, 0.2, 48 * s), G, bevel=0.0); cut.hide_render = True
    m_ = fr.modifiers.new('win', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = cut; m_.solver = 'EXACT'
    box('paBoard', F('linen', '#efe4cf', '#e6d9c0', sheen=0.4, bump=0.5, scale=260), (0, -0.032, -34 * s), (70 * s, 0.01, 50 * s), G, bevel=0.0)
    cz = -34 * s; P = []
    def a(col, u, v, ru, rv, rot=0.0): P.append((col, u, v, ru, rv, rot))
    if scene == 'house':
        for j in range(4):                          # the house: a block of grey wall pebbles, a roof of red pebbles in rows, a door, a window
            for i in range(5): a('wall' if (i + j) % 2 else 'wall2', -27 + i * 4.3 + (j % 2) * 0.6, -9.5 + j * 3.9, 2.3, 2.0)
        for r_, (n, v) in enumerate(((7, 7.3), (5, 10.4), (3, 13.3), (1, 16))):
            for i in range(n): a('roof' if (i + r_) % 2 else 'roof2', -18.4 + (i - (n - 1) / 2) * 4.0, v, 2.4, 1.7)
        a('door', -16.6, -8.2, 1.9, 3.1); a('gold', -15.6, -8.2, 0.5, 0.5); a('win', -23.2, -2.6, 1.7, 1.6); a('win', -10.6, -2.6, 1.7, 1.6)
        a('sun', 23, 14, 3.6, 3.6)
        for k in range(8): t = k / 8 * 2 * math.pi; a('sun2', 23 + math.cos(t) * 6.2, 14 + math.sin(t) * 6.2, 1.0, 1.0)
        for who, x in (('pk', -3.5), ('sp', 8.5), ('sq', 18), ('ca', 28)): P += _figure(who, 0.58 if who == 'pk' else 0.46, x, -12.5)
        gv = -13
    else:
        for who, x in (('sp', -28), ('sq', -11.5), ('pk', 5), ('ca', 23)): P += _figure(who, 0.86, x, -11.5)
        for u, v, col in ((-32, -11, 'roof'), (-19, -11.5, 'win'), (13, -11, 'roof'), (31, -11.5, 'win')):          # little pebble flowers in the grass
            for k in range(5): t = k / 5 * 2 * math.pi; a(col, u + math.cos(t) * 1.3, v + 2 + math.sin(t) * 1.3, 0.9, 0.9)
            a('gold', u, v + 2, 0.6, 0.6)
        a('roof2', 3, 19.5, 1.8, 1.6, 0.6); a('roof2', 4.9, 19.5, 1.8, 1.6, -0.6); a('roof2', 3.95, 17.9, 1.5, 1.6)       # a pebble heart above them
        gv = -13
    for i in range(19): P.append(('grass' if i % 2 else 'grass2', -32 + i * 3.55, gv - 2 + (i % 3) * 0.6, 1.9, 1.3, 0.2 * (i % 3 - 1)))      # a row of green pebbles: the grass
    for col, u, v, ru, rv, rot in P:
        d = 0.012 if col in ('ink', 'beak', 'gold', 'win') and ru < 2 else 0.009
        ob = ball('fp_paPeb', mat('pa' + col, felt, PEB_COL[col], sheen=0.45, bump=0.2, scale=180), (u * s, -0.042 - (0.006 if ru < 2 else 0), cz + v * s), 1.0, G, (ru * s, d, rv * s))
        ob.rotation_euler = (0, rot, 0)
    tube('fp_paString', [(-24 * s, -0.02, -8 * s), (0, -0.02, 1 * s), (24 * s, -0.02, -8 * s)], 0.0025, F('string', '#5b4a40'), G)
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, 1 * s), 1.8 * s, G)
    return G

# what render_room.py makes: name -> (builder, kind, box (half width, height above / below the point) in paper units)

# ---- the fireplace (the user's wish, 2026-12-21: a fireplace for his room; it burns in winter) ----
# red felt bricks, a cream stone mantel shelf (small things stand on it: 104 units up), a dark firebox with logs and embers,
# a hearth stone in front. The flames are the yard fire's (blender/warmth.py flame0-5): the page plays them in the firebox.
FIREBOX = (0, 10, 46, 40)                                # the firebox opening: middle x, bottom, width, height (units)
def fireplace(at):
    G = _g('fireplace', at); s = U; D = 0.32; r = random.Random(41)
    mortar = F('fpMortar', '#e8d8c6', sheen=0.5)
    box('fpBody', mortar, (0, 0, 50 * s), (92 * s, D, 100 * s), G, bevel=0.01)
    bx, bb, bw, bh = FIREBOX
    for row in range(12):                                     # bricks, a row at a time, the opening left clear
        z = 4 + row * 8.2; off = 0 if row % 2 else 7
        x = -46 + off - 14
        while x < 46:
            x0, x1 = max(x, -45.5), min(x + 13, 45.5)
            inside = z + 7 > bb and z < bb + bh + bw / 6 + 2 and x1 > bx - bw / 2 - 2 and x0 < bx + bw / 2 + 2
            if x1 - x0 > 3 and not inside:
                col = r.choice(['#c8664a', '#bf5c42', '#d07452', '#b8563e'])
                box('fpBrick', F('brick' + col, col, sheen=0.6, bump=0.5), ((x0 + x1) / 2 * s, -D / 2 - 0.006, (z + 3.5) * s), ((x1 - x0) * s, 0.02, 7 * s), G, bevel=0.004)
            x += 14
    # the firebox: a rounded-top opening, dark and sooty inside, a stone arch around it
    box('fpBox', F('fpSoot', '#2a2024', sheen=0.2), (bx * s, -D / 2 - 0.006, (bb + bh / 2) * s), (bw * s, 0.01, bh * s), G, bevel=0.0)
    prim('cyl', 'fp_fpBoxTop', F('fpSoot', '#2a2024', sheen=0.2), (bx * s, -D / 2 - 0.006, (bb + bh) * s), (bw / 2 * s, bw / 6 * s, 0.005), (math.pi / 2, 0, 0), G, vertices=32)
    stone = F('fpStone', '#efe4d2', '#e6d8c2', sheen=0.7, bump=0.5)
    for sx in (-1, 1): box('fpJamb', stone, ((bx + sx * (bw / 2 + 3)) * s, -D / 2 - 0.016, (bb + bh / 2) * s), (6 * s, 0.03, (bh + 2) * s), G, bevel=0.006)
    arch = [((bx + math.cos(a) * (bw / 2 + 3)) * s, -D / 2 - 0.02, (bb + bh + math.sin(a) * (bw / 6 + 3)) * s) for a in [k / 12 * math.pi for k in range(13)]]
    tube('fp_fpArch', arch, 3 * s, stone, G)
    # logs and embers in it
    bark = F('fpBark', '#7a4e30', '#6a4228', sheen=0.6, bump=0.6); end = F('fpEnd', '#d9b07a', sheen=0.5)
    for (x, z, rz, L) in ((-4, bb + 5, 0.12, 34), (5, bb + 5, -0.1, 32), (0, bb + 11, 0.02, 28)):
        prim('cyl', 'fp_fpLog', bark, (x * s, -D / 2 - 0.03, z * s), (3.6 * s, 3.6 * s, L / 2 * s), (0, math.pi / 2, rz), G, vertices=20, bevel=0.006)
        for sd in (-1, 1): prim('cyl', 'fp_fpLogEnd', end, ((x + sd * L / 2 * math.cos(rz)) * s, -D / 2 - 0.03, (z - sd * L / 2 * math.sin(rz)) * s), (3.2 * s, 3.2 * s, 0.3 * s), (0, math.pi / 2, rz), G, vertices=20)
    for i, x in enumerate((-14, -6, 2, 9, 15)):
        prim('sphere', 'fp_fpEmber', F('fpEmb' + str(i % 2), '#ff7a2a' if i % 2 else '#ffb84a', sheen=0.3, emit=3.0), (x * s, -D / 2 - 0.055, (bb + 2) * s), (3 * s, 2.4 * s, 1.6 * s), parent=G, segments=12, ring_count=8)
    # the mantel shelf and the hearth stone
    box('fpMantel', Wd('fpMantel', '#a8703f', '#96643a', 7, 'X'), (0, -0.02, 101 * s), (104 * s, D + 0.06, 6 * s), G, bevel=0.008)
    for sx in (-1, 1): box('fpCorbel', Wd('fpMantel', '#a8703f', '#96643a', 7, 'X'), (sx * 40 * s, -D / 2 - 0.02, 95 * s), (6 * s, 0.05, 8 * s), G, bevel=0.006)
    box('fpHearth', stone, (0, -0.08, 2 * s), (104 * s, D + 0.16, 4 * s), G, bevel=0.008)
    return G


def fpstocking(at):
    """a red felt stocking with a white cuff and a little gift peeping out, hung from the mantel at Christmas (at = its hook)"""
    G = _g('fpstocking', at); s = UW
    red = F('fpstRed', '#c8322e', '#b82a28', sheen=0.8); wh = F('fpstCuff', '#fbf8f3', sheen=1.0, bump=0.8, scale=200)
    blobs('fpstLeg', red, [('ell', (0, 0, -16 * s), (6 * s, 4 * s, 11 * s)), ('ell', (4 * s, 0, -26 * s), (9 * s, 4.4 * s, 4.6 * s))], G, res=0.006)
    prim('cyl', 'fp_fpstCuff', wh, (0, 0, -4 * s), (7 * s, 5 * s, 3 * s), parent=G, vertices=24, bevel=0.004)
    box('fpstGift', F('fpstGift', '#4f7fc4', sheen=0.6), (-1 * s, 0.004, 1 * s), (5 * s, 4 * s, 5 * s), G, (0, 0.2, 0.3), bevel=0.003)
    tube('fp_fpstLoop', [(0, 0, -1 * s), (0, 0, 2 * s)], 0.6 * s, F('fpstRed', '#c8322e', '#b82a28', sheen=0.8), G)
    return G


# ================= more furniture (the user's wish, 2026-12-25: more to arrange) =================
def _plane(name, m, c, w, h, G, y=-0.02):
    bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.name = 'fp_' + name
    pl.data.materials.append(m); pl.rotation_euler = (math.pi / 2, 0, 0); pl.scale = (w, h, 1); setp(pl, G); pl.location = (c[0], y, c[1])
    return pl


def rockingchair(at):
    """a wooden rocking chair with a knitted blanket over its back (his: he lies down beside it)"""
    G = _g('rockingchair', at); s = U; wd = Wd('rock', '#b8834f', '#a5743f', 8, 'Z'); wd2 = Wd('rockS', '#c99358', '#b58048', 8, 'X')
    for sx in (-1, 1):                                       # the rockers: two curved runners, front to back
        tube('fp_rocker', [(sx * 22 * s, -0.17 + 0.34 * k / 10, (2.2 + ((k - 5) / 5) ** 2 * 7) * s) for k in range(11)], 2.2 * s, wd, G)
        for (y, z0) in ((-0.1, 6), (0.1, 6)): tube('fp_rockLeg', [(sx * 22 * s, y, z0 * s), (sx * 22 * s, y * 0.9, 38 * s)], 2 * s, wd, G)
        tube('fp_rockArm', [(sx * 23 * s, -0.13, 56 * s), (sx * 23 * s, 0.1, 58 * s)], 2.2 * s, wd, G)
        tube('fp_rockArmP', [(sx * 23 * s, -0.11, 39 * s), (sx * 23 * s, -0.12, 56 * s)], 1.8 * s, wd, G)
    box('rockSeat', wd2, (0, 0, 40 * s), (48 * s, 0.26, 4 * s), G, bevel=0.008)
    for sx in (-1, 1): tube('fp_rockPost', [(sx * 21 * s, 0.13, 40 * s), (sx * 20 * s, 0.17, 92 * s)], 2.2 * s, wd, G)
    box('rockTop', wd2, (0, 0.17, 90 * s), (46 * s, 0.03, 6 * s), G, bevel=0.008)
    for x in (-12, -4, 4, 12): box('rockSlat', wd2, (x * s, 0.155, 66 * s), (4 * s, 0.02, 44 * s), G, bevel=0.004)
    # the blanket: draped over the back and down onto the seat, cream with red and mint bands
    def paint(im, dr):
        W, H = 128, 256; dr.rectangle((0, 0, W, H), fill=(248, 238, 220, 255))
        for k, col in ((40, (232, 110, 96, 255)), (120, (156, 206, 186, 255)), (200, (232, 110, 96, 255))): dr.rectangle((0, k, W, k + 14), fill=col)
        for y in range(0, H, 6): dr.line((0, y, W, y), fill=(255, 255, 255, 60), width=1)
    cm = pil_mat('rockBlanket', (128, 256), paint, sheen=1.0)
    bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.name = 'fp_rockBlanket'; pl.data.materials.append(cm)
    pl.scale = (40 * s, 60 * s, 1); setp(pl, G); pl.location = (2 * s, 0.13, 70 * s); pl.rotation_euler = (math.pi / 2 - 0.15, 0, 0.06)
    sub = pl.modifiers.new('sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 3
    sol = pl.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.012
    return G


def beanbag(at):
    """a big slouchy felt beanbag he can curl up on: wide at the bottom, a soft hump at the back, gathered seams up to the top"""
    G = _g('beanbag', at); s = U; m = F('beanbag', '#e2a95a', '#d69c4e', sheen=0.9, bump=0.4)
    blobs('bbBody', m, [('ell', (0, 0, 15 * s), (46 * s, 0.32, 16 * s)), ('ell', (0, 0.1, 30 * s), (34 * s, 0.2, 18 * s)), ('ell', (0, 0.12, 42 * s), (20 * s, 0.12, 9 * s))], G, res=0.01)
    for k, a in enumerate((-0.9, -0.3, 0.3, 0.9)):              # seams gathered towards the top
        tube('fp_bbSeam', [(math.sin(a) * 44 * s, -0.27 * math.cos(a), 6 * s), (math.sin(a) * 30 * s, -0.2 * math.cos(a), 28 * s), (math.sin(a) * 10 * s, 0.02, 47 * s)], 0.7 * s, F('bbSeam', '#c98a3e'), G)
    ball('fp_bbTop', F('bbSeam', '#c98a3e'), (0, 0.06, 48 * s), 3 * s, G, (1, 1, 0.6))
    return G


def toypiano(at):
    """a little upright piano: keys, a music stand with a page of notes, round knobs (small things stand on top: 62 up)"""
    G = _g('toypiano', at); s = U; D = 0.3
    body = Wd('piano', '#d85a52', '#c84c46', 7, 'Z'); top = Wd('pianoT', '#e66a60', '#d85a52', 7, 'X')
    box('pnBody', body, (0, 0.03, 34 * s), (76 * s, D - 0.06, 58 * s), G, bevel=0.01)
    box('pnTop', top, (0, 0.03, 63 * s), (80 * s, D - 0.03, 4 * s), G, bevel=0.008)
    box('pnShelf', top, (0, -0.13, 30 * s), (78 * s, 0.14, 4 * s), G, bevel=0.006)
    for k in range(13): box('pnKey', F('pnKey', '#fbf8f0', sheen=0.3), ((-33 + k * 5.5) * s, -0.18, 32.6 * s), (5 * s, 0.11, 1.6 * s), G, bevel=0.002)
    for k in (0, 1, 3, 4, 5, 7, 8, 10, 11): box('pnKeyB', F('pnKeyB', '#3a2e2e', sheen=0.2), ((-30.25 + k * 5.5) * s, -0.15, 34 * s), (3 * s, 0.06, 1.4 * s), G, bevel=0.002)
    for sx in (-1, 1): box('pnLeg', body, (sx * 34 * s, -0.12, 14 * s), (5 * s, 0.05, 28 * s), G, bevel=0.006)
    box('pnStand', top, (0, -0.07, 47 * s), (36 * s, 0.02, 14 * s), G, rot=(0.2, 0, 0), bevel=0.004)
    def paint(im, dr):
        dr.rectangle((0, 0, 120, 60), fill=(253, 248, 236, 255))
        for y in (14, 26, 38, 50):
            for k in range(5): dr.line((8, y - 8 + k * 2, 112, y - 8 + k * 2), fill=(150, 130, 120, 255), width=1)
        for (x, y) in ((22, 8), (40, 12), (60, 6), (82, 10), (30, 34), (54, 38), (90, 32)): dr.ellipse((x - 3, y - 2, x + 3, y + 2), fill=(70, 50, 50, 255)); dr.line((x + 3, y, x + 3, y - 10), fill=(70, 50, 50, 255), width=1)
    _plane('pnSheet', pil_mat('pnSheet', (120, 60), paint, sheen=0.3), (0, 48 * s), 30 * s, 12 * s, G, y=-0.085).rotation_euler = (math.pi / 2 + 0.2, 0, 0)
    for sx in (-1, 1): ball('fp_pnKnob', F('pnKnob', '#f5c04a'), (sx * 30 * s, -0.12, 52 * s), 2.4 * s, G)
    return G


def globe(at):
    """a globe on a wooden stand, a brass ring round it (the places he's been are on the wall map)"""
    G = _g('globe', at); s = U; wd = Wd('globeS', '#a8703f', '#96643a', 8, 'Z')
    prim('cyl', 'fp_glFoot', wd, (0, 0, 2 * s), (16 * s, 16 * s, 2 * s), parent=G, vertices=32, bevel=0.004)
    tube('fp_glPole', [(0, 0, 3 * s), (0, 0, 30 * s)], 2.2 * s, wd, G)
    def paint(im, dr):
        W, H = 256, 128; dr.rectangle((0, 0, W, H), fill=(120, 180, 222, 255))
        for poly in ([(30, 20), (70, 15), (90, 40), (75, 55), (60, 70), (45, 50)], [(70, 75), (90, 72), (95, 100), (80, 118)], [(120, 20), (150, 15), (160, 35), (140, 45), (125, 40)],
                     [(125, 50), (150, 48), (160, 75), (145, 100), (130, 80)], [(160, 18), (220, 15), (235, 40), (200, 55), (175, 50)], [(200, 85), (225, 82), (230, 98), (205, 100)]):
            dr.polygon(poly, fill=(190, 214, 150, 255))
        for y in range(0, H, 16): dr.line((0, y, W, y), fill=(255, 255, 255, 50), width=1)
    gm = pil_mat('globe', (256, 128), paint, sheen=0.4, rough=0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=22 * s); sp = bpy.context.object; sp.name = 'fp_glBall'
    for p_ in sp.data.polygons: p_.use_smooth = True
    nt = gm.node_tree; tc = [n for n in nt.nodes if n.type == 'TEX_COORD'][0]; im_ = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    for l in list(nt.links):
        if l.to_node == im_ and l.to_socket.name == 'Vector': nt.links.remove(l)
    nt.links.new(tc.outputs['UV'], im_.inputs['Vector'])
    sp.data.materials.append(gm); setp(sp, G); sp.location = (0, 0, 54 * s); sp.rotation_euler = (0.41, 0, 2.4)
    prim('torus', 'fp_glRing', F('glRing', '#d9a84a', sheen=0.6), (0, 0, 54 * s), (1, 1, 1), (0.41, math.pi / 2, 0), G, major_radius=25 * s, minor_radius=1.2 * s, major_segments=48, minor_segments=8)
    return G


def suitcases(at):
    """three old suitcases stacked up, straps and stickers from his trips (small things stand on top: 58 up)"""
    G = _g('suitcases', at); s = U; z = 0
    for k, (w, h, col, col2) in enumerate(((68, 22, '#8a5a3c', '#7a4e33'), (56, 20, '#4f7fa8', '#436f96'), (44, 16, '#c9824a', '#b97540'))):
        c = (k * 3 * s * (1 if k % 2 else -1), 0.02 * k, (z + h / 2) * s)
        box('scCase', F('sc' + col, col, col2, sheen=0.5), c, (w * s, 0.26 - 0.04 * k, h * s), G, bevel=0.012)
        for sx in (-1, 1): box('scStrap', F('scStrap', '#5a3a2a', sheen=0.3), (c[0] + sx * w * 0.28 * s, c[1] - (0.13 - 0.02 * k) - 0.002, c[2]), (4 * s, 0.006, h * s + 0.002), G, bevel=0.0)
        for j, (dx, dz, sc) in enumerate(((-0.12, 0.15, '#f5c04a'), (0.12, -0.12, '#fbf3e4'), (0.02, 0.2, '#e86a5a'))):
            if (k + j) % 2 == 0: prim('cyl', 'fp_scSticker', F('scSt' + sc, sc, sheen=0.3), (c[0] + dx * w * s, c[1] - (0.13 - 0.02 * k) - 0.004, c[2] + dz * h * s), (5 * s, 0.002, 5 * s), (math.pi / 2, 0, 0), G, vertices=20)
        z += h
    tube('fp_scHandle', [(-6 * s, 0.04, (z) * s), (-4 * s, 0.04, (z + 5) * s), (4 * s, 0.04, (z + 5) * s), (6 * s, 0.04, z * s)], 1.2 * s, F('scStrap', '#5a3a2a', sheen=0.3), G)
    return G


def toychest(at):
    """a painted wooden toy chest, its lid propped open, a ball, a rope toy and a little duck peeping over the edge"""
    G = _g('toychest', at); s = U; D = 0.3
    box('tcBody', Wd('tcBody', '#7fb0c8', '#6fa0b8', 6, 'X'), (0, 0, 20 * s), (72 * s, D, 40 * s), G, bevel=0.01)
    for z in (6, 34): box('tcBand', F('tcBand', '#f5c04a', sheen=0.4), (0, -D / 2 - 0.003, z * s), (72 * s, 0.008, 3 * s), G, bevel=0.0)
    pawish = [(0, 0, 3.2), (-3.6, 4, 1.4), (-1.2, 5.4, 1.4), (1.2, 5.4, 1.4), (3.6, 4, 1.4)]
    for (x, z, r) in pawish: prim('cyl', 'fp_tcPaw', F('tcPaw', '#fbf3e4'), (x * s, -D / 2 - 0.006, (18 + z) * s), (r * s, 0.003, r * s), (math.pi / 2, 0, 0), G, vertices=20)
    box('tcLid', Wd('tcLid', '#8fc0d6', '#7fb0c8', 6, 'X'), (0, D / 2 + 0.03, 52 * s), (74 * s, 0.04, 30 * s), G, rot=(-0.35, 0, 0), bevel=0.01)
    ball('fp_tcBall', F('tcBall', '#e8604c', sheen=0.8), (-18 * s, 0.0, 42 * s), 9 * s, G)
    for k in range(4): ball('fp_tcRope', F('tcRope', '#f3e3c8' if k % 2 else '#e8604c', sheen=0.6), ((2 + k * 4) * s, 0.02, (41 + k * 1.5) * s), 3.4 * s, G)
    blobs('tcDuck', F('tcDuck', '#f5d04a', sheen=0.8), [('ell', (18 * s, 0.0, 43 * s), (8 * s, 0.06, 6 * s)), ('ball', (21 * s, -0.03, 50 * s), 5 * s)], G, res=0.006)
    prim('cone', 'fp_tcBeak', F('tcBeak', '#f08a3c'), (24 * s, -0.08, 49.5 * s), (1, 1, 1), (-math.pi / 2, 0, 0), G, radius1=1.8 * s, depth=4 * s, vertices=12)
    for x in (19, 23): ball('fp_tcEye', F('tcEye', '#3a2e2e'), (x * s, -0.075, 51.5 * s), 0.8 * s, G)
    return G


def orangetree(at):
    """a little potted orange tree, round and full, hung with oranges"""
    G = _g('orangetree', at); s = U; r = random.Random(77)
    prim('cone', 'fp_otPot', F('otPot', '#c97a52', '#b86c46', sheen=0.4), (0, 0, 13 * s), (1, 1, 1), parent=G, radius1=15 * s, radius2=19 * s, depth=26 * s, vertices=32)
    prim('torus', 'fp_otRim', F('otRim', '#d98b62'), (0, 0, 26 * s), (1, 1, 0.6), parent=G, major_radius=19 * s, minor_radius=2.2 * s, major_segments=32, minor_segments=8)
    prim('cyl', 'fp_otSoil', F('otSoil', '#6e4a32'), (0, 0, 25 * s), (18 * s, 18 * s, 1 * s), parent=G, vertices=32)
    tube('fp_otTrunk', [(0, 0, 25 * s), (1 * s, 0, 50 * s), (0, 0, 70 * s)], 2.6 * s, Wd('otTrunk', '#7a5236', '#6a4630', 10, 'Z'), G)
    leaves = [('ball', (r.uniform(-18, 18) * s, r.uniform(-0.1, 0.1), (84 + r.uniform(-14, 18)) * s), (13 + r.uniform(-2, 4)) * s) for _ in range(9)]
    blobs('otCrown', F('otLeaf', '#4f8a4a', '#3f7a3e', sheen=0.6, bump=0.6), leaves, G, res=0.008)
    for k in range(9):
        a = r.uniform(0, math.tau); h = r.uniform(70, 104)
        ball('fp_otOrange', F('otOr', '#f39a2a', sheen=0.7), (math.cos(a) * 22 * s, -abs(math.sin(a)) * 0.16 - 0.04, h * s), 3.6 * s, G)
    return G


def worldmap(at):
    """a framed map of the world on the wall (the page pins a little red flag on every place he's been)"""
    G = _g('worldmap', at); s = UW; MW, MH = 84, 46
    def paint(im, dr):
        W, H = 336, 184; k = W / 360; dr.rectangle((0, 0, W, H), fill=(214, 232, 238, 255))
        land = (236, 224, 190, 255)
        # rough continents on an equirectangular map, lon -180..180, lat 80..-60 (y = (80 - lat) / 140)
        P = lambda lon, lat: ((lon + 180) * k, (80 - lat) / 140 * H)
        for poly in ([(-165, 70), (-60, 72), (-55, 50), (-80, 25), (-105, 20), (-125, 40), (-150, 60)],      # North America
                     [(-80, 10), (-35, -5), (-40, -25), (-70, -55), (-75, -15)],                             # South America
                     [(-10, 70), (40, 70), (60, 45), (30, 35), (-10, 36)],                                    # Europe
                     [(-17, 30), (35, 30), (50, 10), (40, -15), (20, -35), (10, -5), (-15, 10)],              # Africa
                     [(40, 70), (180, 70), (145, 45), (120, 20), (100, 8), (75, 8), (60, 25), (45, 40)],     # Asia
                     [(113, -20), (153, -25), (146, -40), (115, -35)],                                        # Australia
                     [(166, -45), (178, -37), (175, -47)], [(130, 33), (142, 40), (140, 35)], [(-25, 65), (-14, 66), (-18, 63)]):
            dr.polygon([P(*q) for q in poly], fill=land, outline=(206, 190, 150, 255))
        for lat in (60, 30, 0, -30): dr.line((0, P(0, lat)[1], W, P(0, lat)[1]), fill=(255, 255, 255, 110), width=1)
        for lon in range(-150, 180, 30): dr.line((P(lon, 0)[0], 0, P(lon, 0)[0], H), fill=(255, 255, 255, 110), width=1)
    cm = pil_mat('worldmap', (336, 184), paint, sheen=0.3)
    _plane('wmPaper', cm, (0, -(8 + MH / 2) * s), MW * s, MH * s, G, y=-0.03)
    outer = [(-(MW / 2 + 4) * s, -(MH + 12) * s), ((MW / 2 + 4) * s, -(MH + 12) * s), ((MW / 2 + 4) * s, -4 * s), (-(MW / 2 + 4) * s, -4 * s)]
    fr = shape_prism('fp_wmFrame', outer, 0.025, Wd('wmFrame', '#7a5236', '#6a4630', 10, 'X'), G, (0, -0.02, 0), bevel=0.004)
    cut = _rbox('fp_wmCut', None, (0, -0.03, -(8 + MH / 2) * s), (MW * s, 0.2, MH * s), G, bevel=0.0); cut.hide_render = True
    m_ = fr.modifiers.new('win', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = cut; m_.solver = 'EXACT'
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, 1 * s), 1.8 * s, G)
    tube('fp_wmString', [(-30 * s, -0.02, -4 * s), (0, -0.02, 1 * s), (30 * s, -0.02, -4 * s)], 0.0025, F('string', '#5b4a40'), G)
    return G
WORLDMAP_WIN = (-42, 8, 84, 46)          # the map itself (paper units, y down from the nail): lon -180..180, lat 80..-60


def portrait(at):
    """an oval gold frame, a painted backdrop in it (the page paints Parker himself in, in whatever he's wearing)"""
    G = _g('portrait', at); s = UW
    def paint(im, dr):
        dr.ellipse((0, 0, 160, 200), fill=(150, 120, 110, 255)); dr.ellipse((10, 10, 150, 190), fill=(186, 152, 130, 255)); dr.ellipse((30, 20, 130, 140), fill=(206, 176, 150, 255))
    _plane('ptCanvas', pil_mat('ptCanvas', (160, 200), paint, sheen=0.4), (0, -30 * s), 40 * s, 50 * s, G, y=-0.028)
    pts = [(math.cos(k / 40 * math.tau) * 24 * s, -30 * s + math.sin(k / 40 * math.tau) * 30 * s) for k in range(41)]
    tube('fp_ptFrame', [(x, -0.03, z) for x, z in pts], 3.6 * s, F('ptGold', '#d9a84a', '#c8963a', sheen=0.8), G)
    for k in range(12): a = k / 12 * math.tau; ball('fp_ptBead', F('ptGoldL', '#f0c868', sheen=0.8), (math.cos(a) * 24 * s, -0.045, -30 * s + math.sin(a) * 30 * s), 1.6 * s, G)
    ball('fp_ptBow', F('ptBow', '#c84c46', sheen=0.6), (0, -0.04, 1 * s), 3 * s, G, (1.6, 0.6, 0.8))
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, 3 * s), 1.8 * s, G)
    # the canvas mask: we leave it blank in the page's own oval (a painted Parker goes in it)
    return G
PORTRAIT_WIN = (0, 30, 20, 25)           # the oval (paper units from the nail): middle x, middle y down, half-width, half-height


def bunting(at):
    """a string of felt pennants across the wall"""
    G = _g('bunting', at); s = UW; cols = ['#e8604c', '#f5c04a', '#7fb0c8', '#8fcf9a', '#f3a6b8', '#b49ae0']
    pts = [((-50 + k * 10) * s, -0.02, -(0.012 * (k - 5) ** 2 * -1 + 0.3) * s * 20 - 6 * s * math.sin(k / 10 * math.pi)) for k in range(11)]
    tube('fp_buString', pts, 0.6 * s, F('buStr', '#8a7060'), G)
    for k in range(10):
        a, b = pts[k], pts[k + 1]; mx, mz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
        shape_prism('fp_buFlag', [(a[0] + 0.6 * s, a[2]), (b[0] - 0.6 * s, b[2]), (mx, mz - 12 * s)], 0.004, F('bu' + cols[k % 6], cols[k % 6], sheen=0.8), G, (0, -0.022, 0), bevel=0.0015)
    for x in (-50, 50): ball('fp_nail', F('nail', '#5b4a40'), (x * s, -0.01, pts[0 if x < 0 else -1][2]), 1.6 * s, G)
    return G


def corkboard(at):
    """a cork board in a wooden frame, pinned with notes (the page pins three of his postcards on it)"""
    G = _g('corkboard', at); s = UW; BW, BH = 64, 44
    def paint(im, dr):
        r = random.Random(5); dr.rectangle((0, 0, 256, 176), fill=(206, 160, 108, 255))
        for _ in range(900): x, y = r.uniform(0, 256), r.uniform(0, 176); dr.point((x, y), fill=(176, 128, 80, 255))
    _plane('cbCork', pil_mat('cbCork', (256, 176), paint, sheen=0.4), (0, -(6 + BH / 2) * s), BW * s, BH * s, G, y=-0.026)
    for (x0, z0, x1, z1) in ((-BW / 2 - 3, -4, BW / 2 + 3, -7), (-BW / 2 - 3, -(BH + 6), BW / 2 + 3, -(BH + 9)), (-BW / 2 - 3, -4, -BW / 2, -(BH + 9)), (BW / 2, -4, BW / 2 + 3, -(BH + 9))):
        box('cbFrame', Wd('cbFrame', '#b57a4a', '#a06a40', 10, 'X'), ((x0 + x1) / 2 * s, -0.03, (z0 + z1) / 2 * s), (abs(x1 - x0) * s, 0.02, abs(z1 - z0) * s), G, bevel=0.003)
    for (x, z, col) in ((20, -12, '#fbe98a'), (-24, -38, '#f8c8d0')): box('cbNote', F('cbN' + col, col, sheen=0.3), (x * s, -0.03, z * s), (12 * s, 0.003, 10 * s), G, (0, 0.12, 0), bevel=0.0)
    ball('fp_nail', F('nail', '#5b4a40'), (0, -0.01, 1 * s), 1.8 * s, G)
    return G
CORK_WIN = (-32, 6, 64, 44)              # the cork (paper units from the nail)

CATALOG = {
    'bed': (bed, 'floor', (80, 60, 8)), 'cushion': (cushion, 'floor', (44, 30, 8)), 'rug': (rug, 'flat', (92, 20, 20)),
    'plant': (plant, 'floor', (48, 116, 8)), 'floorlamp': (floorlamp, 'floor', (28, 152, 8)), 'lowtable': (lowtable, 'floor', (48, 40, 8)),
    'bookcase': (bookcase, 'floor', (36, 120, 8)), 'wardrobe': (wardrobe, 'floor', (42, 150, 8)), 'sqnest': (stump, 'floor', (38, 56, 8)),
    'catbed': (catbed, 'floor', (50, 36, 8)),
    'fireplace': (fireplace, 'floor', (56, 108, 10)), 'fpstocking': (fpstocking, 'wall', (12, 4, 32)),
    'rockingchair': (rockingchair, 'floor', (32, 96, 8)), 'beanbag': (beanbag, 'floor', (48, 50, 8)), 'toypiano': (toypiano, 'floor', (44, 70, 8)),
    'globe': (globe, 'floor', (28, 86, 8)), 'suitcases': (suitcases, 'floor', (38, 64, 8)), 'toychest': (toychest, 'floor', (42, 66, 8)), 'orangetree': (orangetree, 'floor', (36, 112, 8)),
    'worldmap': (worldmap, 'wall', (50, 6, 62)), 'portrait': (portrait, 'wall', (30, 8, 64)), 'bunting': (bunting, 'wall', (54, 6, 26)), 'corkboard': (corkboard, 'wall', (38, 6, 56)),
    'shelfL': (lambda at: shelf(at, 80), 'wall', (88, 4, 22)), 'shelfS': (lambda at: shelf(at, 48), 'wall', (56, 4, 22)),
    'clock': (clock, 'wall', (24, 8, 48)), 'tapestry': (tapestry, 'wall', (34, 14, 84)), 'frame': (frame, 'wall', (40, 6, 60)),
    'book': (book, 'small', (22, 46, 4)),
    'driedflowers': (driedflowers, 'small', (24, 56, 4)), 'flowerbasket': (flowerbasket, 'floor', (44, 72, 8)),
    'pinestring': (pinestring, 'wall', (44, 8, 40)), 'pinewreath': (pinewreath, 'wall', (34, 8, 64)),
    'paintedpebbles': (paintedpebbles, 'small', (30, 22, 4)), 'pebbleart': (pebbleart, 'wall', (42, 6, 66)),
}
for st in ('0', '1', 'wake', 'wakeopen'): CATALOG['catbed_' + st] = (lambda at, st=st: catbed_cat(at, st), 'floor', (54, 70, 8))
for k in (0, 1): CATALOG[f'sqnest_peek{k}'] = (lambda at, k=k: stump_peek(at, k), 'floor', (38, 56, 8))
for n in range(1, 6): CATALOG[f'stash{n}'] = (lambda at, n=n: stash_nuts(at, n), 'floor', (30, 14, 8))
