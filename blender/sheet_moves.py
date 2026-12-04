# A model sheet of Parker's moves: one picture of each pose on a soft studio background, for checking before the
# big render. usage: python sheet_moves.py OUT_DIR [names,comma,separated]
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from lib import *
import parker

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
# (name, label, face, mouth, heading in degrees, pose)
MOVES = [
    ('walk_front', '朝镜头走', 'open', 'smile', -178, dict(walk=1, phase=0.8, wag=1)),
    ('walk_back', '背对镜头走', 'open', 'smile', 2, dict(walk=1, phase=0.8, wag=1)),
    ('turn', '转身', 'open', 'open', -176, dict(wag=1)),
    ('look', '东张西望', 'open', 'smile', -150, dict(yaw=0.6, pitch=-0.15)),
    ('sniff', '低头闻', 'open', 'smile', -128, dict(pitch=0.7, drop=0.05, lean=0.03)),
    ('sit_happy', '坐着开心', 'happy', 'open', -138, dict(sit=1, wag=1, ears=0.2)),
    ('sit_content', '眯眼满足', 'sleep', 'smile', -138, dict(sit=1, tilt=0.12)),
    ('sit_sleepy', '困了', 'sleepy', 'smile', -138, dict(sit=1, pitch=0.14)),
    ('sit_calm', '坐着', 'open', 'open', -138, dict(sit=1, wag=1)),
    ('yawn', '打哈欠', 'sleep', 'yawn', -150, dict(sit=1, pitch=-0.25)),
    ('belly', '翻肚皮', 'happy', 'open', -140, dict(lie=0.2, roll=-1.85, legup=1, spread=0.6, tilt=0.9, yaw=-0.6, wag=1)),
    ('flat', '热得摊成一片', 'sleepy', 'open', -150, dict(lie=1, splay=1, drop=0.24, pitch=0.3)),
    ('bow', '玩耍鞠躬', 'open', 'open', -118, dict(bow=1, pitch=-0.35, wag=1)),
    ('stretch', '伸懒腰', 'sleep', 'smile', -108, dict(hindback=1.5, lean=0.08, pitch=-0.25, bow=0.15)),
    ('shake', '甩水', 'squint', 'open', -165, dict(twist=0.35, tilt=0.3, ears=0.45)),
    ('bat', '抬爪拍', 'open', 'smile', -128, dict(paw=1.3, pitch=0.35, lean=-0.03)),
    ('tug', '拔河往后拽', 'squint', 'smile', -108, dict(lean=-0.08, bow=0.45, pitch=0.2)),
    ('nosepush', '鼻子拱球', 'happy', 'smile', -122, dict(pitch=0.72, lean=0.06, drop=0.04, wag=1)),
]
reset(); sc = scene()
prim('plane', 'ground', vinyl('floor', '#b7c8e3', rough=0.8, sub=0, coat=0, sheen=0), (0, 0, 0), (8, 8, 1), size=1)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = lin('#c3d2ea'); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
def area(name, loc, size, col, energy):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.color = lin(col)[:3]; l.energy = energy
    o = bpy.data.objects.new(name, l); link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 0.5)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area('key', (-2.4, -3.0, 3.2), 3.0, '#fff1e6', 380); area('fill', (2.6, -2.4, 1.6), 3.0, '#f4f6ff', 170); area('rim', (1.5, 2.6, 2.4), 2.0, '#fff0ea', 160)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); sc.camera = cam; cam.data.lens = 105
cam.location = (0, -6.0, 1.45); cam.rotation_euler = (math.radians(82.5), 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 420; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -1.5
built = None
for name, label, face, mouth, hd, kw in MOVES:
    if ONLY and name not in ONLY: continue
    if built != (face, mouth):
        for o in list(bpy.data.objects):
            if o.name.startswith('pk_'): bpy.data.objects.remove(o, do_unlink=True)
        P = parker.build(face, mouth, tex_dir=OUT); built = (face, mouth)
    kw = dict(kw); kw.setdefault('wag', 0); kw['wag'] = kw['wag'] * math.pi / 2
    parker.pose(P, heading=math.radians(hd), **kw)
    sc.render.filepath = os.path.join(OUT, name + '.png'); t = time.time(); bpy.ops.render.render(write_still=True); print('rendered', name, round(time.time() - t, 1), flush=True)

# one sheet with a label under each picture (needs Pillow in this python)
from PIL import Image, ImageDraw, ImageFont
done = [(n, l) for n, l, *_ in MOVES if os.path.exists(os.path.join(OUT, n + '.png'))]
cols = 4; cw, ch = 300, 336; rows = (len(done) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cw, rows * ch), '#eef2f8'); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 24)
except Exception: font = ImageFont.load_default()
for i, (n, l) in enumerate(done):
    im = Image.open(os.path.join(OUT, n + '.png')).convert('RGB').resize((cw, cw)); x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x, y)); tw = dr.textlength(l, font=font); dr.text((x + (cw - tw) / 2, y + cw + 4), l, fill='#5b3f37', font=font)
sheet.save(os.path.join(OUT, 'moves_sheet.png')); print('sheet', len(done))
