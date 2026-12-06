# The things in the sky, each rendered on its own (render_variants.py parts=sky) so the page can move them:
# a few felt clouds (drifting; greyer and more of them when it's cloudy or raining), the felt sun (by the real time of day),
# the moon and a little star for the night. Everything is built around AT, far out in front of the camera, like the old clouds.
import bpy, math
from mathutils import Vector
from lib import *
from yard import shape_prism

AT = Vector((0.0, 42.0, 15.0))
N_CLOUDS = 5
# puffs (x, z, rx, rz) of each cloud shape, in cloud units
SHAPES = [
    [(0, 0, 2.4, 1.0), (-1.4, -0.15, 1.5, 0.8), (1.5, -0.1, 1.6, 0.85), (0.3, 0.55, 1.3, 0.9)],                       # the old one
    [(0, 0, 1.7, 0.9), (-1.0, -0.1, 1.1, 0.7), (1.1, 0.0, 1.2, 0.75), (-0.2, 0.5, 0.9, 0.75)],                         # small
    [(0, 0, 3.0, 0.9), (-2.1, -0.15, 1.6, 0.75), (2.2, -0.1, 1.7, 0.8), (-0.6, 0.55, 1.4, 0.85), (1.0, 0.5, 1.2, 0.8)],  # long
    [(0, 0, 1.9, 1.1), (-1.1, -0.2, 1.2, 0.8), (1.2, -0.15, 1.1, 0.8), (0.1, 0.75, 1.2, 1.0)],                          # tall
    [(0, 0, 2.2, 0.8), (-1.5, -0.1, 1.3, 0.65), (1.6, -0.05, 1.4, 0.7), (-0.4, 0.45, 1.1, 0.7), (0.8, 0.4, 0.9, 0.65)],  # flat, lumpy
]
SUN = {'morning': ('#ffbf4a', '#ffad3a'), 'day': ('#ffc93a', '#ffb52e'), 'dusk': ('#ff8a3a', '#f0742e')}
MADE = []


def _keep(o): MADE.append(o); return o


def clear():
    for o in MADE:
        if o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
    MADE.clear()


def cloud(i, s=1.0):
    els = [('ell', (x, 0, z), (rx, 0.9, rz)) for x, z, rx, rz in SHAPES[i]]
    m = bpy.data.materials.get('cloudf') or felt('cloudf', '#fbeedd', '#f5e2cc', sheen=1.0, sub=0.4, emit=0.25)
    ob = _keep(blob('sky_cloud', els, m, res=0.08, loc=tuple(AT))); ob.scale = (s, s, s * 0.85)
    fur(ob, 1200, 0.05, children=8, rough=0.02, radius=0.004)
    w = max(abs(x) + rx for x, z, rx, rz in SHAPES[i]) * s; t = max(z + rz for x, z, rx, rz in SHAPES[i]) * s
    return ob, AT + Vector((-w - 0.4, -1.2, -1.3 * s)), AT + Vector((w + 0.4, 1.2, t + 0.4))


def sun(tod, r=2.2):
    """a round felt sun with soft rounded rays, glowing a little"""
    c1, c2 = SUN[tod]
    m = felt('sunf_' + tod, c1, c2, sheen=1.0, sub=0.3, bump=0.3, scale=30, emit=0.45)
    G = _keep(empty('sky_sun', tuple(AT)))
    _keep(prim('sphere', 'sky_sunD', m, (0, 0, 0), (r, r * 0.45, r), parent=G, segments=48, ring_count=24))
    for k in range(10):
        a = k / 10 * math.tau
        ray = _keep(prim('sphere', 'sky_ray', m, (math.cos(a) * r * 1.2, 0.15, math.sin(a) * r * 1.2), (r * 0.2, r * 0.14, r * 0.32), parent=G, segments=16, ring_count=10))
        ray.rotation_euler = (0, -a + math.pi / 2, 0)
    e = r * 1.6
    return G, AT + Vector((-e, -r, -e)), AT + Vector((e, r, e))


def moon(r=1.9):
    """a cream felt crescent, glowing softly"""
    m = felt('moonf', '#f6e3a8', '#ecd18c', sheen=1.0, sub=0.3, bump=0.35, scale=30, emit=0.9)
    ob = _keep(prim('sphere', 'sky_moon', m, tuple(AT), (r, r * 0.5, r), segments=48, ring_count=24))
    cut = _keep(prim('sphere', 'sky_moonCut', None, tuple(AT + Vector((r * 0.58, 0, r * 0.32))), (r * 0.86, r * 2, r * 0.86), segments=48, ring_count=24))
    cut.hide_render = True
    b = ob.modifiers.new('bite', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cut; b.solver = 'EXACT'
    ob.rotation_euler = (0, -0.35, 0)
    return ob, AT + Vector((-r * 1.15, -r, -r * 1.15)), AT + Vector((r * 1.15, r, r * 1.15))


def star(r=0.55):
    """a little puffy five-pointed felt star"""
    m = felt('starf', '#ffe08a', '#ffd270', sheen=1.0, sub=0.3, emit=1.1)
    pts = [(math.cos(math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.48), math.sin(math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.48)) for k in range(10)]
    ob = _keep(shape_prism('sky_star', pts, 0.18, m, loc=tuple(AT + Vector((0, -0.09, 0))), bevel=0.08, subd=1))
    return ob, AT + Vector((-r * 1.3, -0.5, -r * 1.3)), AT + Vector((r * 1.3, 0.5, r * 1.3))
