# Festival things (the user's wishes, 2026-12-06):
#   birthdays (Parker's, big sister's, Mommy's): a bunch of felt balloons tied to the mailbox (the page writes one character
#     on each and makes them bob), a paper confetti cannon by the door (the page fires it now and then)
#   Christmas: a little decorated tree with presents under it, a red stocking full of small gifts by the mailbox (yard props);
#     a wreath on the door (on each house)
#   Spring Festival: couplets either side of the door, a banner over it, an upside-down 福, two red lanterns (on each house)
# Yard props are built like blender/props.py (standing at `at`, named pp_…, rendered by render_variants.py parts=props);
# the door decorations are built onto a house (house_deco) and rendered over its picture (render_variants.py parts=deco).
import bpy, math, os, random
from mathutils import Vector
from lib import *
from yard import _rbox, ball, shape_prism, snow_cap
from props import mat, group

BALLOON_COLS = ['#f28aa8', '#f5c04a', '#7fb0e8', '#8fd0a8', '#f2846a', '#b49ae0', '#f6a54a', '#e85a6a', '#6fc0c8']


def balloon(at, i):
    """a round felt balloon, a little knot under it (at = the knot)"""
    G = group('balloon', at); col = BALLOON_COLS[i % len(BALLOON_COLS)]
    m = mat('balloon' + str(i), felt, col, sheen=0.9, sub=0.35, rough=0.6, bump=0.12, scale=200)
    m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.35
    blob('pp_balloon', [('ell', (0, 0, 0.27), (0.2, 0.19, 0.24)), ('ell', (0, 0, 0.1), (0.07, 0.07, 0.08))], m, parent=G, res=0.01)
    prim('cone', 'pp_bKnot', m, (0, 0, 0.025), (1, 1, 1), parent=G, radius1=0.035, radius2=0.012, depth=0.05, vertices=16)
    return G


# letter balloons (the user's wish, 2026-12-06: the characters themselves are the balloons, nothing printed on them):
# each character puffed up out of the font, shiny like a foil party balloon but in the yard's soft pastel colours
GLYPHS = {'gou': '狗', 'zai': '崽', 'sheng': '生', 'ri': '日', 'kuai': '快', 'le': '乐', 'jie': '姐', 'ma': '妈', 'mi': '咪', 'zai2': '崽', 'jie2': '姐',   # (a second colour for a character that comes twice)
          'H': 'H', 'A': 'A', 'P': 'P', 'Y': 'Y', 'B': 'B', 'D': 'D', 'heart': '♥'}
GLYPH_COLS = ['#f6a0b8', '#f7cf62', '#8cbcf0', '#94d8b4', '#f59a7c', '#c0a6ec', '#f7b25c']


def _glyph_maps(key, tex_dir, N=256):
    """the character drawn bold (its outline = the balloon's seam), and how high it puffs up: a soft hill inside the shape"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
    mp, hp = os.path.join(tex_dir, f'glyph_{key}_mask.png'), os.path.join(tex_dir, f'glyph_{key}_h.png')
    if os.path.exists(mp) and os.path.exists(hp): return mp, hp
    im = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im); ch = GLYPHS[key]
    if ch == '♥':
        d.ellipse((40, 50, 132, 142), fill=255); d.ellipse((124, 50, 216, 142), fill=255); d.polygon([(46, 112), (210, 112), (128, 218)], fill=255)
    else:
        f = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', int(N * 0.74))
        d.text((N / 2, N / 2), ch, font=f, fill=255, anchor='mm', stroke_width=int(N * 0.035), stroke_fill=255)
    im = im.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 110 else 0)          # rounded corners
    h = im
    for r in (3, 5, 7): h = ImageChops.multiply(h.filter(ImageFilter.GaussianBlur(r)), im)        # a hill that falls to 0 at the seam
    px = h.load(); mx = max(h.getdata()) or 1
    out = Image.new('L', (N, N)); po = out.load()
    for y in range(N):
        for x in range(N): po[x, y] = int(255 * (px[x, y] / mx) ** 0.5)                         # (rounder: puffed, not peaked)
    im.save(mp); out.save(hp); return mp, hp


def glyph_balloon(at, key, i=0):
    """one character as a puffy foil-like balloon about 0.5 tall: two sheets the shape of the character, puffed out front and
    back and meeting at a thin seam (at = where its string is tied on, under it)"""
    G = group('glyph', at); col = GLYPH_COLS[i % len(GLYPH_COLS)]; T = os.environ.get('TEX_DIR', '/tmp')
    mp, hp = _glyph_maps(key, T)
    m = bpy.data.materials.get('pp_glyphM' + key + str(i))
    if not m:
        m = bpy.data.materials.new('pp_glyphM' + key + str(i)); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = 0.26; b.inputs['Coat Weight'].default_value = 0.6
        b.inputs['Sheen Weight'].default_value = 0.3; b.inputs['Metallic'].default_value = 0.15
        tc = nt.nodes.new('ShaderNodeTexCoord'); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(mp, check_existing=True); im.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(tc.outputs['UV'], im.inputs['Vector']); nt.links.new(im.outputs['Color'], b.inputs['Alpha'])
    tex = bpy.data.textures.get('pp_glyphT' + key) or bpy.data.textures.new('pp_glyphT' + key, 'IMAGE')
    tex.image = bpy.data.images.load(hp, check_existing=True); tex.image.colorspace_settings.name = 'Non-Color'; tex.extension = 'CLIP'
    size = 0.56
    for side in (1, -1):                                   # front sheet, back sheet
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=150, y_subdivisions=150, size=1)
        ob = bpy.context.object; ob.name = 'pp_glyph'; ob.data.materials.append(m)
        for p_ in ob.data.polygons: p_.use_smooth = True
        dm = ob.modifiers.new('puff', 'DISPLACE'); dm.texture = tex; dm.texture_coords = 'UV'; dm.strength = 0.075; dm.mid_level = 0.0
        ob.scale = (size, size, side); ob.rotation_euler = (math.pi / 2, 0, 0)          # (the back one turned inside out: puffs away from us, the character not mirrored)
        setp(ob, G); ob.location = (0, 0, 0.06 + size / 2)
    prim('cone', 'pp_gKnot', m, (0, 0, 0.1), (1, 1, 1), parent=G, radius1=0.02, radius2=0.008, depth=0.05, vertices=12)
    return G


def cannon(at):
    """a paper party popper the size of a small post: a striped tube on a little foot, its mouth open to the sky"""
    G = group('cannon', at)
    def stripes(n, c1, c2):
        m = mat('popper', felt, c1, sheen=0.5, sub=0.1); nt = m.node_tree; b = nt.nodes['Principled BSDF']
        tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 6.0
        w.inputs['Distortion'].default_value = 0; nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
        sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sx.outputs['Z'], ad.inputs[0]); nt.links.new(sx.outputs['X'], ad.inputs[1])
        wv = nt.nodes.new('ShaderNodeMath'); wv.operation = 'SINE'; mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 22.0
        nt.links.new(ad.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], wv.inputs[0])
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[0].color = lin(c1); r.color_ramp.elements[1].position = 0.5; r.color_ramp.elements[1].color = lin(c2)
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; nt.links.new(wv.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], r.inputs['Fac'])
        nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
        return m
    tube_m = stripes(6, '#e2574a', '#fbf3e4')
    prim('cone', 'pp_popTube', tube_m, (0, 0, 0.36), (1, 1, 1), parent=G, radius1=0.07, radius2=0.13, depth=0.56, vertices=32)
    prim('torus', 'pp_popRim', mat('popRim', felt, '#f5c04a', sheen=0.6), (0, 0, 0.64), (1, 1, 1), parent=G, major_radius=0.13, minor_radius=0.018, major_segments=32, minor_segments=8)
    prim('cyl', 'pp_popIn', mat('popIn', felt, '#5b4a40'), (0, 0, 0.63), (0.115, 0.115, 0.01), parent=G, vertices=32)
    prim('cyl', 'pp_popFoot', mat('popFoot', felt, '#5b8ed1', sheen=0.5), (0, 0, 0.05), (0.16, 0.16, 0.05), parent=G, vertices=32, bevel=0.01)
    for k, col in enumerate(('#f5c04a', '#8fd0a8', '#f28aa8')):          # a few streamers peeping out of its mouth
        a = k * 2.1
        tube('pp_popTail', [(math.cos(a) * 0.05, math.sin(a) * 0.05, 0.6), (math.cos(a) * 0.08, math.sin(a) * 0.08 - 0.02, 0.7), (math.cos(a) * 0.1, math.sin(a) * 0.1 - 0.04, 0.66)], 0.008, mat('popTail' + col, felt, col, sheen=0.6), G)
    return G


def xmas_tree(at):
    """a little decorated fir, a felt star on top, baubles and fairy lights, presents under it"""
    G = group('xtree', at); R = random.Random(25)
    green = mat('xtGreen', felt, '#3f7f52', '#356f48', sheen=0.7, bump=0.5, scale=60)
    prim('cyl', 'pp_xtTrunk', mat('xtTrunk', felt, '#7a4c2a'), (0, 0, 0.12), (0.08, 0.08, 0.12), parent=G, vertices=16)
    tiers = [(0.25, 0.75, 0.55), (0.62, 0.6, 0.5), (0.95, 0.45, 0.45), (1.25, 0.3, 0.4), (1.5, 0.16, 0.32)]
    for z, r, h in tiers: prim('cone', 'pp_xtTier', green, (0, 0, z + h / 2), (1, 1, 1), parent=G, radius1=r, radius2=r * 0.12, depth=h, vertices=40, bevel=0.02)
    pts = [(math.cos(k * math.pi / 5 + math.pi / 2) * (0.14 if k % 2 == 0 else 0.06), math.sin(k * math.pi / 5 + math.pi / 2) * (0.14 if k % 2 == 0 else 0.06)) for k in range(10)]
    shape_prism('pp_xtStar', pts, 0.05, mat('xtStar', glossy, '#f2c040', rough=0.25, coat=0.4), G, (0, -0.025, 1.92), bevel=0.012)
    def rad(z):                                           # the tree's surface at a height: on the tier it falls in
        for z0, r1, h in reversed(tiers):
            if z0 <= z <= z0 + h: return r1 * (1 - (z - z0) / h * 0.88)
        return 0.1
    bm = [mat('xtB' + c, glossy, c, rough=0.18, coat=0.8) for c in ('#d6474c', '#e2b04a', '#4f7fc4', '#fbf3e4')]
    for k in range(22):                                   # baubles, on the front side
        t = R.random(); z = 0.32 + t * 1.25; r = rad(z) * 0.93; a = R.uniform(-2.6, -0.5)
        ball('pp_xtBall', bm[k % 4], (math.cos(a) * r, math.sin(a) * r, z), 0.045, G)
    lm = mat('fairy', glow, '#ffd27a', 9.0)               # (the renderer lights these at dusk and night: the material 'fairy')
    for k in range(40):
        u = k / 40; z = 0.3 + u * 1.35; r = rad(z) * 0.97; a = -math.pi / 2 + math.sin(u * 30) * 1.4
        ball('pp_xtLight', lm, (math.cos(a) * r, math.sin(a) * r, z), 0.018, G)
    for (x, y, w, h, c1, c2) in ((-0.42, -0.45, 0.26, 0.2, '#d6474c', '#f5c04a'), (0.38, -0.5, 0.22, 0.24, '#4f7fc4', '#fbf3e4'), (0.05, -0.62, 0.18, 0.15, '#8fd0a8', '#d6474c')):
        bx = mat('xtBox' + c1, felt, c1, sheen=0.6); rb = mat('xtRib' + c2, felt, c2, sheen=0.8)
        _rbox('pp_xtBox', bx, (x, y, h / 2), (w, w * 0.9, h), G, bevel=0.012)
        _rbox('pp_xtRibV', rb, (x, y, h / 2 + 0.002), (0.035, w * 0.92, h + 0.006), G, bevel=0.005)
        _rbox('pp_xtRibH', rb, (x, y, h / 2 + 0.002), (w + 0.006, 0.035, h + 0.006), G, bevel=0.005)
        for s in (-1, 1): ball('pp_xtBow', rb, (x + s * 0.035, y, h + 0.02), 0.032, G, (1.2, 0.55, 0.75))
    return G


def stocking(at):
    """a red felt stocking with a white cuff, full of little presents and a candy cane, leaning on the mailbox post"""
    G = group('stocking', at); red = mat('stRed', felt, '#c8322e', '#b82a28', sheen=0.8); wh = mat('stCuff', felt, '#fbf8f3', sheen=1.0, bump=0.8, scale=200)
    blob('pp_stLeg', [('ell', (0, 0, 0.22), (0.1, 0.07, 0.17)), ('ell', (0.07, 0, 0.07), (0.15, 0.08, 0.075))], red, parent=G, res=0.008)
    prim('cyl', 'pp_stCuff', wh, (0, 0, 0.4), (0.115, 0.085, 0.05), parent=G, vertices=24, bevel=0.015)
    _rbox('pp_stGift', mat('xtBox#4f7fc4', felt, '#4f7fc4', sheen=0.6), (-0.03, 0.0, 0.47), (0.09, 0.08, 0.09), G, (0, 0.2, 0.3), bevel=0.01)
    _rbox('pp_stGift2', mat('xtBox#f5c04a', felt, '#f5c04a', sheen=0.6), (0.05, 0.01, 0.46), (0.08, 0.07, 0.08), G, (0, -0.25, -0.2), bevel=0.01)
    cane = mat('cane', felt, '#fbf3e4', sheen=0.6)
    tube('pp_stCane', [(0.02, 0.02, 0.36), (0.03, 0.02, 0.56), (0.06, 0.02, 0.62), (0.1, 0.02, 0.6), (0.11, 0.02, 0.56)], 0.014, cane, G)
    for k in range(5): prim('torus', 'pp_stCaneR', mat('caneR', felt, '#d6474c'), (0.03, 0.02, 0.4 + k * 0.035), (1, 1, 0.6), (0.3, 0, 0), G, major_radius=0.016, minor_radius=0.004, major_segments=12, minor_segments=6)
    return G


def catalog():
    """props for render_variants.py parts=props: name -> (builder, box half-width, height, size)"""
    C = {f'balloon{i}': (lambda at, i=i: balloon(at, i), 0.25, 0.55, 1.0) for i in range(len(BALLOON_COLS))}
    C.update({f'glyph_{k}': (lambda at, k=k, i=i: glyph_balloon(at, k, i), 0.32, 0.62, 1.0) for i, k in enumerate(GLYPHS)})
    C.update(cannon=(cannon, 0.25, 0.8, 1.0), xtree=(xmas_tree, 0.85, 2.05, 1.0), stocking=(stocking, 0.22, 0.68, 1.0))
    return C


def shadowless(name): return name.startswith(('balloon', 'glyph'))


# ================= on the house: the door decorations =================
# where each house's door is (house-local, from blender/yard.py): middle x, the door's face y, its bottom and top z, how wide
# its frame is; where lanterns hang; where the banner goes. The doghouse has an arched way in instead of a door.
DOORS = {
    1: dict(x=0.0, y=-0.13, z0=0.16, z1=1.17, fw=0.96, lant=((-0.95, -0.35, 1.18), (0.95, -0.35, 1.18)), banner=(0.0, -0.16, 1.62, 0.7), couplets=((-0.66, -0.16), (0.66, -0.16), 0.32, 0.98)),
    2: dict(x=-0.55, y=-0.28, z0=0.2, z1=1.57, fw=0.98, lant=((-1.25, -0.42, 1.98), (0.2, -0.42, 1.98)), banner=(-0.55, -0.3, 1.74, 0.9), couplets=((-1.13, -0.27), (0.03, -0.27), 0.32, 1.38)),
    3: dict(x=-0.35, y=-0.2, z0=0.2, z1=1.88, fw=1.1, lant=((-1.25, -1.15, 2.02), (0.55, -1.15, 2.02)), banner=(-0.35, -1.24, 1.96, 1.2), couplets=((-1.12, -1.17), (0.42, -1.17), 0.4, 1.62)),
}
CNY = dict(left='一年四季行好运', right='八方财宝进家门', top='家和万事兴')
FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'


def _text_png(path, text, w, h, vertical, gold=True, diamond=False):
    """red paper with characters on it (gold, a little dark edge so they read): vertical (couplets), across (banner), one big 福 on a diamond"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    red = (204, 40, 38, 255); edge = (150, 24, 24, 255)
    if diamond: d.polygon([(w / 2, 0), (w, h / 2), (w / 2, h), (0, h / 2)], fill=red, outline=edge)
    else: d.rectangle((0, 0, w - 1, h - 1), fill=red, outline=edge, width=4)
    n = len(text); col = (245, 200, 80, 255) if gold else (30, 20, 20, 255)
    if diamond:
        f = ImageFont.truetype(FONT, int(w * 0.5)); ch = Image.new('RGBA', (w, h), (0, 0, 0, 0)); cd = ImageDraw.Draw(ch)
        cd.text((w / 2, h / 2), text, font=f, fill=col, anchor='mm'); ch = ch.rotate(180)    # (upside down: 福到了)
        im.alpha_composite(ch)
    elif vertical:
        f = ImageFont.truetype(FONT, int(min(w * 0.72, h / n * 0.82)))
        for i, c in enumerate(text): d.text((w / 2, h * (i + 0.5) / n), c, font=f, fill=col, anchor='mm', stroke_width=2, stroke_fill=(120, 20, 20, 255))
    else:
        f = ImageFont.truetype(FONT, int(min(h * 0.7, w / n * 0.8)))
        for i, c in enumerate(text): d.text((w * (i + 0.5) / n, h / 2), c, font=f, fill=col, anchor='mm', stroke_width=2, stroke_fill=(120, 20, 20, 255))
    im.save(path); return path


def _paper(name, png, w, h, loc, parent, rot=(0, 0, 0)):
    """a sheet of paper (w × h metres) facing the camera, with a picture on it"""
    m = bpy.data.materials.get('fd_' + name)
    if not m:
        m = bpy.data.materials.new('fd_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        tc = nt.nodes.new('ShaderNodeTexCoord'); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(png, check_existing=False); im.extension = 'CLIP'
        nt.links.new(tc.outputs['UV'], im.inputs['Vector']); nt.links.new(im.outputs['Color'], b.inputs['Base Color']); nt.links.new(im.outputs['Alpha'], b.inputs['Alpha'])
        b.inputs['Roughness'].default_value = 0.8; b.inputs['Sheen Weight'].default_value = 0.4
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 140; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.name = 'fd_' + name; pl.data.materials.append(m)
    pl.scale = (w, h, 1); pl.rotation_euler = (math.pi / 2 + rot[0], rot[1], rot[2]); setp(pl, parent); pl.location = loc
    pl.modifiers.new('sol', 'SOLIDIFY').thickness = 0.004
    return pl


def lantern(name, at, parent, r=0.17):
    """a round red silk lantern with gold caps and a tassel, hanging on a cord (at = where the cord hangs from); glows at night"""
    lm = bpy.data.materials.get('fd_lanternM') or felt('fd_lanternM', '#d9302c', '#e2403a', sheen=0.9, sub=0.6, emit=0.0)
    gold = bpy.data.materials.get('fd_gold') or glossy('fd_gold', '#e2b04a', rough=0.25, coat=0.3)
    x, y, z = at; zc = z - 0.12 - r
    tube('fd_lanCord', [(x, y, z), (x, y, z - 0.12)], 0.006, gold, parent)
    o = prim('sphere', 'fd_' + name, lm, (x, y, zc), (r, r, r * 0.85), parent=parent, segments=32, ring_count=16)
    for k in range(6):                                  # ribs
        prim('torus', 'fd_lanRib', bpy.data.materials.get('fd_lanRib') or felt('fd_lanRib', '#b82424'), (x, y, zc), (1, 1, 0.85), (math.pi / 2, 0, k * math.pi / 6), parent, major_radius=r * 1.005, minor_radius=0.004, major_segments=32, minor_segments=6)
    for dz in (r * 0.85, -r * 0.85): prim('cyl', 'fd_lanCap', gold, (x, y, zc + dz), (r * 0.45, r * 0.45, 0.02), parent=parent, vertices=24)
    tube('fd_lanTassel', [(x, y, zc - r * 0.85), (x, y, zc - r * 0.85 - 0.16)], 0.014, bpy.data.materials.get('fd_tassel') or felt('fd_tassel', '#f2c040', sheen=0.8), parent)
    L = bpy.data.lights.new('fd_lanLight', 'POINT'); L.color = lin('#ff7a4a')[:3]; L.energy = 0; L.shadow_soft_size = r
    lo = bpy.data.objects.new('fd_lanLight', L); link(lo); setp(lo, parent); lo.location = (x, y, zc)
    return o


def house_deco(kind, lv, H, tex_dir):
    """put the door decorations for `kind` ('xmas' | 'cny') on house H (level lv); returns what was made"""
    D = DOORS[lv]; before = set(bpy.data.objects.keys()); x = D['x']
    if kind == 'xmas':                                   # a wreath: a ring of felt greenery, red berries, a red bow
        zc = D['z0'] + (D['z1'] - D['z0']) * {1: 0.98, 2: 0.45, 3: 0.62}[lv]; r = 0.17 if lv > 1 else 0.15     # (under the cabin's round window)
        g = felt('fd_wreath', '#3f7f52', '#356f48', sheen=0.8, bump=0.8, scale=90)
        prim('torus', 'fd_wreath', g, (x, D['y'] - 0.05, zc), (1, 1, 1), (math.pi / 2, 0, 0), H, major_radius=r, minor_radius=r * 0.32, major_segments=40, minor_segments=14)
        R = random.Random(9)
        for k in range(26):                               # leaves standing out of it
            a = k / 26 * math.tau; rr = r + R.uniform(-0.04, 0.04)
            prim('sphere', 'fd_wLeaf', g, (x + math.cos(a) * rr, D['y'] - 0.09, zc + math.sin(a) * rr), (0.045, 0.018, 0.022), (0, -a + R.uniform(-0.5, 0.5), 0), H, segments=10, ring_count=6)
        for k in range(9):
            a = R.uniform(0, math.tau); prim('sphere', 'fd_wBerry', glossy('fd_berry', '#d42a3a', rough=0.2, coat=0.6), (x + math.cos(a) * r, D['y'] - 0.11, zc + math.sin(a) * r), (0.018,) * 3, (0, 0, 0), H, segments=12, ring_count=8)
        bow = felt('fd_bow', '#d6474c', sheen=0.8)
        for s in (-1, 1): prim('sphere', 'fd_wBow', bow, (x + s * 0.05, D['y'] - 0.11, zc - r - 0.02), (0.055, 0.02, 0.035), (0, s * 0.3, 0), H, segments=14, ring_count=8)
        prim('sphere', 'fd_wKnot', bow, (x, D['y'] - 0.12, zc - r - 0.02), (0.02,) * 3, (0, 0, 0), H, segments=10, ring_count=8)
        for s in (-1, 1): tube('fd_wTail', [(x + s * 0.01, D['y'] - 0.11, zc - r - 0.03), (x + s * 0.04, D['y'] - 0.11, zc - r - 0.12)], 0.012, bow, H)
    else:
        (lx, ly), (rx, ry), cw, ch = D['couplets'][0], D['couplets'][1], 0.24 if lv > 1 else 0.17, D['couplets'][3] - D['couplets'][2]
        zc = (D['couplets'][2] + D['couplets'][3]) / 2
        _paper('cplL', _text_png(os.path.join(tex_dir, 'cny_left.png'), CNY['left'], 120, 840, True), cw, ch, (lx, ly - 0.02, zc), H)
        _paper('cplR', _text_png(os.path.join(tex_dir, 'cny_right.png'), CNY['right'], 120, 840, True), cw, ch, (rx, ry - 0.02, zc), H)
        bx, by, bz, bw = D['banner']
        _paper('cplTop', _text_png(os.path.join(tex_dir, 'cny_top.png'), CNY['top'], 620, 150, False), bw, bw * 150 / 620, (bx, by - 0.02, bz), H)
        if lv > 1:                                        # an upside-down 福 on the door (the doghouse has no door)
            fz = D['z0'] + (D['z1'] - D['z0']) * 0.48; fs = 0.44 if lv == 3 else 0.38
            _paper('fu', _text_png(os.path.join(tex_dir, 'cny_fu.png'), '福', 400, 400, False, diamond=True), fs, fs, (x, D['y'] - 0.04, fz), H)
        for i, a in enumerate(D['lant']): lantern(f'lantern{i}', a, H, {1: 0.16, 2: 0.2, 3: 0.21}[lv])
    return [o for k_, o in bpy.data.objects.items() if k_ not in before]
