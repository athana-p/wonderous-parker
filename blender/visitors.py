# The small visitors to Parker's yard in the same Q soft-vinyl look as him: the neighbour's cat (a ginger tabby with a
# white chest and socks, a blue collar with a gold bell), the red squirrel (ear tufts, a big plume of a tail) and the
# sparrow (chestnut cap, white cheeks with a black spot), the sparrow's straw nest under the eaves, and what each one
# brings when it moves in. Built like Parker: soft blobs, painted faces, glossy eyes; one model per pose (cheap to build).
# Each builder makes the animal standing on the snow at `at`, facing +Y turned by `heading`, and returns its empty;
# everything is named pp_… so props.clear() takes it away. Units as Parker (he sits about 1.0 tall).
import bpy, math, os, tempfile
from mathutils import Vector
from lib import *
from parker import surf, ear_shape
from props import mat, group
from yard import ball

TEX = os.environ.get('TEX_DIR') or tempfile.gettempdir()
SKIN = dict(rough=0.88, sub=0.3, coat=0.0, sheen=1.0, fuzz=0.08)          # Parker's velvety vinyl


def skin(key, col, **k):
    return mat(key, vinyl, col, **{**SKIN, **k})


def tabby(key, col, dark, axis='Z', scale=4.6):
    """ginger vinyl with soft darker stripes running round the body (bands along `axis` in the object's own space)"""
    def make(name):
        m = vinyl(name, col, **SKIN); nt = m.node_tree; b = nt.nodes['Principled BSDF']
        co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
        w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = axis
        w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = 2.5; w.inputs['Detail'].default_value = 1.0
        nt.links.new(co, w.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB'); E = r.color_ramp.elements
        E[0].position, E[1].position = 0.7, 0.8; E[0].color, E[1].color = lin(col), lin(dark)
        nt.links.new(w.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
        return m
    return mat(key, make)


def face_decal(name, box, draw, base, **k):
    """paint a face (blush, mouth, closed eyes, markings) flat and project it onto the front (+Y) of a head:
    draw(ops) gets helpers working in head space (x across, z up); box = (centre x, centre z, width, height)"""
    from PIL import Image, ImageDraw, ImageFilter
    N, S = 1024, 2; cx, cz, w, h = box
    P = lambda x, z: ((x - (cx - w / 2)) / w * N * S, (1 - (z - (cz - h / 2)) / h) * N * S)
    L = lambda d: max(1, int(d / w * N * S))
    soft = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0)); im = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0))
    class O:
        def ell(self, x, z, rx, rz, fill, blur=False):
            a, b = P(x - rx, z + rz), P(x + rx, z - rz); ImageDraw.Draw(soft if blur else im).ellipse([a[0], a[1], b[0], b[1]], fill=fill)
        def arc(self, x, z, r, a0, a1, width, fill, rz=None):
            rz = rz or r; a, b = P(x - r, z + rz), P(x + r, z - rz); ImageDraw.Draw(im).arc([a[0], a[1], b[0], b[1]], a0, a1, fill=fill, width=L(width))
        def line(self, pts, width, fill):
            ImageDraw.Draw(im).line([P(*p) for p in pts], fill=fill, width=L(width), joint='curve')
        def poly(self, pts, fill):
            ImageDraw.Draw(im).polygon([P(*p) for p in pts], fill=fill)
    draw(O())
    soft = soft.filter(ImageFilter.GaussianBlur(L(0.008)))
    out = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0)); out.alpha_composite(soft); out.alpha_composite(im)
    path = os.path.join(TEX, name + '.png'); out.resize((N, N), Image.LANCZOS).save(path)
    m = vinyl('pp_' + name, base, decal=(path,) + box, **{**SKIN, **k}); return m


def glossy_eye(parent, head, centre, d, size, rot, closed):
    """a small glossy dark oval with one catchlight, sat on the head's surface; returns where it is (for the painted face)"""
    ep = surf(head, centre, d, -size[1] * 0.45)
    if not closed:
        prim('sphere', 'pp_eye', mat('vEye', glossy, '#241712', rough=0.1, coat=1.0), tuple(ep), size, rot, parent=parent, segments=32, ring_count=20)
        n = (ep - Vector(centre)).normalized()
        prim('sphere', 'pp_shine', mat('vShine', glow, '#ffffff', 2.2), tuple(ep + n * size[1] * 0.9 + Vector((size[0] * 0.3, 0, size[2] * 0.35))),
             (size[0] * 0.3, size[1] * 0.2, size[2] * 0.25), rot, parent=parent, segments=12, ring_count=8)
    return ep


INK, LINE, BLUSH = (66, 44, 38, 255), (139, 86, 76, 255), (246, 150, 158, 170)


# ================= the neighbour's cat =================
CAT = dict(fur='#eea35e', dark='#cf7a3c', light='#fff6ec', earIn='#f4b6a8', nose='#ee8f98', collar='#4f8fd6', bell='#e9b84a')


def cat_head(G, loc, rot, closed=False, s=1.0):
    """her head: a wide round ginger head with a white muzzle, tabby M on the forehead, pink nose, whiskers, ω mouth"""
    H = empty('pp_catHead', loc, G, rot); H.scale = (s, s, s)
    els = [('ell', (0, 0, 0.0), (0.205, 0.175, 0.165)), ('ell', (0.095, 0.045, -0.055), (0.115, 0.1, 0.09)), ('ell', (-0.095, 0.045, -0.055), (0.115, 0.1, 0.09))]
    hm = blob('pp_catHeadM', els, None, parent=H)
    eyes = [glossy_eye(H, hm, (0, 0, 0), (sx * 0.47, 0.86, 0.12), (0.03, 0.02, 0.04), (0.1, 0, sx * 0.47), closed) for sx in (-1, 1)]
    # the muzzle: two round white whisker pads and a little chin, a pink triangle nose where they meet, the mouth drawn
    # on the pads, and whiskers standing out past her cheeks
    fr = surf(hm, (0, 0, -0.065), (0, 1, -0.12), 0.0); pz = fr.z - 0.008
    light = skin('catLight', CAT['light'])
    pads = [('ell', (sx * 0.032, fr.y - 0.01, pz), (0.044, 0.035, 0.032)) for sx in (-1, 1)] + [('ell', (0, fr.y - 0.022, pz - 0.034), (0.026, 0.022, 0.018))]
    mm = blob('pp_catMuzzle', pads, None, parent=H)
    nose = Vector((0, fr.y + 0.017, pz + 0.026))
    blob('pp_catNose', [('ell', (0, 0, 0.004), (0.021, 0.011, 0.009)), ('ell', (0, -0.001, -0.006), (0.009, 0.009, 0.009))], mat('catNose', glossy, CAT['nose'], rough=0.35, coat=0.5), parent=H, loc=tuple(nose), rot=(0.25, 0, 0))
    def mouth(o):
        o.line([(0, nose.z - 0.012), (0, pz - 0.006)], 0.0055, LINE)
        for sx in (-1, 1): o.arc(sx * 0.019, pz - 0.006, 0.019, 10, 170, 0.0055, LINE, rz=0.015)
        for sx in (-1, 1):                               # the little dots the whiskers grow from
            for dx, dz in ((0.03, 0.006), (0.045, -0.002), (0.034, -0.01)): o.ell(sx * dx, pz + dz, 0.0035, 0.0035, (214, 170, 150, 255))
    mm.data.materials.append(face_decal('cat_mouth', (0, pz, 0.16, 0.12), mouth, CAT['light']))
    wm = mat('catWhisker', vinyl, '#fbf3e8', rough=0.5, sub=0.1, coat=0.1, sheen=0.3)
    for sx in (-1, 1):                                    # along the face just off its surface, then out past the cheek
        for dz, up in ((0.008, 0.02), (-0.002, 0.0), (-0.012, -0.02)):
            pts = [surf(hm, (sx * x, 0, pz + dz + up * (x - 0.05) * 4), (0, 1, 0), 0.008) for x in (0.05, 0.1, 0.15, 0.18)]
            pts.append(pts[-1] + Vector((sx * 0.045, -0.015, up * 0.45 - 0.005)))
            tube('pp_catWhisker', [tuple(p) for p in pts], 0.004, wm, H, res=8)
    tip = nose
    def draw(o):
        for (ex, ez) in [(e.x, e.z) for e in eyes]:
            o.ell(ex + (0.06 if ex > 0 else -0.06), ez - 0.07, 0.045, 0.035, BLUSH, blur=True)
            if closed: o.arc(ex, ez - 0.012, 0.028, 205, 335, 0.01, INK)
        dk = (196, 110, 50, 255)
        for x0, x1, z0 in ((-0.05, -0.035, 0.14), (0, 0, 0.15), (0.05, 0.035, 0.14)): o.line([(x0, z0), (x1 * 0.9, z0 - 0.065)], 0.022, dk)    # the tabby M
        for sx in (-1, 1): o.line([(sx * 0.2, 0.02), (sx * 0.15, 0.01)], 0.02, dk); o.line([(sx * 0.2, -0.03), (sx * 0.155, -0.03)], 0.02, dk)
    hm.data.materials.append(face_decal('cat_face' + ('C' if closed else 'O'), (0, -0.02, 0.44, 0.38), draw, CAT['fur']))
    for sx in (-1, 1):
        e = empty('pp_catEar', (sx * 0.12, -0.02, 0.1), H, (-0.04, sx * 0.32, 0))
        ear_shape(0.08, 0.15, 0.05, 'pp_catEarO', skin('catFur', CAT['fur']), e)
        ei = ear_shape(0.05, 0.1, 0.01, 'pp_catEarI', skin('catEarIn', CAT['earIn'], sub=0.3), e); ei.location = (0, 0.012, 0.018)
    return H


def cat_collar(G, loc, tilt=0.0, r=0.1):
    C = empty('pp_catCollar', loc, G, (tilt, 0, 0))
    prim('torus', 'pp_catCollarB', mat('catCollar', vinyl, CAT['collar'], rough=0.5, sub=0.05, coat=0.1, sheen=0.5), (0, 0, 0), (1, 1, 0.8), (0, 0, 0), C, major_radius=r, minor_radius=0.016, major_segments=40, minor_segments=10)
    ball('pp_catBell', mat('gold', glossy, '#d9a64e', rough=0.25, coat=0.3), (0, r + 0.014, -0.035), 0.028, C)
    return C


def cat(at, pose='sit', heading=-118.0):
    """pose: sit | blink | swat (one paw up, patting) | eat (head down at the dish) | walk0 | walk1"""
    G = group('cat', at); G.rotation_euler = (0, 0, math.radians(heading))
    fur, light = tabby('catTabZ', CAT['fur'], CAT['dark'], 'Z'), skin('catLight', CAT['light'])
    if pose.startswith('walk'):
        k = 1 if pose == 'walk0' else -1
        blob('pp_catBody', [('ell', (0, 0, 0.27), (0.13, 0.25, 0.125)), ('ell', (0, -0.13, 0.27), (0.12, 0.12, 0.12))], tabby('catTabY', CAT['fur'], CAT['dark'], 'Y'), parent=G)
        blob('pp_catBelly', [('ell', (0, 0.1, 0.22), (0.085, 0.13, 0.075))], light, parent=G)
        for sx in (-1, 1):
            for fy, sw in ((0.15, 0.32), (-0.15, -0.32)):
                a = sw * k * (1 if sx > 0 else -1)
                L = empty('pp_catLeg', (sx * 0.07, fy, 0.24), G, (a, 0, 0))
                blob('pp_catLegM', [('cap', (0, 0, -0.11), 0.09, 0.04, (0, math.pi / 2, 0)), ('ell', (0, 0.02, -0.215), (0.042, 0.055, 0.028))], light if fy > 0 else fur, parent=L)
        tube('pp_catTail', [(0, -0.3, 0.3), (0, -0.4, 0.42), (0, -0.38, 0.6), (0, -0.3, 0.7), (0, -0.25, 0.68)], 0.035, tabby('catTabT', CAT['fur'], CAT['dark'], 'Z', 6.0), G)
        cat_collar(G, (0, 0.24, 0.36), -0.9, 0.085)
        cat_head(G, (0, 0.3, 0.47), (0.05, 0, -0.5), closed=False, s=0.92)
        return G
    # sitting: a pear of a body, haunches, a white chest and front legs, the tail wrapped round her paws
    blob('pp_catBody', [('ell', (0, -0.03, 0.26), (0.14, 0.14, 0.2), (-0.12, 0, 0)), ('ell', (0.1, -0.07, 0.11), (0.095, 0.15, 0.11)), ('ell', (-0.1, -0.07, 0.11), (0.095, 0.15, 0.11))], fur, parent=G)
    blob('pp_catChest', [('ell', (0, 0.075, 0.33), (0.09, 0.07, 0.11))], light, parent=G)
    for sx in (-1, 1):
        up = pose == 'swat' and sx > 0
        L = empty('pp_catLeg', (sx * 0.055, 0.1, 0.27), G, (1.9, 0, -0.2) if up else (0, 0, 0))
        blob('pp_catLegM', [('cap', (0, 0.01, -0.12), 0.1, 0.038, (0, math.pi / 2, 0)), ('ell', (0, 0.035, -0.235), (0.042, 0.055, 0.03))], light, parent=L)
    tube('pp_catTail', [(-0.05, -0.2, 0.04), (-0.19, -0.1, 0.04), (-0.2, 0.06, 0.035), (-0.12, 0.17, 0.033), (0.0, 0.2, 0.032), (0.1, 0.19, 0.03)], 0.034,
         tabby('catTabT', CAT['fur'], CAT['dark'], 'X', 6.0), G)
    if pose == 'eat':
        cat_head(G, (0, 0.22, 0.37), (-0.6, 0, -0.3), closed=True)          # (her collar hides under her chin)
    else:
        cat_collar(G, (0, 0.0, 0.45), -0.2, 0.09)
        cat_head(G, (0, 0.02, 0.64), (0, 0.08, -0.4), closed=pose == 'blink')
    return G


def cat_curl(at, state='0', heading=-110.0):
    """curled up asleep in her bed (his room): a round loaf, the tail wrapped along the side we see, chin on her paws.
    state: 0 | 1 (breathing in) | wake (head up, a slow blink) | wakeopen (head up, eyes open)"""
    G = group('catCurl', at); G.rotation_euler = (0, 0, math.radians(heading))
    fur, light = tabby('catTabY', CAT['fur'], CAT['dark'], 'Y'), skin('catLight', CAT['light'])
    br = 1.06 if state == '1' else 1.0
    blob('pp_catBody', [('ell', (0, -0.02, 0.1), (0.16, 0.23, 0.1 * br)), ('ell', (-0.03, -0.12, 0.1), (0.13, 0.12, 0.095 * br))], fur, parent=G)
    blob('pp_catChest', [('ell', (0.02, 0.17, 0.08), (0.09, 0.07, 0.07))], light, parent=G)
    for sx in (-1, 1): ball('pp_catPaw', light, (sx * 0.05 + 0.03, 0.28, 0.035), 0.04, G, (1, 1.3, 0.75))
    tube('pp_catTail', [(0, -0.22, 0.07), (0.12, -0.2, 0.06), (0.18, -0.04, 0.05), (0.16, 0.14, 0.045), (0.08, 0.27, 0.045)], 0.036, tabby('catTabT', CAT['fur'], CAT['dark'], 'X', 6.0), G)
    up = state in ('wake', 'wakeopen')
    cat_head(G, (0.02, 0.21, 0.25 if up else 0.15), (0.05 if up else 0.45, 0.05, -0.55), closed=state != 'wakeopen', s=0.92)
    return G


def sq_peek(at, k):
    """the squirrel looking out of its stump's round door (at = where the door's middle is, on the stump's face):
    0 just its eyes shining in the dark, 1 its head and two paws out on the sill"""
    G = group('sqPeek', at); G.rotation_euler = (0, 0, math.pi)          # (it faces us)
    if not k:
        for sx in (-1, 1):
            ball('pp_sqPeekEye', mat('vEye', glossy, '#241712', rough=0.1, coat=1.0), (sx * 0.026, 0.0, 0.02), 0.013, G)
            ball('pp_sqPeekShine', mat('vShine', glow, '#ffffff', 2.2), (sx * 0.026 + 0.004, 0.012, 0.026), 0.004, G)
        return G
    fur = skin('sqFur', SQ['fur'])
    sq_head(G, (0, 0.05, 0.035), (0.1, 0, 0))
    for sx in (-1, 1): ball('pp_sqPaw', fur, (sx * 0.035, 0.07, -0.085), 0.024, G, (1, 1.3, 0.7))
    return G


def stash(parent_at, n):
    """the nuts it has hidden, in a little heap by its door (n = 1…5), around a point on the floor"""
    G = group('stash', parent_at)
    for i in range(min(5, n)):
        x, z = [(-14, -1), (-9, -2), (-19, -2), (-12, -6), (-16, -5)][i]
        nut(G, (x / 95 / 1.25, -0.3 + (0.02 if z < -3 else 0), 0.045 + (-z - 1) / 95 / 1.25 * 0.6), 1.7)
    return G


# ================= the red squirrel =================
SQ = dict(fur='#c97338', dark='#9a5228', light='#f8e6cc', tail='#d4844a', nut='#8a5a2e')


def sq_head(G, loc, rot, closed=False, nibble=False, mouth=False):
    H = empty('pp_sqHead', loc, G, rot)
    hm = blob('pp_sqHeadM', [('ell', (0, 0, 0), (0.085, 0.085, 0.08)), ('ell', (0, 0.06, -0.025), (0.06, 0.06, 0.05)),
                             ('ell', (0.05, 0.035, -0.03), (0.05, 0.05, 0.045)), ('ell', (-0.05, 0.035, -0.03), (0.05, 0.05, 0.045))], None, parent=H)
    eyes = [glossy_eye(H, hm, (0, 0, 0), (sx * 0.6, 0.75, 0.15), (0.02, 0.015, 0.025), (0.1, 0, sx * 0.6), closed) for sx in (-1, 1)]
    tip = surf(hm, (0, 0.06, -0.02), (0, 1, 0.1), -0.005)
    prim('sphere', 'pp_sqNose', mat('sqNose', glossy, '#5a3a30', rough=0.3, coat=0.6), tuple(tip), (0.014, 0.009, 0.01), (0.2, 0, 0), parent=H, segments=16, ring_count=10)
    def draw(o):
        o.ell(0, -0.045, 0.05, 0.035, (248, 230, 204, 255))                        # the cream muzzle and chin
        for e in eyes:
            o.ell(e.x * 1.25, e.z - 0.04, 0.022, 0.017, BLUSH, blur=True)
            if closed: o.arc(e.x, e.z - 0.008, 0.016, 205, 335, 0.007, INK)
        nz = tip.z - 0.01; o.line([(0, nz), (0, nz - 0.01)], 0.004, LINE)
        for sx in (-1, 1): o.arc(sx * 0.01, nz - 0.006, 0.01, 15, 165, 0.004, LINE, rz=0.008)
        if nibble: o.ell(0, nz - 0.02, 0.008, 0.006, (150, 70, 78, 255))
        if mouth: o.ell(0, nz - 0.024, 0.014, 0.012, (120, 52, 60, 255)); o.ell(0, nz - 0.03, 0.008, 0.005, (226, 120, 130, 255))   # (scolding: chattering, mouth open)
    hm.data.materials.append(face_decal('sq_face' + ('C' if closed else 'O') + ('N' if nibble else '') + ('M' if mouth else ''), (0, -0.01, 0.2, 0.18), draw, SQ['fur']))
    for sx in (-1, 1):
        e = empty('pp_sqEar', (sx * 0.05, -0.01, 0.06), H, (-0.05, sx * 0.2, 0))
        ear_shape(0.03, 0.07, 0.025, 'pp_sqEarO', skin('sqFur', SQ['fur']), e)
        ear_shape(0.018, 0.045, 0.006, 'pp_sqEarI', skin('sqEarIn', '#f2c2a8'), e).location = (0, 0.006, 0.01)
        tube('pp_sqTuft', [(0, -0.012, 0.06), (0, -0.016, 0.09), (sx * 0.004, -0.02, 0.105)], 0.007, skin('sqDark', SQ['dark']), e)
    return H


def nut(parent, loc, s=1.0):
    N = empty('pp_nut', loc, parent)
    ball('pp_nutB', mat('nutB', vinyl, SQ['nut'], rough=0.55, sub=0.1, coat=0.15), (0, 0, 0), 0.026 * s, N, (1, 1, 1.15))
    ball('pp_nutC', mat('nutC', felt, '#6e4426', sheen=0.4, bump=0.5), (0, 0, 0.02 * s), 0.028 * s, N, (1, 1, 0.55))
    return N


def sq_tail(G, pts, r):
    """the big plume: a chain of soft balls, lighter at the tip"""
    els = [('ball', p, rr) for p, rr in zip(pts, r)]
    blob('pp_sqTail', els, mat('sqTail', vinyl, SQ['tail'], rough=0.9, sub=0.35, coat=0, sheen=1.0, fuzz=0.25), parent=G)


def squirrel_life(G, pose, fur, light, dark):
    """the squirrel at home with Parker (the user's wish, 2026-12-23): loaf (lying flat, tail over its back), curl (asleep in
    a ball, tail wrapped round), groom (sitting, washing its face), stand (up on its hind legs, looking round), scold (sitting
    up, chattering, tail flicked up high), dig (nose down, scrabbling at the ground)"""
    if pose == 'loaf':
        blob('pp_sqBody', [('ell', (0, -0.01, 0.065), (0.08, 0.13, 0.062)), ('ell', (0, -0.08, 0.06), (0.07, 0.06, 0.055))], fur, parent=G)
        blob('pp_sqBelly', [('ell', (0, 0.06, 0.045), (0.05, 0.05, 0.035))], light, parent=G)
        for sx in (-1, 1): ball('pp_sqFoot', fur, (sx * 0.035, 0.15, 0.016), 0.022, G, (1, 1.6, 0.6))
        sq_tail(G, [(0, -0.13, 0.07), (0, -0.16, 0.14), (0, -0.11, 0.2), (0, -0.03, 0.21), (0, 0.04, 0.18)], [0.05, 0.065, 0.072, 0.065, 0.05])
        sq_head(G, (0, 0.12, 0.1), (0.15, 0, -0.2))
    elif pose == 'curl':
        blob('pp_sqBody', [('ell', (0, -0.02, 0.085), (0.12, 0.12, 0.085))], fur, parent=G)
        sq_tail(G, [(-0.08, -0.1, 0.07), (-0.13, 0.0, 0.1), (-0.1, 0.09, 0.13), (-0.03, 0.13, 0.15), (0.03, 0.12, 0.16)], [0.06, 0.07, 0.072, 0.065, 0.052])
        sq_head(G, (0.05, 0.09, 0.09), (0.35, -0.25, -0.9), closed=True)
        for sx in (-1, 1): ball('pp_sqFoot', fur, (0.02 + sx * 0.03, 0.15, 0.02), 0.02, G, (1, 1.4, 0.7))
    elif pose == 'dig':
        blob('pp_sqBody', [('ell', (0, -0.02, 0.1), (0.075, 0.11, 0.075), (-0.45, 0, 0)), ('ell', (0, -0.08, 0.07), (0.07, 0.07, 0.06))], fur, parent=G)
        for sx in (-1, 1):
            ball('pp_sqFoot', dark, (sx * 0.055, -0.06, 0.012), 0.026, G, (1, 2.0, 0.5))
            tube('pp_sqLegF', [(sx * 0.035, 0.06, 0.1), (sx * 0.04, 0.12, 0.04), (sx * 0.035, 0.15, 0.012)], 0.016, fur, G)
        sq_tail(G, [(0, -0.12, 0.12), (0, -0.18, 0.22), (0, -0.17, 0.33), (0, -0.11, 0.41), (0, -0.04, 0.43)], [0.05, 0.065, 0.075, 0.07, 0.055])
        sq_head(G, (0, 0.13, 0.07), (0.6, 0, -0.15))
        for k in range(5): ball('pp_sqDirt', mat('sqDirt', felt, '#8a6a4a', sheen=0.3), (0.06 * math.cos(k * 1.3), 0.2 + 0.02 * k, 0.01), 0.012 + 0.004 * (k % 2), G)
    else:                                   # the sitting-up ones: groom, stand, scold
        tall = 0.05 if pose == 'stand' else 0.0
        blob('pp_sqBody', [('ell', (0, 0, 0.16 + tall), (0.08, 0.075, 0.125 + tall * 0.6), (-0.05, 0, 0)), ('ell', (0.055, -0.02, 0.06), (0.055, 0.09, 0.065)), ('ell', (-0.055, -0.02, 0.06), (0.055, 0.09, 0.065))], fur, parent=G)
        blob('pp_sqBelly', [('ell', (0, 0.045, 0.16 + tall), (0.058, 0.048, 0.1 + tall * 0.6), (-0.05, 0, 0))], light, parent=G)
        for sx in (-1, 1): ball('pp_sqFoot', dark, (sx * 0.055, 0.06, 0.012), 0.026, G, (1, 2.0, 0.5))
        if pose == 'scold':                 # tail flicked up high in an S, fluffed
            sq_tail(G, [(0, -0.08, 0.06), (0, -0.15, 0.16), (0, -0.14, 0.3), (0, -0.08, 0.42), (0, -0.1, 0.53), (0, -0.17, 0.58)], [0.055, 0.075, 0.085, 0.085, 0.075, 0.06])
        else:
            sq_tail(G, [(0, -0.08, 0.05), (0, -0.16, 0.12), (0, -0.19, 0.24), (0, -0.17, 0.36), (0, -0.11, 0.45), (0, -0.04, 0.48), (0, 0.01, 0.46)], [0.05, 0.065, 0.078, 0.082, 0.075, 0.06, 0.045])
        hz = 0.34 + tall * 1.6
        if pose == 'groom':                 # both paws up at its face, eyes shut
            for sx in (-1, 1): tube('pp_sqArm', [(sx * 0.05, 0.05, 0.25), (sx * 0.05, 0.12, 0.29), (sx * 0.03, 0.16, hz - 0.045)], 0.017, fur, G); ball('pp_sqPaw', fur, (sx * 0.028, 0.165, hz - 0.04), 0.02, G)
            sq_head(G, (0, 0.035, hz), (0.15, 0, -0.25), closed=True)
        elif pose == 'stand':               # paws tucked at its chest, head up, looking round
            for sx in (-1, 1): tube('pp_sqArm', [(sx * 0.05, 0.05, 0.26 + tall), (sx * 0.035, 0.09, 0.22 + tall), (sx * 0.02, 0.1, 0.205 + tall)], 0.016, fur, G)
            sq_head(G, (0, 0.03, hz), (-0.2, 0, -0.45))
        else:                               # scold: paws out in front, mouth open
            for sx in (-1, 1): tube('pp_sqArm', [(sx * 0.05, 0.05, 0.25), (sx * 0.05, 0.11, 0.23), (sx * 0.045, 0.14, 0.24)], 0.016, fur, G)
            sq_head(G, (0, 0.035, hz), (-0.1, 0, -0.3), mouth=True)
    return G


def squirrel(at, pose='sit', heading=-112.0):
    """pose: sit (upright, a nut held to its chest) | nibble (the nut at its mouth, eyes shut) | hop0 (crouched) | hop1 (mid-leap)"""
    G = group('squirrel', at); G.rotation_euler = (0, 0, math.radians(heading))
    fur, light, dark = skin('sqFur', SQ['fur']), skin('sqLight', SQ['light']), skin('sqDark', SQ['dark'])
    if pose in ('loaf', 'curl', 'groom', 'stand', 'scold', 'dig'): return squirrel_life(G, pose, fur, light, dark)
    if pose.startswith('hop'):
        up = pose == 'hop1'; z0 = 0.09 if up else 0.0
        if up:
            blob('pp_sqBody', [('ell', (0, 0, 0.12 + z0), (0.07, 0.13, 0.065), (-0.15, 0, 0))], fur, parent=G)
            blob('pp_sqBelly', [('ell', (0, 0.02, 0.095 + z0), (0.05, 0.1, 0.04), (-0.15, 0, 0))], light, parent=G)
            for sx in (-1, 1):
                tube('pp_sqLegB', [(sx * 0.045, -0.08, 0.1 + z0), (sx * 0.045, -0.17, 0.06 + z0), (sx * 0.04, -0.23, 0.05 + z0)], 0.022, fur, G)
                tube('pp_sqLegF', [(sx * 0.035, 0.09, 0.12 + z0), (sx * 0.035, 0.15, 0.08 + z0), (sx * 0.035, 0.18, 0.07 + z0)], 0.016, fur, G)
            sq_tail(G, [(0, -0.15, 0.15 + z0), (0, -0.24, 0.2 + z0), (0, -0.33, 0.25 + z0), (0, -0.41, 0.31 + z0), (0, -0.45, 0.38 + z0)], [0.05, 0.065, 0.075, 0.07, 0.055])
            sq_head(G, (0, 0.14, 0.2 + z0), (0.1, 0, 0))
        else:
            blob('pp_sqBody', [('ell', (0, 0, 0.09), (0.075, 0.11, 0.08), (0.2, 0, 0)), ('ell', (0.05, -0.05, 0.06), (0.05, 0.08, 0.06)), ('ell', (-0.05, -0.05, 0.06), (0.05, 0.08, 0.06))], fur, parent=G)
            blob('pp_sqBelly', [('ell', (0, 0.06, 0.08), (0.05, 0.05, 0.055))], light, parent=G)
            for sx in (-1, 1):
                ball('pp_sqFoot', dark, (sx * 0.05, 0.0, 0.012), 0.025, G, (1, 2.0, 0.5))
                tube('pp_sqLegF', [(sx * 0.03, 0.08, 0.08), (sx * 0.03, 0.1, 0.03), (sx * 0.03, 0.11, 0.01)], 0.015, fur, G)
            sq_tail(G, [(0, -0.1, 0.1), (0, -0.16, 0.18), (0, -0.17, 0.28), (0, -0.12, 0.36), (0, -0.04, 0.39)], [0.05, 0.065, 0.075, 0.07, 0.055])
            sq_head(G, (0, 0.11, 0.17), (0.05, 0, 0))
        return G
    nib = pose == 'nibble'
    blob('pp_sqBody', [('ell', (0, 0, 0.16), (0.085, 0.08, 0.125), (-0.12, 0, 0)), ('ell', (0.055, -0.02, 0.06), (0.055, 0.09, 0.065)), ('ell', (-0.055, -0.02, 0.06), (0.055, 0.09, 0.065))], fur, parent=G)
    blob('pp_sqBelly', [('ell', (0, 0.045, 0.16), (0.06, 0.05, 0.1), (-0.12, 0, 0))], light, parent=G)
    for sx in (-1, 1): ball('pp_sqFoot', dark, (sx * 0.055, 0.06, 0.012), 0.026, G, (1, 2.0, 0.5))
    sq_tail(G, [(0, -0.08, 0.05), (0, -0.16, 0.12), (0, -0.19, 0.24), (0, -0.17, 0.36), (0, -0.11, 0.45), (0, -0.04, 0.48), (0, 0.01, 0.46)], [0.05, 0.065, 0.078, 0.082, 0.075, 0.06, 0.045])
    ny, nz = (0.12, 0.31) if nib else (0.1, 0.22)
    nut(G, (0, ny, nz))
    for sx in (-1, 1): tube('pp_sqArm', [(sx * 0.05, 0.05, 0.25), (sx * 0.035, ny - 0.01, nz + 0.005), (sx * 0.02, ny + 0.005, nz)], 0.016, fur, G)
    sq_head(G, (0, 0.035, 0.34), (-0.1 if nib else 0.0, 0, -0.3), closed=nib, nibble=nib)
    return G


# ================= the sparrow =================
SP = dict(body='#b4875e', light='#efe2cc', cap='#a5603c', wing='#8a5e3c', wingD='#5e3e28', tail='#6e4a32', cheek='#fbf6ee', ink='#2f2622', leg='#c99a7a', beak='#4a3a32')


def sparrow(at, frame=0, heading=-105.0, lift=0.0, closed=False, sing=False, legs=True, turn=0.0):
    """frame: 0 standing | 1 pecking (tipped forward) | 2 flying, wings up | 3 flying, wings down. lift: up off the ground;
    turn: its head turned (radians, + to its left)"""
    G = group('sparrow', at); G.rotation_euler = (0, 0, math.radians(heading))
    B = empty('pp_spBody', (0, 0, 0.075 + lift), G, (-0.55 if frame == 1 else (0.1 if frame >= 2 else 0), 0, 0))
    blob('pp_spBodyM', [('ell', (0, 0, 0.02), (0.063, 0.09, 0.06), (0.35, 0, 0))], skin('spBody', SP['body']), parent=B)
    blob('pp_spBelly', [('ell', (0, 0.025, -0.005), (0.048, 0.06, 0.04), (0.35, 0, 0))], skin('spLight', SP['light']), parent=B)
    tail = shape_tail(B)
    # the head: chestnut cap, white cheeks with a black spot, a little black bib, a short dark beak
    H = empty('pp_spHead', (0, 0.065, 0.075), B, (0.35 if sing else 0.0, 0, -0.35 + turn))
    hm = blob('pp_spHeadM', [('ball', (0, 0, 0), 0.043), ('ell', (0, 0.01, -0.019), (0.038, 0.034, 0.026))], None, parent=H)
    eyes = [glossy_eye(H, hm, (0, 0, 0), (sx * 0.7, 0.6, 0.25), (0.011, 0.008, 0.013), (0.1, 0, sx * 0.7), closed) for sx in (-1, 1)]
    def draw(o):
        o.ell(0, -0.03, 0.05, 0.022, (251, 246, 238, 255))                            # pale cheeks and throat
        o.ell(0, -0.045, 0.016, 0.014, (47, 38, 34, 255))                             # the black bib
        for e in eyes:
            if closed: o.arc(e.x, e.z - 0.004, 0.009, 205, 335, 0.004, INK)
            o.ell(e.x * 1.25, e.z - 0.028, 0.007, 0.006, (47, 38, 34, 255))           # the black cheek spot
    hm.data.materials.append(face_decal('sp_face' + ('C' if closed else 'O'), (0, 0.0, 0.11, 0.11), draw, SP['cap']))
    bk = surf(hm, (0, 0, -0.005), (0, 1, -0.1), 0.0)
    if sing:
        for s in (1, -1): prim('cone', 'pp_spBeak', mat('spBeak', glossy, SP['beak'], rough=0.35, coat=0.4), tuple(bk + Vector((0, 0.008, 0.004 * s))), (1, 1, 1), (-math.pi / 2 - 0.3 * s, 0, 0), H, radius1=0.011, depth=0.026, vertices=12)
    else:
        prim('cone', 'pp_spBeak', mat('spBeak', glossy, SP['beak'], rough=0.35, coat=0.4), tuple(bk + Vector((0, 0.008, 0))), (1, 1.0, 0.8), (-math.pi / 2, 0, 0), H, radius1=0.014, depth=0.028, vertices=16)
    # wings: folded at the sides, or spread up / down in flight
    wm = mat('spWing', felt_vinyl, SP['wing'], SP['wingD'])
    for sx in (-1, 1):
        if frame < 2:
            blob('pp_spWing', [('ell', (sx * 0.052, -0.02, 0.025), (0.018, 0.07, 0.04), (-0.25, sx * 0.15, 0))], wm, parent=B)
        else:
            up = frame == 2
            W = empty('pp_spWingE', (sx * 0.04, 0.0, 0.04), B, (0, sx * (-1.0 if up else 0.55), 0))
            blob('pp_spWing', [('ell', (sx * 0.06, 0, 0), (0.065, 0.04, 0.011)), ('ell', (sx * 0.11, -0.015, 0), (0.035, 0.03, 0.009))], wm, parent=W)
    if legs and frame < 2:
        for sx in (-1, 1): tube('pp_spLeg', [(sx * 0.02, 0.0, 0.045 + lift), (sx * 0.02, 0.005, lift + 0.003), (sx * 0.02, 0.025, lift + 0.003)], 0.005, mat('spLeg', vinyl, SP['leg'], rough=0.6), G)
    return G


def shape_tail(B):
    return blob('pp_spTail', [('ell', (0, -0.11, 0.04), (0.03, 0.06, 0.01), (-0.45, 0, 0))], skin('spTail', SP['tail']), parent=B)


def felt_vinyl(name, col, dark):
    """the wing: brown vinyl with a darker band and pale stripe across it"""
    m = vinyl(name, col, **SKIN); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Y'; w.inputs['Scale'].default_value = 7.0; w.inputs['Distortion'].default_value = 1.0
    nt.links.new(co, w.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); E = r.color_ramp.elements; E[0].position, E[1].position = 0.55, 0.7; E[0].color, E[1].color = lin(col), lin(dark)
    nt.links.new(w.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    return m


# ================= the nest under the eaves =================
def nest(at, state='empty'):
    """a woven straw cup; state: empty | in (the sparrow sitting in it) | sing (head up, beak open) | sleep (eyes shut; the page
    also shows it for a blink) | look (looking round the other way)"""
    G = group('nest', at)
    st, stD, stL = mat('straw', felt, '#c99a5a', '#b08446', sheen=0.6, bump=0.6, scale=90), mat('strawD', felt, '#a87a40', sheen=0.5, bump=0.6, scale=90), mat('strawL', felt, '#e6c486', sheen=0.6, bump=0.6, scale=90)
    blob('pp_nestIn', [('ell', (0, 0, 0.1), (0.13, 0.13, 0.02))], mat('nestIn', felt, '#6f4e30', sheen=0.2), parent=G)
    for i in range(7):                      # rings of straw, wider towards the rim
        z = 0.012 + i * 0.016; r = 0.06 + 0.075 * math.sin(min(1, (i + 1) / 7) * math.pi / 2)
        prim('torus', 'pp_nestRing', (st, stD, stL)[i % 3], (0, 0, z), (1, 1, 1), (0.04 * ((i % 2) * 2 - 1), 0.05 * ((i % 3) - 1), 0), G,
             major_radius=r, minor_radius=0.016, major_segments=40, minor_segments=8)
    for a in (0.3, 2.1, 3.6, 5.0):          # a few straws sticking out
        tube('pp_nestStraw', [(math.cos(a) * 0.12, math.sin(a) * 0.12, 0.08), (math.cos(a + 0.2) * 0.2, math.sin(a + 0.2) * 0.2, 0.1 + 0.03 * math.sin(a * 3))], 0.005, stL, G)
    if state != 'empty':
        setp(sparrow(Vector((0, 0.01, 0.03)), 0, heading=-150, closed=state == 'sleep', sing=state == 'sing', legs=False, turn=1.0 if state == 'look' else 0.0), G)      # (sized with the nest)
    return G


# ================= what each brings to the door when it moves in =================
def movein_gift(at, k):
    G = group('mg_' + k, at)
    if k == 'sparrow':          # a bundle of straw tied with red thread
        st = (mat('straw', felt, '#c99a5a', '#b08446', sheen=0.6, bump=0.6, scale=90), mat('strawL', felt, '#e6c486', sheen=0.6, bump=0.6, scale=90))
        for i in range(9):
            o = (i - 4) * 0.012
            tube('pp_mgStraw', [(-0.17, o, 0.02 + abs(o) * 0.5), (0, o * 0.4, 0.035), (0.17, o * 1.3, 0.02 + abs(o) * 0.6)], 0.006, st[i % 2], G)
        prim('torus', 'pp_mgTie', mat('tie', felt, '#e2574a', sheen=0.7), (0, 0, 0.035), (1, 1, 1), (0, math.pi / 2, 0), G, major_radius=0.03, minor_radius=0.008)
    elif k == 'squirrel':       # an acorn on an orange leaf
        blob('pp_mgLeaf', [('ell', (0.06, 0, 0.01), (0.12, 0.05, 0.008), (0, 0, -0.4))], mat('leafO', felt, '#e0913c', sheen=0.7), parent=G)
        ball('pp_acNutB', mat('acorn', felt, '#b9814a', sheen=0.5, bump=0.3), (-0.02, 0, 0.065), 0.05, G, (1, 1, 1.2))
        ball('pp_acCapB', mat('acCap', felt, '#7a4c2a', sheen=0.4, bump=0.6), (-0.02, 0, 0.11), 0.056, G, (1.05, 1.05, 0.55))
        tube('pp_acStemB', [(-0.02, 0, 0.14), (-0.01, 0, 0.17)], 0.008, mat('acCap', felt, '#7a4c2a'), G)
    else:                       # a little grey felt mouse with a red thread tail
        g = mat('mouse', felt, '#a9a6b6', sheen=0.8, bump=0.3)
        blob('pp_mgMouse', [('ell', (0, 0, 0.05), (0.09, 0.055, 0.05)), ('ell', (0.08, 0, 0.04), (0.04, 0.035, 0.03))], g, parent=G)
        for sy in (-1, 1):
            ball('pp_mgEar', g, (0.06, sy * 0.03, 0.1), 0.025, G, (0.5, 1, 1))
            ball('pp_mgEarIn', mat('mouseIn', felt, '#f2b9b0'), (0.072, sy * 0.03, 0.1), 0.015, G, (0.3, 1, 1))
            ball('pp_mgEye', mat('vEye', glossy, '#241712', rough=0.1, coat=1.0), (0.1, sy * 0.017, 0.055), 0.007, G)
        ball('pp_mgNose', mat('mouseNose', felt, '#e98a8a'), (0.122, 0, 0.042), 0.01, G)
        tube('pp_mgTail', [(-0.09, 0, 0.03), (-0.15, 0.03, 0.01), (-0.2, -0.02, 0.008), (-0.25, 0.01, 0.008)], 0.005, mat('tie', felt, '#e2574a', sheen=0.7), G)
    G.rotation_euler = (0, 0, math.radians(-20 if k != 'cat' else 200))
    return G


# rendered without a shadow on the snow: the sparrow (it perches up on things and flies; the game draws its shadow on the
# grass) and the nest (it hangs under the eaves)
def shadowless(name):
    return name.startswith(('sparrow', 'nest'))


# a little bigger than life next to Parker, as the paper ones were (the cat about his height, the squirrel about 3/5 of it,
# the sparrow about 1/3), so they read and are easy to tap
SIZE = {'cat': 1.15, 'squirrel': 1.25, 'sparrow': 2.0, 'nest': 2.0, 'mg': 2.0}


def catalog():
    """name -> (builder, box half-width, height, size)"""
    C = {}
    for p in ('sit', 'blink', 'swat', 'eat', 'walk0', 'walk1'): C['cat_' + p] = (lambda at, p=p: cat(at, p), 0.55, 1.0)
    for p in ('sit', 'nibble', 'hop0', 'hop1', 'loaf', 'curl', 'groom', 'stand', 'scold', 'dig'): C['squirrel_' + p] = (lambda at, p=p: squirrel(at, p), 0.55, 0.65)
    for f in range(4): C[f'sparrow{f}'] = (lambda at, f=f: sparrow(at, f), 0.3, 0.32)
    C['sparrow4'] = (lambda at: sparrow(at, 0, closed=True), 0.3, 0.32)          # standing, a blink
    for s in ('empty', 'in', 'sing', 'sleep', 'look'): C['nest_' + s] = (lambda at, s=s: nest(at, s), 0.3, 0.34)
    for k in ('sparrow', 'squirrel', 'cat'): C['mg_' + k] = (lambda at, k=k: movein_gift(at, k), 0.3, 0.25)
    out = {}
    for n, (b, h, t) in C.items():
        k = SIZE[n.split('_')[0].rstrip('0123456789')] * float(os.environ.get('VIS_ZOOM', 1)); out[n] = (b, h * k, t * k, k)
    return out
