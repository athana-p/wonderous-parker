# A design sheet of the three houses in the yard, seen through the game's camera, with Parker sitting by the door for
# scale: one picture per house per look. usage: python sheet_houses.py OUT_DIR [looks=spring_day,winter_dusk] [houses=1,2,3]
import sys, os, runpy, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
A = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
LOOKS = A.get('looks', 'spring_day,winter_dusk').split(','); HOUSES = [int(h) for h in A.get('houses', '1,2,3').split(',')]
DOOR = {1: (0.75, -1.5), 2: (0.9, -1.4), 3: (0.6, -2.0)}       # where Parker sits, beside each door
shots = []
for lv in HOUSES:
    for lk in LOOKS:
        season, tod = lk.split('_')
        argv = ['render_variants.py', OUT, f'seasons={season}', 'parts=none', f'house={lv}']
        sys.argv = argv
        for m in [k for k in sys.modules if k in ('yard', 'parker', 'lib')]: del sys.modules[m]
        g = runpy.run_path(os.path.join(HERE, 'render_variants.py'), run_name='sheet')
        import parker
        P = parker.build('open', 'smile', tex_dir=os.environ.get('TEX_DIR', OUT))
        x, y = DOOR[lv]; parker.pose(P, sit=1, heading=math.radians(-150), x=x, y=y)
        g['look'](tod); sc = g['sc']
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = 0.17, 0.72; sc.render.border_min_y, sc.render.border_max_y = 0.2, 0.68
        path = os.path.join(OUT, f'house{lv}_{lk}.png'); g['render'](path, 48, 1560, 1688); shots.append((lv, lk, path))
from PIL import Image, ImageDraw, ImageFont
ims = [Image.open(p).convert('RGB') for *_, p in shots]; w, h = ims[0].size; s = 520 / w; cw, ch = int(w * s), int(h * s)
sheet = Image.new('RGB', (cw * len(LOOKS), (ch + 40) * len(HOUSES)), '#f3efe8'); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 24)
except Exception: font = ImageFont.load_default()
NAME = {1: '1 狗屋', 2: '2 小木屋', 3: '3 大房子'}; LK = {'spring_day': '春天白天', 'winter_dusk': '冬天傍晚', 'winter_day': '冬天白天', 'spring_dusk': '春天傍晚', 'winter_night': '冬天夜里', 'spring_night': '春天夜里'}
for (lv, lk, _), im in zip(shots, ims):
    c, r = LOOKS.index(lk), HOUSES.index(lv); x, y = c * cw, r * (ch + 40)
    sheet.paste(im.resize((cw, ch)), (x, y)); t = f'{NAME[lv]} · {LK.get(lk, lk)}'; dr.text((x + (cw - dr.textlength(t, font=font)) / 2, y + ch + 6), t, fill='#5b3f37', font=font)
sheet.save(os.path.join(OUT, 'houses_sheet.png')); print('sheet', len(shots))
