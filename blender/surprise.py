# Little surprises on ordinary days (2026-12-12, the user's idea): things that turn up now and then, not on any festival.
#   castleballoon   a foil party balloon in the shape of a little castle (the user asked for a shaped one, not a round one):
#                   puffy towers with pointed roofs and flags, a keep with a gate and windows, a battlement of round bumps;
#                   drifting over the yard, its string dangling (the game draws the string)
# Props for render_variants.py parts=props (names pp_…), without a shadow.
import bpy, math
from mathutils import Vector
from lib import *
from yard import ball
from props import mat, group


def _foil(key, col):
    """shiny like a foil party balloon, soft pastel (as the letter balloons)"""
    m = mat(key, glossy, col, rough=0.18, coat=0.7)
    return m


def castle_balloon(at):
    G = group('castleballoon', at)
    wall, wall2, roof, roof2, gold, door, win = _foil('cbWall', '#f6b8c8'), _foil('cbWall2', '#f9cdd8'), _foil('cbRoof', '#8cbcf0'), _foil('cbRoof2', '#b9a4ec'), _foil('cbGold', '#f2c55e'), _foil('cbDoor', '#e48aa6'), _foil('cbWin', '#bfe0fa')
    z0 = 0.06                                                    # (the knot at the bottom, the castle above it)
    prim('cone', 'pp_cbKnot', wall, (0, 0, 0.025), (1, 1, 1), parent=G, radius1=0.03, radius2=0.012, depth=0.05, vertices=16)
    # the keep: a puffy block with a row of round bumps along its top (the battlement)
    blob('pp_cbKeep', [('ell', (x, 0, z0 + 0.17), (0.11, 0.09, 0.17)) for x in (-0.12, -0.04, 0.04, 0.12)], wall2, parent=G, res=0.008)      # (four puffs side by side: a wide, squarish block)
    for i in range(5): ball('pp_cbMerlon', wall2, (-0.16 + i * 0.08, 0, z0 + 0.35), 0.035, G, (1, 0.9, 0.9))
    # the towers: two at the sides, a taller one at the back in the middle; each with a pointed roof and a little flag
    for x, h, r, rm in ((-0.24, 0.42, 0.075, roof), (0.24, 0.42, 0.075, roof), (0, 0.55, 0.085, roof2)):
        y = 0.04 if x == 0 else 0.0
        blob('pp_cbTower', [('cap', (x, y, z0 + h / 2), h / 2 - r * 0.6, r, (0, math.pi / 2, 0))], wall, parent=G, res=0.008)
        blob('pp_cbBand', [('ell', (x, y, z0 + h - 0.01), (r * 1.25, r * 1.25, 0.03))], wall2, parent=G, res=0.006)
        blob('pp_cbRoof', [('ell', (x, y, z0 + h + 0.04), (r * 1.3, r * 1.3, 0.04)), ('ell', (x, y, z0 + h + 0.1), (r * 0.8, r * 0.8, 0.06)), ('ell', (x, y, z0 + h + 0.16), (r * 0.35, r * 0.35, 0.05))], rm, parent=G, res=0.006)
        tube('pp_cbPole', [(x, y, z0 + h + 0.19), (x, y, z0 + h + 0.27)], 0.006, gold, G)
        blob('pp_cbFlag', [('ell', (x + 0.035, y, z0 + h + 0.245), (0.035, 0.008, 0.02))], gold, parent=G, res=0.004)
        ball('pp_cbWin', win, (x, y - r * 0.95, z0 + h * 0.62), 0.022, G, (0.8, 0.3, 1.3))       # a little window high on each tower
    # the gate: an arch in a deeper pink, a gold dot of a handle; two windows on the keep
    blob('pp_cbGate', [('ell', (0, -0.088, z0 + 0.08), (0.05, 0.012, 0.07)), ('ell', (0, -0.088, z0 + 0.14), (0.05, 0.012, 0.04))], door, parent=G, res=0.004)      # (a flat arch, not a bump)
    ball('pp_cbKnob', gold, (0.025, -0.1, z0 + 0.08), 0.009, G)
    for x in (-0.12, 0.12): ball('pp_cbKeepWin', win, (x, -0.088, z0 + 0.22), 0.024, G, (0.8, 0.25, 1.2))
    return G


def catalog():
    """name -> (builder, box half-width, height, size) for render_variants.py parts=props"""
    C = dict(castleballoon=(castle_balloon, 0.4, 0.9))
    return {n: (b, h * 1.6, t * 1.6, 1.6) for n, (b, h, t) in C.items()}


def shadowless(name): return True
