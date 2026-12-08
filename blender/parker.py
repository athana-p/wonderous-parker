# Parker as a soft, velvety designer toy (the Q look the user picked from a reference): a white Shiba with a big round
# mochi-cheeked head, a flat little face (small glossy eyes, brow dots, big soft blush, a tiny nose, an ω mouth painted on),
# short stubby legs and a big curled tail. His harness is thin straps cut from his own body surface (band), so it hugs him.
# Built from soft blobs (metaballs baked to meshes), rigged with empties so poses are just transforms.
# Dog frame: +Y forward, +Z up, +X = his right side. Units: he stands about 1.05 tall to the ear tips.
import bpy, bmesh, math
from mathutils import Vector
from lib import *

C = dict(fur='#fffdfa', fur2='#fbf4ea', cream='#fbf1e3', muzzle='#ffffff', ear='#f2cfaa', earIn='#f6b6b0', nose='#6b4036', noseD='#3e2722',
         eye='#241712', line='#4e322b', tongue='#e98597', mouth='#5e2c2f', brow='#ecd0a8',
         hYellow='#e3ad3a', hGreen='#86a54b', hNavy='#2f3b62', hRed='#c45e4b', hKhaki='#cbbb8a', hBlue='#4f93bf', metal='#d9d4ca')


def mats(face_png=None):
    return dict(
        fur=vinyl('pk_skin', C['fur'], rough=0.88, sub=0.35, coat=0.0, sheen=1.0, fuzz=0.08), cream=vinyl('pk_cream', C['cream'], rough=0.88, sub=0.35, coat=0.0, sheen=1.0, fuzz=0.08),
        head=vinyl('pk_head', C['fur'], decal=(face_png,) + FACE_BOX if face_png else None),
        ear=vinyl('pk_ear', C['ear'], rough=0.88, coat=0, sheen=1.0, fuzz=0.08), earIn=vinyl('pk_earIn', C['earIn'], rough=0.85, sub=0.3, coat=0, sheen=0.8),
        nose=glossy('pk_nose', C['nose'], rough=0.3, coat=0.7, freckles=C['noseD']), eye=glossy('pk_eye', C['eye'], rough=0.1, coat=1.0),
        shine=glow('pk_shine', '#ffffff', 2.2),
        hYellow=vinyl('pk_hy', C['hYellow'], rough=0.65, sub=0.05, coat=0.05, sheen=0.5), hGreen=vinyl('pk_hg', C['hGreen'], rough=0.65, sub=0.05, coat=0.05, sheen=0.5), hNavy=vinyl('pk_hn', C['hNavy'], rough=0.65, sub=0.05, coat=0.05, sheen=0.5),
        hRed=vinyl('pk_hr', C['hRed'], rough=0.65, sub=0.05, coat=0.05, sheen=0.5), hKhaki=vinyl('pk_hk', C['hKhaki'], rough=0.65, sub=0.05, coat=0.05, sheen=0.5), hBlue=vinyl('pk_hb', C['hBlue'], rough=0.65, sub=0.05, coat=0.05, sheen=0.5),
        metal=plain('pk_metal', C['metal'], 0.3, 0.0, 1.0))


# the face picture covers this part of the head, seen from the front: (centre x, centre z, width, height) in head space
FACE_BOX = (0.0, -0.03, 0.64, 0.58)


def paint_face(path, face, mouth, eyes, nose):
    """brow dots, big soft blush, closed eyes, the ω mouth (and a little tongue), drawn flat and projected onto his face"""
    from PIL import Image, ImageDraw, ImageFilter
    N, S = 1024, 2; cx, cz, w, h = FACE_BOX
    P = lambda x, z: ((x - (cx - w / 2)) / w * N * S, (1 - (z - (cz - h / 2)) / h) * N * S)
    L = lambda d: d / w * N * S
    def ell(dr, x, z, rx, rz, fill):
        a, b = P(x - rx, z + rz), P(x + rx, z - rz); dr.ellipse([a[0], a[1], b[0], b[1]], fill=fill)
    def arc(dr, x, z, r, a0, a1, width, fill, rz=None):
        rz = rz or r; a, b = P(x - r, z + rz), P(x + r, z - rz); dr.arc([a[0], a[1], b[0], b[1]], a0, a1, fill=fill, width=max(1, int(L(width))))
    soft = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0)); sd = ImageDraw.Draw(soft)
    for (ex, ez) in eyes:                                   # big soft blush, out on the cheeks, a little below the eyes
        ell(sd, ex + (0.07 if ex > 0 else -0.07), ez - 0.085, 0.062, 0.052, (246, 150, 158, 175))
    soft = soft.filter(ImageFilter.GaussianBlur(L(0.01)))
    im = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0)); im.alpha_composite(soft); dr = ImageDraw.Draw(im)
    for (ex, ez) in eyes:                                   # brow dots (his are cream, like his ears)
        ell(dr, ex - (0.004 if ex > 0 else -0.004), ez + 0.1, 0.03, 0.022, (236, 206, 172, 255))
    ink = (66, 44, 38, 255); line = (139, 86, 76, 255)
    if face != 'open':                                      # closed eyes: happy ^ ^, squint > <, sleepy, or soft u u
        for (ex, ez) in eyes:
            if face == 'happy': arc(dr, ex, ez - 0.018, 0.034, 205, 335, 0.012, ink)
            elif face == 'squint':
                o = 0.028 if ex > 0 else -0.028
                dr.line([P(ex - o, ez + 0.022), P(ex + o * 0.9, ez), P(ex - o, ez - 0.022)], fill=ink, width=int(L(0.012)), joint='curve')
            elif face == 'sleepy':                           # heavy lids: a flat top line and a little dark below it
                ell(dr, ex, ez - 0.012, 0.03, 0.017, ink); dr.rectangle([P(ex - 0.04, ez + 0.02)[0], P(ex - 0.04, ez + 0.02)[1], P(ex + 0.04, ez - 0.006)[0], P(ex + 0.04, ez - 0.006)[1]], fill=(0, 0, 0, 0))
                dr.line([P(ex - 0.036, ez - 0.004), P(ex + 0.036, ez - 0.004)], fill=ink, width=int(L(0.011)))
            elif face == 'flat':                             # "-_-": frozen stiff in new clothes, a few gloomy lines on his brow
                dr.line([P(ex - 0.03, ez), P(ex + 0.03, ez)], fill=ink, width=int(L(0.011)))
                if ex > 0:
                    for k in (-1, 0, 1): dr.line([P(ex + 0.03 + k * 0.022, ez + 0.2 + (k == 0) * 0.01), P(ex + 0.03 + k * 0.022, ez + 0.14)], fill=(122, 138, 176, 255), width=int(L(0.008)))
            else: arc(dr, ex, ez + 0.012, 0.034, 25, 155, 0.011, ink)
    nx, nz = nose; top = nz - 0.024; mid = top - 0.018
    if mouth == 'yawn':                                     # a great big yawn: a tall dark oval, the tongue curled at the bottom
        ell(dr, 0, mid - 0.04, 0.034, 0.046, (122, 52, 62, 255)); ell(dr, 0, mid - 0.07, 0.024, 0.016, (243, 140, 158, 255))
    if mouth == 'open':                                     # the ω opens a little, the tongue peeks out
        pts = [P(-0.034, mid - 0.004), P(-0.02, mid - 0.034), P(0, mid - 0.042), P(0.02, mid - 0.034), P(0.034, mid - 0.004)]
        dr.polygon(pts, fill=(150, 70, 78, 255))
        ell(dr, 0, mid - 0.045, 0.022, 0.024, (243, 140, 158, 255))
        dr.line([P(0, mid - 0.03), P(0, mid - 0.058)], fill=(224, 112, 134, 255), width=int(L(0.004)))
    dr.line([P(0, top), P(0, mid)], fill=line, width=int(L(0.008)))
    for sgn in (-1, 1):
        arc(dr, sgn * 0.022, mid + 0.004, 0.022, 15, 165, 0.008, line, rz=0.018)
    im = im.resize((N, N), Image.LANCZOS); im.save(path)


def paint_paws(path):
    """two little toe lines on the front of each paw"""
    from PIL import Image, ImageDraw
    N = 256; im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); cx, cz, w, h = PAW_BOX
    P = lambda x, z: ((x - (cx - w / 2)) / w * N, (1 - (z - (cz - h / 2)) / h) * N)
    for x in (-0.022, 0.022): dr.line([P(x, -0.268), P(x, -0.245)], fill=(214, 160, 150, 255), width=6)
    im.save(path)


PAW_BOX = (0.0, -0.24, 0.2, 0.12)


def band(src, name, mat, parent, planes, keep=None, thick=0.007, lift=0.002):
    """a thin strap hugging src: the part of its surface between cutting planes [(point, normal pointing away)],
    optionally only faces where keep(centre, normal), given a little thickness outward"""
    me = src.data.copy(); bm = bmesh.new(); bm.from_mesh(me)
    for co, no in planes:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector(co), plane_no=Vector(no).normalized(), clear_outer=True)
    if keep:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median(), f.normal)], context='FACES')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * lift
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); me.materials.clear(); me.materials.append(mat)
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = thick; so.offset = 1.0; so.use_even_offset = True; so.use_rim = True
    bv = ob.modifiers.new('soft', 'BEVEL'); bv.width = thick * 0.45; bv.segments = 2; bv.limit_method = 'ANGLE'
    for p in me.polygons: p.use_smooth = True
    setp(ob, parent); return ob


def surf(ob, center, d, off):
    """the point on ob's surface in direction d from center (object-local), pushed out by off"""
    d = Vector(d).normalized(); o = Vector(center) + d * 3
    ok, loc, nor, _ = ob.ray_cast(o, -d)
    return (loc + nor * off) if ok else Vector(center) + d * 0.2


def ear_shape(w, h, depth, name, mat, parent):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); pts = []
    for i in range(7):                     # left side up to the tip, then down the right, a slightly curved base
        u = i / 6; pts.append((-w * (1 - u) ** 1.15, h * (1 - (1 - u) ** 1.6)))
    for i in range(1, 7):
        u = i / 6; pts.append((w * u ** 1.15, h * (1 - u ** 1.6)))
    pts += [(w * 0.4, -h * 0.06), (0, -h * 0.08), (-w * 0.4, -h * 0.06)]
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, -depth, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); me.materials.append(mat)
    s = ob.modifiers.new('subd', 'SUBSURF'); s.levels = s.render_levels = 3
    for p in me.polygons: p.use_smooth = True
    setp(ob, parent); return ob


def build(face='open', mouth='smile', hair=False, fur_k=1.0, tex_dir='/tmp'):
    M = mats(); P = {}
    paint_paws(f"{tex_dir}/pk_paws.png"); M['paw'] = vinyl('pk_paw', C['fur'], rough=0.88, sub=0.35, coat=0.0, sheen=1.0, fuzz=0.08, decal=(f"{tex_dir}/pk_paws.png",) + PAW_BOX)
    root = P['root'] = empty('pk_root')
    pivot = P['pivot'] = empty('pk_pivot', (0, -0.17, 0.30), root)
    # body, chest and haunches melt into one soft shape
    body = P['body'] = blob('pk_body', [('ell', (0, 0.18, 0.06), (0.2, 0.28, 0.2)), ('ell', (0, 0.36, 0.09), (0.16, 0.12, 0.17)),
                                        ('ell', (0.115, 0.03, -0.01), (0.1, 0.15, 0.125)), ('ell', (-0.115, 0.03, -0.01), (0.1, 0.15, 0.125))], M['fur'], parent=pivot)
    # tail: a fluffy curl over his back, a little to one side, cream on top
    tail = P['tail'] = empty('pk_tail', (0, -0.08, 0.2), pivot)
    R = 0.1; els = []
    for i in range(16):
        t = i / 15 * math.pi * 1.55; r = 0.085 + 0.02 * math.sin(i / 15 * math.pi) - 0.03 * (i / 15) ** 2
        els.append(('ball', (0.035 * t / math.pi, -R * math.sin(t), R - R * math.cos(t)), r))
    P['tailm'] = blob('pk_tailm', els, M['cream'], parent=tail)
    # legs: short soft posts, pivot at the top; their place is worked out per pose
    P['legs'] = {}
    for k, sx, front in (('fl', -1, 1), ('fr', 1, 1), ('hl', -1, 0), ('hr', 1, 0)):
        L = empty('pk_leg_' + k, (0, 0, 0), root)
        lm = blob('pk_legm_' + k, [('ball', (0, 0, -0.01), 0.078), ('ball', (0, 0.0, -0.1), 0.074), ('ball', (0, 0.0, -0.16), 0.074), ('ball', (0, 0.012, -0.214), 0.076)], None, parent=L)
        lm.data.materials.append(M['paw'])
        L['sx'] = sx; L['front'] = front; P['legs'][k] = L
    # head (pivots at the neck)
    neck = P['neck'] = empty('pk_neck', (0, 0.36, 0.2), pivot)
    head = P['head'] = empty('pk_head', (0, 0.08, 0.19), neck)
    hm = P['headm'] = blob('pk_headm', [('ell', (0, -0.01, 0.04), (0.325, 0.29, 0.29)), ('ell', (0.175, 0.06, -0.09), (0.165, 0.15, 0.14)), ('ell', (-0.175, 0.06, -0.09), (0.165, 0.15, 0.14)),
                                         ('ell', (0, 0.13, -0.09), (0.15, 0.13, 0.12))], None, parent=head)
    tipN = surf(hm, (0, 0.05, -0.06), (0, 1, 0.12), -0.012)              # a small nose low on the flat face
    prim('sphere', 'pk_nose', M['nose'], tuple(tipN), (0.042, 0.026, 0.028), (0.25, 0, 0), parent=head, segments=32, ring_count=20)
    eyes = []
    for sx in (-1, 1):
        ep = surf(hm, (0, 0, 0), (sx * 0.5, 0.86, 0.07), -0.012); eyes.append((ep.x, ep.z))
        if face == 'open':          # small glossy dark ovals, one catchlight each
            prim('sphere', 'pk_eye', M['eye'], tuple(ep), (0.044, 0.026, 0.06), (0.1, 0.0, sx * 0.5), parent=head, segments=40, ring_count=24)
            n = (ep - Vector((0, -0.05, 0))).normalized()
            prim('sphere', 'pk_shine', M['shine'], tuple(ep + n * 0.024 + Vector((0.012, 0, 0.022))), (0.013, 0.005, 0.015), (0.1, 0, sx * 0.5), parent=head, segments=16, ring_count=10)
    png = f"{tex_dir}/pk_face_{face}_{mouth}.png"; paint_face(png, face, mouth, eyes, (tipN.x, tipN.z))
    hm.data.materials.append(vinyl('pk_headskin', C['fur'], decal=(png,) + FACE_BOX))
    # ears: thick soft triangles, apricot outside, pink inside
    P['ears'] = []
    for sx in (-1, 1):
        e = empty('pk_ear', (sx * 0.175, -0.05, 0.215), head, (-0.06, sx * 0.3, 0))
        eo = ear_shape(0.155, 0.27, 0.08, 'pk_earo', M['ear'], e)
        ein = ear_shape(0.095, 0.18, 0.012, 'pk_eari', M['earIn'], e); ein.location = (0, 0.017, 0.03)
        P.setdefault('earms', []).append(eo)
        P['ears'].append(e)
    # harness: thin straps cut from his body surface — yellow (his right) + green neck loop, red / khaki girth,
    # navy strap along his back, light-blue strap down his chest, a little metal ring on the back
    na = Vector((0, 0.62, 0.78)).normalized(); nc = Vector((0, 0.36, 0.2)); hw = 0.022
    for side, mat in ((1, M['hYellow']), (-1, M['hGreen'])):
        band(body, 'pk_neck' + ('Y' if side > 0 else 'G'), mat, pivot, [(nc + na * hw, na), (nc - na * hw, -na), ((0, 0, 0), (-side, 0, 0))])
    gy, gw = 0.215, 0.026          # just behind his front legs (they start at y 0.26), well clear of the hind legs
    band(body, 'pk_girthR', M['hRed'], pivot, [((0, gy + gw, 0), (0, 1, 0)), ((0, gy - gw, 0), (0, -1, 0)), ((0, 0, 0.0), (0, 0, -1))])
    band(body, 'pk_girthK', M['hKhaki'], pivot, [((0, gy + gw, 0), (0, 1, 0)), ((0, gy - gw, 0), (0, -1, 0)), ((0, 0, 0.0), (0, 0, 1))], lift=0.001)
    band(body, 'pk_back', M['hNavy'], pivot, [((0.016, 0, 0), (1, 0, 0)), ((-0.016, 0, 0), (-1, 0, 0)), ((0, 0.33, 0), (0, 1, 0)), ((0, gy, 0), (0, -1, 0)), ((0, 0, 0.12), (0, 0, -1))], lift=0.003)
    band(body, 'pk_chest', M['hBlue'], pivot, [((0.017, 0, 0), (1, 0, 0)), ((-0.017, 0, 0), (-1, 0, 0)), ((0, gy, 0), (0, -1, 0))],
         keep=lambda c, n: (c.y > 0.3 and c.z < 0.2) or c.z < -0.06, lift=0.003)
    rp = surf(body, (0, gy, 0.06), (0, 0, 1), 0.012)
    prim('torus', 'pk_ring', M['metal'], tuple(rp), (1, 1, 1), (0, math.pi / 2, 0), parent=pivot, major_radius=0.022, minor_radius=0.005)
    # the coat: short dense fibres on the furry parts
    if hair:
        k = fur_k
        # peach fuzz only: a soft halo on the edges, the faces stay clean
        for ob, n, ln in ((body, 3000, 0.006), (hm, 3600, 0.005), (P['tailm'], 1400, 0.009)):
            fur(ob, int(n * k), ln, children=10, rough=0.002, radius=0.0005)
        for eo in P['earms']: fur(eo, int(400 * k), 0.004, children=8, rough=0.002, radius=0.0005)
        for L in P['legs'].values():
            fur(L.children[0], int(500 * k), 0.005, children=8, rough=0.002, radius=0.0005)
    P.update(sit=0, lie=0, walk=0, phase=0, wag=0, yaw=0, pitch=0, tilt=0, drop=0, hop=0, heading=0, x=0, y=0)
    return P


def pose(P, sit=0.0, lie=0.0, walk=0.0, phase=0.0, wag=0.0, yaw=0.0, pitch=0.0, tilt=0.0, drop=0.0, hop=0.0, heading=0.0, x=0.0, y=0.0, ears=0.0,
         bow=0.0, roll=0.0, legup=0.0, paw=0.0, hindback=0.0, lean=0.0, twist=0.0, splay=0.0, spread=0.0, rear=0.0, reach=0.0,
         scratch=0.0, pawL=0.0, loose=0.0, scratchR=0.0, forward=0.0):
    """the rig: the body tips up to sit and sinks to lie; legs follow shoulders and hips; the head stays level.
    bow: front down, rump up (play bow) · roll: turn over onto his back (radians) with legup: paws in the air ·
    paw: lift his right front paw · hindback: stretch his left hind leg out behind · lean: shift the body forward (+) or back (-) ·
    twist: turn the body about its length (a shake) · splay: legs out to the sides and back (flat on a hot day) ·
    spread: front paws apart (on his back, so the chest strap runs cleanly between them) ·
    rear: up on his hind legs (body upright, hind legs straight) with reach: front legs up and forward (paws on a wall) ·
    scratch: sitting, his left hind leg up by his ear (scratching) · pawL: lift his left front paw (digging, with paw) ·
    loose: lying on his side, legs out long and easy (not folded under him) ·
    forward: lying, his front legs out straight in front of him (his chin on his paws)"""
    s = math.sin(phase); bob = abs(math.cos(phase)) * 0.025 * walk
    a = 0.62 * sit - 0.42 * bow + 1.2 * rear; pz = 0.30 - 0.08 * sit - 0.145 * lie + bob + 0.03 * bow + 0.02 * rear; py = -0.17 + 0.05 * sit + lean - 0.06 * rear
    # turned over (roll about his length): lift him so the side / back of his body just rests on the ground
    zc, cr, sr = pz + 0.06, math.cos(roll), math.sin(roll)
    lift = (math.sqrt((0.21 * sr) ** 2 + (0.215 * cr) ** 2) - zc * cr) if roll else 0.0
    P['root'].location = (x, y, hop + max(0.0, lift)); P['root'].rotation_euler = (0, roll, heading)
    P['pivot'].location = (0, py, pz); P['pivot'].rotation_euler = (a, math.sin(phase) * 0.03 * walk + twist, 0)
    P['neck'].location = (0, 0.36 + drop * 0.25, 0.2 - drop); P['neck'].rotation_euler = (-a - pitch, tilt, yaw)
    P['tail'].rotation_euler = (0, math.sin(wag) * 0.45, 0)
    for e, sx in zip(P['ears'], (-1, 1)): e.rotation_euler = (-0.06 - ears, sx * 0.3, 0)
    c, sn, L0 = math.cos(a), math.sin(a), 0.274
    for k, L in P['legs'].items():
        sx, front = L['sx'], L['front']; lu, lf = -0.026, (0.34 if front else 0.0)
        z = pz + lu * c + lf * sn; yy = py + lf * c - lu * sn
        L.location = (sx * (0.1 if front else 0.115), yy, z)
        sw = (s if (sx > 0) == bool(front) else -s) * 0.6 * walk
        if front:
            fold = max(lie, bow * 0.9)
            fold *= (1 - loose) * (1 - forward)
            if forward and front: L.location = (sx * (0.1 + 0.05 * forward), yy + 0.3 * forward, z + 0.02 * forward)      # (paws out in front, under his chin)
            L.rotation_euler = (-sw + 1.45 * fold + legup * 1.1 + (paw if sx > 0 else pawL) + reach + 0.5 * loose - 1.5 * forward, sx * (0.9 * splay + 0.5 * spread), 0)
            L.scale = (1, 1, ((1 - fold) * max(0.6, min(1.6, z / L0)) + fold * 0.85 - 0.12 * legup) * (1 - rear) + rear * 1.05)
        else:
            m = max(sit, lie) * (1 - rear) * (1 - loose); back = (hindback if sx < 0 else 0) + 1.3 * splay - 0.35 * loose
            sc_ = scratch if sx < 0 else scratchR
            if sc_: L.location = (sx * (0.115 + 0.11 * sc_), yy + 0.16 * sc_, z + 0.24 * sc_)      # (cartoon-style: the scratching foot up by his cheek — his legs are far too short to reach)
            L.rotation_euler = (-sw + 1.25 * m * (1 - splay) - back + legup * 0.7 + 0.9 * sc_, sx * 0.35 * lie + sx * 0.5 * splay + sx * 1.1 * sc_, 0)
            L.scale = (1, 1, (1 - m) * max(0.6, min(1.4, z / L0)) + m * 0.8 - 0.1 * legup - 0.15 * sc_)
    bpy.context.view_layer.update()
