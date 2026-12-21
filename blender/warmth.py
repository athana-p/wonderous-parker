# Warm things for winter (the user's wish, 2026-12-21): a little fire bowl in the yard (every winter, December to
# February) and its flames; the fireplace for his room is in blender/furniture.py and burns the same flames.
#   firepit  : a round felt "cast-iron" bowl on three short legs, a few logs criss-crossed in it, embers glowing between
#              them (the embers glow in every picture: in winter it is always lit)
#   flame0-5 : the flames on their own, a little loop the page plays over the logs (shadowless, lit from inside)
# Built like blender/props.py (standing at `at`, named pp_…, rendered by render_variants.py parts=props).
import bpy, math
from lib import *
from yard import _rbox
from props import mat, group

N_FLAMES = 6
FIRE_RIM = 0.3          # how high the rim of the bowl is (the page puts the flames' foot a little below it)


def firepit(at):
    G = group('firepit', at)
    iron = mat('fpIron', felt, '#2e2a32', '#26232a', sheen=0.5, bump=0.5, scale=220)
    rim = mat('fpRim', felt, '#3e3944', sheen=0.7, bump=0.4)
    # the bowl: a wide shallow dish, a rolled rim, three stubby legs with round feet
    blob('pp_fpBowl', [('ell', (0, 0, 0.21), (0.34, 0.34, 0.1)), ('ell', (0, 0, 0.17), (0.24, 0.24, 0.08))], iron, parent=G, res=0.01)
    prim('torus', 'pp_fpRim', rim, (0, 0, 0.27), (1, 1, 0.8), parent=G, major_radius=0.33, minor_radius=0.025, major_segments=48, minor_segments=10)
    for k in range(3):
        a = k * math.tau / 3 + 0.5
        tube('pp_fpLeg', [(math.cos(a) * 0.17, math.sin(a) * 0.17, 0.16), (math.cos(a) * 0.24, math.sin(a) * 0.24, 0.03)], 0.022, iron, G)
        prim('sphere', 'pp_fpFoot', rim, (math.cos(a) * 0.245, math.sin(a) * 0.245, 0.025), (0.035, 0.035, 0.025), parent=G, segments=16, ring_count=8)
    # the logs: felt wood with pale cut ends, a dark charred side, criss-crossed
    bark = mat('fpBark', felt, '#7a4e30', '#6a4228', sheen=0.6, bump=0.6)
    end = mat('fpEnd', felt, '#d9b07a', sheen=0.5)
    char = mat('fpChar', felt, '#3a2a28', sheen=0.4)
    for (x, y, z, rz, L) in ((0, -0.05, 0.31, 0.35, 0.5), (0, 0.06, 0.31, -0.4, 0.48), (0.02, 0, 0.37, 1.45, 0.42)):
        ob = prim('cyl', 'pp_fpLog', bark, (x, y, z), (0.045, 0.045, L / 2), (0, math.pi / 2, rz), G, vertices=20, bevel=0.012)
        ob2 = prim('cyl', 'pp_fpLogC', char, (x, y, z - 0.012), (0.04, 0.04, L / 2 * 0.7), (0, math.pi / 2, rz), G, vertices=20)
        for s in (-1, 1):
            prim('cyl', 'pp_fpEnd', end, (x + math.cos(rz) * s * L / 2, y + math.sin(rz) * s * L / 2, z), (0.04, 0.04, 0.004), (0, math.pi / 2, rz), G, vertices=20)
    # embers glowing in the gaps and under the logs
    emb = mat('fpEmber', felt, '#ff7a2a', sheen=0.3, emit=3.5); emb2 = mat('fpEmber2', felt, '#ffb84a', sheen=0.3, emit=4.5)
    for i, (x, y) in enumerate(((-0.1, 0.02), (0.08, -0.08), (0.12, 0.08), (-0.04, -0.12), (0.0, 0.1), (-0.15, -0.06), (0.16, -0.02))):
        prim('sphere', 'pp_fpEmb', emb if i % 2 else emb2, (x, y, 0.285), (0.035, 0.03, 0.02), parent=G, segments=12, ring_count=8)
    return G


def flame(at, i):
    """one frame of the flames: a flat layered felt flame (deep orange, then gold, then a pale core in front), a body with
    three tips (tall in the middle, the side ones leaning out), each layer lit from inside; the tips sway and stretch a
    little from frame to frame (a loop of N_FLAMES)"""
    G = group('flame', at); u = i / N_FLAMES * math.tau
    lay = [mat('flOut', felt, '#ee5a26', sheen=0.4, sub=0.4, emit=1.4), mat('flMid', felt, '#f8a032', sheen=0.4, sub=0.4, emit=1.7), mat('flCore', felt, '#ffe08a', sheen=0.3, sub=0.4, emit=1.6)]
    for L, (m, k) in enumerate(zip(lay, (1.0, 0.68, 0.4))):
        els = [('ell', (0, -0.03 * L, 0.06 * k + 0.02), (0.2 * k + 0.02, 0.03, 0.075 * k + 0.02))]          # the body, low and wide
        for t, (x0, h0, w0, out) in enumerate(((0.0, 0.42, 0.085, 0.0), (-0.1, 0.26, 0.06, -1), (0.1, 0.28, 0.06, 1))):
            h = (h0 * (1 + 0.16 * math.sin(u + t * 2.1)) + 0.04) * (0.55 + 0.45 * k); sway = 0.035 * math.sin(u + t * 1.7 + 0.6)
            for j in range(12):                                   # a tongue: from the body up to a fine tip (close steps: no loose dots)
                v = j / 11; r = w0 * k * (1 - v) ** 0.9 + 0.014
                x = x0 * (0.6 + 0.4 * k) + out * 0.05 * v * v + sway * v * v
                els.append(('ell', (x, -0.03 * L, 0.05 + h * v), (r, 0.022, max(r * 1.4, 0.025))))
        blob(f'pp_fl{L}', els, m, parent=G, res=0.007)
    return G


def catalog():
    """props for render_variants.py parts=props: name -> (builder, box half-width, height, size)"""
    C = dict(firepit=(firepit, 0.45, 0.6, 1.0))
    C.update({f'flame{i}': (lambda at, i=i: flame(at, i), 0.28, 0.56, 1.0) for i in range(N_FLAMES)})
    return C


def shadowless(name): return name.startswith('flame')
