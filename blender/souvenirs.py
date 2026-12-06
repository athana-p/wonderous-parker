# The souvenirs he brings home from each place (js/props.js drawSouvenir: the paper ones), as little felt, wood, clay
# and glass figures for his room's shelves. Each is built standing at a point (the middle of its base), facing the camera
# (-Y), at the size the paper one is drawn in the room (its paper units × js/decor.js SV_K, on the back wall: room.KB).
# render_room.py parts=furn renders them like the book (catalog names sv_<place>).
import bpy, math, random
from mathutils import Vector
from lib import *
from yard import _rbox, ball, shape_prism
import room, furniture

SV_K = 0.6
U = SV_K / room.KB                       # a paper unit, in metres
F = furniture.F
def G_(name, at): return furniture._g('sv_' + name, at)
def box(n, m, c, size, G, rot=(0, 0, 0), bevel=0.004): return furniture.box(n, m, tuple(v for v in c), size, G, rot, bevel)
def sph(n, m, c, r, G, sc=(1, 1, 1), seg=24): return prim('sphere', 'fp_' + n, m, c, (r * sc[0], r * sc[1], r * sc[2]), parent=G, segments=seg, ring_count=max(8, seg // 2))
def cyl(n, m, c, r, h, G, rot=(0, 0, 0), sc=(1, 1), v=24, bevel=0.0):
    return prim('cyl', 'fp_' + n, m, c, (r * sc[0], r * sc[1], h / 2), rot, G, vertices=v, bevel=bevel)
def cone(n, m, c, r1, r2, h, G, rot=(0, 0, 0), v=32):
    return prim('cone', 'fp_' + n, m, c, (1, 1, 1), rot, G, radius1=r1, radius2=r2, depth=h, vertices=v)
def tb(n, pts, r, m, G): return tube('fp_' + n, [tuple(p) for p in pts], r, m, G)
def glass(name='svGlass', tint='#dfeef5'):
    m = furniture.mat(name, glossy, tint, rough=0.05, coat=0.3)
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 0.92; b.inputs['IOR'].default_value = 1.3
    return m
def wood(n, c, d): return furniture.Wd(n, c, d, 12, 'Z')
GOLD = lambda: furniture.mat('gold', glossy, '#e2b04a', rough=0.25, coat=0.3)
s = U


def chiangmai(at):          # Bo Sang paper umbrella
    G = G_('chiangmai', at)
    tb('umbStick', [(0, 0, 0), (0, 0, 52 * s)], 1.5 * s, F('umbStick', '#8a5a3a'), G)
    cn = cone('umbCan', F('umbRed', '#e8604c', '#e05a46', sheen=0.8, sub=0.3), (0, 0, 44 * s), 27 * s, 1 * s, 16 * s, G, v=16)
    for k in range(8):
        a = k / 8 * math.tau; box('umbRib', F('umbRib', '#f39a6a'), (math.cos(a) * 13.5 * s, math.sin(a) * 13.5 * s, 44.6 * s), (27 * s, 1.8 * s, 0.6 * s), G, (0, 0.535, a), bevel=0.001)   # (lying on the canopy)
    sph('umbTop', GOLD(), (0, 0, 53 * s), 2.6 * s, G)
    return G


def pai(at):                # little wooden elephant
    G = G_('pai', at); w = F('ele', '#a8703f', '#9a6436', sheen=0.4)
    blob('fp_eleBody', [('ell', (-4 * s, 0, 18 * s), (14 * s, 9 * s, 10 * s)), ('ball', (12 * s, 0, 22 * s), 8.5 * s)], w, parent=G, res=0.004)
    for x in (-12, -2, 4, 12): cyl('eleLeg', w, (x * s * 0.85, 4 * s * (1 if x % 2 else -1), 6 * s), 3.2 * s, 12 * s, G)
    tb('eleTrunk', [(19 * s, 0, 22 * s), (22 * s, -1 * s, 14 * s), (23 * s, -2 * s, 8 * s)], 2.4 * s, w, G)
    sph('eleEar', F('eleEar', '#93602f'), (10 * s, -6 * s, 23 * s), 6 * s, G, (0.9, 0.3, 1.1))
    sph('eleEye', furniture.mat('eye', glossy, '#241712', rough=0.1), (16 * s, -6.5 * s, 25 * s), 1.1 * s, G)
    tb('eleTail', [(-17 * s, 0, 20 * s), (-20 * s, 0, 14 * s)], 0.8 * s, w, G)
    return G


def krabi(at):              # seashell
    G = G_('krabi', at); m = F('shell', '#f2b9b0', '#f6cfc6', sheen=0.6); G.scale = (1.6, 1.6, 1.6)
    for k in range(9):
        a = math.radians(-60 + k * 15)
        sph('shellRib', m, (math.sin(a) * 9 * s, 0, 6 * s + math.cos(a) * 9 * s), 1, G, (3.4 * s, 2 * s, 11 * s)).rotation_euler = (0, a, 0)
    box('shellHinge', F('shellH', '#e9a59c'), (0, 0, 3 * s), (8 * s, 4 * s, 5 * s), G, bevel=0.003)
    return G


def floatingmarket(at):     # green coconut with a straw
    G = G_('floatingmarket', at)
    sph('coco', F('coco', '#7fb85a', '#6aa84b', sheen=0.6), (0, 0, 17 * s), 17 * s, G, (1, 1, 1.05))
    cyl('cocoTop', F('cocoTop', '#f3edd9'), (0, 0, 33.5 * s), 8 * s, 2 * s, G)
    tb('straw', [(2 * s, 0, 32 * s), (6 * s, -1 * s, 45 * s), (9 * s, -2 * s, 54 * s)], 1.3 * s, F('straw', '#f28aa8', sheen=0.4), G)
    sph('cocoShine', F('cocoShine', '#a8d690'), (-7 * s, -14 * s, 20 * s), 4 * s, G, (1, 0.3, 1.6))
    return G


def inthanon(at):           # a sack of hill-grown coffee
    G = G_('inthanon', at); G.scale = (1.4, 1.4, 1.4)
    blob('fp_sack', [('ell', (0, 0, 13 * s), (14 * s, 9 * s, 13 * s)), ('ell', (0, 0, 26 * s), (10 * s, 7 * s, 5 * s))], F('sack', '#c9a06a', '#bb9058', sheen=0.4, bump=0.6), parent=G, res=0.004)
    box('sackTie', F('sackTie', '#8a5a3a'), (0, 0, 24 * s), (20 * s, 14 * s, 2 * s), G, bevel=0.002)
    for (x, z) in ((-5, 14), (4, 17), (-1, 9), (6, 10)): sph('bean', F('bean', '#5a3a26'), (x * s, -8.5 * s, z * s), 1.7 * s, G, (1, 0.5, 1.3))
    return G


def fuji(at):               # mini Mount Fuji figurine
    G = G_('fuji', at)
    box('fujiBase', wood('fujiBase', '#b57a4a', '#9a6440'), (0, 0, 2 * s), (44 * s, 18 * s, 4 * s), G, bevel=0.003)
    cone('fujiM', F('fujiM', '#6d94c9', '#5e86bd', sheen=0.6), (0, 0, 16 * s), 22 * s, 4 * s, 24 * s, G)
    cone('fujiS', F('fujiS', '#fbf8f3', sheen=0.7), (0, 0, 25 * s), 10.5 * s, 3.5 * s, 8 * s, G)
    return G


def fushimi(at):            # tiny torii gate
    G = G_('fushimi', at); red = F('torii', '#d9493c', sheen=0.5)
    for x in (-11, 11): cyl('toriiPost', red, (x * s, 0, 15 * s), 2.2 * s, 30 * s, G)
    box('toriiNuki', red, (0, 0, 24 * s), (30 * s, 2.4 * s, 2.6 * s), G)
    box('toriiKasagi', F('toriiTop', '#2f2b2a', sheen=0.3), (0, 0, 31 * s), (40 * s, 4 * s, 3 * s), G)
    box('toriiShimaki', red, (0, 0, 28.6 * s), (34 * s, 3 * s, 2 * s), G)
    box('toriiPlaque', F('toriiPl', '#2f2b2a'), (0, -1 * s, 26 * s), (4 * s, 1.5 * s, 4 * s), G)
    return G


def guilin(at):             # bamboo raft
    G = G_('guilin', at); m = F('bamboo', '#9cbf6a', '#8aaf5c', sheen=0.6)
    for k in range(4): cyl('raftPole', m, ((k % 2) * 1.5 * s, 0, (3 + k * 5.6) * s), 3 * s, 46 * s, G, (0, math.pi / 2, 0))     # (a little stack of poles, as the paper one)
    for x in (-15, 15): box('raftTie', F('raftTie', '#8a5a3a'), (x * s, 0, 11.5 * s), (2 * s, 6.6 * s, 23 * s), G, bevel=0.001)
    tb('raftPole2', [(12 * s, -3 * s, 20 * s), (20 * s, -3 * s, 36 * s), (24 * s, -3 * s, 46 * s)], 1.1 * s, F('raftStick', '#8a5a3a'), G)
    return G


def swiss(at):              # cowbell on a red strap
    G = G_('swiss', at); g = GOLD()
    cone('bell', g, (0, 0, 15 * s), 13 * s, 7 * s, 28 * s, G)
    cyl('bellLip', g, (0, 0, 1.5 * s), 13.6 * s, 3 * s, G)
    sph('clapper', F('clapper', '#5b4a40'), (0, -2 * s, 1 * s), 3 * s, G)
    box('strap', F('strap', '#d9493c', sheen=0.6), (0, 0, 31 * s), (28 * s, 3 * s, 5 * s), G, bevel=0.003)
    box('strapW', F('strapW', '#fbf3ea'), (0, -1.6 * s, 31 * s), (4 * s, 1 * s, 3.6 * s), G, bevel=0.001)
    return G


def furano(at):             # a bundle of lavender
    G = G_('furano', at); stem = F('lavStem', '#7f9a5a'); bud = F('lavBud', '#9a7fd0', '#8a6fc4', sheen=0.8)
    r = random.Random(3)
    for k in range(9):
        a = (k - 4) * 0.09; x0 = (k - 4) * 0.8 * s
        tip = Vector((x0 + math.sin(a) * 40 * s, r.uniform(-2, 2) * s, math.cos(a) * 40 * s))
        tb('lavS', [(x0 * 0.3, 0, 0), tuple(tip)], 0.6 * s, stem, G)
        for j in range(6): sph('lavB', bud, tuple(tip + Vector((math.sin(a), 0, math.cos(a))) * (-j * 2.6 * s) + Vector((r.uniform(-1, 1) * s, 0, 0))), 2.1 * s, G, (1, 1, 1.3), seg=10)
    box('lavRibbon', F('lavRib', '#f2b9c4', sheen=0.8), (0, 0, 12 * s), (8 * s, 5 * s, 3 * s), G, bevel=0.002)
    return G


def dunhuang(at):           # bottle of layered sand
    G = G_('dunhuang', at)
    for k, col in enumerate(('#e8a04c', '#d9604c', '#f2d07a', '#c97a4a', '#f6e2b0')):
        cyl('sand', F('sand' + col, col, sheen=0.3, bump=0.6), (0, 0, (2.5 + k * 5) * s), 10.5 * s, 5 * s, G)
    cyl('bottle', glass(), (0, 0, 14 * s), 11.5 * s, 28 * s, G)
    cone('neck', glass(), (0, 0, 31 * s), 11.5 * s, 5 * s, 6 * s, G)
    cyl('cork', F('cork', '#a8703f'), (0, 0, 37 * s), 4.4 * s, 6 * s, G)
    return G


def hoian(at):              # a red silk lantern on a little wooden stand
    G = G_('hoian', at); w = wood('hoianW', '#8a5a3a', '#6e4426')
    box('hoianBase', w, (-6 * s, 0, 1.5 * s), (22 * s, 12 * s, 3 * s), G)
    cyl('hoianPost', w, (-14 * s, 0, 22 * s), 1.4 * s, 42 * s, G)
    box('hoianArm', w, (-5 * s, 0, 42 * s), (20 * s, 2 * s, 2 * s), G)
    sph('lantern', F('lantern', '#d9493c', '#e2574a', sheen=0.9, sub=0.6, emit=0.15), (4 * s, 0, 28 * s), 8 * s, G, (1, 1, 1.35))
    for z in (17.5, 38.5): cyl('lanCap', GOLD(), (4 * s, 0, z * s), 4 * s, 2 * s, G)
    tb('lanTassel', [(4 * s, 0, 16 * s), (4 * s, 0, 10 * s)], 0.8 * s, F('tassel', '#e2b04a'), G)
    tb('lanCord', [(4 * s, 0, 39 * s), (4 * s, 0, 42 * s)], 0.4 * s, F('cord', '#5b4a40'), G)
    return G


def bali(at):               # a little palm-leaf offering tray with flowers
    G = G_('bali', at)
    shape_prism('fp_tray', [(-24 * s, 16 * s), (24 * s, 16 * s), (18 * s, 0), (-18 * s, 0)], 22 * s, F('tray', '#8fbf5a', '#7fb04c', sheen=0.6), G, (0, -11 * s, 0), bevel=0.003)
    for (x, col) in ((-11, '#f6e7a8'), (-4, '#f5c04a'), (3, '#e8604c'), (10, '#c97ad0'), (-7, '#fbf3ea'), (6, '#f5c04a')):
        sph('balFl', F('balFl' + col, col, sheen=0.9), (x * s, (-3 + (x % 3)) * s, 19 * s), 4 * s, G, seg=14)
    tb('incense', [(6 * s, 2 * s, 18 * s), (10 * s, 2 * s, 34 * s)], 0.6 * s, F('incense', '#8a5a3a'), G)
    sph('incTip', F('incTip', '#e8604c', emit=0.6), (10 * s, 2 * s, 34.5 * s), 0.9 * s, G)
    return G


def venice(at):             # a carnival mask: white and gold, with a feather
    G = G_('venice', at)
    tb('maskStick', [(4 * s, 0, 0), (2 * s, 0, 16 * s)], 0.9 * s, F('mStick', '#5b4a40'), G)
    blob('fp_mask', [('ell', (-7 * s, 0, 24 * s), (9 * s, 4 * s, 6 * s)), ('ell', (7 * s, 0, 24 * s), (9 * s, 4 * s, 6 * s)), ('ell', (0, -1 * s, 22 * s), (5 * s, 4 * s, 5 * s))],
         F('mask', '#fbf8f3', sheen=0.6), parent=G, res=0.003)
    for x in (-7, 7): sph('maskEye', F('mEye', '#2f2b2a'), (x * s, -3.4 * s, 25 * s), 2.6 * s, G, (1.3, 0.4, 0.8))
    tb('maskTrim', [(-15 * s, -2 * s, 26 * s), (-8 * s, -3.6 * s, 30 * s), (0, -3 * s, 27 * s), (8 * s, -3.6 * s, 30 * s), (15 * s, -2 * s, 26 * s)], 0.9 * s, GOLD(), G)
    for k, col in enumerate(('#9a6fd0', '#6d94c9')):
        sph('feather', F('feather' + col, col, sheen=1.0), ((13 + k * 3) * s, 1 * s, (36 + k * 2) * s), 1, G, (2.6 * s, 0.8 * s, 11 * s)).rotation_euler = (0, 0.5 + k * 0.25, 0)
    return G


def santorini(at):          # a tiny white house with a blue dome
    G = G_('santorini', at)
    box('santHouse', F('santW', '#fbf8f3', sheen=0.4), (0, 0, 13 * s), (30 * s, 22 * s, 26 * s), G, bevel=0.004)
    sph('santDome', F('santDome', '#3f6fb0', '#4a7cc0', sheen=0.6), (0, 0, 26 * s), 12 * s, G, (1, 1, 0.95))
    sph('santCross', F('santW', '#fbf8f3'), (0, 0, 38.5 * s), 1.4 * s, G)
    box('santDoor', F('santDoor', '#3f6fb0'), (-5 * s, -11.1 * s, 7 * s), (7 * s, 0.6 * s, 14 * s), G, bevel=0.001)
    box('santWin', F('santDoor', '#3f6fb0'), (7 * s, -11.1 * s, 16 * s), (5 * s, 0.6 * s, 5 * s), G, bevel=0.001)
    return G


def holland(at):            # a wooden clog with a red tulip in it
    G = G_('holland', at); w = F('clog', '#e8c07a', '#ddb26a', sheen=0.5)
    blob('fp_clog', [('ell', (0, 0, 6 * s), (24 * s, 9 * s, 6 * s)), ('ell', (-10 * s, 0, 9 * s), (12 * s, 9 * s, 8 * s)), ('ell', (16 * s, 0, 5 * s), (9 * s, 6 * s, 4 * s), (0, -0.3, 0))], w, parent=G, res=0.004)
    sph('clogHole', F('clogIn', '#a8703f'), (-9 * s, 0, 15.5 * s), 7 * s, G, (1, 1, 0.25))
    box('clogStripe', F('clogStripe', '#d9493c'), (6 * s, -8.6 * s, 6 * s), (12 * s, 0.6 * s, 1.6 * s), G, bevel=0.0)
    tb('tulStem', [(-9 * s, 0, 14 * s), (-8 * s, 0, 30 * s), (-7 * s, 0, 38 * s)], 0.9 * s, F('tulStem', '#5f9a4f'), G)
    sph('tulLeaf', F('tulLeaf', '#5f9a4f'), (-12 * s, 0, 24 * s), 1, G, (2 * s, 1 * s, 8 * s)).rotation_euler = (0, -0.4, 0)
    for a in (-0.35, 0, 0.35):
        sph('tulPet', F('tulip', '#e2574a', sheen=0.9), ((-7 + a * 8) * s, 0, 40 * s), 1, G, (3 * s, 3 * s, 5.5 * s)).rotation_euler = (0, a, 0)
    return G


def paris(at):              # a little Eiffel Tower
    G = G_('paris', at); m = F('eiffel', '#8a6a5a', '#7a5c4e', sheen=0.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tb('eifLeg', [(sx * 11 * s, sy * 5 * s, 0), (sx * 6 * s, sy * 3 * s, 14 * s), (sx * 2.6 * s, sy * 1.4 * s, 32 * s), (0, 0, 52 * s)], 1.1 * s, m, G)
    for z, w_ in ((14, 16), (32, 8)): box('eifDeck', m, (0, 0, z * s), (w_ * s, w_ * 0.5 * s, 1.6 * s), G, bevel=0.001)
    prim('torus', 'fp_eifArch', m, (0, -4 * s, 7 * s), (1, 1, 1), (math.pi / 2, 0, 0), G, major_radius=6 * s, minor_radius=0.8 * s, major_segments=24, minor_segments=6)
    tb('eifSpire', [(0, 0, 52 * s), (0, 0, 59 * s)], 0.5 * s, m, G)
    return G


def kenya(at):              # a carved wooden giraffe
    G = G_('kenya', at); w = F('giraffe', '#d9a058', '#cf9550', sheen=0.4); dark = F('giraffeD', '#8a5a30')
    blob('fp_girBody', [('ell', (-2 * s, 0, 18 * s), (8 * s, 4 * s, 5 * s))], w, parent=G, res=0.003)
    for x in (-7, -3, 2, 5): cyl('girLeg', w, (x * s, 1.6 * s * (1 if x % 2 else -1), 7.5 * s), 1.2 * s, 15 * s, G, v=10)
    tb('girNeck', [(4 * s, 0, 20 * s), (7 * s, 0, 36 * s), (8 * s, 0, 46 * s)], 2 * s, w, G)
    blob('fp_girHead', [('ell', (10 * s, 0, 49 * s), (4.5 * s, 2.4 * s, 2.6 * s), (0, 0.4, 0))], w, parent=G, res=0.003)
    for x in (7.5, 9.5): tb('girHorn', [(x * s, 0, 51 * s), (x * s, 0, 54 * s)], 0.5 * s, dark, G)
    for (x, z) in ((-5, 19), (0, 20), (-2, 16), (5, 27), (6, 33), (7, 40)): sph('girSpot', dark, (x * s, -3.5 * s if z < 22 else -1.6 * s, z * s), 1.3 * s, G, (1, 0.4, 1), seg=10)
    return G


def antarctica(at):         # a snow globe with a penguin inside
    G = G_('antarctica', at)
    box('globeBase', F('globeB', '#5b8ed1', sheen=0.4), (0, 0, 3.5 * s), (28 * s, 22 * s, 7 * s), G, bevel=0.004)
    sph('globeSnow', F('globeSnow', '#fbf8f3', sheen=0.6), (0, 0, 8 * s), 13 * s, G, (1, 1, 0.25))
    sph('globe', glass('svGlobe', '#eef6fb'), (0, 0, 22 * s), 16 * s, G, seg=40)
    blob('fp_pengBody', [('ell', (0, 0, 15 * s), (4.5 * s, 4 * s, 7 * s)), ('ball', (0, 0, 23.5 * s), 3.6 * s)], F('peng', '#2f2b2a', sheen=0.4), parent=G, res=0.002)
    sph('pengBelly', F('pengW', '#fbf8f3'), (0, -2.8 * s, 15 * s), 3.2 * s, G, (1, 0.5, 1.6))
    sph('pengBeak', F('pengBk', '#f5a54a'), (0, -3.8 * s, 23 * s), 1.1 * s, G)
    for x in (-6, 5, -2, 8): sph('flake', F('globeSnow', '#fbf8f3'), (x * s, -2 * s, (27 + x % 4) * s), 0.8 * s, G, seg=8)
    return G


def egypt(at):              # a little golden pyramid on a blue base
    G = G_('egypt', at)
    box('pyrBase', F('pyrBase', '#3f6fb0', sheen=0.4), (0, 0, 2 * s), (44 * s, 26 * s, 4 * s), G, bevel=0.003)
    cone('pyr', GOLD(), (0, 0, 17 * s), 21 * s, 0.2 * s, 26 * s, G, (0, 0, math.pi / 4), v=4)
    return G


def istanbul(at):           # a tulip-shaped glass of Turkish tea
    G = G_('istanbul', at)
    cyl('saucer', F('saucer', '#d9493c', sheen=0.5), (0, 0, 1.5 * s), 16 * s, 3 * s, G, bevel=0.002)
    cone('teaLow', F('tea', '#b4532e', sheen=0.3, sub=0.4), (0, 0, 12 * s), 6.5 * s, 4 * s, 14 * s, G)
    cone('teaHigh', F('tea', '#b4532e'), (0, 0, 24 * s), 4 * s, 7 * s, 10 * s, G)
    cone('glassLow', glass(), (0, 0, 12 * s), 7.5 * s, 5 * s, 16 * s, G)
    cone('glassHigh', glass(), (0, 0, 27 * s), 5 * s, 8 * s, 15 * s, G)
    return G


def jiufen(at):             # a little clay teapot and its cup
    G = G_('jiufen', at); clay = F('clayPot', '#8a4a30', '#7a4028', sheen=0.4)
    sph('pot', clay, (-5 * s, 0, 12 * s), 12 * s, G, (1, 1, 0.8))
    tb('potSpout', [(5 * s, 0, 10 * s), (12 * s, 0, 15 * s), (16 * s, 0, 20 * s)], 2 * s, clay, G)
    prim('torus', 'fp_potHandle', clay, (-17 * s, 0, 13 * s), (1, 1, 1), (math.pi / 2, 0, 0), G, major_radius=5 * s, minor_radius=1.5 * s, major_segments=24, minor_segments=8)
    cyl('potLid', clay, (-5 * s, 0, 21 * s), 5 * s, 2 * s, G); sph('potKnob', clay, (-5 * s, 0, 23.5 * s), 2 * s, G)
    cone('cup', F('clayCup', '#a85a3a'), (20 * s, -4 * s, 4.5 * s), 4 * s, 6 * s, 9 * s, G)
    return G


def nara(at):               # a stack of deer crackers in a paper band
    G = G_('nara', at)
    for k in range(6): cyl('cracker', F('cracker', '#e0b27a', '#d6a46a', sheen=0.3, bump=0.5), (0, 0, (2.2 + k * 4.2) * s), 15 * s, 3.6 * s, G, sc=(1, 0.55), bevel=0.002)
    box('band', F('band', '#fbf8f3'), (0, -0.5 * s, 12 * s), (9 * s, 17.5 * s, 26 * s), G, bevel=0.001)
    box('bandR', F('bandR', '#d9493c'), (0, -9 * s, 12 * s), (3 * s, 0.5 * s, 26 * s), G, bevel=0.0)
    return G


def watarun(at):            # a little tuk-tuk
    G = G_('watarun', at); blue = F('tuk', '#3f6fb0', '#4a7cc0', sheen=0.5)
    box('tukBody', blue, (0, 0, 10 * s), (44 * s, 20 * s, 10 * s), G, bevel=0.004)
    box('tukFront', blue, (22 * s, 0, 15 * s), (10 * s, 14 * s, 20 * s), G, bevel=0.004)
    box('tukScreen', glass(), (25 * s, 0, 26 * s), (2 * s, 12 * s, 8 * s), G, bevel=0.001)
    box('tukSeat', F('tukSeat', '#8a5a3a'), (-12 * s, 0, 18 * s), (14 * s, 16 * s, 6 * s), G, bevel=0.003)
    for k in range(6): box('tukCanopy', F('tukC' + str(k % 2), '#e2574a' if k % 2 else '#f5c04a', sheen=0.6), ((-20 + k * 7) * s, 0, 38 * s), (7 * s, 22 * s, 2 * s), G, bevel=0.001)
    for x in (-18, 24): cyl('tukPole', F('tukPole', '#5b4a40'), (x * s, -9 * s, 26 * s), 0.8 * s, 24 * s, G, v=8)
    for (x, y) in ((-14, -10), (-14, 10), (22, 0)): cyl('tukWheel', F('wheel', '#2f2b2a', sheen=0.3), (x * s, y * s, 4.5 * s), 4.5 * s, 3 * s, G, (math.pi / 2, 0, 0))
    return G


def queenstown(at):         # a greenstone koru on a little wooden base
    G = G_('queenstown', at); jade = furniture.mat('jade', glossy, '#2f8a62', rough=0.25, coat=0.6)
    box('koruBase', wood('koruBase', '#a8703f', '#93602f'), (0, 0, 2 * s), (36 * s, 16 * s, 4 * s), G, bevel=0.003)
    pts = [(math.cos(a) * r_ * s, -1 * s, (24 + math.sin(a) * r_) * s) for a, r_ in [(t * 0.35, 15 - t * 0.55) for t in range(22)]]
    tb('koru', pts, 3.2 * s, jade, G)
    sph('koruEnd', jade, pts[-1], 3.6 * s, G)
    tb('koruCord', [(0, 2 * s, 39 * s), (-6 * s, 3 * s, 46 * s), (6 * s, 3 * s, 46 * s), (0, 2 * s, 39 * s)], 0.6 * s, F('cord', '#5b4a40'), G)
    for x in (-8, 8): cyl('koruPeg', wood('koruBase', '#a8703f', '#93602f'), (x * s, 0, 6 * s), 1.2 * s, 6 * s, G, v=8)
    return G


def sunmoonlake(at):        # a tin of black tea with a lake-and-mountain label
    G = G_('sunmoonlake', at)
    box('tin', F('tin', '#c9473c', sheen=0.5), (0, 0, 17 * s), (26 * s, 16 * s, 34 * s), G, bevel=0.003)
    box('tinLid', F('tinLid', '#a83a30', sheen=0.5), (0, 0, 35 * s), (27 * s, 17 * s, 3 * s), G, bevel=0.003)
    box('label', F('label', '#fbf3e4'), (0, -8.1 * s, 17 * s), (20 * s, 0.4 * s, 14 * s), G, bevel=0.0)
    shape_prism('fp_labMt', [(-9 * s, 0), (9 * s, 0), (2 * s, 9 * s), (-2 * s, 6 * s)], 0.3 * s, F('labMt', '#7fb86a'), G, (0, -8.4 * s, 14 * s))
    box('labLake', F('labLake', '#6d94c9'), (0, -8.5 * s, 12 * s), (18 * s, 0.3 * s, 3 * s), G, bevel=0.0)
    return G


def kamakura(at):           # a little Enoden tram
    G = G_('kamakura', at)
    box('tramLow', F('tramG', '#3f8a56', sheen=0.5), (0, 0, 8 * s), (56 * s, 18 * s, 10 * s), G, bevel=0.004)
    box('tramHigh', F('tramC', '#f3ead2', sheen=0.4), (0, 0, 19 * s), (56 * s, 18 * s, 12 * s), G, bevel=0.004)
    box('tramRoof', F('tramR', '#8a8a8a', sheen=0.3), (0, 0, 26 * s), (52 * s, 16 * s, 2.5 * s), G, bevel=0.003)
    for k in range(4): box('tramWin', glass('svTramWin', '#bfe0f2'), ((-19 + k * 12.5) * s, -9.1 * s, 19.5 * s), (8 * s, 0.6 * s, 7 * s), G, bevel=0.0)
    for x in (-18, 18): cyl('tramWheel', F('wheel', '#2f2b2a'), (x * s, -8 * s, 2.5 * s), 3.2 * s, 3 * s, G, (math.pi / 2, 0, 0))
    tb('pant', [(-4 * s, 0, 27 * s), (0, 0, 34 * s), (4 * s, 0, 27 * s)], 0.6 * s, F('pant', '#5b4a40'), G)
    box('pantTop', F('pant', '#5b4a40'), (0, 0, 34 * s), (12 * s, 2 * s, 0.8 * s), G, bevel=0.0)
    return G


def erhai(at):              # a folded tie-dye hanky
    G = G_('erhai', at); m = F('tiedye', '#33508f', '#3b5a9a', sheen=0.7)
    shape_prism('fp_hanky', [(-22 * s, 0), (22 * s, 0), (15 * s, 22 * s), (-15 * s, 22 * s)], 18 * s, m, G, (0, -9 * s, 0), bevel=0.004)
    for (x, z) in ((-10, 15), (8, 16), (-14, 5), (13, 5), (-2, 7)):
        for k in range(6): sph('tdDot', F('tdW', '#fbf8f3'), ((x + math.cos(k) * 2.6) * s, -9.3 * s, (z + math.sin(k) * 2.6) * s), 0.9 * s, G, (1, 0.3, 1), seg=8)
    return G


def suzhou(at):             # a round silk fan with a plum branch, on a little stand
    G = G_('suzhou', at); w = wood('fanW', '#8a5a3a', '#6e4426')
    box('fanBase', w, (0, 0, 1.5 * s), (22 * s, 10 * s, 3 * s), G, bevel=0.002)
    cyl('fanStick', w, (0, 0, 10 * s), 1.4 * s, 16 * s, G)
    cyl('fanSilk', F('silk', '#f8efe0', sheen=0.8, sub=0.4), (0, 0, 33 * s), 15 * s, 1 * s, G, (math.pi / 2, 0, 0), v=40)
    prim('torus', 'fp_fanRim', w, (0, 0, 33 * s), (1, 1, 1), (math.pi / 2, 0, 0), G, major_radius=15.5 * s, minor_radius=1.3 * s, major_segments=40, minor_segments=8)
    tb('plum', [(-9 * s, -0.8 * s, 25 * s), (-2 * s, -0.8 * s, 31 * s), (6 * s, -0.8 * s, 38 * s)], 0.7 * s, F('plumB', '#5b4a40'), G)
    for (x, z) in ((-5, 28), (0, 33), (3, 36), (7, 39), (-1, 29)): sph('plumF', F('plumF', '#e98a9a', sheen=0.8), (x * s, -1.2 * s, z * s), 1.6 * s, G, (1, 0.5, 1), seg=10)
    return G


def shifen(at):             # a little sky lantern on a stand, a wish brushed on it
    G = G_('shifen', at); w = wood('slW', '#8a5a3a', '#6e4426')
    box('slBase', w, (0, 0, 1.5 * s), (24 * s, 12 * s, 3 * s), G, bevel=0.002)
    cyl('slPost', w, (0, 0, 7 * s), 1.2 * s, 10 * s, G)
    cone('sl', F('skyLan', '#e2574a', '#d9493c', sheen=0.8, sub=0.6, emit=0.1), (0, 0, 28 * s), 9 * s, 13 * s, 30 * s, G, v=4)
    for (z, x) in ((34, -2), (28, 1), (22, -1)): box('slInk', F('ink', '#2f2b2a'), (x * s, -9.6 * s, z * s), (6 * s, 0.4 * s, 1.2 * s), G, (0, 0.5, 0), bevel=0.0)
    cyl('slRing', F('slRing', '#2f2b2a'), (0, 0, 13 * s), 9.4 * s, 1 * s, G, v=4)
    return G


def okinawa(at):            # a little shisa
    G = G_('okinawa', at); clay = F('shisa', '#d9774f', '#cf6c45', sheen=0.5); mane = F('mane', '#c9603a', sheen=0.5)
    blob('fp_shisaBody', [('ell', (0, 0, 12 * s), (11 * s, 9 * s, 12 * s))], clay, parent=G, res=0.003)
    for x in (-6, 6): cyl('shisaLeg', clay, (x * s, -5 * s, 5 * s), 3 * s, 10 * s, G)
    sph('shisaHead', clay, (0, -2 * s, 33 * s), 13 * s, G)
    for k in range(14):
        a = k / 14 * math.tau; sph('shisaMane', mane, (math.cos(a) * 13 * s, 1 * s, 33 * s + math.sin(a) * 13 * s), 4 * s, G, seg=12)
    for x in (-5, 5):
        sph('shisaEye', F('shisaEyeW', '#fbf8f3'), (x * s, -13.4 * s, 36 * s), 3.2 * s, G, (1, 0.4, 1))
        sph('shisaPupil', furniture.mat('eye', glossy, '#241712', rough=0.1), (x * s, -14.6 * s, 36 * s), 1.6 * s, G)
    blob('fp_shisaMouth', [('ell', (0, -12 * s, 27 * s), (7 * s, 3 * s, 3 * s))], F('shisaMouth', '#7a2a20'), parent=G, res=0.002)
    for k in range(5): box('shisaTooth', F('tooth', '#fbf8f3'), ((-4 + k * 2) * s, -14.4 * s, 28.6 * s), (1.4 * s, 0.6 * s, 1.6 * s), G, bevel=0.0)
    sph('shisaNose', clay, (0, -14.5 * s, 31 * s), 3 * s, G, (1.3, 0.8, 0.9))
    return G


def ayutthaya(at):          # a little elephant in its red saddle cloth
    G = G_('ayutthaya', at); grey = F('eleG', '#9a9aa6', '#8e8e9a', sheen=0.5)
    blob('fp_aeBody', [('ell', (-3 * s, 0, 17 * s), (15 * s, 10 * s, 11 * s)), ('ball', (13 * s, 0, 22 * s), 9 * s)], grey, parent=G, res=0.004)
    for x in (-13, -4, 3, 11): cyl('aeLeg', grey, (x * s * 0.85, 4.5 * s * (1 if x % 2 else -1), 5 * s), 3.4 * s, 10 * s, G)
    tb('aeTrunk', [(20 * s, 0, 22 * s), (24 * s, -1 * s, 14 * s), (26 * s, -2 * s, 18 * s)], 2.4 * s, grey, G)
    sph('aeEar', F('aeEar', '#8a8a96'), (11 * s, -7 * s, 23 * s), 6.5 * s, G, (0.9, 0.3, 1.1))
    sph('aeEye', furniture.mat('eye', glossy, '#241712', rough=0.1), (17 * s, -7 * s, 25 * s), 1.1 * s, G)
    blob('fp_aeCloth', [('ell', (-4 * s, 0, 25 * s), (10 * s, 10.6 * s, 5 * s))], F('aeCloth', '#d9493c', sheen=0.7), parent=G, res=0.003)
    tb('aeTrim', [(-13 * s, -9 * s, 21 * s), (5 * s, -9 * s, 21 * s)], 0.8 * s, GOLD(), G)
    return G


def westlake(at):           # a little bamboo basket of Longjing tea leaves
    G = G_('westlake', at)
    cyl('basket', F('basket', '#c9a06a', '#b98f58', sheen=0.4, bump=0.8, scale=200), (0, 0, 10 * s), 15 * s, 20 * s, G, v=32)
    for k in range(5): prim('torus', 'fp_bWeave', F('bWeave', '#a8803f'), (0, 0, (2 + k * 4) * s), (1, 1, 1), parent=G, major_radius=15.2 * s, minor_radius=0.7 * s, major_segments=32, minor_segments=6)
    r = random.Random(7)
    for k in range(18): sph('teaLeaf', F('teaLeaf', '#6f9a4a', '#7fa85a', sheen=0.6), (r.uniform(-11, 11) * s, r.uniform(-10, 6) * s, (20 + r.uniform(0, 4)) * s), 1, G, (2.6 * s, 1.2 * s, 1.2 * s), seg=10).rotation_euler = (0, 0, r.uniform(0, 3))
    return G


def lijiang(at):            # a notebook of rough Dongba paper, tied with string, a pictograph on the cover
    G = G_('lijiang', at)
    box('dongba', F('dongba', '#e8d9b0', '#ddcb9e', sheen=0.3, bump=0.8), (0, 0, 18 * s), (28 * s, 8 * s, 36 * s), G, bevel=0.003)
    box('dongbaSpine', F('dongbaSp', '#c9b48a'), (-13 * s, -0.5 * s, 18 * s), (3 * s, 8.4 * s, 36 * s), G, bevel=0.002)
    for z in (10, 18, 26): box('dongbaStr', F('string', '#8a5a3a'), (-12 * s, -4.4 * s, z * s), (5 * s, 0.6 * s, 0.8 * s), G, bevel=0.0)
    prim('torus', 'fp_dbSun', F('ink', '#2f2b2a'), (2 * s, -4.3 * s, 22 * s), (1, 1, 1), (math.pi / 2, 0, 0), G, major_radius=4 * s, minor_radius=0.6 * s, major_segments=24, minor_segments=6)
    tb('dbLine', [(-6 * s, -4.3 * s, 14 * s), (10 * s, -4.3 * s, 14 * s)], 0.6 * s, F('ink', '#2f2b2a'), G)
    tb('dbLeg', [(2 * s, -4.3 * s, 18 * s), (2 * s, -4.3 * s, 14 * s)], 0.6 * s, F('ink', '#2f2b2a'), G)
    return G


def wuzhen(at):             # a blue print cloth pouch, drawstring at the top
    G = G_('wuzhen', at); m = F('pouch', '#2a3f7a', '#33508f', sheen=0.7)
    blob('fp_pouch', [('ell', (0, 0, 13 * s), (16 * s, 12 * s, 14 * s)), ('ell', (0, 0, 28 * s), (10 * s, 8 * s, 5 * s))], m, parent=G, res=0.004)
    prim('torus', 'fp_pouchTie', F('pouchTie', '#fbf8f3'), (0, 0, 25 * s), (1, 1, 1), parent=G, major_radius=9 * s, minor_radius=0.9 * s, major_segments=24, minor_segments=6)
    r = random.Random(5)
    for k in range(9):
        x, z = r.uniform(-11, 11), r.uniform(4, 22)
        for j in range(5): sph('pDot', F('tdW', '#fbf8f3'), ((x + math.cos(j * 1.26) * 1.8) * s, -(math.sqrt(max(0, 1 - (x / 16) ** 2 - ((z - 13) / 14) ** 2)) * 12 + 0.2) * s, (z + math.sin(j * 1.26) * 1.8) * s), 0.8 * s, G, (1, 0.3, 1), seg=8)
    return G


def milford(at):            # a kiwi plush
    G = G_('milford', at); m = F('kiwi', '#8a5a3a', '#7a4e33', sheen=1.0, bump=0.9, scale=220)
    sph('kiwiBody', m, (0, 0, 13 * s), 15 * s, G, (1.15, 0.9, 0.85))
    tb('kiwiBeak', [(14 * s, -1 * s, 15 * s), (24 * s, -2 * s, 10 * s), (30 * s, -2 * s, 6 * s)], 1.1 * s, F('kiwiBeak', '#e8c07a'), G)
    sph('kiwiEye', furniture.mat('eye', glossy, '#241712', rough=0.1), (12 * s, -8 * s, 18 * s), 1.2 * s, G)
    for x in (-4, 4): tb('kiwiLeg', [(x * s, 0, 3 * s), (x * s, -1 * s, 0)], 1.2 * s, F('kiwiLeg', '#e8c07a'), G)
    return G


def whitetemple(at):        # a little white wind chime with a glinting tip
    G = G_('whitetemple', at); wt = F('wt', '#fbf8f3', sheen=0.6)
    box('wtTop', wt, (0, 0, 52 * s), (34 * s, 8 * s, 3 * s), G, bevel=0.003)
    for k, x in enumerate((-12, -6, 0, 6, 12)):
        tb('wtStr', [(x * s, 0, 51 * s), (x * s, 0, (44 - abs(x) * 0.3) * s)], 0.3 * s, F('cord', '#8a8a8a'), G)
        cyl('wtRod', furniture.mat('wtRod', glossy, '#f2f2f6', rough=0.2), (x * s, 0, (36 - abs(x) * 0.3) * s), 1.2 * s, 16 * s, G, v=12)
    cone('wtTip', furniture.mat('wtTip', glossy, '#dfe8f5', rough=0.08, coat=1.0), (0, 0, 16 * s), 0.3 * s, 5 * s, 10 * s, G, v=4)
    tb('wtTipStr', [(0, 0, 28 * s), (0, 0, 21 * s)], 0.3 * s, F('cord', '#8a8a8a'), G)
    tb('wtHang', [(0, 0, 53.5 * s), (0, 0, 58 * s)], 0.4 * s, F('cord', '#8a8a8a'), G)
    box('wtStand', wood('wtStand', '#b57a4a', '#9a6440'), (0, 0, 1.5 * s), (8 * s, 8 * s, 3 * s), G)   # (it stands: a little post holds it up)
    cyl('wtPost', wood('wtStand', '#b57a4a', '#9a6440'), (-18 * s, 0, 30 * s), 1 * s, 58 * s, G, v=8)
    box('wtArm', wood('wtStand', '#b57a4a', '#9a6440'), (-9 * s, 0, 59 * s), (20 * s, 1.6 * s, 1.6 * s), G)
    return G


def hobbiton(at):           # a little round green door in a mound of grass
    G = G_('hobbiton', at)
    mm = F('mound', '#7fb85a', '#6aa84b', sheen=0.8, bump=0.7)
    cyl('moundFoot', mm, (0, 0, 3 * s), 28.5 * s, 6 * s, G, sc=(1, 0.58), v=40)          # (flat underneath: it sits on the shelf)
    sph('mound', mm, (0, 0, 6 * s), 30 * s, G, (1, 0.6, 0.75), seg=40)
    cyl('hobFrame', F('hobStone', '#d8d2ca', sheen=0.3), (0, -16 * s, 13 * s), 12 * s, 3 * s, G, (math.pi / 2, 0, 0), v=40)
    cyl('hobDoor', F('hobDoor', '#3f8a56', sheen=0.4), (0, -17.8 * s, 13 * s), 9.5 * s, 2 * s, G, (math.pi / 2, 0, 0), v=40)
    sph('hobKnob', GOLD(), (0, -19 * s, 13 * s), 1.4 * s, G)
    return G


def alishan(at):            # a slice of cypress on a little stand, its rings showing
    G = G_('alishan', at)
    box('cypBase', wood('cypBase', '#8a5a3a', '#6e4426'), (0, 0, 2 * s), (30 * s, 12 * s, 4 * s), G, bevel=0.002)
    cyl('cypBark', F('cypBark', '#7a4c2a', bump=0.8), (0, 0, 26 * s), 21 * s, 5 * s, G, (math.pi / 2, 0, 0), v=48)
    cyl('cypFace', F('cypFace', '#e0b27a', '#d6a46a', sheen=0.3), (0, -2.6 * s, 26 * s), 19.5 * s, 0.4 * s, G, (math.pi / 2, 0, 0), v=48)
    for r_ in (16, 12.5, 9, 6, 3): prim('torus', 'fp_cypRing', F('cypRing', '#c9965f'), (0, -2.8 * s, 26 * s), (1, 1, 1), (math.pi / 2, 0, 0), G, major_radius=r_ * s, minor_radius=0.45 * s, major_segments=48, minor_segments=6)
    return G


def shirakawa(at):          # a little gassho house with snow on its roof
    G = G_('shirakawa', at)
    box('gHouse', F('gHouse', '#8a5a3a', sheen=0.3), (0, 0, 7 * s), (36 * s, 22 * s, 14 * s), G, bevel=0.003)
    for x in (-8, 8): box('gWin', F('gWin', '#f5c04a', emit=0.3), (x * s, -11.1 * s, 7 * s), (6 * s, 0.6 * s, 5 * s), G, bevel=0.0)
    shape_prism('fp_gRoof', [(-24 * s, 13 * s), (24 * s, 13 * s), (0, 52 * s)], 26 * s, F('thatch', '#a8803f', '#9a7438', sheen=0.4, bump=0.9, scale=220), G, (0, -13 * s, 0), bevel=0.003)
    shape_prism('fp_gSnow', [(-18 * s, 24 * s), (18 * s, 24 * s), (0, 54 * s)], 27 * s, F('svSnow', '#fbf8f3', sheen=0.7, sub=0.5), G, (0, -13.5 * s, 0.5 * s), bevel=0.004)
    return G


def waitomo(at):            # a dark pebble with tiny blue lights on it
    G = G_('waitomo', at)
    sph('pebble', F('pebble', '#2a3346', '#232b3c', sheen=0.4), (0, 0, 11 * s), 22 * s, G, (1, 0.7, 0.5), seg=40)
    r = random.Random(11)
    for k in range(9):
        a = r.uniform(0.2, 2.9); b = r.uniform(-0.6, 0.9)
        p = Vector((math.cos(a) * 21 * s * math.cos(b), -math.sin(a) * 15 * s * math.cos(b), 11 * s + math.sin(b) * 10.5 * s))
        sph('glow', furniture.mat('glowworm', glow, '#9fe8ff', 4.0), tuple(p), (0.8 + r.random() * 0.6) * s, G, seg=8)
    return G


def yuanyang(at):           # a little bundle of golden rice ears tied with red string
    G = G_('yuanyang', at); stem = F('riceStem', '#d9b24a'); ear = F('riceEar', '#e8c05a', '#ddb24c', sheen=0.6)
    for k in range(9):
        a = (k - 4) * 0.07; x0 = (k - 4) * 0.7 * s
        tip = Vector((x0 + math.sin(a) * 44 * s, 0, math.cos(a) * 44 * s))
        tb('riceS', [(x0 * 0.2, 0, 0), tuple(tip)], 0.5 * s, stem, G)
        for j in range(5): sph('riceG', ear, tuple(tip + Vector((math.sin(a) + 0.15 * (j % 2 - 0.5), 0, math.cos(a))) * (-j * 2.2 * s)), 1.5 * s, G, (1, 1, 1.5), seg=8)
    box('riceTie', F('riceTie', '#d9493c'), (0, 0, 14 * s), (7 * s, 4 * s, 2 * s), G, bevel=0.001)
    return G


def tekapo(at):             # a jar of stars
    G = G_('tekapo', at)
    cyl('jarIn', F('jarIn', '#2a3360', sheen=0.3), (0, 0, 16 * s), 13 * s, 30 * s, G)
    cyl('jar', glass(), (0, 0, 16 * s), 14 * s, 32 * s, G)
    cyl('jarLid', F('jarLid', '#a8703f'), (0, 0, 33.5 * s), 11 * s, 4 * s, G)
    r = random.Random(4)
    for k in range(7):
        pts = [(math.cos(math.pi / 2 + j * math.pi / 5) * (2.6 if j % 2 == 0 else 1.1) * s, math.sin(math.pi / 2 + j * math.pi / 5) * (2.6 if j % 2 == 0 else 1.1) * s) for j in range(10)]
        shape_prism('fp_jarStar', pts, 0.8 * s, furniture.mat('jarStar', glow, '#ffd86a', 2.0), G, (r.uniform(-8, 8) * s, -12 * s, r.uniform(6, 28) * s))
    return G


CATALOG = {k: v for k, v in list(globals().items()) if callable(v) and k in (
    'chiangmai pai krabi floatingmarket inthanon fuji fushimi guilin swiss furano dunhuang hoian bali venice santorini holland paris kenya '
    'antarctica egypt istanbul jiufen nara watarun queenstown sunmoonlake kamakura erhai suzhou shifen okinawa ayutthaya westlake lijiang '
    'wuzhen milford whitetemple hobbiton alishan shirakawa waitomo yuanyang tekapo').split()}
