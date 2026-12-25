# His room inside the cabin (level 2) and the big house (level 3), as a felt-and-wood doll's house cut open at the front.
# Built to the paper room's own layout (js/room.js), so everything the game already knows still fits: the room is w
# scene units wide, the back wall meets the floor at F0 = F1 - 92, the ceiling is at C = F0 - 300, things stand on the
# floor in three rows (F0 + 16 / 46 / 76, sized 0.94 / 1 / 1.06), the door, windows and lamp are where the paper ones are.
# Scene units are given from F1 (the front edge of the floor) because the game hangs the room off the screen's bottom.
#
# The camera: level (so walls stay upright, like a doll's house), high up and far back, with its lens shifted down.
# Working back from the three rows' sizes: a row's size goes as 1/distance, so with the rows 30 units apart on screen
# and 0.94 : 1.06, the floor is FD deep, the camera HC high and ZB from the back wall. KB = scene units per metre on the
# back wall. Parker sitting is about 1.3 m to the tips of his ears; at K_MID units per metre in the middle row he is
# about 124 units, like the paper one (with the room as big as the paper one he would not have fitted through the door).
#
# The page puts it together in layers (render_room.py): what's outside the windows (the 3D yard) → the back wall →
# the floor → the shell (attic, roof in section, side walls, window frames and curtains, door frame, lamp, skirting) →
# the door → the furniture and Parker, row by row. Wallpapers and floors are layers of their own, so any wall goes
# with any floor without rendering every pair.
import bpy, math, os, random
from mathutils import Vector
from lib import *
from lib import _mat
from yard import _rbox, ball, shape_prism, arch

A = 0.13 / 57.92                       # (k_front_row / k_back_row = 1.13 with the rows at +16 and +76)
K_MID = 95.0                           # scene units per metre in the middle row
KB = K_MID / (1 + 46 * A)              # scene units per metre on the back wall (≈ 86)
HC = 1 / (KB * A)                      # camera height above the floor (≈ 5.2 m)
ZB = 11.68 * 115 / K_MID               # camera to the back wall (≈ 14.1 m; the room's look is the same at any size)
# the floor's front edge, in scene units in front of F0: the cabin keeps three rows (92); the big house is three rows
# deeper (182: six rows, user 2026-12-07). Same camera, so the walls, the furniture and Parker look just as before.
FRONTS = {2: 92, 3: 182}
FRONT = FD = ROWS = None
def set_level(lv):
    global FRONT, FD, ROWS
    FRONT = float(os.environ.get('ROOM_FRONT') or FRONTS[lv])
    FD = ZB * (1 - 1 / (1 + FRONT * A))                  # floor depth, back wall to the front edge (≈ 2.4 m with three rows)
    ROWS = tuple(range(16, int(FRONT) - 15, 30))         # (16, 46, 76, …): a row every 30 units
set_level(2)
# the paper rooms (js/room.js ROOMS)
ROOMS = {
    2: dict(w=400, door=dict(x=62, w=56, h=118, col='#9a6242', colD='#7e4c31'), windows=[dict(x=170, w=100, h=84, top=96)], lamp=300,
            wall='logs', floor='planks', side='logs', roof='#7189bd', roofD='#556c9f', peak=124),
    3: dict(w=640, door=dict(x=72, w=58, h=124, col='#5b8ed1', colD='#3f6fb0'), windows=[dict(x=252, w=100, h=88, top=100), dict(x=444, w=100, h=88, top=100)], lamp=348,
            wall='cream', floor='honey', side='siding', roof='#e8604c', roofD='#c94b3b', peak=110),
}
WALLS = ('logs', 'cream', 'stripe', 'gingham', 'paw', 'daisy', 'starry', 'bones', 'clouds')
FLOORS = ('planks', 'honey', 'herring', 'checker', 'terra', 'oak', 'cocoa', 'hex', 'plaid')
WALL_H = 292 / KB                      # back wall, floor to the ceiling ledge (C + 8)
LEDGE = 0.32                           # the ceiling ledge / attic floor reaches this far out from the back wall
WAIN = 64 / KB                         # the panelling along the bottom of a papered wall


# ---- scene units <-> the world ----
def wx(w, x):
    """a room x (scene units) on the back wall -> world x (the room's middle is at 0)"""
    return (x - w / 2) / KB


def wz(y_from_f0):
    """a height on the back wall, given as scene units above F0 -> world z"""
    return y_from_f0 / KB


def row_y(off):
    """a floor row, given as scene units in front of F0 (on screen) -> world y (the back wall is y = 0, the room is y < 0)"""
    return -(ZB - ZB / (1 + off * A))


def row_k(off):
    """scene units per metre at a floor row"""
    return KB * (1 + off * A)


def camera(sc, w, px):
    """the level, lens-shifted camera; the picture covers x -16 … w + 16 and from 532 above F1 to 118 below it"""
    x0, x1, top, bot = -16, w + 16, -(440 + FRONT), 118          # (y from F1, down is +; 532 above it with the usual floor)
    W, H = round((x1 - x0) * px), round((bot - top) * px)
    cam = bpy.data.objects.get('roomcam') or bpy.data.objects.new('roomcam', bpy.data.cameras.new('roomcam'))
    if cam.name not in sc.collection.objects: link(cam)
    sc.camera = cam; d = cam.data
    d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36.0
    f_px = KB * ZB * px; d.lens = f_px * d.sensor_width / W
    cx = (x0 + x1) / 2; cam.location = (wx(w, cx), -ZB, HC); cam.rotation_euler = (math.pi / 2, 0, 0)
    # the horizon (camera height) is at F0 - KB*HC on screen; the picture's middle at (top + bot) / 2 from F1
    yh = -FRONT - KB * HC; ymid = (top + bot) / 2
    d.shift_x = 0.0; d.shift_y = (ymid - yh) * px / W * -1        # (with the sensor fitted to the width, the shift is in widths)
    d.dof.use_dof = False
    sc.render.resolution_x, sc.render.resolution_y = W, H
    return cam, (x0, top, W, H)


# ---- textures painted with PIL (wallpapers, floors) ----
def _pil_tile(path, size, paint):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', size); dr = ImageDraw.Draw(im); paint(im, dr); im.save(path); return path


def _hex(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tex_mat(name, png, tile, plane='XZ', sheen=0.5, rough=0.85, bump=0.25, bump_scale=120.0, coat=0.0):
    """a cloth / painted surface: the picture repeated every tile = (a, b) metres along the plane's two axes"""
    m, nt, b = _mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    a, c = plane[0], plane[1]
    sx = {'X': 0, 'Y': 1, 'Z': 2}
    scale = [1.0, 1.0, 1.0]; scale[sx[a]] = 1 / tile[0]; scale[sx[c]] = 1 / tile[1]
    # the picture's u, v come from the plane's two axes: swizzle with a separate / combine
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    cb = nt.nodes.new('ShaderNodeCombineXYZ')
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1 / tile[0]; nt.links.new(sp.outputs[a], mu.inputs[0])
    mv = nt.nodes.new('ShaderNodeMath'); mv.operation = 'MULTIPLY'; mv.inputs[1].default_value = 1 / tile[1]; nt.links.new(sp.outputs[c], mv.inputs[0])
    nt.links.new(mu.outputs[0], cb.inputs['X']); nt.links.new(mv.outputs[0], cb.inputs['Y'])
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(png, check_existing=False); im.extension = 'REPEAT'; im.interpolation = 'Cubic'
    nt.links.new(cb.outputs[0], im.inputs['Vector']); nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.5
    b.inputs['Coat Weight'].default_value = coat
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump_scale; n.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.003
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def wallpaper(style, tex_dir):
    """the papered walls' patterns (one tile each) and their panelling colours"""
    P = 64                                    # pixels per tile side
    path = os.path.join(tex_dir, f'room_wall_{style}.png')
    if style == 'cream':                      # cream with little sprigs: two leaves and a pink dot
        def paint(im, dr):
            dr.rectangle((0, 0, 2 * P, 2 * P), fill=_hex('#f7ead2'))
            for (cx, cy) in ((P * 0.5, P * 0.5), (P * 1.5, P * 1.5)):
                dr.ellipse((cx - 13, cy - 2, cx - 1, cy + 6), fill=_hex('#c3d4a8')); dr.ellipse((cx + 1, cy - 2, cx + 13, cy + 6), fill=_hex('#c3d4a8'))
                dr.ellipse((cx - 3.5, cy - 9, cx + 3.5, cy - 2), fill=_hex('#f2b2a8'))
        return _pil_tile(path, (2 * P, 2 * P), paint), (0.33, 0.33), ('#e9cfa6', '#d9b98c')
    if style == 'stripe':                     # soft blue stripes with a thin pink line
        def paint(im, dr):
            dr.rectangle((0, 0, P, P), fill=_hex('#f3f6f4')); dr.rectangle((0, 0, P * 0.47, P), fill=_hex('#cfe0ef')); dr.rectangle((P * 0.7, 0, P * 0.77, P), fill=_hex('#f3c4bb'))
        return _pil_tile(path, (P, P), paint), (0.29, 0.29), ('#d5e4f1', '#b7cde2')
    if style == 'gingham':                    # butter-yellow gingham
        def paint(im, dr):
            dr.rectangle((0, 0, P, P), fill=_hex('#fbf2d4')); dr.rectangle((0, 0, P / 2, P), fill=_hex('#f6e2a2')); dr.rectangle((0, 0, P, P / 2), fill=_hex('#f6e2a2'))
            dr.rectangle((0, 0, P / 2, P / 2), fill=_hex('#efcf78'))
        return _pil_tile(path, (P, P), paint), (0.21, 0.21), ('#ecd6a0', '#d9bd7c')
    if style == 'paw':                        # pale pink with little paw prints
        def paint(im, dr):
            dr.rectangle((0, 0, 2 * P, 2 * P), fill=_hex('#f9e3dc'))
            for (cx, cy, col) in ((P * 0.5, P * 0.55, '#ecb3a7'), (P * 1.5, P * 1.55, '#f0bfb4')):
                dr.ellipse((cx - 8, cy - 2, cx + 8, cy + 10), fill=_hex(col))
                for dx, dy in ((-10, -6), (-4, -11), (4, -11), (10, -6)): dr.ellipse((cx + dx - 3.4, cy + dy - 4, cx + dx + 3.4, cy + dy + 4), fill=_hex(col))
        return _pil_tile(path, (2 * P, 2 * P), paint), (0.38, 0.38), ('#efcbc2', '#e0afa4')
    # (2026-12-25, the user's wish: four more) mint with little daisies · a night sky with stars and moons · cream with bones
    # and hearts · pale lilac with clouds
    if style == 'daisy':
        def paint(im, dr):
            dr.rectangle((0, 0, 2 * P, 2 * P), fill=_hex('#d6eee0'))
            for (cx, cy, r) in ((P * 0.5, P * 0.5, 9), (P * 1.5, P * 1.5, 9), (P * 1.45, P * 0.45, 5.5), (P * 0.45, P * 1.5, 5.5)):
                for k in range(6):
                    a = k * math.pi / 3; px, py = cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62
                    dr.ellipse((px - r * 0.42, py - r * 0.42, px + r * 0.42, py + r * 0.42), fill=_hex('#fffdf6'))
                dr.ellipse((cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34), fill=_hex('#f5c94e'))
        return _pil_tile(path, (2 * P, 2 * P), paint), (0.56, 0.56), ('#bfe0cd', '#9fcab2')
    if style == 'starry':
        def paint(im, dr):
            dr.rectangle((0, 0, 2 * P, 2 * P), fill=_hex('#3e4a82'))
            def star(cx, cy, r, col):
                pts = [(cx + math.cos(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.45), cy + math.sin(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.45)) for k in range(10)]
                dr.polygon(pts, fill=_hex(col))
            star(P * 0.5, P * 0.5, 8, '#f6d77a'); star(P * 1.55, P * 1.35, 6, '#f6d77a'); star(P * 1.2, P * 0.3, 3.5, '#fbe9b8'); star(P * 0.3, P * 1.6, 3.5, '#fbe9b8')
            cx, cy = P * 1.45, P * 0.62; dr.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=_hex('#fbeec2')); dr.ellipse((cx - 4, cy - 11, cx + 12, cy + 7), fill=_hex('#3e4a82'))   # a crescent
            for (x, y) in ((P * 0.9, P * 1.0), (P * 0.15, P * 0.95), (P * 1.85, P * 1.9), (P * 0.8, P * 1.85)): dr.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill=_hex('#e8e2f6'))
        return _pil_tile(path, (2 * P, 2 * P), paint), (0.4, 0.4), ('#56629c', '#46518a')
    if style == 'bones':
        def paint(im, dr):
            dr.rectangle((0, 0, 2 * P, 2 * P), fill=_hex('#f8eedc'))
            def bone(cx, cy, a, col):
                ca, sa = math.cos(a), math.sin(a); L = 9
                for s_ in (-1, 1):
                    ex, ey = cx + ca * L * s_, cy + sa * L * s_
                    for t in (-1, 1): dr.ellipse((ex - sa * 3.2 * t - 3.6, ey + ca * 3.2 * t - 3.6, ex - sa * 3.2 * t + 3.6, ey + ca * 3.2 * t + 3.6), fill=_hex(col))
                dr.line((cx - ca * L, cy - sa * L, cx + ca * L, cy + sa * L), fill=_hex(col), width=5)
            def heart(cx, cy, r, col):
                dr.ellipse((cx - r, cy - r * 0.9, cx, cy + r * 0.1), fill=_hex(col)); dr.ellipse((cx, cy - r * 0.9, cx + r, cy + r * 0.1), fill=_hex(col)); dr.polygon([(cx - r * 0.98, cy - r * 0.25), (cx + r * 0.98, cy - r * 0.25), (cx, cy + r)], fill=_hex(col))
            bone(P * 0.5, P * 0.5, 0.5, '#e8c9a2'); bone(P * 1.5, P * 1.5, -0.5, '#e8c9a2'); heart(P * 1.45, P * 0.5, 6, '#f2a9a6'); heart(P * 0.5, P * 1.5, 6, '#f2a9a6')
        return _pil_tile(path, (2 * P, 2 * P), paint), (0.38, 0.38), ('#ecd7b8', '#dcc29e')
    if style == 'clouds':
        def paint(im, dr):
            dr.rectangle((0, 0, 2 * P, 2 * P), fill=_hex('#e6def4'))
            for (cx, cy, k) in ((P * 0.55, P * 0.5, 1.0), (P * 1.5, P * 1.45, 0.85)):
                for (dx, dy, r) in ((-10, 2, 7), (0, -3, 9), (10, 1, 7), (3, 5, 7), (-4, 5, 6)): dr.ellipse((cx + dx * k - r * k, cy + dy * k - r * k, cx + dx * k + r * k, cy + dy * k + r * k), fill=_hex('#fbf9ff'))
            for (x, y) in ((P * 1.4, P * 0.4), (P * 0.4, P * 1.5)): dr.ellipse((x - 2.2, y - 2.2, x + 2.2, y + 2.2), fill=_hex('#f6d77a'))
        return _pil_tile(path, (2 * P, 2 * P), paint), (0.44, 0.44), ('#d4c8ea', '#bfb0dc')
    raise ValueError(style)


def floor_tex(style, tex_dir):
    """the floors: a picture repeated over the floor (x along the room, y into it)"""
    path = os.path.join(tex_dir, f'room_floor_{style}.png')
    if style in ('planks', 'honey'):          # long boards with staggered ends and a soft grain
        base, line, lite = (('#dcaa6c', '#c08e55', '#ecc48c') if style == 'honey' else ('#c98f58', '#a8713f', '#dca46c'))
        def paint(im, dr):
            r = random.Random(41 if style == 'honey' else 42); W, H = 512, 256
            dr.rectangle((0, 0, W, H), fill=_hex(base))
            for k in range(4):
                y = k * H / 4
                if k % 2: dr.rectangle((0, y + 6, W, y + 14), fill=_hex(lite))
                for g in range(6): yy = y + r.uniform(10, H / 4 - 6); dr.line((0, yy, W, yy + r.uniform(-3, 3)), fill=_hex(line), width=1)
                dr.rectangle((0, y, W, y + 3), fill=_hex(line))
                x = r.uniform(0, 120)
                while x < W: dr.rectangle((x, y, x + 3, y + H / 4), fill=_hex(line)); x += r.uniform(150, 230)
        return _pil_tile(path, (512, 256), paint), (2.4, 0.8)
    if style == 'herring':                    # herringbone parquet
        def paint(im, dr):
            W, H = 256, 256; dr.rectangle((0, 0, W, H), fill=_hex('#c98f58')); bh = H / 4
            for k in range(4):
                y0, dirn = k * bh, (1 if k % 2 else -1)
                for i, x in enumerate(range(-64, W + 64, 32)):
                    pts = [(x, y0 + bh), (x + 28, y0 + bh), (x + 28 + dirn * bh * 0.7, y0), (x + dirn * bh * 0.7, y0)]
                    dr.polygon(pts, fill=_hex('#d9a467' if i % 2 else '#cf9a5e'), outline=_hex('#b07a46'))
        return _pil_tile(path, (256, 256), paint), (0.7, 0.7)
    if style == 'checker':                    # cream and sage tiles
        def paint(im, dr):
            dr.rectangle((0, 0, 128, 128), fill=_hex('#f1e8d2')); dr.rectangle((0, 0, 64, 64), fill=_hex('#b9cfa6')); dr.rectangle((64, 64, 128, 128), fill=_hex('#b9cfa6'))
            for v in (0, 64): dr.line((v, 0, v, 128), fill=_hex('#e2d6bb'), width=2); dr.line((0, v, 128, v), fill=_hex('#e2d6bb'), width=2)
        return _pil_tile(path, (128, 128), paint), (0.5, 0.5)
    if style == 'terra':                      # terracotta tiles, staggered, with pale grout
        def paint(im, dr):
            r = random.Random(43); dr.rectangle((0, 0, 256, 256), fill=_hex('#f1d9c0'))
            for k in range(4):
                for x in range(-64 if k % 2 else 0, 256, 128):
                    for xx in (x, x + 256):
                        dr.rounded_rectangle((xx + 4, k * 64 + 4, xx + 124, k * 64 + 60), 6, fill=_hex('#d98b62' if r.random() < 0.5 else '#d1815a'))
        return _pil_tile(path, (256, 256), paint), (1.0, 1.0)
    # (2026-12-25) pale white-oak boards · a big cream-and-cocoa checker · blue-and-white hexagon tiles · a plaid wool carpet
    if style == 'oak':
        def paint(im, dr):
            r = random.Random(44); W, H = 512, 256
            dr.rectangle((0, 0, W, H), fill=_hex('#e9d7b8'))
            for k in range(3):
                y = k * H / 3
                for g in range(7): yy = y + r.uniform(8, H / 3 - 6); dr.line((0, yy, W, yy + r.uniform(-3, 3)), fill=_hex('#d9c29c'), width=1)
                dr.rectangle((0, y, W, y + 3), fill=_hex('#cdb38a'))
                x = r.uniform(0, 160)
                while x < W: dr.rectangle((x, y, x + 3, y + H / 3), fill=_hex('#cdb38a')); x += r.uniform(220, 300)
        return _pil_tile(path, (512, 256), paint), (2.6, 1.0)
    if style == 'cocoa':
        def paint(im, dr):
            dr.rectangle((0, 0, 128, 128), fill=_hex('#f3e7d2')); dr.rectangle((0, 0, 64, 64), fill=_hex('#8a5e44')); dr.rectangle((64, 64, 128, 128), fill=_hex('#8a5e44'))
            for v in (0, 64): dr.line((v, 0, v, 128), fill=_hex('#d9c6a6'), width=2); dr.line((0, v, 128, v), fill=_hex('#d9c6a6'), width=2)
        return _pil_tile(path, (128, 128), paint), (0.8, 0.8)
    if style == 'hex':                        # blue-and-white hexagon tiles (flat-topped, so the tile repeats: 3R wide, √3·R tall)
        R = 30; W, H = 3 * R, round(math.sqrt(3) * R)                # (the tile is two rows tall, so every other blue tile lines up)
        def paint(im, dr):
            dr.rectangle((0, 0, W, 2 * H), fill=_hex('#dfe7f0'))
            for i in range(-1, 4):
                for j in range(-1, 4):
                    cx, cy = i * 1.5 * R, j * H + (i % 2) * H / 2
                    blue = (i % 2 == 0 and j % 2 == 0)
                    pts = [(cx + math.cos(k * math.pi / 3) * (R - 2), cy + math.sin(k * math.pi / 3) * (R - 2)) for k in range(6)]
                    dr.polygon(pts, fill=_hex('#5b86c4' if blue else '#fbfdff'))
                    if not blue: dr.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=_hex('#9cbbe2'))
        return _pil_tile(path, (W, 2 * H), paint), (0.5, 0.5 * 2 * H / W)
    if style == 'plaid':
        def paint(im, dr):
            dr.rectangle((0, 0, 128, 128), fill=_hex('#c8d8b4'))
            for v in (0, 64): dr.rectangle((v, 0, v + 22, 128), fill=_hex('#b2c79a')); dr.rectangle((0, v, 128, v + 22), fill=_hex('#b2c79a'))
            for v in (0, 64): dr.rectangle((v + 8, 0, v + 14, 128), fill=_hex('#e9a28c')); dr.rectangle((0, v + 8, 128, v + 14), fill=_hex('#e9a28c'))
            for v in (32, 96): dr.line((v, 0, v, 128), fill=_hex('#f3f1e4'), width=2); dr.line((0, v, 128, v), fill=_hex('#f3f1e4'), width=2)
        return _pil_tile(path, (128, 128), paint), (0.7, 0.7)
    raise ValueError(style)


# ---- building it ----
def mats(tex_dir):
    return dict(
        trim=felt('r_trim', '#fff6e6', sheen=0.5, sub=0.05, bump=0.15, scale=90),
        beam=wood('r_beam', '#9a6e45', '#7e5735', scale=6, axis='X'),
        attic=felt('r_attic', '#b98a5c', '#ad7f52', sheen=0.4, bump=0.25, scale=70, var_scale=3),
        rafter=wood('r_rafter', '#a77a4e', '#8a613c', scale=8, axis='Z'),
        shelfwood=wood('r_shelf', '#b57a4a', '#9a6440', scale=8, axis='X'),
        logs=felt('r_logs', '#e7b67c', '#dcab70', sheen=0.4, sub=0.05, bump=0.3, scale=70, var_scale=2.5),
        logend=felt('r_logend', '#f0c891', '#e4b67a', sheen=0.4, bump=0.3, scale=60),
        logring=felt('r_logring', '#c4864e', sheen=0.3),
        siding=felt('r_siding', '#f6cf86', '#ecc074', sheen=0.4, bump=0.2, scale=80),
        sidingL=felt('r_sidingL', '#e8b86a', sheen=0.3),
        footing=felt('r_footing', '#d9cdb9', '#cbbca7', sheen=0.4, bump=0.35, scale=50),
        glass=glossy('r_glass', '#cfe8f5', rough=0.08, coat=0.4),
        curtain=felt('r_curtain', '#f3b9b0', '#e9a59c', sheen=1.0, sub=0.25, bump=0.3, scale=70),
        rod=wood('r_rod', '#9a6e45', '#7e5735', scale=10, axis='X'),
        sill=wood('r_sill', '#e8cfa4', '#d8bb8a', scale=6, axis='X'),
        shade=felt('r_shade', '#f6d79a', '#e9c47e', sheen=0.8, sub=0.5),
        bulb=glow('r_bulb', '#fff1c2', 0.0),
        cord=plain('r_cord', '#5b4a40', 0.6, 0.1),
        dark=plain('r_dark', '#3b2a2b', 0.95, 0.0),
        gold=glossy('r_gold', '#d9a64e', rough=0.25, coat=0.3),
    )


def build(lv, tex_dir, wall=None, floor=None):
    """the whole room; returns {'wall': [...], 'floor': [...], 'shell': [...], 'door': {'shut': [...], 'open': [...]}, 'lights': {...}}"""
    R = ROOMS[lv]; w = R['w']; M = mats(tex_dir); out = dict(wall=[], floor=[], shell=[], door=dict(shut=[], open=[]))
    wall = wall or R['wall']; floor = floor or R['floor']
    X0, X1 = wx(w, 14), wx(w, w - 14)                      # the back wall between the side walls
    S = lambda *obs: out['shell'].extend(obs) or obs[-1]

    # ---------- the back wall, with holes for the windows and the door ----------
    out['wall'] += back_wall(lv, wall, M, tex_dir)

    # ---------- the floor ----------
    out['floor'].append(make_floor(lv, floor, tex_dir)); out['M'] = M

    # ---------- the shell ----------
    # skirting board along the foot of the back wall
    S(_rbox('rm_skirt', M['trim'], ((X0 + X1) / 2, -0.025, 0.045), (X1 - X0, 0.05, 0.09), bevel=0.01))
    # the ceiling ledge (the beam in section) and the attic above it: a back wall with a round window, rafters, the roof in section
    top = WALL_H; peak = (300 + R['peak']) / KB                 # the roof's apex, above F0 (paper: C - peak)
    S(_rbox('rm_ledge', M['beam'], ((X0 + X1) / 2, -LEDGE / 2, top + 0.06), (wx(w, w + 8) - wx(w, -8), LEDGE, 0.12), bevel=0.015))
    half = (wx(w, w + 6) - wx(w, -6)) / 2
    tri = [(-half, 0), (half, 0), (0, peak - top - 0.12)]
    S(shape_prism('rm_attic', tri, 0.05, M['attic'], loc=(0, 0.0, top + 0.12)))
    for k in range(1, 9):                                          # rafters, up the attic wall
        x = -half + k * 2 * half / 9; h = (peak - top - 0.14) * (1 - abs(x) / half)
        if h > 0.05: S(_rbox('rm_rafter', M['rafter'], (x, -0.03, top + 0.12 + h / 2), (0.06, 0.04, h), bevel=0.01))
    S(_rbox('rm_purlin', M['rafter'], (0, -0.04, top + 0.42), (2 * half * 0.86, 0.05, 0.07), bevel=0.01))
    rz = top + 0.12 + (peak - top - 0.12) * 0.48                  # the little round attic window
    S(prim('torus', 'rm_owin', M['trim'], (0, -0.04, rz), (1, 1, 1), (math.pi / 2, 0, 0), major_radius=0.105, minor_radius=0.03))
    S(prim('cyl', 'rm_owinG', M['glass'], (0, -0.03, rz), (0.1, 0.1, 0.015), (math.pi / 2, 0, 0), vertices=32))
    S(_rbox('rm_owinB', M['trim'], (0, -0.05, rz), (0.19, 0.02, 0.025), bevel=0.005))
    # the roof boards in section, with rounded tiles along them
    roof = felt(f'r_roof{lv}', R['roof'], R['roofD'], sheen=0.5, sub=0.05, bump=0.25, scale=70, var_scale=3)
    roofD = felt(f'r_roofD{lv}', R['roofD'], sheen=0.4, sub=0.05)
    run = half + 16 / KB; rise = peak - top - 0.06; ang = math.atan2(rise, run); Lr = math.hypot(run, rise)
    for s in (-1, 1):
        cx, cz = s * run / 2, top + 0.06 + rise / 2
        S(_rbox('rm_roof', roof, (cx, -LEDGE / 2 + 0.02, cz + 0.1), (Lr + 0.1, LEDGE + 0.1, 0.19), rot=(0, s * ang, 0), bevel=0.03))
        for k in range(1, 12):
            u = k / 12; p = Vector((s * run * u, -LEDGE - 0.03, top + 0.06 + rise * (1 - u) + 0.16))
            S(prim('sphere', 'rm_tile', roofD, tuple(p), (0.045, 0.02, 0.045), segments=16, ring_count=8))
    # the side walls in section
    for side in (-1, 1):
        xa, xb = (wx(w, -2), wx(w, 14)) if side < 0 else (wx(w, w - 14), wx(w, w + 2))
        cx = (xa + xb) / 2; t = xb - xa
        if R['side'] == 'logs':
            S(_rbox('rm_side', M['logs'], (cx, -FD / 2, top / 2 + 0.03), (t, FD, top + 0.06), bevel=0.01))
            n = int((top) / (22 / KB))
            for k in range(n):
                z = 0.1 + k * 22 / KB
                S(prim('cyl', 'rm_logend', M['logend'], (cx, -FD - 0.005, z), (t * 0.5, t * 0.62, 0.02), (math.pi / 2, 0, 0), vertices=24))
                S(prim('cyl', 'rm_logring', M['logring'], (cx, -FD - 0.02, z), (t * 0.23, t * 0.3, 0.01), (math.pi / 2, 0, 0), vertices=20))
        else:
            S(_rbox('rm_side', M['siding'], (cx, -FD / 2, top / 2 + 0.03), (t, FD, top + 0.06), bevel=0.01))
            for k in range(int(top / (14 / KB))):
                S(_rbox('rm_sideL', M['sidingL'], (cx, -FD - 0.004, 0.08 + k * 14 / KB), (t * 0.9, 0.01, 0.012), bevel=0.003))
    # the floor in section: a beam, then a stone footing
    S(_rbox('rm_beamF', M['beam'], ((X0 + X1) / 2, -FD - 0.02, -0.06 - 0.0), (wx(w, w + 4) - wx(w, -4), 0.06, 12 / KB), bevel=0.015))
    S(_rbox('rm_footing', M['footing'], ((X0 + X1) / 2, -FD + 0.06, -12 / KB - 6 / KB), (wx(w, w + 8) - wx(w, -8), 0.22, 12 / KB), bevel=0.02))   # (only a strip at the front: the floor layer is drawn without the shell)
    # windows: frame, glazing bars, sill, curtains on a rod
    for win in R['windows']:
        x0, x1 = wx(w, win['x'] - win['w'] / 2), wx(w, win['x'] + win['w'] / 2)
        zt, zb = wz(300 - win['top']), wz(300 - win['top'] - win['h'])
        cx, ww, hh = (x0 + x1) / 2, x1 - x0, zt - zb; fr = 6 / KB
        for (dx, dz, sx, sz) in ((0, hh / 2 + fr / 2, ww + 2 * fr, fr), (0, -hh / 2 - fr / 2, ww + 2 * fr, fr), (-ww / 2 - fr / 2, 0, fr, hh), (ww / 2 + fr / 2, 0, fr, hh)):
            S(_rbox('rm_wframe', M['trim'], (cx + dx, -0.03, (zt + zb) / 2 + dz), (sx, 0.08, sz), bevel=0.01))
        S(_rbox('rm_wbarV', M['trim'], (cx, 0.0, (zt + zb) / 2), (4 / KB, 0.04, hh), bevel=0.005))
        S(_rbox('rm_wbarH', M['trim'], (cx, 0.0, (zt + zb) / 2), (ww, 0.04, 4 / KB), bevel=0.005))
        S(_rbox('rm_sill', M['sill'], (cx, -0.08, zb - fr - 0.02), (ww + 24 / KB, 0.16, 7 / KB), bevel=0.012))
        S(_rbox('rm_rod', M['rod'], (cx, -0.09, zt + 11 / KB), (ww + 32 / KB, 0.025, 0.025), bevel=0.01))
        for s in (-1, 1):                                          # gathered curtains, a few soft folds each
            ccx = cx + s * (ww / 2 + 8 / KB)
            for k in range(-2, 3):
                S(_rbox('rm_curt', M['curtain'], (ccx + k * 0.028 + s * 0.01, -0.1 - (k % 2) * 0.015, zt + 0.06 - hh * 0.38), (0.034, 0.03, hh * 0.85 + 0.06), rot=(0, s * 0.05, 0), bevel=0.012))
            S(_rbox('rm_tie', M['rod'], (ccx + s * 0.01, -0.13, zb + hh * 0.2), (0.17, 0.02, 0.02), bevel=0.008))
    # the door frame (the door itself is its own layer: it opens)
    d = R['door']; dx = wx(w, d['x']); dy = -0.045                                          # (in front of the round logs, and of the panelling's rail)
    fr_ = S(shape_prism('rm_dframe', arch((d['w'] + 12) / KB, (d['h'] + 6) / KB - (d['w'] + 12) / KB / 2), 0.04, M['trim'], loc=(dx, -0.035 + dy, 0.0), bevel=0.01))
    cu = shape_prism('rm_dframeCut', arch(d['w'] / KB, d['h'] / KB - d['w'] / KB / 2), 0.2, None, loc=(dx, -0.1 + dy, -0.05)); cu.hide_render = True
    m_ = fr_.modifiers.new('hole', 'BOOLEAN'); m_.operation = 'DIFFERENCE'; m_.object = cu; m_.solver = 'EXACT'
    # the door: shut (painted planks, gold knob) and open (just the leaf, swung back: the doorway is left empty, so the game's
    # outside shows through it as it does through the windows — user, 2026-12-07; the dark doorway and its slice of green went)
    dcol = felt(f'r_door{lv}', d['col'], d['colD'], sheen=0.5, sub=0.05, bump=0.2, scale=80, var_scale=4); dw, dh = d['w'] / KB, d['h'] / KB
    out['door']['shut'].append(shape_prism('rm_door', arch(dw, dh - dw / 2), 0.03, dcol, loc=(dx, -0.055 + dy, 0.0), bevel=0.008))
    for k in (1, 2, 3):
        out['door']['shut'].append(_rbox('rm_doorL', felt(f'r_doorL{lv}', d['colD'], sheen=0.3), (dx - dw / 2 + k * dw / 4, -0.073 + dy, (dh - dw / 2) / 2), (0.012, 0.006, dh - dw / 2 - 0.04), bevel=0.003))
    out['door']['shut'].append(ball('rm_knob', M['gold'], (dx + dw / 2 - 10 / KB, -0.085 + dy, dh * 0.45), 0.026))
    # out['door']['open'].append(shape_prism('rm_doorway', arch(dw, dh - dw / 2), 0.02, M['dark'], loc=(dx, -0.02 + dy, 0.0)))
    # out['door']['open'].append(_rbox('rm_doorOut', felt('r_doorOut', '#a6d878', sheen=0.5), (dx + 6 / KB, -0.035 + dy, (dh * 0.42) / 2), (dw - 24 / KB, 0.01, dh * 0.42)))
    out['door']['open'].append(_rbox('rm_doorLeaf', dcol, (dx - dw / 2 + 5 / KB, -0.12 + dy, (dh - dw / 2 + dw / 2) / 2), (10 / KB, 0.2, dh - 0.02), bevel=0.008))
    # the lamp hanging from the ledge
    lx = wx(w, R['lamp'])
    S(prim('cyl', 'rm_cord', M['cord'], (lx, -0.2, top - 15 / KB), (0.006, 0.006, 15 / KB), vertices=8))
    shade = prim('cone', 'rm_shade', M['shade'], (lx, -0.2, top - 38 / KB), (1, 1, 1), radius1=18 / KB, radius2=9 / KB, depth=16 / KB, vertices=32)
    sol = shade.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.008
    shade.visible_shadow = False                                  # (its shadow made a hard bow-tie of light on the wall)
    S(shade)
    bulb = prim('sphere', 'rm_bulb', M['bulb'], (lx, -0.2, top - 47 / KB), (0.04, 0.04, 0.04), segments=16, ring_count=8); S(bulb)
    L = bpy.data.lights.new('roomLamp', 'POINT'); L.color = lin('#ffcf8a')[:3]; L.shadow_soft_size = 0.35; L.energy = 0
    lo = bpy.data.objects.new('roomLamp', L); link(lo); lo.location = (lx, -0.2, top - 52 / KB)
    out['lights'] = dict(lamp=lo, bulb=M['bulb'])
    return out


def make_floor(lv, style, tex_dir):
    """the floor in one of the styles (a box whose top is the floor, z = 0)"""
    w = ROOMS[lv]['w']; X0, X1 = wx(w, 14), wx(w, w - 14)
    png, tile = floor_tex(style, tex_dir)
    fm = tex_mat(f'r_floor_{style}', png, tile, plane='XY', sheen=0.3, rough=0.7, bump=0.2, coat=0.15 if style in ('checker', 'terra') else 0.05)
    return _rbox('rm_floor', fm, ((X0 + X1) / 2 + 0, -FD / 2, -0.06), (wx(w, w + 2) - wx(w, -2), FD, 0.12), bevel=0.01)


def back_wall(lv, style, M, tex_dir):
    """the back wall's face, between the side walls, from the floor to the ledge, with holes for the windows and the door"""
    R = ROOMS[lv]; w = R['w']; X0, X1 = wx(w, 14), wx(w, w - 14); obs = []
    # an outline with holes: build the wall as a thin box, then cut the holes with booleans
    if style == 'logs':
        lm = M['logs']; n = int(WALL_H / (22 / KB)) + 1
        base = _rbox('rw_back', felt('rw_logsBack', '#c99560', sheen=0.3), ((X0 + X1) / 2, 0.06, WALL_H / 2), (X1 - X0, 0.04, WALL_H), bevel=0.0)
        obs.append(base)
        for k in range(n):
            z = 11 / KB + k * 22 / KB
            if z > WALL_H + 0.05: break
            lg = prim('cyl', 'rw_log', lm, ((X0 + X1) / 2, 0.0, z), (11.5 / KB, 0.07, (X1 - X0) / 2), (0, math.pi / 2, 0), vertices=24)
            lg.rotation_euler = (0, math.pi / 2, 0); obs.append(lg)
    else:
        png, tile, (wcol, wline) = wallpaper(style, tex_dir)
        pm = tex_mat(f'rw_paper_{style}', png, tile, plane='XZ', sheen=0.35, rough=0.9, bump=0.12)
        obs.append(_rbox('rw_paper', pm, ((X0 + X1) / 2, 0.0, (WALL_H + WAIN) / 2), (X1 - X0, 0.04, WALL_H - WAIN), bevel=0.0))
        wm = felt(f'rw_wain_{style}', wcol, sheen=0.4, bump=0.15, scale=90); lm_ = felt(f'rw_wainL_{style}', wline, sheen=0.3)
        obs.append(_rbox('rw_wain', wm, ((X0 + X1) / 2, -0.01, WAIN / 2), (X1 - X0, 0.05, WAIN), bevel=0.005))
        x = X0 + 10 / KB
        while x < X1 - 0.02:
            obs.append(_rbox('rw_wainL', lm_, (x, -0.037, WAIN / 2 - 2 / KB), (2.2 / KB, 0.006, WAIN - 8 / KB), bevel=0.002)); x += 26 / KB
        obs.append(_rbox('rw_rail', M['trim'], ((X0 + X1) / 2, -0.04, WAIN + 3 / KB), (X1 - X0, 0.04, 6 / KB), bevel=0.008))
    # the holes: windows and the door
    cutters = []
    for win in R['windows']:
        x0, x1 = wx(w, win['x'] - win['w'] / 2), wx(w, win['x'] + win['w'] / 2)
        zt, zb = wz(300 - win['top']), wz(300 - win['top'] - win['h'])
        cutters.append(_rbox('rw_cut', None, ((x0 + x1) / 2, 0.0, (zt + zb) / 2), (x1 - x0, 0.6, zt - zb), bevel=0.0))
    d = R['door']; dw, dh = d['w'] / KB, d['h'] / KB
    c = shape_prism('rw_cutD', arch(dw, dh - dw / 2), 0.6, None, loc=(wx(w, d['x']), -0.3, -0.05)); cutters.append(c)
    for ob in obs:
        for cu in cutters:
            m = ob.modifiers.new('hole', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cu; m.solver = 'EXACT'
    for cu in cutters: cu.hide_render = True; cu.hide_viewport = False
    return obs
