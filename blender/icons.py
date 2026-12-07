# The shop things that only ever show as pictures in the menus (2026-12-07): food for his trips, his lucky charms, and the
# visitors' snacks. Toys, gifts and furniture already have rendered pictures; these are the rest, made like the paper ones:
#   ic_onigiri  a rice ball with its strip of nori            ic_jerky    two strips of jerky, crossed
#   ic_bento    a red lunch box, its lid off: rice with a pickled plum, rolled egg, broccoli
#   ic_clover   a four-leaf clover on a little red key ring   ic_omamori  a red brocade charm bag, gold band, cord, a bell
#   ic_seed / ic_nuts / ic_fish   a brown paper bag with a paw stamp; what's in it spilled in front
# They are props (render_variants.py parts=props tods=day, names pp_ic_…), without shadows; the menus draw them.
import bpy, math, random
from mathutils import Vector
from lib import *
from yard import _rbox, ball, shape_prism
from props import mat, group, walnut_obj


def _round_poly(pts, r, n=6):
    """a closed outline with its corners rounded off by radius r"""
    out = []
    for i, p in enumerate(pts):
        a, c = Vector(pts[i - 1]), Vector(pts[(i + 1) % len(pts)]); p = Vector(p)
        u, v = (a - p).normalized(), (c - p).normalized(); half = u.angle(v) / 2
        d = r / math.tan(half); ctr = p + (u + v).normalized() * (r / math.sin(half))
        s, e = p + u * d, p + v * d
        a0, a1 = math.atan2(s.y - ctr.y, s.x - ctr.x), math.atan2(e.y - ctr.y, e.x - ctr.x)
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1): t = a0 + da * k / n; out.append((ctr.x + math.cos(t) * r, ctr.y + math.sin(t) * r))
    return out


def onigiri(at):
    G = group('ic_onigiri', at); G.rotation_euler = (0, 0, -0.3)
    rice = mat('icRice', felt, '#fbf8f1', '#f1ece2', sheen=0.7, sub=0.4, bump=0.9, scale=420)
    shape_prism('pp_icRice', _round_poly([(-0.16, 0.0), (0.16, 0.0), (0.0, 0.27)], 0.06), 0.13, rice, G, (0, -0.065, 0.005), bevel=0.035)
    nori = mat('icNori', felt, '#24423a', '#1d3830', sheen=0.4, bump=0.3, scale=200)
    _rbox('pp_icNori', nori, (0, 0, 0.05), (0.13, 0.145, 0.1), G, bevel=0.012)
    return G


def jerky(at):
    G = group('ic_jerky', at)
    m = mat('icJerky', felt, '#8c4a30', '#733822', sheen=0.35, sub=0.1, bump=0.9, scale=90)
    groove = mat('icJerkyG', felt, '#5e2c1a', sheen=0.2)
    for k, (a, z) in enumerate(((0.45, 0.02), (-0.4, 0.05))):
        S = empty('pp_icJk', (0, 0, z), G, (0.06 * (1 if k else -1), 0, a))
        _rbox('pp_icJkStrip', m, (0, 0, 0), (0.36, 0.07, 0.026), S, (0.08, 0.03, 0), bevel=0.012)
        for j in range(5):                    # the scored lines across it
            _rbox('pp_icJkLine', groove, (-0.12 + j * 0.06, 0, 0.012), (0.006, 0.072, 0.006), S, (0, 0, 0.35), bevel=0.0)
    return G


def bento(at):
    G = group('ic_bento', at); G.rotation_euler = (0.75, 0, -0.1); G.location.z += 0.12        # tipped up towards us, so we see into it (lifted: its front edge stays above the ground)
    red = mat('icBentoR', glossy, '#c8443a', rough=0.3, coat=0.5); black = mat('icBentoK', glossy, '#2b2422', rough=0.35)
    W, D, H = 0.36, 0.26, 0.07
    _rbox('pp_icBox', black, (0, 0, H / 2), (W, D, H), G, bevel=0.01)
    for sx, sy, w, d in ((0, -1, W, 0.025), (0, 1, W, 0.025), (-1, 0, 0.025, D), (1, 0, 0.025, D)):      # the red rim
        _rbox('pp_icRim', red, (sx * (W / 2 - 0.0125), sy * (D / 2 - 0.0125), H / 2 + 0.005), (w, d, H + 0.012), G, bevel=0.008)
    _rbox('pp_icDiv', red, (-0.02, 0, H / 2 + 0.002), (0.014, D - 0.03, H), G, bevel=0.004)
    rice = mat('icRice', felt, '#fbf8f1', '#f1ece2', sheen=0.7, sub=0.4, bump=0.9, scale=420)
    _rbox('pp_icBRice', rice, (-0.095, 0, H - 0.006), (0.13, D - 0.04, 0.03), G, bevel=0.012)
    ball('pp_icUme', mat('icUme', felt, '#d8424a', sheen=0.7), (-0.095, 0.0, H + 0.012), 0.022, G, (1, 1, 0.75))
    egg = mat('icEgg', felt, '#f2c84e', '#e9b93c', sheen=0.6)
    _rbox('pp_icEgg2', egg, (0.075, -0.06, H + 0.01), (0.12, 0.05, 0.04), G, bevel=0.014)
    gr = mat('icBroc', felt, '#5f9a4c', '#4f8a3e', sheen=0.6, bump=0.8, scale=200); st = mat('icBrocS', felt, '#9cc27a', sheen=0.5)
    for dx, dy in ((0.05, 0.05), (0.1, 0.06), (0.075, 0.035)):
        tube('pp_icBrocS', [(dx, dy, H - 0.02), (dx, dy, H + 0.01)], 0.008, st, G)
        for k in range(3): a = k * 2.1; ball('pp_icBrocH', gr, (dx + math.cos(a) * 0.012, dy + math.sin(a) * 0.012, H + 0.025), 0.02, G)
    return G


def clover(at):
    G = group('ic_clover', at)
    g = mat('icClover', felt, '#4f9a55', '#438a4a', sheen=0.8, sub=0.25)
    tube('pp_icClStem', [(0, 0.012, 0.17), (0.02, 0.008, 0.11), (0.06, 0.0, 0.03)], 0.011, g, G)
    for i in range(4):                         # four heart-shaped leaves, two lobes each, facing us, meeting in the middle
        a = i / 4 * 6.28 + 0.785; cx, cz = math.cos(a), math.sin(a)
        blob('pp_icClLeaf', [('ell', (cx * 0.03, 0, 0.2 + cz * 0.03), (0.03, 0.012, 0.03))] +
             [('ball', (cx * 0.068 + s * 0.026 * -cz, 0, 0.2 + cz * 0.068 + s * 0.026 * cx), 0.04) for s in (-1, 1)], g, parent=G, res=0.006).scale = (1, 0.35, 1)
    ball('pp_icClMid', mat('icCloverD', felt, '#3f8746', sheen=0.6), (0, -0.012, 0.2), 0.016, G, (1, 0.6, 1))
    prim('torus', 'pp_icRing', mat('icRing', vinyl, '#e0594f', rough=0.3, coat=0.4), (0, 0, 0.36), (1, 1, 1), (math.pi / 2, 0, 0), G,
         major_radius=0.045, minor_radius=0.009, major_segments=32, minor_segments=10)
    tube('pp_icRingLink', [(0, 0, 0.27), (0, 0, 0.318)], 0.006, mat('icRingL', glossy, '#d9a64e', rough=0.25), G)
    return G


def omamori(at):
    G = group('ic_omamori', at); G.rotation_euler = (0, 0, -0.2)
    red = mat('icOmaR', felt, '#d1423e', '#c23a37', sheen=0.9, bump=0.5, scale=260)
    gold = mat('icOmaG', glossy, '#e0b04a', rough=0.3, coat=0.4)
    shape_prism('pp_icOma', _round_poly([(-0.1, 0.0), (0.1, 0.0), (0.1, 0.27), (-0.1, 0.27)], 0.035), 0.05, red, G, (0, -0.025, 0.02), bevel=0.012)
    _rbox('pp_icOmaBand', gold, (0, 0, 0.17), (0.205, 0.058, 0.04), G, bevel=0.006)
    _rbox('pp_icOmaLabel', mat('icOmaW', felt, '#fbf6ec', sheen=0.6), (0, -0.028, 0.235), (0.07, 0.006, 0.05), G, bevel=0.004)
    for k in range(3):                                         # three tiny strokes on the label, like writing
        _rbox('pp_icOmaInk', mat('icInk', plain, '#3b2f2a', 0.7), (0, -0.032, 0.25 - k * 0.013), (0.04 - k * 0.008, 0.003, 0.004), G, bevel=0.0)
    cord = mat('icCord', felt, '#e7b84f', sheen=0.8)
    tube('pp_icCord', [(-0.02, 0, 0.28), (-0.035, 0, 0.33), (0, 0, 0.36), (0.035, 0, 0.33), (0.02, 0, 0.28)], 0.009, cord, G)
    ball('pp_icKnot', cord, (0, 0, 0.29), 0.018, G)
    ball('pp_icBell', gold, (0.11, -0.02, 0.02), 0.03, G)
    prim('cyl', 'pp_icBellSlit', mat('coal', glossy, '#2b2522'), (0.11, -0.048, 0.012), (0.016, 0.004, 0.005), (math.pi / 2, 0, 0), G, vertices=12)
    return G


SNACK = {'seed': '#7ea7d8', 'nuts': '#86b979', 'fish': '#ec9a55'}      # the label stripe: the visitors' dish colours


def snack_bag(at, kind):
    G = group('ic_' + kind, at); G.rotation_euler = (0, 0, -0.18)
    kraft = mat('icKraft', felt, '#c9a676', '#bd9a69', sheen=0.4, bump=0.45, scale=140)
    W, D, H = 0.26, 0.12, 0.3
    _rbox('pp_icBag', kraft, (0, 0.03, H / 2), (W, D, H), G, bevel=0.012)
    _rbox('pp_icBagTop', mat('icKraftD', felt, '#b99464', sheen=0.4), (0, 0.03, H + 0.015), (W + 0.004, D * 0.35, 0.03), G, bevel=0.005)
    for k in range(7): _rbox('pp_icBagRib', mat('icKraftD', felt, '#b99464'), (-W / 2 + (k + 1) * W / 8, 0.03 - D * 0.18, H + 0.015), (0.006, 0.005, 0.03), G, bevel=0.0)
    _rbox('pp_icLabel', mat('icLabel', felt, '#fbf6ec', sheen=0.5), (0, 0.03 - D / 2 - 0.002, H * 0.48), (W * 0.72, 0.004, H * 0.42), G, bevel=0.003)
    _rbox('pp_icStripe', mat('icStripe' + kind, felt, SNACK[kind], sheen=0.6), (0, 0.03 - D / 2 - 0.005, H * 0.48 + H * 0.17), (W * 0.72, 0.004, H * 0.08), G, bevel=0.002)
    paw = mat('icPaw', felt, '#9a6a45', sheen=0.4); px, pz = W * 0.3, 0.05
    ball('pp_icPaw', paw, (px, 0.03 - D / 2 - 0.004, pz), 0.016, G, (1, 0.25, 0.85))
    for k in range(3): ball('pp_icToe', paw, (px - 0.014 + k * 0.014, 0.03 - D / 2 - 0.004, pz + 0.022 + (0.004 if k == 1 else 0)), 0.007, G, (1, 0.25, 1))
    ly = 0.03 - D / 2 - 0.008; lz = H * 0.45          # a little picture on the label of what's inside
    if kind == 'seed':
        for i, (x, z) in enumerate(((-0.03, 0.0), (0.0, 0.012), (0.03, 0.0), (-0.012, -0.018), (0.018, -0.016))):
            ball('pp_icLbSeed', mat('seed', felt, '#e9d39a', sheen=0.4), (x, ly, lz + z), 0.011, G, (1.4, 0.5, 0.8))
    elif kind == 'nuts':
        for x in (-0.025, 0.025): walnut_obj(G, (x, ly, lz), 0.02)
    else:
        S = empty('pp_icLbFishS', (0, ly, lz), G)
        blob('pp_icLbFish', [('ell', (0, 0, 0), (0.05, 0.008, 0.017)), ('ell', (0.055, 0, 0), (0.013, 0.004, 0.018))], mat('fish', felt, '#b8c6d6', '#9fb0c4', sheen=0.8), parent=S)
    R = random.Random(5)
    if kind == 'seed':                       # a little heap of seeds, and a few rolled away
        sm = mat('seed', felt, '#e9d39a', sheen=0.4); dk = mat('seedD', felt, '#c9a96a', sheen=0.4)
        for i in range(40):
            a, d = R.uniform(0, 6.28), R.uniform(0, 0.07) ** 0.8
            z = 0.012 + max(0, 0.035 - d * 0.6) * R.uniform(0.4, 1)
            ball('pp_icSeed', sm if i % 3 else dk, (0.02 + math.cos(a) * d * 1.5, -0.12 + math.sin(a) * d * 0.7, z), 0.012, G, (1.4, 0.9, 0.7))
    elif kind == 'nuts':
        for i, (x, y) in enumerate(((-0.04, -0.12), (0.05, -0.13), (0.005, -0.15), (0.09, -0.1))): walnut_obj(G, (x, y, 0.035), 0.035)
    else:
        f = mat('fish', felt, '#b8c6d6', '#9fb0c4', sheen=0.8)
        for k, (x, y, a) in enumerate(((-0.01, -0.13, 0.25), (0.08, -0.11, -0.3))):
            S = empty('pp_icFishS', (x, y, 0.025), G, (0, 0, a))
            blob('pp_icFish', [('ell', (0, 0, 0), (0.08, 0.028, 0.022)), ('ell', (0.09, 0, 0), (0.022, 0.008, 0.03))], f, parent=S)
            ball('pp_icFishEye', mat('eye', glossy, '#2a2321', rough=0.15), (-0.055, -0.024, 0.006), 0.0065, S)
    return G


def catalog():
    """name -> (builder, box half-width, height, size) for render_variants.py parts=props"""
    C = dict(ic_onigiri=(onigiri, 0.22, 0.32), ic_jerky=(jerky, 0.25, 0.2), ic_bento=(bento, 0.24, 0.42), ic_clover=(clover, 0.16, 0.42), ic_omamori=(omamori, 0.18, 0.4))
    for k in SNACK: C['ic_' + k] = (lambda at, k=k: snack_bag(at, k), 0.22, 0.38)
    return {n: (b, h * 2.6, t * 2.6, 2.6) for n, (b, h, t) in C.items()}


def shadowless(name): return True
