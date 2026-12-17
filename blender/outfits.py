# Parker's twelve outfits in 3D (the paper ones are in js/outfits.js): each garment is cut from his own body surface
# (parker.band) and thickened, so it follows every pose; hats, flowers and masks ride on his head.
#   dress(P, fit, tex_dir) puts outfit `fit` on a built Parker (parker.build) and returns the new objects.
#   The harness stays on top of the clothes, as on a real dog: its straps over the garment are lifted clear of it.
# Patterns are painted (PIL) on a sheet wrapped round his body: u goes round it (0.5 = along his back, 0.75 = his right
# side, the one facing the camera), v runs from his rump (0) to his chest (1).
import bpy, math, os
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
import lib
from lib import *
from parker import surf
import bmesh


def band(src, name, mat, parent, planes, keep=None, thick=0.007, lift=0.002):
    """like parker.band (a piece of src's surface between cutting planes, thickened outward), but the slivers the cuts
    leave are merged away first, so nothing spikes out of the edges"""
    me = src.data.copy(); bm = bmesh.new(); bm.from_mesh(me)
    for co, no in planes:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector(co), plane_no=Vector(no).normalized(), clear_outer=True)
    if keep:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median(), f.normal)], context='FACES')
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0025)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=0.0015)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * lift
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); link(ob); me.materials.clear(); me.materials.append(mat)
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = thick; so.offset = 1.0; so.use_even_offset = True; so.use_rim = True
    for p in me.polygons: p.use_smooth = True
    setp(ob, parent); return ob

NC = Vector((0, 0.36, 0.2)); NA = Vector((0, 0.62, 0.78)).normalized()       # his neck (the harness neck loop goes round here)
Y0, Y1 = -0.16, 0.5                       # the sheet's length along his body
TW, TH = 1024, 512
LIFT, THICK = 0.004, 0.012                # a garment over his coat; the harness goes over that
UP = LIFT + THICK + 0.002


# ---------- painting ----------
def sheet(path, base, paint=None, w=TW, h=TH):
    im = Image.new('RGBA', (w, h), base); d = ImageDraw.Draw(im)
    if paint: paint(d, w, h)
    im.save(path); return path
def uv(u, v, w=TW, h=TH): return (u * w, (1 - v) * h)
def vrow(y): return (y - Y0) / (Y1 - Y0)      # a place along his body -> v


def cloth(name, col='#ffffff', png=None, proj='body', rough=0.86, sheen=0.6, bump=0.22, scale=220.0, quilt=0.0):
    """woven / felted cloth: a fine fuzzy bump, sheen on the edges; png wraps round the body ('body') or a leg ('leg')"""
    m, nt, b = lib._mat(name)
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.5
    b.inputs['Subsurface Weight'].default_value = 0.08; b.inputs['Subsurface Scale'].default_value = 0.03
    tc = nt.nodes.new('ShaderNodeTexCoord'); co = tc.outputs['Object']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8
    nt.links.new(co, n.inputs['Vector']); h = n.outputs['Fac']
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0])
    if quilt:                                  # quilted: soft puffy rows round the body
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = quilt
        wv.wave_profile = 'SIN'; nt.links.new(co, wv.inputs['Vector'])
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; nt.links.new(wv.outputs['Fac'], mx.inputs[0]); mx.inputs[1].default_value = 3.0
        nt.links.new(h, mx.inputs[2]); h = mx.outputs[0]
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.003
    nt.links.new(h, bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if png:
        def math_(op, a, b_=None, v=None):
            q = nt.nodes.new('ShaderNodeMath'); q.operation = op
            nt.links.new(a, q.inputs[0]) if not isinstance(a, float) else None
            if isinstance(a, float): q.inputs[0].default_value = a
            if b_ is not None: nt.links.new(b_, q.inputs[1])
            if v is not None: q.inputs[1].default_value = v
            return q
        if proj == 'body':
            at = math_('ARCTAN2', sp.outputs['X'], sp.outputs['Z'])
            u = math_('MULTIPLY_ADD', at.outputs[0], v=1 / (2 * math.pi)); u.inputs[2].default_value = 0.5
            vv = math_('MULTIPLY_ADD', sp.outputs['Y'], v=1 / (Y1 - Y0)); vv.inputs[2].default_value = -Y0 / (Y1 - Y0)
        else:                                  # round a leg (its own space: z down the leg from 0 at the top)
            at = math_('ARCTAN2', sp.outputs['X'], sp.outputs['Y'])
            u = math_('MULTIPLY_ADD', at.outputs[0], v=1 / (2 * math.pi)); u.inputs[2].default_value = 0.5
            vv = math_('MULTIPLY_ADD', sp.outputs['Z'], v=1 / 0.14); vv.inputs[2].default_value = 1.0
        cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(u.outputs[0], cb.inputs['X']); nt.links.new(vv.outputs[0], cb.inputs['Y'])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(png, check_existing=False); im.extension = 'EXTEND'
        im.interpolation = 'Cubic'; nt.links.new(cb.outputs[0], im.inputs['Vector']); nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    return m


def striped(name, c1, c2, scale=26.0, axis='Z'):
    """cloth in bands of two colours (horizontal stripes in the object's own space)"""
    m, nt, b = lib._mat(name)
    b.inputs['Roughness'].default_value = 0.7; b.inputs['Sheen Weight'].default_value = 0.6; b.inputs['Coat Weight'].default_value = 0.15
    co = lib._objcoords(nt); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = axis; wv.inputs['Scale'].default_value = scale
    nt.links.new(co, wv.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[0].color = lin(c1); r.color_ramp.elements[1].position = 0.55; r.color_ramp.elements[1].color = lin(c2)
    nt.links.new(wv.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 220.0; nt.links.new(co, n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.2; bp.inputs['Distance'].default_value = 0.003
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


# ---------- the pieces ----------
def body_of(P): return bpy.data.objects['pk_body']
def coat(P, name, mat, hem=0.03, cape=False, neck=0.035):
    """the garment on his body: from just below the harness neck loop back to `hem` along his body; a cape leaves his belly bare"""
    planes = [(NC - NA * neck, NA), ((0, hem, 0), (0, -1, 0))]
    keep = (lambda c, n: n.z > -0.35 or c.y > 0.3) if cape else None
    return band(body_of(P), name, mat, P['pivot'], planes, keep=keep, thick=THICK, lift=LIFT)
def collar(P, name, mat, w=0.035, neck=0.035, lift=UP - 0.004, thick=0.01):
    """a band along the garment's neck edge (a happi's collar, a hanten's wide black one)"""
    return band(body_of(P), name, mat, P['pivot'], [(NC - NA * neck, NA), (NC - NA * (neck + w), -NA)], thick=thick, lift=lift)
def hemband(P, name, mat, hem=0.03, w=0.03, cape=False):
    keep = (lambda c, n: n.z > -0.35) if cape else None
    return band(body_of(P), name, mat, P['pivot'], [((0, hem + w, 0), (0, 1, 0)), ((0, hem, 0), (0, -1, 0))], keep=keep, thick=0.01, lift=UP - 0.004)
def sleeves(P, mat, trim=None, length=0.115):
    out = []
    for k in ('fl', 'fr'):
        L = P['legs'][k]; lm = L.children[0]
        s = band(lm, 'pk_fit_sleeve', mat, L, [((0, 0, -length), (0, 0, -1)), ((0, 0, 0.02), (0, 0, 1))], thick=THICK, lift=LIFT); out.append(s)
        if trim: out.append(band(lm, 'pk_fit_cuff', trim, L, [((0, 0, -length), (0, 0, -1)), ((0, 0, -length + 0.022), (0, 0, 1))], thick=0.009, lift=UP - 0.004))
    return out
def around(src, c, axis, n, off, droop=0.0, start=0.0):
    """points round src's surface in a ring about `axis` through c (sagging `droop` at the bottom)"""
    axis = Vector(axis).normalized(); a = axis.cross(Vector((1, 0, 0))).normalized(); b = axis.cross(a)
    pts = []
    for i in range(n):
        t = start + i / n * 2 * math.pi; d = a * math.cos(t) + b * math.sin(t)
        p = surf(src, Vector(c), d, off); sag = max(0.0, -d.z) ** 2 * droop
        pts.append(p + axis * sag)
    return pts
def head_pt(P, d, off=0.0, c=(0, 0, 0.04)): return surf(P['headm'], c, d, off)
def lift_harness(P):
    """the harness over the clothes: its straps on his body are cut again, further out (the neck loop above the garment stays)"""
    body = body_of(P); pivot = P['pivot']; gy, gw = 0.215, 0.026
    spec = {'pk_girthR': ([((0, gy + gw, 0), (0, 1, 0)), ((0, gy - gw, 0), (0, -1, 0)), ((0, 0, 0.0), (0, 0, -1))], None, 0.002),
            'pk_girthK': ([((0, gy + gw, 0), (0, 1, 0)), ((0, gy - gw, 0), (0, -1, 0)), ((0, 0, 0.0), (0, 0, 1))], None, 0.001),
            'pk_back': ([((0.016, 0, 0), (1, 0, 0)), ((-0.016, 0, 0), (-1, 0, 0)), ((0, 0.33, 0), (0, 1, 0)), ((0, gy, 0), (0, -1, 0)), ((0, 0, 0.12), (0, 0, -1))], None, 0.003),
            'pk_chest': ([((0.017, 0, 0), (1, 0, 0)), ((-0.017, 0, 0), (-1, 0, 0)), ((0, gy, 0), (0, -1, 0))], lambda c, n: (c.y > 0.3 and c.z < 0.2) or c.z < -0.06, 0.003)}
    for name, (planes, keep, lift) in spec.items():
        ob = bpy.data.objects.get(name)
        if not ob: continue
        mat = ob.data.materials[0]; bpy.data.objects.remove(ob, do_unlink=True)
        band(body, name, mat, pivot, planes, keep=keep, thick=0.007, lift=lift + UP)
    ring = bpy.data.objects.get('pk_ring')
    if ring: ring.location += Vector((0, 0, UP))


# ---------- the twelve ----------
INK = '#2a2228'
def happi(P, T):          # 1. Kyoto festival: an indigo happi coat, white collar band, white waves at the hem, a crest on the back; a fox mask
    def paint(d, w, h):
        y = uv(0, vrow(0.07))[1]
        for x in range(-20, w + 20, 34):
            for dy, dx in ((0, 0), (12, 17)): d.arc((x + dx - 17, y - 17 + dy, x + dx + 17, y + 17 + dy), 180, 360, fill='#f6f0e4', width=5)
        d.rectangle((0, y + 14, w, h), fill='#f6f0e4')
        cx, cy = uv(0.5, vrow(0.17))
        d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill='#f6f0e4'); d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill='#d9383a'); d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill='#f6f0e4')
    m = cloth('fit_happi', png=sheet(f'{T}/fit_happi.png', '#2f4a8a', paint))
    out = [coat(P, 'pk_fit_coat', m), collar(P, 'pk_fit_collar', felt('fit_happiCol', '#f6f0e4', sheen=0.6, bump=0.15))]
    out += sleeves(P, cloth('fit_happiSl', '#2f4a8a'), felt('fit_happiCuff', '#f6f0e4', sheen=0.6, bump=0.15))
    out += fox_mask(P, T)
    return out
def fox_mask(P, T):
    H = P['head']; c = head_pt(P, (0.85, 0.3, 0.6), 0.03)
    G = empty('pk_fit_fox', tuple(c), H, (0.25, -0.35, -math.pi / 2 + 0.55)); G.scale = (2.0, 2.0, 2.0)
    def paint(d, w, h):
        for sx in (-1, 1):
            d.polygon([(w / 2 + sx * 70, 150), (w / 2 + sx * 80, 60), (w / 2 + sx * 36, 140)], fill='#d9383a')       # inner ears
            d.line([(w / 2 + sx * 20, 210), (w / 2 + sx * 62, 196)], fill=INK, width=9)                                   # narrow eyes
            d.polygon([(w / 2 + sx * 20, 232), (w / 2 + sx * 66, 214), (w / 2 + sx * 60, 236)], fill='#d9383a')          # red flicks under them
        d.ellipse((w / 2 - 12, 300, w / 2 + 12, 318), fill=INK)
        d.ellipse((w / 2 - 9, 150, w / 2 + 9, 190), fill='#d9383a')
    png = sheet(f'{T}/fit_fox.png', (0, 0, 0, 0), paint, 256, 384)
    mm = vinyl('fit_foxSkin', '#fbf8f2', rough=0.35, coat=0.5, decal=(png, 0, 0.0, 0.17, 0.255))
    face = blob('pk_fit_foxm', [('ell', (0, 0, -0.01), (0.06, 0.035, 0.07)), ('ell', (0, 0.025, -0.06), (0.028, 0.03, 0.035)),
                                ('ell', (-0.045, 0, 0.06), (0.018, 0.015, 0.04), (0, -0.4, 0)), ('ell', (0.045, 0, 0.06), (0.018, 0.015, 0.04), (0, 0.4, 0))], mm, parent=G)
    cord = tube('pk_fit_foxcord', [(0.06, -0.01, 0.0), (0.09, -0.05, 0.0), (0.1, -0.1, -0.02)], 0.004, felt('fit_cord', '#d9383a', bump=0.1), G)
    return [G, face, cord]

def thai(P, T):           # 2. Thailand: a golden silk waistcoat with a deep-red border and a diamond weave; a jasmine garland; a frangipani
    def paint(d, w, h):
        for k in range(-30, 60):
            d.line([(k * 22, 0), (k * 22 + h, h)], fill='#c48a2c', width=2); d.line([(k * 22, 0), (k * 22 - h, h)], fill='#c48a2c', width=2)
        y = uv(0, vrow(0.07))[1]; d.rectangle((0, y - 6, w, h), fill='#b8282a'); d.rectangle((0, y - 10, w, y - 6), fill='#f5c04a')
        for u0 in (0.03, 0.97):                # the open front, bordered in red and gold
            x = u0 * w; d.rectangle((x - 22, 0, x + 22, h), fill='#b8282a'); d.rectangle((x - 26, 0, x - 22, h), fill='#f5c04a'); d.rectangle((x + 22, 0, x + 26, h), fill='#f5c04a')
    m = cloth('fit_thai', png=sheet(f'{T}/fit_thai.png', '#e8b84a', paint), rough=0.5, sheen=0.9)
    out = [coat(P, 'pk_fit_coat', m)]
    out += garland(P, '#fbf8f2', ['#e0402e', '#f59a24', '#f59a24'])
    out += flower(P, 'pk_fit_plumeria', (0.85, 0.05, 0.62), ['#fbf6ea'] * 5, '#f7c948', 0.05)
    return out
def garland(P, bead, pend):
    body = body_of(P); mb = felt('fit_bead', bead, sheen=0.5, bump=0.1); out = []
    for i, p in enumerate(around(body, NC - NA * 0.07, NA, 26, 0.03, droop=0.16)):
        out.append(prim('sphere', 'pk_fit_bead', mb if i % 3 else felt('fit_leaf', '#8ac07a', bump=0.1), tuple(p), (0.024,) * 3, parent=P['pivot'], segments=12, ring_count=8))
    low = around(body, NC - NA * 0.07, NA, 26, 0.04, droop=0.16)
    bot = min(low, key=lambda p: p.z + 0.5 * p.y * 0)                # the lowest bead: the flowers hang there
    for j, col in enumerate(pend):
        out.append(prim('sphere', 'pk_fit_pend', felt(f'fit_pend{j}', col, bump=0.3, scale=400), tuple(bot + Vector((0, 0.02, -0.03 - j * 0.04))), (0.024,) * 3, parent=P['pivot'], segments=16, ring_count=10))
    return out
def flower(P, name, d, petals, mid, r, c=(0, 0, 0.04)):
    H = P['head']; at = head_pt(P, d, 0.005, c); n = (at - Vector(c)).normalized()
    G = empty(name, tuple(at), H); G.rotation_euler = n.to_track_quat('Z', 'Y').to_euler(); out = [G]
    for i, col in enumerate(petals):
        a = i / len(petals) * 2 * math.pi
        out.append(prim('sphere', name + 'P', felt(f'{name}{i}', col, sheen=0.7, bump=0.1), (math.cos(a) * r * 0.9, math.sin(a) * r * 0.9, 0.004), (r * 0.75, r * 0.45, r * 0.18), (0, 0, a), G, segments=16, ring_count=8))
    out.append(prim('sphere', name + 'C', felt(name + 'mid', mid, bump=0.2), (0, 0, 0.012), (r * 0.35,) * 3, parent=G, segments=12, ring_count=8))
    return out

def breton(P, T):         # 3. Paris: a navy-and-white striped Breton top, a red neckerchief, the red beret
    def paint(d, w, h):
        for k in range(0, h, 40): d.rectangle((0, k, w, k + 17), fill='#2f3f78')
    m = cloth('fit_breton', png=sheet(f'{T}/fit_breton.png', '#fbf8f2', paint))
    def legp(d, w, h):
        for k in range(0, h, 40): d.rectangle((0, k, w, k + 17), fill='#2f3f78')
    out = [coat(P, 'pk_fit_coat', m)] + sleeves(P, cloth('fit_bretonSl', png=sheet(f'{T}/fit_bretonL.png', '#fbf8f2', legp), proj='leg'), felt('fit_navy', '#2f3f78', bump=0.1))
    red = felt('fit_red', '#d9383a', sheen=0.7, bump=0.15)
    out.append(band(body_of(P), 'pk_fit_scarf', red, P['pivot'], [(NC + NA * 0.03, NA), (NC - NA * 0.045, -NA)], thick=0.012, lift=UP))
    tip = surf(body_of(P), NC - NA * 0.04, (0, 0.6, -0.8), UP + 0.01)
    out.append(blob('pk_fit_scarfTip', [('ell', tuple(tip + Vector((0, 0.01, -0.03))), (0.05, 0.016, 0.045), (0.5, 0, 0)), ('ball', tuple(tip + Vector((0, 0.012, 0.005))), 0.022)], red, parent=P['pivot']))
    out += beret(P, '#c8282c')
    return out
def beret(P, col):
    H = P['head']; top = head_pt(P, (0.25, -0.1, 1), -0.03)
    G = empty('pk_fit_beret', tuple(top), H, (0.1, 0.32, 0)); m = felt('fit_beret', col, sheen=0.8, bump=0.25, scale=300)
    return [G, blob('pk_fit_beretm', [('ell', (0, 0, 0.0), (0.2, 0.19, 0.055)), ('ell', (0.02, 0, 0.03), (0.16, 0.15, 0.05))], m, parent=G),
            prim('cyl', 'pk_fit_stalk', m, (0.03, 0, 0.085), (0.012, 0.012, 0.022), parent=G, vertices=12)]

def sweater(P, T):        # 4. Switzerland: a red knitted jumper with a white Nordic band of little snowflakes; a red bobble hat
    def flake(d, x, y, r, col):
        for a in range(0, 180, 60):
            t = math.radians(a); d.line([(x - r * math.cos(t), y - r * math.sin(t)), (x + r * math.cos(t), y + r * math.sin(t))], fill=col, width=4)
    def paint(d, w, h):
        y0, y1 = uv(0, vrow(0.3))[1], uv(0, vrow(0.2))[1]
        d.rectangle((0, y0, w, y1), fill='#fbf6ec')
        for x in range(20, w, 52): flake(d, x, (y0 + y1) / 2, 15, '#c8322e')
        for yy in (y0 - 8, y1 + 8):
            for x in range(0, w, 16): d.polygon([(x, yy), (x + 8, yy - 7 if yy < y0 else yy + 7), (x + 16, yy)], fill='#fbf6ec')
        d.rectangle((0, uv(0, vrow(0.06))[1], w, h), fill='#a82420')      # ribbed hem
        for x in range(0, w, 10): d.line([(x, uv(0, vrow(0.06))[1]), (x, h)], fill='#8e1c1a', width=3)
    m = cloth('fit_sweater', png=sheet(f'{T}/fit_sweater.png', '#c8322e', paint), bump=0.4, scale=320)
    out = [coat(P, 'pk_fit_coat', m)] + sleeves(P, cloth('fit_sweaterSl', '#c8322e', bump=0.4, scale=320), felt('fit_rib', '#a82420', bump=0.3))
    out.append(collar(P, 'pk_fit_rib', felt('fit_rib2', '#a82420', bump=0.3), w=0.03))
    out += knit_hat(P, T, '#c8322e', '#fbf6ec', bobble=True)
    return out
def knit_hat(P, T, col, band_col, bobble=False, fold=True):
    H = P['head']; top = head_pt(P, (0, -0.15, 1), -0.07)
    G = empty('pk_fit_hat', tuple(top), H, (-0.15, 0, 0)); m = cloth('fit_knit', col, bump=0.6, scale=90)
    out = [G, blob('pk_fit_hatm', [('ell', (0, 0, 0.03), (0.19, 0.17, 0.12)), ('ell', (0, 0, 0.1), (0.13, 0.12, 0.08))], m, parent=G)]
    if fold: out.append(prim('torus', 'pk_fit_fold', cloth('fit_fold', band_col, bump=0.6, scale=90), (0, 0, -0.005), (1.0, 0.92, 1.4), parent=G, major_radius=0.185, minor_radius=0.03, major_segments=48, minor_segments=16))
    if bobble: out.append(prim('sphere', 'pk_fit_bobble', felt('fit_bob', band_col, bump=0.7, scale=260), (0, 0, 0.2), (0.06,) * 3, parent=G, segments=24, ring_count=16))
    return out

def pharaoh(P, T):        # 5. Egypt: a broad collar of gold and turquoise beads, a gold-and-blue striped nemes headcloth with a little cobra
    body = body_of(P); out = []
    for i, (col, off, dn) in enumerate((('#f2c14e', 0.0, 0.0), ('#2bb3b1', 0.006, 0.035), ('#f2c14e', 0.012, 0.07), ('#2f4a8a', 0.016, 0.1), ('#f2c14e', 0.02, 0.125))):
        out.append(band(body, f'pk_fit_usekh{i}', glossy(f'fit_us{i}', col, rough=0.35, coat=0.4) if col == '#f2c14e' else felt(f'fit_us{i}', col, bump=0.1), P['pivot'],
                        [(NC - NA * (0.02 + dn), NA), (NC - NA * (0.055 + dn), -NA)], keep=lambda c, n: n.z > -0.6, thick=0.008, lift=LIFT + off))
    # the nemes: a striped cloth over his head (ears tucked in) that flares out into wide wings past his cheeks, two
    # lappets hanging down in front of his shoulders, a tail at the back; a gold band across his brow, a little cobra
    H = P['head']; nm = striped('fit_nemes', '#f2c14e', '#2f4a8a', 5.5)
    hood = blob('pk_fit_nemes', [('ell', (0, -0.04, 0.07), (0.335, 0.3, 0.29)),
                                 ('ell', (0.3, -0.07, -0.13), (0.07, 0.17, 0.25), (0, -0.4, 0)), ('ell', (-0.3, -0.07, -0.13), (0.07, 0.17, 0.25), (0, 0.4, 0)),
                                 ('ell', (0, -0.27, -0.12), (0.12, 0.07, 0.2))], nm, parent=H)
    laps = [blob('pk_fit_lappet', [('ell', (sx * 0.2, 0.08, -0.33), (0.055, 0.03, 0.13), (0.25, sx * 0.25, 0))], nm, parent=H) for sx in (-1, 1)]
    # (his ears poke out through it, as in the paper one: his plain frames have them, so they stay)
    band_ = prim('torus', 'pk_fit_nemesB', glossy('fit_gold', '#f2c14e', rough=0.3, coat=0.5), (0, -0.02, 0.1), (1.04, 0.97, 0.55), (0.3, 0, 0), H, major_radius=0.32, minor_radius=0.016, major_segments=64, minor_segments=12)
    cob = head_pt(P, (0, 0.55, 0.85), 0.03)
    cobra = tube('pk_fit_cobra', [tuple(cob + Vector((0, -0.02, -0.03))), tuple(cob + Vector((0, 0.01, 0.0))), tuple(cob + Vector((0, 0.015, 0.04)))], 0.012, glossy('fit_gold2', '#f2c14e', rough=0.3, coat=0.5), H)
    return out + [hood, band_, cobra] + laps

def penguin(P, T):        # 6. Antarctica: a penguin cape — black on his back, white on his chest; a black hood with eyes and an orange beak
    def paint(d, w, h):
        d.rectangle((0, 0, w, h), fill='#2a2a36')
        d.ellipse((w * 0.62, -h * 0.2, w * 1.38, h * 1.6), fill='#fbf8f2'); d.ellipse((-w * 0.38, -h * 0.2, w * 0.38, h * 1.6), fill='#fbf8f2')
    m = cloth('fit_penguin', png=sheet(f'{T}/fit_penguin.png', '#2a2a36', paint), sheen=0.8)
    out = [coat(P, 'pk_fit_coat', m)] + sleeves(P, cloth('fit_pengSl', '#2a2a36', sheen=0.8))
    H = P['head']; top = head_pt(P, (0, -0.25, 1), -0.09)
    G = empty('pk_fit_hood', tuple(top), H, (-0.25, 0, 0)); bm = cloth('fit_hood', '#2a2a36', sheen=0.8)
    out += [G, blob('pk_fit_hoodm', [('ell', (0, 0, 0.04), (0.27, 0.24, 0.15))], bm, parent=G)]
    for sx in (-1, 1):
        out.append(prim('sphere', 'pk_fit_pEye', felt('fit_pEyeW', '#fbf8f2', bump=0.1), (sx * 0.08, 0.2, 0.09), (0.035, 0.012, 0.035), parent=G, segments=16, ring_count=10))
        out.append(prim('sphere', 'pk_fit_pPup', glossy('fit_pPup', INK), (sx * 0.08, 0.212, 0.09), (0.016, 0.006, 0.016), parent=G, segments=12, ring_count=8))
    out.append(prim('cone', 'pk_fit_beak', felt('fit_beak', '#f59a24', bump=0.1), (0, 0.25, 0.02), (0.05, 0.035, 0.07), (-math.pi / 2 + 0.3, 0, 0), G, vertices=16, depth=1.0, radius1=1, radius2=0))
    return out

def flower_vest(P, T):    # 7. Taiwan: a red "big-flower" cotton waistcoat with peonies; a woven bamboo hat
    def peony(d, x, y, r):
        for a in range(0, 360, 60):
            t = math.radians(a); d.ellipse((x + math.cos(t) * r * 0.6 - r * 0.55, y + math.sin(t) * r * 0.6 - r * 0.55, x + math.cos(t) * r * 0.6 + r * 0.55, y + math.sin(t) * r * 0.6 + r * 0.55), fill='#f7a8c4')
        d.ellipse((x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45), fill='#e2507e'); d.ellipse((x - r * 0.15, y - r * 0.15, x + r * 0.15, y + r * 0.15), fill='#f7d34a')
    def paint(d, w, h):
        import random; R = random.Random(7)
        for _ in range(26):
            x, y = R.random() * w, R.random() * h
            for s in (-1, 1): d.ellipse((x + s * 34 - 16, y + 18 - 8, x + s * 34 + 16, y + 18 + 8), fill='#3f8f4a')
            peony(d, x, y, 30)
    m = cloth('fit_flower', png=sheet(f'{T}/fit_flower.png', '#d9383a', paint))
    out = [coat(P, 'pk_fit_coat', m), collar(P, 'pk_fit_collar', felt('fit_flCol', '#8a1e22', bump=0.15), w=0.025)]
    H = P['head']; top = head_pt(P, (0, -0.1, 1), 0.0)
    G = empty('pk_fit_bamboo', tuple(top + Vector((0, 0, -0.07))), H, (-0.1, 0, 0))
    straw = felt('fit_straw', '#d8b46a', col2='#c49a4c', bump=0.6, scale=120)
    out += [G, prim('cone', 'pk_fit_bambooC', straw, (0, 0, 0.04), (1, 1, 1), parent=G, vertices=48, depth=0.17, radius1=0.42, radius2=0.0, bevel=0.01),
            prim('sphere', 'pk_fit_bambooT', straw, (0, 0, 0.13), (0.02,) * 3, parent=G, segments=12, ring_count=8)]
    out[-2].modifiers.new('solid', 'SOLIDIFY').thickness = 0.01
    return out

def hanten(P, T):         # 8. Japan, winter: a quilted hanten — navy with fine white stripes, a wide black collar; a mustard knitted beanie
    def paint(d, w, h):
        for x in range(0, w, 18): d.line([(x, 0), (x, h)], fill='#d8dde8', width=2)
    m = cloth('fit_hanten', png=sheet(f'{T}/fit_hanten.png', '#2a3a62', paint), quilt=18.0, bump=0.35)
    out = [coat(P, 'pk_fit_coat', m, hem=0.0), collar(P, 'pk_fit_collar', cloth('fit_hantenCol', '#1e1e26', quilt=0.0), w=0.055, thick=0.016)]
    out += sleeves(P, cloth('fit_hantenSl', '#2a3a62', quilt=0.0), cloth('fit_hantenCuff', '#1e1e26'))
    out += knit_hat(P, T, '#d8a42c', '#c8922a', bobble=False)
    return out

def songkran(P, T):       # 9. Thailand, Songkran: a sky-blue shirt with pink hibiscus, and little sunglasses
    def hib(d, x, y, r):
        for a in range(0, 360, 72):
            t = math.radians(a); d.ellipse((x + math.cos(t) * r * 0.55 - r * 0.5, y + math.sin(t) * r * 0.55 - r * 0.5, x + math.cos(t) * r * 0.55 + r * 0.5, y + math.sin(t) * r * 0.55 + r * 0.5), fill='#f46aa0')
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill='#c8205a')
    def paint(d, w, h):
        import random; R = random.Random(3)
        for _ in range(30):
            x, y = R.random() * w, R.random() * h; d.ellipse((x + 18, y - 8, x + 46, y + 6), fill='#5fbf6a'); hib(d, x, y, 24)
    m = cloth('fit_songkran', png=sheet(f'{T}/fit_songkran.png', '#3fa0e0', paint))
    out = [coat(P, 'pk_fit_coat', m)] + sleeves(P, cloth('fit_sgSl', '#3fa0e0'), felt('fit_sgCuff', '#1f6fae', bump=0.1))
    out.append(collar(P, 'pk_fit_collar', felt('fit_sgCol', '#1f6fae', bump=0.1), w=0.025))
    H = P['head']; lens = glossy('fit_lens', '#1a1a22', rough=0.12, coat=1.0); frame = glossy('fit_frame', '#1a1a22', rough=0.3)
    eyes = [surf(P['headm'], (0, 0, 0), (sx * 0.5, 0.86, 0.07), -0.012) for sx in (-1, 1)]      # where parker.py puts the eyes (closed-eye faces have no eye objects)
    for p in eyes:
        n = (p - Vector((0, -0.05, 0))).normalized()
        out.append(prim('cyl', 'pk_fit_lens', lens, tuple(p + n * 0.03), (0.06, 0.06, 0.008), n.to_track_quat('Z', 'Y').to_euler(), H, vertices=32, bevel=0.004))
    if len(eyes) == 2:
        a, b = eyes; m_ = (a + b) / 2 + Vector((0, 0.06, 0.02))
        out.append(tube('pk_fit_bridge', [tuple(a + (m_ - a) * 0.4 + Vector((0, 0.03, 0.01))), tuple(m_), tuple(b + (m_ - b) * 0.4 + Vector((0, 0.03, 0.01)))], 0.006, frame, H))
        for p in (a, b):
            sx = 1 if p.x > 0 else -1
            out.append(tube('pk_fit_arm', [tuple(p + Vector((sx * 0.06, 0.02, 0.01))), tuple(surf(P['headm'], (0, 0, 0.04), (sx, -0.2, 0.1), 0.006))], 0.005, frame, H))
    return out

def raincoat(P, T):       # 10. New Zealand: a yellow rain jacket with toggles; a yellow sou'wester (the brim longer at the back)
    m = vinyl('fit_rain', '#f4c430', rough=0.3, coat=0.4, sub=0.05)
    out = [coat(P, 'pk_fit_coat', m, hem=0.0)] + sleeves(P, vinyl('fit_rainSl', '#f4c430', rough=0.3, coat=0.4, sub=0.05), vinyl('fit_rainCuff', '#d8a420', rough=0.35))
    out.append(collar(P, 'pk_fit_collar', vinyl('fit_rainCol', '#d8a420', rough=0.35), w=0.03))
    tog = felt('fit_toggle', '#7a5232', bump=0.1); body = body_of(P)
    for i, t in enumerate((0.27, 0.33)):          # two toggles down the front of his chest
        p = surf(body, (0, t, 0.05), (0, 0.55, -0.4), UP + 0.006)
        out.append(prim('cyl', 'pk_fit_toggle', tog, tuple(p), (0.009, 0.009, 0.03), (0, math.pi / 2, 0), P['pivot'], vertices=12))
    H = P['head']; top = head_pt(P, (0, -0.1, 1), -0.04)
    G = empty('pk_fit_sou', tuple(top), H, (-0.1, 0, 0)); sm = vinyl('fit_sou', '#f4c430', rough=0.3, coat=0.4, sub=0.05)
    brim = blob('pk_fit_souB', [('ell', (0, -0.04, -0.01), (0.33, 0.37, 0.02)), ('ell', (0, -0.13, -0.03), (0.28, 0.25, 0.02))], sm, parent=G)
    crown = blob('pk_fit_souC', [('ell', (0, 0, 0.06), (0.17, 0.16, 0.09))], sm, parent=G)
    seams = [prim('torus', 'pk_fit_souS', vinyl('fit_souSeam', '#d8a420', rough=0.35), (0, 0, 0.005), (1, 0.95, 1), parent=G, major_radius=0.17, minor_radius=0.008, major_segments=48, minor_segments=8)]
    return out + [G, brim, crown] + seams

def tiedye(P, T):         # 11. Yunnan: a Dali tie-dye cape — indigo with white blooms; a sprig of red camellias by his ear
    def paint(d, w, h):
        from PIL import ImageFilter
        import random; R = random.Random(5)
        im = Image.new('L', (w, h), 0); dd = ImageDraw.Draw(im)
        for _ in range(11):                    # big uneven blooms: a ring of blotchy petals, a hollow, a dot; fine creases out from them
            x, y, r = R.random() * w, R.random() * h, 42 + R.random() * 40; n = R.choice((5, 6, 7, 8)); a0 = R.random() * 6.3
            for k in range(n):
                t = a0 + k / n * 2 * math.pi + R.uniform(-0.25, 0.25); rr = r * R.uniform(0.75, 1.15); pr = r * R.uniform(0.28, 0.42)
                dd.ellipse((x + math.cos(t) * rr - pr, y + math.sin(t) * rr - pr * 0.8, x + math.cos(t) * rr + pr, y + math.sin(t) * rr + pr * 0.8), fill=R.randint(170, 240))
                dd.line([(x + math.cos(t) * rr * 0.45, y + math.sin(t) * rr * 0.45), (x + math.cos(t) * rr * 0.8, y + math.sin(t) * rr * 0.8)], fill=200, width=3)
            dd.ellipse((x - r * 0.22, y - r * 0.22, x + r * 0.22, y + r * 0.22), fill=230); dd.ellipse((x - r * 0.1, y - r * 0.1, x + r * 0.1, y + r * 0.1), fill=60)
            for _ in range(4):                 # creases
                t = R.random() * 6.3; L = r * R.uniform(1.3, 1.9)
                dd.line([(x + math.cos(t) * r * 1.1, y + math.sin(t) * r * 1.1), (x + math.cos(t) * L, y + math.sin(t) * L)], fill=140, width=2)
        for _ in range(60):                    # little white specks between them
            x, y, r = R.random() * w, R.random() * h, R.uniform(3, 8); dd.ellipse((x - r, y - r, x + r, y + r), fill=R.randint(120, 200))
        im = im.filter(ImageFilter.GaussianBlur(3.2))
        base = Image.new('RGBA', (w, h), '#2b4a8c'); white = Image.new('RGBA', (w, h), '#e8eef8')
        d._image.paste(Image.composite(white, base, im))
    m = cloth('fit_tiedye', png=sheet(f'{T}/fit_tiedye.png', '#2b4a8c', paint), sheen=0.7)
    out = [coat(P, 'pk_fit_coat', m, hem=-0.05, cape=True)]
    out += flower(P, 'pk_fit_cam1', (0.85, 0.0, 0.6), ['#d42a3a'] * 6, '#f7d34a', 0.045)
    out += flower(P, 'pk_fit_cam2', (0.8, -0.22, 0.52), ['#e04050'] * 6, '#f7d34a', 0.036)
    leaf = felt('fit_camLeaf', '#3f7f46', bump=0.1)
    p = head_pt(P, (0.85, -0.28, 0.6), 0.01)
    out.append(prim('sphere', 'pk_fit_leaf', leaf, tuple(p), (0.035, 0.016, 0.008), (0.3, 0.5, 0.8), P['head'], segments=12, ring_count=8))
    return out

def santa(P, T):          # Christmas (the user's wish, 2026-12-06): a red felt cape trimmed with white fur, a fur collar; a Santa hat
    red = felt('fit_santa', '#c8322e', '#b82a28', sheen=0.8, bump=0.3, scale=160); fur_ = felt('fit_santaFur', '#fbf8f3', '#f2eee8', sheen=1.0, sub=0.4, bump=0.9, scale=260)
    out = [coat(P, 'pk_fit_coat', red, hem=-0.04, cape=True)]
    out.append(hemband(P, 'pk_fit_hem', fur_, hem=-0.04, w=0.045, cape=True))
    out.append(collar(P, 'pk_fit_furc', fur_, w=0.045))
    H = P['head']; top = head_pt(P, (0, -0.15, 1), -0.07)
    G = empty('pk_fit_hat', tuple(top), H, (-0.15, 0, 0)); out.append(G)
    els = [('ell', (0, 0, 0.03), (0.19, 0.17, 0.1))] + [('ball', (0.025 * k * k * 0.25 + 0.0, -0.015 * k, 0.06 + 0.055 * k), 0.15 - 0.022 * k) for k in range(1, 6)]
    out.append(blob('pk_fit_hatm', els, red, parent=G))                                       # a soft cone, flopping back a little
    out.append(prim('torus', 'pk_fit_fold', fur_, (0, 0, -0.005), (1.0, 0.92, 1.5), parent=G, major_radius=0.185, minor_radius=0.035, major_segments=48, minor_segments=16))
    out.append(prim('sphere', 'pk_fit_bobble', fur_, (0.16, -0.1, 0.31), (0.058,) * 3, parent=G, segments=24, ring_count=16))
    return out


def bluecloth(P, T):      # 12. Jiangnan: an indigo jacket printed with little white flowers, cloth knot buttons; a black felt "wu" hat
    def paint(d, w, h):
        for j, y in enumerate(range(10, h, 46)):
            for x in range((j % 2) * 26, w, 52):
                for a in range(0, 360, 72):
                    t = math.radians(a); d.ellipse((x + math.cos(t) * 7 - 5, y + math.sin(t) * 7 - 5, x + math.cos(t) * 7 + 5, y + math.sin(t) * 7 + 5), fill='#eef2f8')
    m = cloth('fit_blue', png=sheet(f'{T}/fit_blue.png', '#24407a', paint))
    out = [coat(P, 'pk_fit_coat', m)] + sleeves(P, cloth('fit_blueSl', '#24407a'), felt('fit_blueCuff', '#eef2f8', bump=0.1))
    out.append(collar(P, 'pk_fit_collar', cloth('fit_blueCol', '#1c3262'), w=0.022))
    knot = felt('fit_knot', '#eef2f8', bump=0.2, scale=400); body = body_of(P)
    for t in (0.26, 0.31, 0.36):
        p = surf(body, (0, t, 0.06), (0, 0.6, -0.45), UP + 0.008)
        out.append(prim('sphere', 'pk_fit_knot', knot, tuple(p), (0.011,) * 3, parent=P['pivot'], segments=12, ring_count=8))
    H = P['head']; top = head_pt(P, (0, -0.1, 1), -0.03)
    G = empty('pk_fit_wu', tuple(top), H, (-0.1, 0, 0)); fm = felt('fit_wu', '#1e1e24', sheen=0.8, bump=0.2, scale=300)
    out += [G, prim('cyl', 'pk_fit_wuB', fm, (0, 0, 0.0), (0.26, 0.26, 0.012), parent=G, vertices=48, bevel=0.01),
            blob('pk_fit_wuC', [('ell', (0, 0, 0.06), (0.17, 0.16, 0.08))], fm, parent=G)]
    return out


def travel_pack(P, T):    # his red travel pack: a dog's saddlebags, a pouch on each side, cream flaps, gold buttons, a paw print
    body = body_of(P); pv = P['pivot']; out = []
    red = felt('fit_pack', '#e2574a', sheen=0.6, bump=0.2); cream = felt('fit_packFlap', '#fff1dc', sheen=0.6, bump=0.2)
    gold = glossy('fit_gold3', '#f2c14e', rough=0.3, coat=0.5)
    # the saddle over his back joining them
    out.append(band(body, 'pk_fit_saddle', red, pv, [((0, 0.25, 0), (0, 1, 0)), ((0, 0.11, 0), (0, -1, 0)), ((0, 0, 0.05), (0, 0, -1))], thick=0.01, lift=UP + 0.004))
    for sx in (-1, 1):
        at = surf(body, (0, 0.18, 0.04), (sx, 0, 0.05), UP + 0.03)
        G = empty('pk_fit_pouch', tuple(at), pv, (0, sx * 0.12, 0))
        out += [G, blob('pk_fit_pouchm', [('ell', (0, 0, -0.01), (0.045, 0.1, 0.08)), ('ell', (sx * 0.01, 0, -0.04), (0.04, 0.09, 0.05))], red, parent=G),
                blob('pk_fit_pouchF', [('ell', (sx * 0.012, 0, 0.035), (0.042, 0.098, 0.04))], cream, parent=G),
                prim('sphere', 'pk_fit_packB', gold, (sx * 0.05, 0, 0.0), (0.012,) * 3, parent=G, segments=12, ring_count=8)]
        for dy, dz, r in ((0.0, -0.045, 0.016), (-0.022, -0.022, 0.008), (0.0, -0.014, 0.008), (0.022, -0.022, 0.008)):
            out.append(prim('sphere', 'pk_fit_packPaw', cream, (sx * 0.047, dy, dz), (0.004, r, r), parent=G, segments=12, ring_count=6))
    return out

# held in his mouth (layers like the clothes, so his jaw and cheeks hide what they should): the ball and a postcard,
# made by blender/props.py, a little smaller than they are lying on the snow
def _mouth(P): return surf(P['headm'], (0, 0.05, -0.06), (0, 1, 0.12), -0.012) + Vector((0, 0.0, -0.085))     # under his nose
def _adopt(G, H, loc, k, rot=(0, 0, 0)):
    stack = [G]
    while stack:
        o = stack.pop(); o.name = 'pk_fit_' + o.name; stack += list(o.children)
    G.parent = H; G.matrix_parent_inverse.identity(); G.location = loc; G.scale = (k, k, k); G.rotation_euler = rot
    return [G]
def held_ball(P, T):
    import props
    k = 0.72; m = _mouth(P); G = props.toy_ball(Vector((0, 0, 0)))
    return _adopt(G, P['head'], tuple(m + Vector((0, 0.035, -0.19 * k))), k)
def held_card(P, T):
    import props
    k = 1.05; m = _mouth(P); G = props.card(Vector((0, 0, 0)), turn=180)
    return _adopt(G, P['head'], tuple(m + Vector((0, 0.012, -0.17 * k))), k, (math.radians(6), 0, math.pi))



# ---------- made from his friends' gifts (js/craft.js, the user 2026-12-17): 20 feathers make a scarf, 40 a cape ----------
FEATHER_COLS = [('#b8987a', '#7d6048'), ('#a8865f', '#6f5440'), ('#cdb394', '#8a6a4e'), ('#c2a27e', '#7d6048')]
def feather(name, at, axis, flat, length, width, cols, parent):
    """one sparrow feather: a soft long vane lying flat (its thin side along `flat`), a cream tip, the quill down its middle"""
    Z = Vector(axis).normalized(); X = Z.cross(Vector(flat)).normalized(); Y = Z.cross(X)
    rot = Matrix((X, Y, Z)).transposed().to_euler(); at = Vector(at); out = []
    vane, bar = cols
    out.append(prim('sphere', name, felt(f'fit_fe{vane}', vane, bar, sheen=0.9, bump=0.25, scale=300), tuple(at), (width, 0.005, length), rot, parent, segments=20, ring_count=12))
    out.append(prim('sphere', name + 'T', felt('fit_feTip', '#e4d2b8', sheen=0.9, bump=0.2, scale=300), tuple(at + Z * length * 0.62), (width * 0.86, 0.0052, length * 0.42), rot, parent, segments=16, ring_count=10))
    for k in (-0.3, 0.05, 0.4):                 # dark bars across it
        out.append(prim('sphere', name + 'B', felt(f'fit_feBar{bar}', bar, sheen=0.6, bump=0.2), tuple(at + Z * length * k + Y * 0.001), (width * 0.85, 0.0053, length * 0.07), rot, parent, segments=12, ring_count=8))
    out.append(tube(name + 'Q', [tuple(at - Z * length * 1.05), tuple(at + Z * length * 0.95)], 0.0025, felt('fit_feQuill', '#efe4d2', bump=0.05), parent))
    return out
def feather_ruff(P, n=18, off=0.022, length=0.1, width=0.048, flare=0.3, rows=2):
    """a soft boa of feathers round his neck: rings of them lying back over his shoulders, the lower ring tucked under"""
    body = body_of(P); out = []
    for row in range(rows):
        c = NC - NA * (0.05 + 0.06 * row)
        for i, p in enumerate(around(body, c, NA, n, off - 0.006 * row, droop=0.05, start=row * math.pi / n)):
            r = (p - c); r = (r - NA * r.dot(NA)).normalized()
            ax = (r * flare - NA * (1 - flare)).normalized()
            k = 0.9 + 0.2 * ((i * 7) % 3) / 2
            out += feather('pk_fit_fe', p + ax * length * k * 0.7, ax, r, length * k, width, FEATHER_COLS[(i * 5 + row) % len(FEATHER_COLS)], P['pivot'])
    return out
def featherscarf(P, T):   # 20 feathers: a soft feather ruff round his neck, tied with a little red felt bead
    out = feather_ruff(P, n=16, length=0.09, width=0.046, rows=1)
    body = body_of(P); front = surf(body, NC - NA * 0.06, Vector((0, 0.45, -1)).normalized(), 0.05)
    out.append(prim('sphere', 'pk_fit_feKnot', felt('fit_feKnot', '#d9583a', sheen=0.8, bump=0.2), tuple(front), (0.026,) * 3, parent=P['pivot'], segments=16, ring_count=10))
    return out
def feathercape(P, T):    # 40 feathers: a little cape of feathers in rows (painted), a fuller ruff, a feather tucked by his ear
    def paint(d, w, h):
        cols = ['#b8987a', '#a8865f', '#cdb394', '#c2a27e']
        for j, y in enumerate(range(h + 60, -100, -58)):          # rows of rounded feather tips, from his rump up to his neck
            for i, x in enumerate(range(-40 + (j % 2) * 38, w + 60, 76)):
                col = cols[(i * 3 + j) % 4]
                d.ellipse((x - 44, y - 120, x + 44, y + 14), fill=col, outline='#7d6048', width=3)
                d.ellipse((x - 30, y - 34, x + 30, y + 10), fill='#dcc6a6')
                d.line((x, y - 110, x, y + 6), fill='#efe4d2', width=3)
    m = cloth('fit_feCape', png=sheet(f'{T}/fit_feCape.png', '#b8987a', paint), sheen=0.9, bump=0.3)
    out = [coat(P, 'pk_fit_coat', m, hem=-0.02, cape=True)]
    out += feather_ruff(P, n=20, off=0.026, length=0.11, width=0.05)
    H = P['head']; at = head_pt(P, (0.9, -0.1, 0.5), 0.0); n = (at - Vector((0, 0, 0.04))).normalized()
    out += feather('pk_fit_feEar', at + Vector((0.01, -0.02, 0.07)), Vector((0.45, -0.35, 1)), n, 0.09, 0.034, FEATHER_COLS[0], H)
    return out

FITS = dict(happi=happi, thai=thai, breton=breton, sweater=sweater, pharaoh=pharaoh, penguin=penguin, flower=flower_vest,
            hanten=hanten, songkran=songkran, raincoat=raincoat, tiedye=tiedye, bluecloth=bluecloth, santa=santa, featherscarf=featherscarf, feathercape=feathercape, pack=travel_pack, ball=held_ball, card=held_card)
EXTRA = ('pack', 'ball', 'card')         # not clothes: worn over them, no harness moved


def dress(P, fit, tex_dir='/tmp'):
    if not fit or fit not in FITS: return []
    if fit not in EXTRA: lift_harness(P)           # (the pack, the ball, the card go on over his harness and whatever he wears)
    out = FITS[fit](P, tex_dir)
    bpy.context.view_layer.update()
    return [o for o in out if o]


# in the clothes-only renders (render_variants.py layer=1): what is drawn over his plain frame; the rest of him only hides it
LIFTED = ('pk_girthR', 'pk_girthK', 'pk_back', 'pk_chest', 'pk_ring')
def on_top(name, fit=None): return name.startswith('pk_fit') or (fit not in EXTRA and name.split('.')[0] in LIFTED)
