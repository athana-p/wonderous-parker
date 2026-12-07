# The things in Parker's yard, built in code like everything else: his toys, the gift box, the snowman (as it grows and
# as it melts), the visitors' snack dishes, what they leave him, what he carries in his mouth, and a few little effects
# (hearts, sleepy z, the puff of a sigh, a sparkle). Toys are soft vinyl like him; snow, dishes and gifts are felt.
# Each builder makes one prop standing on the snow at `at` (the camera looks at it along +Y) and returns its empty;
# every object it makes is named pp_… so the renderer can clear it away. Sizes are in the yard's units (Parker ≈ 1.3 tall).
import bpy, math, random
from mathutils import Vector
from lib import *
from yard import _rbox, ball, shape_prism, snow_cap

R = random.Random(11)
_M = {}


def mat(key, fn, *a, **k):
    if key not in _M: _M[key] = fn('pp_' + key, *a, **k)
    return _M[key]


def group(name, at):
    return empty('pp_' + name, at)


def clear():
    for o in list(bpy.data.objects):
        if o.name.startswith('pp_'): bpy.data.objects.remove(o, do_unlink=True)


# ---------------- toys ----------------
def toy_ball(at, spin=0.0):
    """his blue ball with white stars, spun by `spin` (radians) about the axis it rolls on as it goes across the view"""
    G = group('ball', at); r = 0.16
    S = empty('pp_ballS', (0, 0, r), G, (0, spin, 0))
    ball('pp_ball', mat('ballB', vinyl, '#3f78c8', rough=0.35, sub=0.15, coat=0.4), (0, 0, 0), r, S)
    for i, (th, ph) in enumerate(((0, 0), (1.1, 0.3), (1.1, 2.4), (1.1, 4.5), (2.0, 1.35), (2.0, 3.45), (2.0, 5.55), (3.14, 0))):
        d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        st = shape_prism('pp_star', [(math.cos(a) * (0.055 if k % 2 == 0 else 0.026), math.sin(a) * (0.055 if k % 2 == 0 else 0.026)) for k, a in ((k, math.pi / 2 + k * math.pi / 5) for k in range(10))],
                         0.012, mat('ballW', vinyl, '#fbf7f0', rough=0.4, sub=0.1, coat=0.3), S, d * (r - 0.004), (0, 0, 0), bevel=0.004)
        st.rotation_euler = d.to_track_quat('-Y', 'Z').to_euler()
    return G


def toy_duck(at, heading=0.0):
    G = group('duck', at); G.rotation_euler = (0, 0, heading)
    y = mat('duck', vinyl, '#f6cc45', rough=0.3, sub=0.15, coat=0.5)
    blob('pp_duckB', [('ell', (0, 0, 0.11), (0.17, 0.13, 0.1)), ('ell', (0.13, 0, 0.13), (0.05, 0.05, 0.07)), ('ball', (-0.1, 0, 0.27), 0.1)], y, parent=G)
    ball('pp_beak', mat('beak', vinyl, '#ef8a3a', rough=0.35), (-0.2, 0, 0.255), 0.045, G, (1.3, 0.9, 0.55))
    for s in (-1, 1): ball('pp_eye', mat('eye', glossy, '#2a2321', rough=0.15), (-0.155, s * 0.055, 0.3), 0.017, G)
    return G


def toy_bone(at, heading=0.0):
    G = group('bone', at); G.rotation_euler = (0, 0, heading); m = mat('bone', vinyl, '#f4e6cf', rough=0.5, sub=0.25, coat=0.2)
    blob('pp_bone', [('cap', (0, 0, 0.06), 0.15, 0.045)] + [('ball', (sx * 0.17, sy * 0.045, 0.065), 0.055) for sx in (-1, 1) for sy in (-1, 1)], m, parent=G)
    return G


def toy_bubbles(at):
    """the bubble machine: a mint box, a round grille, a yellow button, the pink wand loop on top"""
    G = group('bubbles', at)
    _rbox('pp_bmBox', mat('bm', vinyl, '#8fd0b5', rough=0.4, sub=0.1, coat=0.3), (0, 0, 0.13), (0.36, 0.26, 0.24), G, bevel=0.05)
    prim('cyl', 'pp_bmGrille', mat('bmW', vinyl, '#f4f1ea', rough=0.45), (-0.05, -0.132, 0.13), (0.075, 0.075, 0.01), (math.pi / 2, 0, 0), G, vertices=28)
    for a in range(7):
        ang = a / 7 * 2 * math.pi; ball('pp_bmHole', mat('bmH', plain, '#7fb5a0', 0.6), (-0.05 + math.cos(ang) * 0.045, -0.142, 0.13 + math.sin(ang) * 0.045), 0.011, G)
    ball('pp_bmBtn', mat('bmY', vinyl, '#f3c443', rough=0.35), (0.11, -0.13, 0.17), 0.028, G, (1, 0.5, 1))
    tube('pp_bmStick', [(0.06, 0, 0.25), (0.08, 0, 0.36), (0.1, 0, 0.44)], 0.012, mat('bmP', vinyl, '#ef8f96', rough=0.4), G)
    prim('torus', 'pp_bmRing', mat('bmP', vinyl, '#ef8f96', rough=0.4), (0.12, 0, 0.5), (1, 1, 1), (math.pi / 2, 0, 0.2), G, major_radius=0.06, minor_radius=0.013)
    return G


def toy_rope(at, heading=0.0):
    """the tug rope: blue and white twisted, a knot at each end"""
    G = group('rope', at); G.rotation_euler = (0, 0, heading)
    b, w = mat('ropeB', felt, '#4f7fc9', sheen=0.6, bump=0.3, scale=90), mat('ropeW', felt, '#f6f2ea', sheen=0.6, bump=0.3, scale=90)
    n = 9
    for i in range(n):
        x = -0.24 + i * 0.48 / (n - 1)
        prim('sphere', 'pp_ropeSeg', b if i % 2 else w, (x, 0, 0.045), (0.04, 0.034, 0.034), (0.5 if i % 2 else -0.5, 0, 0), G, segments=16, ring_count=10)
    for sx in (-1, 1): ball('pp_ropeKnot', b, (sx * 0.3, 0, 0.06), 0.06, G)
    return G


def toy_kite(at, lying=False):
    """a diamond kite facing us: cream / yellow / red / yellow quarters, a tail with bows (it flies: the game turns it).
    lying: put down flat on the snow, tilted a little toward us, its tail trailing on the ground"""
    G0 = group('kite', at)
    G = empty('pp_kiteL', (0, 0.0, -0.8), empty('pp_kiteT', (0, 0.1, 0.2), G0, (-math.pi / 2 + 0.45, 0, 0.3)), (0, 0, 0)) if lying else G0
    q = [mat('kC', felt, '#f6ead2', sheen=0.4), mat('kY', felt, '#f0bf4a', sheen=0.4), mat('kR', felt, '#e0614e', sheen=0.4), mat('kY', felt, '#f0bf4a', sheen=0.4)]
    T, B, L, Rr = (0, 0.42), (0, -0.42), (-0.28, 0.08), (0.28, 0.08)
    for i, tri in enumerate(((T, Rr, (0, 0.08)), (Rr, B, (0, 0.08)), (B, L, (0, 0.08)), (L, T, (0, 0.08)))):
        shape_prism('pp_kite', list(tri), 0.012, q[i], G, (0, 0, 0.8), (0, 0, 0))
    for p, r in ((T, B), (L, Rr)): tube('pp_kSpar', [(p[0], 0.02, 0.8 + p[1]), (r[0], 0.02, 0.8 + r[1])], 0.007, mat('kW', wood, '#b9875c', '#956a45'), G)
    if lying:                      # the tail lies on the snow beside it, from its lower point off to the right
        T, pts = G0, [(0.11 + 0.08 * i, -0.27 - 0.03 * math.sin(i * 1.2), 0.016) for i in range(7)]
    else:
        T, pts = G, [(0.03 * math.sin(i * 1.3), -0.01, 0.38 - i * 0.07) for i in range(7)]
    tube('pp_kTail', pts, 0.005, mat('kS', plain, '#8a6d5a', 0.8), T)
    for i in (2, 4, 6): ball('pp_kBow', mat('kB', felt, '#7fa6dd', sheen=0.6), pts[i], 0.028, T, (1.5, 0.5, 0.8) if not lying else (1.5, 0.8, 0.4))
    return G0


def toy_sprinkler(at):
    G = group('sprinkler', at)
    prim('cyl', 'pp_spBase', mat('spG', vinyl, '#5fae6e', rough=0.4), (0, 0, 0.03), (0.17, 0.17, 0.03), (0, 0, 0), G, vertices=32, bevel=0.015)
    prim('cyl', 'pp_spPost', mat('spY', vinyl, '#efc04a', rough=0.35), (0, 0, 0.12), (0.025, 0.025, 0.08), (0, 0, 0), G, vertices=16)
    _rbox('pp_spArm', mat('spY', vinyl, '#efc04a', rough=0.35), (0, 0, 0.2), (0.38, 0.05, 0.03), G, bevel=0.012)
    for sx in (-1, 1): ball('pp_spNoz', mat('spY', vinyl, '#efc04a', rough=0.35), (sx * 0.19, 0, 0.215), 0.028, G)
    tube('pp_spHose', [(0.15, 0.05, 0.03), (0.28, 0.1, 0.025), (0.33, 0.25, 0.025), (0.22, 0.38, 0.025)], 0.022, mat('spH', vinyl, '#3f8a55', rough=0.45), G)
    return G


def toy_yarn(at, spin=0.0, tail=True):
    """the cat's red yarn ball: wound strands over a soft core, a loose end (rolling: turned by `spin`, no end: the game
    draws the thread it leaves behind)"""
    G = group('yarn', at); r = 0.13; m = mat('yarn', felt, '#d8474f', '#c43a43', sheen=0.8, bump=0.4, scale=120)
    S = empty('pp_yarnS', (0, 0, r), G, (0, spin, 0)); rr = random.Random(5)
    ball('pp_yarnCore', m, (0, 0, 0), r, S)
    for i in range(9):
        prim('torus', 'pp_yarnW', m, (0, 0, 0), (1, 1, 1), (rr.uniform(0, 3.1), rr.uniform(0, 3.1), 0), S, major_radius=r * 0.99, minor_radius=0.011, major_segments=40, minor_segments=8)
    if tail: tube('pp_yarnEnd', [(r * 0.8, -0.02, 0.05), (r + 0.1, -0.06, 0.012), (r + 0.22, 0.03, 0.012), (r + 0.3, -0.05, 0.012)], 0.01, m, G)
    return G


def toy_temari(at, spin=0.0):
    """Kinako's temari: a cream ball wound with bands of red, teal, gold and blue, a little bell tassel (turned by `spin` as it rolls)"""
    G0 = group('temari', at); r = 0.13
    G = empty('pp_tmS', (0, 0, r), G0, (0, spin, 0)); G = empty('pp_tmO', (0, 0, -r), G)
    ball('pp_tmCore', mat('tmC', felt, '#f5ecd9', sheen=0.6, scale=150), (0, 0, r), r, G)
    cols = ['#d6534f', '#3c9c97', '#e8b544', '#4b6db2', '#d6534f', '#3c9c97']
    for i, c in enumerate(cols):
        a = i * math.pi / len(cols)
        prim('torus', 'pp_tmBand', mat('tm' + str(i % 4), felt, c, sheen=0.7, scale=150), (0, 0, r), (1, 1, 1), (math.pi / 2, 0, a), G, major_radius=r * 1.005, minor_radius=0.014, major_segments=48, minor_segments=8)
    prim('torus', 'pp_tmBelt', mat('tm2', felt, '#e8b544', sheen=0.7), (0, 0, r), (1, 1, 1), (0, 0, 0), G, major_radius=r * 1.01, minor_radius=0.016, major_segments=48, minor_segments=8)
    ball('pp_tmBell', mat('gold', glossy, '#d9a64e', rough=0.25, coat=0.3), (0.0, -r * 0.9, r * 1.75), 0.03, G)
    return G0


# ---------------- in the yard ----------------
def giftbox(at):
    """the box by his door where the visitors' gifts are kept: kraft cardboard, a red ribbon and bow, a paw on the front"""
    G = group('giftbox', at); bx = mat('gbox', felt, '#d3a46b', '#c7955c', sheen=0.4, bump=0.25, scale=80); rb = mat('gRib', felt, '#d6474c', sheen=0.8)
    _rbox('pp_gbBody', bx, (0, 0, 0.17), (0.42, 0.36, 0.3), G, bevel=0.03)
    _rbox('pp_gbLid', bx, (0, 0, 0.34), (0.47, 0.41, 0.07), G, bevel=0.025)
    _rbox('pp_gbRibV', rb, (0, 0, 0.19), (0.07, 0.42, 0.38), G, bevel=0.012)
    _rbox('pp_gbRibH', rb, (0, 0, 0.19), (0.48, 0.07, 0.38), G, bevel=0.012)
    for s in (-1, 1): ball('pp_gbLoop', rb, (s * 0.07, 0, 0.42), 0.065, G, (1.2, 0.55, 0.75))
    ball('pp_gbKnot', rb, (0, 0, 0.41), 0.035, G)
    from yard import paw
    before = set(o.name for o in bpy.data.objects)
    paw(mat('gPaw', felt, '#b5673f', sheen=0.4), G, (0.12, -0.185, 0.13), 0.04)
    for o in bpy.data.objects:
        if o.name not in before: o.name = 'pp_' + o.name          # (so it is cleared away with the rest)
    return G


def snowman(at, stage=3, melt=0.0):
    """what Parker builds on snowy days: 0 a pile, 1 a big snowball, 2 + head, face, scarf and buttons, 3 + twig arms.
    melt 0…1: it slumps, the head sinks, the scarf droops; nearly gone it is a low pile again (with his twig if it had arms)"""
    G = group('snowman', at); sn = mat('snow', felt, '#fdf9f5', '#f0ebea', sheen=0.7, sub=0.6, bump=0.3, scale=40, var_scale=0.8)
    if stage == 0 or melt > 0.92:
        k = 1.0 if stage == 0 else max(0.25, 1 - (melt - 0.92) * 8)
        blob('pp_smPile', [('ell', (0, 0, 0.05), (0.42 * k, 0.32 * k, 0.16 * k)), ('ell', (0.12 * k, 0.05, 0.1 * k), (0.2 * k, 0.18 * k, 0.12 * k))], sn, parent=G)
        if stage == 3: twig_obj(G, (0.25, -0.1, 0.04), (0, 0, 0.3), 0.6)
        return G
    sq, wx = 1 - melt * 0.55, 1 + melt * 0.25
    r1 = 0.36
    blob('pp_smBody', [('ell', (0, 0, r1 * sq), (r1 * wx, r1 * wx, r1 * sq))], sn, parent=G)
    if stage >= 2:
        r2 = 0.24; hz = 2 * r1 * sq + r2 * 0.8 * (1 - melt * 0.25)
        blob('pp_smHead', [('ell', (0, 0, hz), (r2 * (1 + melt * 0.1), r2, r2 * (1 - melt * 0.2)))], sn, parent=G)
        coal = mat('coal', glossy, '#2b2522', rough=0.35, coat=0.3)
        for s in (-1, 1): ball('pp_smEye', coal, (s * 0.08, -r2 * 0.88, hz + 0.05), 0.03, G)
        for i in range(5): ball('pp_smMouth', coal, (-0.08 + i * 0.04, -r2 * 0.9, hz - 0.07 - 0.02 * math.sin(i / 4 * math.pi)), 0.016, G)
        prim('cone', 'pp_smNose', mat('carrot', felt, '#ee8a3c', sheen=0.6), (0.0, -r2 - 0.07, hz), (1, 1, 1), (math.pi / 2 + 0.15 + melt * 0.6, 0, 0), G, radius1=0.035, depth=0.16, vertices=12)
        for s in (-1, 1): ball('pp_smCheek', mat('cheek', felt, '#f3b2b6', sheen=0.6), (s * 0.15, -r2 * 0.78, hz - 0.02), 0.03, G, (1, 0.4, 0.8))
        sc = mat('scarf', felt, '#d24f55', '#bf434b', sheen=0.8)
        nz = 2 * r1 * sq + 0.02
        prim('torus', 'pp_smScarf', sc, (0, 0, nz), (1, 1, 0.8), (0.08, 0, 0), G, major_radius=r2 * 0.9, minor_radius=0.05, major_segments=32, minor_segments=10)
        _rbox('pp_smTail', sc, (0.12, -0.2, nz - 0.16 - melt * 0.05), (0.1, 0.04, 0.3), G, (0.15, 0, 0.2 + melt * 0.5), bevel=0.02)
        for i in range(3): ball('pp_smBtn', coal, (0, -r1 * wx * 0.96, r1 * sq * (1.45 - i * 0.38)), 0.026, G)
    if stage >= 3 and melt < 0.7:              # twig arms stuck into his sides, reaching out and up (drooping as he melts) — the user saw them floating beside him
        a = 0.45 - melt * 0.8; half = 0.22 * 0.75
        for s in (-1, 1):
            inner = Vector((s * 0.22 * wx, -0.02, r1 * sq * 1.3)); d = Vector((s * math.cos(a), 0, math.sin(a)))
            twig_obj(G, tuple(inner + d * half), (0, -a, 0 if s > 0 else math.pi), 0.75)
    return G


def dish(at, kind):
    """a snack put out for a visitor: seeds for the sparrow (blue rim), nuts for the squirrel (green), a little fish for the cat (orange)"""
    G = group('dish_' + kind, at); rim = {'sparrow': '#7ea7d8', 'squirrel': '#86b979', 'cat': '#ec9a55'}[kind]
    prim('cyl', 'pp_dPlate', mat('dPlate', felt, '#f6f1e8', sheen=0.5, scale=90), (0, 0, 0.02), (0.24, 0.24, 0.02), (0, 0, 0), G, vertices=36, bevel=0.012)
    prim('torus', 'pp_dRim', mat('dRim' + kind, felt, rim, sheen=0.6), (0, 0, 0.04), (1, 1, 0.6), (0, 0, 0), G, major_radius=0.23, minor_radius=0.025, major_segments=40, minor_segments=10)
    if kind == 'sparrow':
        for i in range(26):
            a, d = R.uniform(0, 6.28), R.uniform(0, 0.15)
            ball('pp_dSeed', mat('seed', felt, '#e9d39a', sheen=0.4), (math.cos(a) * d, math.sin(a) * d, 0.055), 0.016, G, (1.4, 0.9, 0.7))
    elif kind == 'squirrel':
        for i in range(6):
            a, d = i / 6 * 6.28 + 0.3, 0.09 if i else 0
            walnut_obj(G, (math.cos(a) * d, math.sin(a) * d, 0.06), 0.045)
    else:
        f = mat('fish', felt, '#b8c6d6', '#9fb0c4', sheen=0.8)
        blob('pp_dFish', [('ell', (0, 0, 0.07), (0.13, 0.045, 0.035)), ('ell', (0.15, 0, 0.07), (0.035, 0.012, 0.05), (0, 0, 0))], f, parent=G)
        ball('pp_dFishEye', mat('eye', glossy, '#2a2321', rough=0.15), (-0.09, -0.04, 0.08), 0.01, G)
    return G


# ---------------- small things: what he carries, what the visitors leave ----------------
def twig_obj(G, loc, rot, s=1.0):
    T = empty('pp_twigG', loc, G, rot); T.scale = (s, s, s); w = mat('twig', felt, '#7a5236', '#6a4630', sheen=0.3, bump=0.4, scale=60)
    tube('pp_twig', [(-0.22, 0, 0), (-0.05, 0, 0.01), (0.12, 0, 0.0), (0.24, 0, 0.02)], 0.014, w, T)
    tube('pp_twigF', [(-0.02, 0, 0.01), (0.05, 0, 0.08), (0.08, 0, 0.11)], 0.009, w, T)
    tube('pp_twigF', [(0.12, 0, 0.0), (0.17, 0, -0.05)], 0.008, w, T)
    return T


def twig(at, heading=0.0): G = group('twig', at); twig_obj(G, (0, 0, 0.03), (0, 0, heading)); return G


def card(at, turn=-8.0):
    """a postcard from his trip, standing up a little toward us: a picture, a stamp, a few written lines"""
    G0 = group('card', at); G0.rotation_euler = (math.radians(-12), 0, math.radians(turn))       # facing us, leaning back a little (he carries it so)
    G = empty('pp_cardIn', (0, 0, 0.13), G0)
    _rbox('pp_cBack', mat('cWhite', felt, '#fbf6ec', sheen=0.4, scale=200), (0, 0, 0), (0.36, 0.008, 0.25), G, bevel=0.006)
    _rbox('pp_cPic', mat('cPic', felt, '#7fb0d9', '#6c9fca', sheen=0.4), (-0.07, -0.006, 0.01), (0.18, 0.004, 0.18), G, bevel=0.003)
    ball('pp_cSun', mat('cSun', felt, '#f3c95a', sheen=0.4), (-0.11, -0.01, 0.06), 0.025, G, (1, 0.2, 1))
    _rbox('pp_cHill', mat('cHill', felt, '#7fb36f', sheen=0.4), (-0.07, -0.009, -0.05), (0.18, 0.004, 0.06), G, bevel=0.003)
    _rbox('pp_cStamp', mat('cStamp', felt, '#d9605a', sheen=0.4), (0.12, -0.006, 0.07), (0.07, 0.004, 0.08), G, bevel=0.003)
    for i in range(3): _rbox('pp_cLine', mat('cInk', plain, '#a8978a', 0.8), (0.1, -0.006, -0.02 - i * 0.04), (0.12, 0.003, 0.008), G)
    return G0


def walnut_obj(G, loc, r):
    w = mat('walnut', felt, '#a8743f', '#8f6033', sheen=0.4, bump=0.6, scale=110)
    for s in (-1, 1): ball('pp_wal', w, (loc[0] + s * r * 0.35, loc[1], loc[2]), r * 0.75, G, (0.8, 1.0, 0.9))


def gift(at, kind):
    """one of the little things the visitors leave on the snow for him"""
    G = group('gift_' + kind, at)
    if kind in ('feather', 'bluefeather'):
        c = '#a8805f' if kind == 'feather' else '#5f8fd6'
        blob('pp_feather', [('ell', (0, 0, 0.025), (0.15, 0.045, 0.012), (0, 0, 0.5))], mat('fe' + kind, felt, c, sheen=0.9, bump=0.2), parent=G)
        tube('pp_quill', [(-0.17 * math.cos(0.5), -0.17 * math.sin(0.5), 0.02), (0.15 * math.cos(0.5), 0.15 * math.sin(0.5), 0.03)], 0.005, mat('quill', felt, '#f1e6d3'), G)
    elif kind == 'pinecone':
        pc = mat('pine', felt, '#9a643a', '#7f512e', sheen=0.4, bump=0.5)
        for i in range(6):
            z = 0.03 + i * 0.04; rr = 0.07 * math.sin(math.pi * (i + 0.7) / 6.4) + 0.02
            prim('cone', 'pp_pcRing', pc, (0, 0, z), (1, 1, 1), (math.pi, 0, i * 0.5), G, radius1=rr, depth=0.05, vertices=8)
        tube('pp_pcStem', [(0, 0, 0.25), (0.01, 0, 0.29)], 0.01, mat('twig', felt, '#7a5236'), G)
    elif kind == 'pebble':
        ball('pp_pebble', mat('pebble', felt, '#9aa3ad', '#8a94a0', sheen=0.3, bump=0.2), (0, 0, 0.04), 0.09, G, (1.25, 1, 0.5))
    elif kind == 'flower':
        tube('pp_flStem', [(0, 0, 0), (0.01, 0, 0.12), (0, 0, 0.22)], 0.009, mat('leaf', felt, '#6f9f5e'), G)
        ball('pp_flLeaf', mat('leaf', felt, '#6f9f5e'), (0.04, 0, 0.08), 0.03, G, (1.6, 0.4, 0.7))
        for i in range(5):
            a = i / 5 * 6.28; ball('pp_flPetal', mat('flP', felt, '#a98ad8', sheen=0.8), (math.cos(a) * 0.04, -0.01, 0.24 + math.sin(a) * 0.04), 0.03, G, (1, 0.5, 1))
        ball('pp_flMid', mat('flY', felt, '#f3cf5a', sheen=0.6), (0, -0.02, 0.24), 0.02, G)
    elif kind == 'clover':
        tube('pp_clStem', [(0, 0, 0), (0, 0, 0.14)], 0.008, mat('clG', felt, '#4f9a55', sheen=0.7), G)
        for i in range(4):
            a = i / 4 * 6.28 + 0.785
            for s in (-1, 1): ball('pp_clLeaf', mat('clG', felt, '#4f9a55', sheen=0.7), (math.cos(a) * 0.05 + s * 0.015 * math.sin(a), -0.01, 0.16 + math.sin(a) * 0.05 - s * 0.015 * math.cos(a)), 0.032, G, (1, 0.35, 1))
    elif kind == 'walnut':
        walnut_obj(G, (0, 0, 0.06), 0.07)
    elif kind == 'yarnbit':
        m = mat('yarnP', felt, '#e5788f', sheen=0.8, bump=0.4, scale=120)
        ball('pp_ybCore', m, (0, 0, 0.06), 0.06, G)
        for i in range(4): prim('torus', 'pp_ybW', m, (0, 0, 0.06), (1, 1, 1), (R.uniform(0, 3), R.uniform(0, 3), 0), G, major_radius=0.06, minor_radius=0.007, major_segments=32, minor_segments=6)
        tube('pp_ybEnd', [(0.05, -0.02, 0.02), (0.12, -0.04, 0.008), (0.18, 0.02, 0.008)], 0.007, m, G)
    elif kind == 'button':
        prim('cyl', 'pp_btn', mat('btn', vinyl, '#e0594f', rough=0.35), (0, 0, 0.02), (0.07, 0.07, 0.018), (0, 0, 0), G, vertices=28, bevel=0.01)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): ball('pp_btnH', mat('btnH', plain, '#9e3a33', 0.6), (dx * 0.017, dy * 0.017, 0.038), 0.009, G, (1, 1, 0.4))
    elif kind == 'goldacorn':
        g = mat('gold', glossy, '#d9a64e', rough=0.25, coat=0.3)
        ball('pp_acNut', g, (0, 0, 0.07), 0.055, G, (1, 1, 1.25))
        ball('pp_acCap', mat('acCap', felt, '#8a5a35', sheen=0.4, bump=0.6), (0, 0, 0.12), 0.06, G, (1.05, 1.05, 0.55))
        tube('pp_acStem', [(0, 0, 0.15), (0.01, 0, 0.18)], 0.008, mat('acCap', felt, '#8a5a35'), G)
    elif kind == 'bell':
        g = mat('gold', glossy, '#d9a64e', rough=0.25, coat=0.3)
        ball('pp_bell', g, (0, 0, 0.07), 0.06, G, (1, 1, 0.95))
        prim('cyl', 'pp_bellSlit', mat('coal', glossy, '#2b2522'), (0, -0.05, 0.05), (0.03, 0.008, 0.01), (math.pi / 2, 0, 0), G, vertices=12)
        ball('pp_bellRib', mat('bellRib', felt, '#5f8fd6', sheen=0.8), (0.05, 0, 0.13), 0.035, G, (1.4, 0.5, 0.7))
    return G


# ---------------- little effects (they float: the game moves them) ----------------
def fx_heart(at):
    G = group('heart', at)
    blob('pp_heart', [('ball', (-0.045, 0, 0.32), 0.06), ('ball', (0.045, 0, 0.32), 0.06), ('ell', (0, 0, 0.26), (0.075, 0.045, 0.07), (0, 0.0, 0))], mat('heart', vinyl, '#f07a8f', rough=0.3, coat=0.5), parent=G)
    return G


def fx_z(at):
    G = group('z', at)
    shape_prism('pp_z', [(-0.07, 0.07), (0.07, 0.07), (0.07, 0.04), (-0.02, -0.04), (0.07, -0.04), (0.07, -0.07), (-0.07, -0.07), (-0.07, -0.04), (0.02, 0.04), (-0.07, 0.04)],
                0.035, mat('zz', vinyl, '#c9d7f2', rough=0.35, coat=0.4), G, (0, 0, 0.3), (0, 0, 0), bevel=0.012)
    return G


def fx_puff(at):
    """the little cloud of a sigh"""
    G = group('puff', at); m = mat('puffW', felt, '#fbf8f3', sheen=0.8, sub=0.5, bump=0.2, scale=60)
    for (x, z, r) in ((0, 0.3, 0.07), (0.07, 0.31, 0.055), (-0.06, 0.29, 0.05), (0.02, 0.35, 0.05)): ball('pp_puffB', m, (x, 0, z), r, G)
    return G


def fx_sparkle(at):
    G = group('sparkle', at)
    pts = [(math.cos(math.pi / 2 + k * math.pi / 4) * (0.1 if k % 2 == 0 else 0.03), math.sin(math.pi / 2 + k * math.pi / 4) * (0.1 if k % 2 == 0 else 0.03)) for k in range(8)]
    shape_prism('pp_spark', pts, 0.02, mat('spark', glossy, '#f6cf63', rough=0.2, coat=0.6), G, (0, 0, 0.3), (0, 0, 0), bevel=0.006)
    return G


def snowflake(at, i):
    """falling snow (the page drops them over the yard): soft white wool — a single puff, two or three stuck together,
    and a little six-armed felt flake facing us. Sat in the middle of a box FLAKE wide and tall, so the cut-out is centred"""
    G = group('flake', at); m = mat('flakeW', felt, '#fdfcfa', '#eef1f6', sheen=1.0, sub=0.6, bump=0.25, scale=120)
    c = FLAKE / 2
    if i == 3:
        for k in range(3): ball('pp_flakeArm', m, (0, 0, c), 0.05, G, (1, 0.28, 0.2)).rotation_euler = (0, k * math.pi / 3, 0)
        for k in range(6): ball('pp_flakeTip', m, (math.cos(k * math.pi / 3) * 0.045, -0.004, c + math.sin(k * math.pi / 3) * 0.045), 0.011, G)
        ball('pp_flakeMid', m, (0, -0.006, c), 0.016, G)
    else:
        # (lumps to one side and below: two lumps on top looked like a little heart)
        for x, z, r in (((0, 0, 0.036),), ((0.006, 0.006, 0.033), (-0.028, -0.02, 0.02)), ((0, 0.008, 0.031), (0.032, -0.006, 0.021), (-0.01, -0.03, 0.017)))[i]:
            ball('pp_flakeB', m, (x, 0, c + z), r, G)
    return G
FLAKE = 0.13


# rendered without a shadow on the snow: what floats, flies or is held in his mouth (the ball's shadow is drawn by the game)
def mail_flag(at, up):
    """the mailbox's flag (the paper mailbox had one): a little wooden arm with a red felt flag on the box's left side,
    lying along it, or standing up when a postcard has come (then a corner of the card peeps out under the lid too).
    at = the foot of the mailbox's post (blender/yard.py mailbox: the box is 0.78 wide, 1.19…1.67 up)"""
    G = group('mailflag', at); arm = mat('flagArm', wood, '#8a5a3a', '#6e4426', scale=10, axis='Z'); red = mat('flagRed', felt, '#d6474c', sheen=0.8)
    _rbox('pp_flagMount', arm, (-0.43, -0.18, 1.42), (0.08, 0.06, 0.08), G, bevel=0.012)       # (a little block holds it out from the box, clear of the snow on the lid)
    P = empty('pp_flagPivot', (-0.5, -0.2, 1.42), G, (math.pi / 2 if not up else 0.0, 0, 0))     # (down: lying along the box, pointing to the front)
    _rbox('pp_flagArm', arm, (0, 0, 0.24), (0.035, 0.035, 0.5), P, bevel=0.01)
    F = empty('pp_flagF', (-0.0, 0, 0.42), P, (0, 0, math.radians(-50)))                          # the cloth turned toward us (side on it was a line)
    _rbox('pp_flag', red, (-0.13, 0, 0), (0.26, 0.02, 0.18), F, bevel=0.014)
    ball('pp_flagPin', mat('gold', glossy, '#e2b04a', rough=0.25, coat=0.3), (-0.02, 0, 0), 0.025, P)
    if up:
        cd = mat('mailCard', felt, '#fbf3e4', sheen=0.3)
        _rbox('pp_mailCard', cd, (0.08, -0.27, 1.66), (0.24, 0.012, 0.15), G, (0.25, 0.1, 0.12), bevel=0.004)
        _rbox('pp_mailStamp', mat('mailStamp', felt, '#5b8ed1'), (0.16, -0.285, 1.7), (0.045, 0.004, 0.05), G, (0.25, 0.1, 0.12), bevel=0.0)
    return G


def shadowless(name):
    return name in ('heart', 'z', 'puff', 'sparkle', 'kite', 'card') or name.startswith(('held_', 'ball', 'flake', 'mailflag'))


# what the renderer makes: name -> (builder, box half-width, height, size) — the box is cropped around the prop at Parker's
# spot; size: things are drawn bigger than life next to him (as the paper ones were), small things most
SIZE = {'flake': 2.5, 'held_bone': 1.6, 'held_rope': 1.5, 'held_twig': 1.8, 'held_card': 2.0, 'held_duck': 1.5, 'ball': 1.5, 'duck': 1.5, 'bone': 1.6, 'bubbles': 1.4, 'rope': 1.5, 'kite': 1.3, 'sprinkler': 1.4, 'yarn': 1.4, 'temari': 1.6, 'giftbox': 1.3,
        'dish': 1.5, 'card': 2.0, 'twig': 1.8, 'gift': 2.2, 'snowman': 1.1, 'heart': 2.0, 'z': 2.0, 'puff': 2.0, 'sparkle': 2.0}
def catalog():
    return {n: (b, h * size_of(n), t * size_of(n), size_of(n)) for n, (b, h, t) in _catalog().items()}
def size_of(name):
    for k in sorted(SIZE, key=len, reverse=True):
        if name.startswith(k): return SIZE[k]
    return 1.0
def _catalog():
    C = {}
    for k in (0, 1): C[f'mailflag{k}'] = (lambda at, k=k: mail_flag(at, k == 1), 0.6, 2.0)
    for i in range(8): C[f'ball{i}'] = (lambda at, i=i: toy_ball(at, i * math.pi / 4), 0.3, 0.4)
    for i in range(8):        # rolling: the yarn (without its loose end) and the temari, turned like the ball
        C[f'yarn{i}'] = (lambda at, i=i: toy_yarn(at, i * math.pi / 4, tail=False), 0.3, 0.35); C[f'temari{i}'] = (lambda at, i=i: toy_temari(at, i * math.pi / 4), 0.25, 0.4)
    C['kiteground'] = (lambda at: toy_kite(at, lying=True), 0.75, 0.35)
    C.update(duck=(lambda at: toy_duck(at, math.radians(-20)), 0.3, 0.45), bone=(lambda at: toy_bone(at, math.radians(-12)), 0.32, 0.2),
             bubbles=(toy_bubbles, 0.35, 0.65), rope=(lambda at: toy_rope(at, math.radians(-8)), 0.42, 0.2), kite=(toy_kite, 0.4, 1.3),
             sprinkler=(toy_sprinkler, 0.45, 0.35), yarn=(toy_yarn, 0.5, 0.35), temari=(toy_temari, 0.25, 0.4),
             giftbox=(giftbox, 0.4, 0.55), dish_sparrow=(lambda at: dish(at, 'sparrow'), 0.32, 0.15), dish_squirrel=(lambda at: dish(at, 'squirrel'), 0.32, 0.18),
             dish_cat=(lambda at: dish(at, 'cat'), 0.32, 0.15), card=(card, 0.3, 0.35), twig=(twig, 0.3, 0.15),
             heart=(fx_heart, 0.15, 0.45), z=(fx_z, 0.15, 0.45), puff=(fx_puff, 0.18, 0.45), sparkle=(fx_sparkle, 0.15, 0.45))
    # held in his mouth when he is seen side on: the long things turned along his muzzle (seen shorter), the card half turned
    C.update(held_bone_s=(lambda at: toy_bone(at, math.radians(62)), 0.32, 0.2), held_rope_s=(lambda at: toy_rope(at, math.radians(62)), 0.42, 0.2),
             held_twig_s=(lambda at: twig(at, math.radians(58)), 0.3, 0.15), held_card_s=(lambda at: card(at, -58), 0.3, 0.35),
             held_duck_s=(lambda at: toy_duck(at, math.radians(180)), 0.3, 0.45),
             held_bone_f=(lambda at: toy_bone(at, math.radians(-12)), 0.32, 0.2), held_rope_f=(lambda at: toy_rope(at, math.radians(-8)), 0.42, 0.2),
             held_twig_f=(lambda at: twig(at, math.radians(-6)), 0.3, 0.15), held_card_f=(card, 0.3, 0.35), held_duck_f=(lambda at: toy_duck(at, math.radians(-20)), 0.3, 0.45))
    for i in range(4): C[f'flake{i}'] = (lambda at, i=i: snowflake(at, i), FLAKE / 2, FLAKE)
    for st in range(4):
        for k, m in enumerate((0.0, 0.4, 0.75) if st else (0.0,)):
            C[f'snowman{st}_{k}'] = (lambda at, st=st, m=m: snowman(at, st, m), 0.75, 1.3)
    C['snowmanGone'] = (lambda at: snowman(at, 3, 0.95), 0.6, 0.4)
    for g in ('feather', 'pinecone', 'pebble', 'flower', 'clover', 'bluefeather', 'walnut', 'yarnbit', 'button', 'goldacorn', 'bell'):
        C['gift_' + g] = (lambda at, g=g: gift(at, g), 0.25, 0.35)
    return C
