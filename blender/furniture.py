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


# what render_room.py makes: name -> (builder, kind, box (half width, height above / below the point) in paper units)
CATALOG = {
    'bed': (bed, 'floor', (80, 60, 8)), 'cushion': (cushion, 'floor', (44, 30, 8)), 'rug': (rug, 'flat', (92, 20, 20)),
    'plant': (plant, 'floor', (48, 116, 8)), 'floorlamp': (floorlamp, 'floor', (28, 152, 8)), 'lowtable': (lowtable, 'floor', (48, 40, 8)),
    'bookcase': (bookcase, 'floor', (36, 120, 8)), 'wardrobe': (wardrobe, 'floor', (42, 150, 8)), 'sqnest': (stump, 'floor', (38, 56, 8)),
    'catbed': (catbed, 'floor', (50, 36, 8)),
    'shelfL': (lambda at: shelf(at, 80), 'wall', (88, 4, 22)), 'shelfS': (lambda at: shelf(at, 48), 'wall', (56, 4, 22)),
    'clock': (clock, 'wall', (24, 8, 48)), 'tapestry': (tapestry, 'wall', (34, 14, 84)), 'frame': (frame, 'wall', (40, 6, 60)),
    'book': (book, 'small', (22, 46, 4)),
}
for st in ('0', '1', 'wake', 'wakeopen'): CATALOG['catbed_' + st] = (lambda at, st=st: catbed_cat(at, st), 'floor', (54, 70, 8))
for k in (0, 1): CATALOG[f'sqnest_peek{k}'] = (lambda at, k=k: stump_peek(at, k), 'floor', (38, 56, 8))
for n in range(1, 6): CATALOG[f'stash{n}'] = (lambda at, n=n: stash_nuts(at, n), 'floor', (30, 14, 8))
