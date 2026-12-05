# A design sheet of the small visitors for the user to look at before the big render: each as rendered at Parker's spot
# (render_variants.py parts=props tods=day frames=…), all at the same scale as Parker beside them, then the small ones close up.
# usage: python3 sheet_visitors.py RENDER_OUT PARKER_FRAME OUT.png      (needs Pillow; the normal python)
import sys, os, json
from PIL import Image, ImageDraw, ImageFont

OUT, PK, DEST = sys.argv[1], sys.argv[2], sys.argv[3]
meta = json.load(open(os.path.join(OUT, 'meta.json'))); spot = meta['spot']
ROW1 = [('cat_sit', '猫 · 坐'), ('cat_blink', '猫 · 眨眼'), ('cat_swat', '猫 · 拍爪'), ('cat_eat', '猫 · 吃'), ('cat_walk0', '猫 · 走')]
ROW2 = [('squirrel_sit', '松鼠 · 坐'), ('squirrel_nibble', '松鼠 · 啃'), ('squirrel_hop0', '松鼠 · 蹲'), ('squirrel_hop1', '松鼠 · 跳'), ('mg_cat', '猫送的'), ('mg_squirrel', '松鼠送的'), ('mg_sparrow', '麻雀送的')]
CLOSE = [('sparrow0', '麻雀 · 站'), ('sparrow1', '麻雀 · 啄'), ('sparrow2', '麻雀 · 飞'), ('sparrow3', '麻雀 · 飞'), ('nest_empty', '窝 · 空'), ('nest_in', '窝 · 在家'), ('nest_sing', '窝 · 唱歌'), ('nest_sleep', '窝 · 睡觉')]
cw, ch, cols = 230, 280, 8
sheet = Image.new('RGB', (cw * cols, ch * 3 + 50), '#eef1f7'); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 22)
except Exception: font = ImageFont.load_default()
def cell(i, row, im, crop, label, S, y0=0):
    x, y = i * cw, row * ch + y0
    dr.rounded_rectangle((x + 6, y + 6, x + cw - 6, y + ch - 6), 14, fill='#f8f9fc')
    gx, gy = x + cw / 2, y + ch - 50
    im = im.resize((max(1, int(im.width * S)), max(1, int(im.height * S))))
    sheet.paste(im, (int(gx + (crop[0] - spot[0]) * S), int(gy + (crop[1] - spot[1]) * S)), im)
    dr.text((x + (cw - dr.textlength(label, font=font)) / 2, y + ch - 38), label, fill='#5b3f37', font=font)
def load(n): p = os.path.join(OUT, 'pk_day', f'pp_{n}.png'); return Image.open(p).convert('RGBA') if os.path.exists(p) else None
S = 0.5
pk = Image.open(PK).convert('RGBA')
for r, row in enumerate((ROW1, ROW2)):
    cell(0, r, pk, meta['pk']['crop'], '帕克（比大小）', S)
    for i, (n, label) in enumerate(row):
        im = load(n)
        if im: cell(i + 1, r, im, meta['props'][n], label, S)
dr.text((16, 2 * ch + 10), '麻雀和窝：放大 2 倍看', fill='#5b3f37', font=font)
for i, (n, label) in enumerate(CLOSE):
    im = load(n)
    if im: cell(i, 2, im, meta['props'][n], label, S * 2, 40)
sheet.save(DEST); print('sheet')
