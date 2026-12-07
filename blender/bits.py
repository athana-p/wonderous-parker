# The little things that fly about the yard, as felt / glass / water (the last of the paper effects, 2026-12-07):
#   dandypuff  a dandelion gone to seed (the white puff you blow), on its stem in its leaves (like yard.dandelion)
#   seed       one seed floating off it; petal: a yellow petal (picking a yellow one)
#   bubble     a soap bubble, thin and see-through with a rainbow sheen
#   drop       a drop of water (the sprinkler, his shake)
#   ropeseg    a length of the tug rope, two strands twisted (blue and cream), lying along x; ropeknot: its knotted end
#   kick_snow0/1, kick_soil0/1   what his paws kick up when he lands (snow, earth and grass)
#   raindrop, splash             rain: a falling drop, the little crown where it lands
#   fog0..2                      soft cotton-wool banks of fog
#   bit_<season><i>              what the wind blows about: petals in spring, leaves the rest of the year
# They are props (render_variants.py parts=props, names pp_…): the page draws them where the paper ones were, at the size
# the paper ones were (most are made big here so their pictures are sharp when drawn small).
import bpy, math, random
from mathutils import Vector
from lib import *
from yard import _rbox, ball, shape_prism
from props import mat, group


def dandypuff(at):
    """a dandelion clock: the leaves and stem of the yellow one, a ball of white seeds on top"""
    G = group('dandypuff', at); grn = mat('ddLeaf', felt, '#6f8f64', sheen=0.6)
    for i in range(3):
        a = i * 2.1 + 0.3
        ball('pp_ddLeaf', grn, (math.cos(a) * 0.13, math.sin(a) * 0.13, 0.02), 0.13, G, (1.0, 0.35, 0.18)).rotation_euler = (0, 0, a)
    prim('cyl', 'pp_ddStem', grn, (0, 0, 0.19), (0.016, 0.016, 0.19), parent=G, vertices=10)
    ball('pp_ddCore', mat('ddCore', felt, '#c9b98a', sheen=0.4), (0, 0, 0.4), 0.028, G)
    wh = mat('pappus', felt, '#fbfaf6', sheen=1.0, sub=0.6, rough=0.95, bump=0.6, scale=300)
    stalk = mat('ddStalk', felt, '#e9e4d6', sheen=0.6)
    R = random.Random(13); n = 90
    for k in range(n):                                  # seeds all round: a thin stalk out, a soft white tuft at its end
        z = 1 - 2 * (k + 0.5) / n; r = math.sqrt(1 - z * z); a = k * 2.39996
        d = Vector((math.cos(a) * r, math.sin(a) * r, z))
        if d.z < -0.55: continue
        tip = Vector((0, 0, 0.4)) + d * 0.1
        tube('pp_ddSeed', [tuple(Vector((0, 0, 0.4)) + d * 0.03), tuple(tip)], 0.0018, stalk, G)
        ball('pp_ddTuft', wh, tuple(tip), 0.017 + R.uniform(-0.003, 0.003), G, (1, 1, 1))
    return G


def seed(at):
    """one dandelion seed adrift: a little brown seed, a fine stalk, a white parasol of hairs"""
    G = group('seed', at); wh = mat('pappusF', felt, '#fbfaf6', sheen=1.0, sub=0.6, rough=0.95)
    ball('pp_seedB', mat('seedB', felt, '#8a6a4a'), (0, 0, 0.0), 0.012, G, (1, 1, 2.2))
    tube('pp_seedStalk', [(0, 0, 0.02), (0, 0, 0.12)], 0.0025, mat('ddStalk', felt, '#e9e4d6', sheen=0.6), G)
    for k in range(12):
        a = k / 12 * math.tau
        tube('pp_seedHair', [(0, 0, 0.12), (math.cos(a) * 0.05, math.sin(a) * 0.05 - 0.01, 0.15), (math.cos(a) * 0.075, math.sin(a) * 0.075 - 0.02, 0.15)], 0.0022, wh, G)
    return G


def petal(at):
    """a yellow felt petal (from a dandelion he picked)"""
    G = group('petal', at)
    ball('pp_petal', mat('dyelP', felt, '#ffd24a', '#f7bf2f', sheen=1.0, sub=0.3), (0, 0, 0.05), 0.05, G, (1.0, 0.28, 0.45)).rotation_euler = (0, 0.3, 0)
    return G


def bubble(at):
    """a soap bubble: clear, a thin rainbow film, two bright window highlights"""
    G = group('bubble', at)
    m = bpy.data.materials.get('pp_bubbleM')
    if not m:
        m = bpy.data.materials.new('pp_bubbleM'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = 0.0; b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.02
        for k, v in (('Thin Film Thickness', 520.0), ('Thin Film IOR', 1.33)):
            if k in b.inputs: b.inputs[k].default_value = v
    prim('sphere', 'pp_bubble', m, (0, 0, 0.2), (0.2, 0.2, 0.2), parent=G, segments=48, ring_count=24)
    gl = mat('bubbleGlint', glow, '#ffffff', 3.0)
    ball('pp_bubGlint', gl, (-0.08, -0.17, 0.29), 0.028, G, (1.4, 0.3, 0.8))
    ball('pp_bubGlint2', gl, (0.09, -0.18, 0.12), 0.012, G, (1, 0.3, 1))
    return G


def drop(at):
    """a drop of water: clear, a touch of blue, a highlight"""
    G = group('drop', at)
    m = mat('water', glossy, '#bfe2f6', rough=0.02, coat=0.8); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 0.85; b.inputs['IOR'].default_value = 1.33
    blob('pp_drop', [('ball', (0, 0, 0.06), 0.05), ('ell', (0, 0, 0.11), (0.025, 0.025, 0.04))], m, parent=G, res=0.004)
    ball('pp_dropGlint', mat('bubbleGlint', glow, '#ffffff', 3.0), (-0.018, -0.045, 0.075), 0.01, G)
    return G


def ropeseg(at, L=1.0):
    """the tug rope: two felt strands (blue and cream) twisted round each other, L long along x, its middle at `at` (0.3 up)"""
    G = group('ropeseg', at)
    for j, col in enumerate(('#5b8ed1', '#f6efe2')):
        m = mat('ropeS' + col, felt, col, sheen=0.7, bump=0.5, scale=200)
        pts = [(-L / 2 + L * i / 80, math.cos(i / 80 * L * 40 + j * math.pi) * 0.018, 0.3 + math.sin(i / 80 * L * 40 + j * math.pi) * 0.018) for i in range(81)]
        tube('pp_ropeS', pts, 0.022, m, G)
    return G


def ropeknot(at):
    G = group('ropeknot', at)
    blob('pp_ropeK', [('ball', (0, 0, 0.3), 0.06), ('ell', (0.03, 0, 0.3), (0.05, 0.045, 0.045))], mat('ropeS#5b8ed1', felt, '#5b8ed1', sheen=0.7, bump=0.5, scale=200), parent=G, res=0.006)
    return G


def kick(at, kind, i):
    """a little clump flung up by his paws: snow (soft white felt crumbs) or soil (earth crumbs and a blade or two of grass)"""
    G = group('kick', at); R = random.Random(31 + i * 7 + (kind == 'snow') * 3)
    m = mat('kickSnow', felt, '#fbf9f6', '#eef0f4', sheen=0.8, sub=0.5, bump=0.5, scale=120) if kind == 'snow' else mat('kickSoil', felt, '#b99a6a', '#a8875a', sheen=0.4, bump=0.8, scale=150)
    for k in range(3 + i):
        ball('pp_kick', m, (R.uniform(-0.05, 0.05), R.uniform(-0.03, 0.03), 0.06 + R.uniform(-0.04, 0.04)), R.uniform(0.025, 0.04), G, (1, 0.9, 0.8))
    if kind != 'snow':
        for k in range(1 + i): tube('pp_kickGrass', [(R.uniform(-0.03, 0.03), -0.02, 0.04), (R.uniform(-0.06, 0.06), -0.03, 0.12)], 0.005, mat('kickGrass', felt, '#7fae5a'), G)
    return G


def raindrop(at):
    """a falling raindrop, a little drawn out (the page stretches it a bit more as it falls)"""
    G = group('raindrop', at)
    m = mat('rain', glossy, '#cfe4f4', rough=0.03, coat=0.8); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 0.7; b.inputs['IOR'].default_value = 1.33
    blob('pp_rainD', [('ell', (0, 0, 0.06), (0.03, 0.03, 0.04)), ('ell', (0, 0, 0.14), (0.012, 0.012, 0.07))], m, parent=G, res=0.003)
    ball('pp_rainGlint', mat('bubbleGlint', glow, '#ffffff', 3.0), (-0.012, -0.026, 0.07), 0.006, G)
    return G


def splash(at):
    """where a drop lands: a little ring of water and a crown of droplets"""
    G = group('splash', at)
    m = mat('rain', glossy, '#cfe4f4', rough=0.03, coat=0.8)
    prim('torus', 'pp_splashRing', m, (0, 0, 0.01), (1, 1, 0.5), parent=G, major_radius=0.08, minor_radius=0.012, major_segments=32, minor_segments=8)
    for k in range(7):
        a = k / 7 * math.tau; ball('pp_splashD', m, (math.cos(a) * 0.08, math.sin(a) * 0.08, 0.05 + 0.02 * (k % 2)), 0.014, G)
    return G


def fog(at, i):
    """a long soft bank of fog, like pulled-out cotton wool"""
    G = group('fog', at); R = random.Random(70 + i)
    m = mat('fogM', felt, '#f4f6f8', '#eceff3', sheen=1.0, sub=0.8, rough=0.98, bump=0.5, scale=40)
    els = [('ell', (x, 0, 0.25 + R.uniform(-0.05, 0.08)), (R.uniform(0.35, 0.55), 0.2, R.uniform(0.12, 0.2))) for x in [(-1.4 + k * 0.4) for k in range(8)]]
    blob('pp_fog', els, m, parent=G, res=0.03)
    return G


BIT_COLS = {'spring': ['#f6bfd0', '#fbe0e7', '#f4a9c0'], 'summer': ['#5fa055', '#6fb062'], 'autumn': ['#e0893a', '#d2603e', '#e8b444'], 'winter': ['#a9845f', '#97754f']}


def bit(at, season, i):
    """a petal (spring) or a leaf, flat, facing us (the page turns and squashes it as it tumbles)"""
    G = group('bit', at); col = BIT_COLS[season][i]
    m = mat('bit' + col, felt, col, sheen=0.9, sub=0.3)
    if season == 'spring':                                # a cherry petal: a rounded fan with a notch
        blob('pp_petal', [('ell', (-0.02, 0, 0.1), (0.05, 0.008, 0.07)), ('ell', (0.02, 0, 0.1), (0.05, 0.008, 0.07)), ('ell', (0, 0, 0.06), (0.04, 0.008, 0.05))], m, parent=G, res=0.004)
    else:                                                 # a leaf: a pointed oval, a pale midrib, a short stalk
        blob('pp_leaf', [('ell', (0, 0, 0.1), (0.09, 0.008, 0.05))], m, parent=G, res=0.004).rotation_euler = (0, 0.15, 0)
        rib = '#' + ''.join(f'{min(255, int(int(col[k:k + 2], 16) * 0.75 + 255 * 0.25)):02x}' for k in (1, 3, 5))     # (just a little lighter than the leaf)
        _rbox('pp_leafRib', mat('ribL' + col, felt, rib), (0, -0.009, 0.1), (0.15, 0.002, 0.004), G, (0, 0.15, 0), bevel=0.0)
        tube('pp_leafStalk', [(0.09, 0, 0.087), (0.12, 0, 0.08)], 0.004, m, G)
    return G


def catalog():
    """name -> (builder, box half-width, height, size) for render_variants.py parts=props"""
    C = dict(dandypuff=(dandypuff, 0.25, 0.55, 1.0), seed=(seed, 0.1, 0.18, 4.0), petal=(petal, 0.08, 0.12, 4.0), bubble=(bubble, 0.24, 0.45, 2.0),
             drop=(drop, 0.07, 0.17, 4.0), ropeseg=(ropeseg, 0.55, 0.36, 1.0), ropeknot=(ropeknot, 0.08, 0.38, 1.0), raindrop=(raindrop, 0.05, 0.23, 4.0), splash=(splash, 0.12, 0.1, 4.0))
    for k in (0, 1): C[f'kick_snow{k}'] = (lambda at, k=k: kick(at, 'snow', k), 0.1, 0.14, 3.0); C[f'kick_soil{k}'] = (lambda at, k=k: kick(at, 'soil', k), 0.1, 0.16, 3.0)
    for i in range(3): C[f'fog{i}'] = (lambda at, i=i: fog(at, i), 1.75, 0.55, 1.0)
    for s, cols in BIT_COLS.items():
        for i in range(len(cols)): C[f'bit_{s}{i}'] = (lambda at, s=s, i=i: bit(at, s, i), 0.12, 0.18, 4.0)
    return {n: (b, h * k, t * k, k) for n, (b, h, t, k) in C.items()}       # (the box grows with the size, as props.catalog does)


def shadowless(name): return name != 'dandypuff'
