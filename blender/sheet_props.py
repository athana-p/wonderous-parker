# A design sheet of the yard's things for the user to look at before the big render: each prop as rendered at
# Parker's spot (render_variants.py parts=props tods=day), on a snowy ground, Parker beside the first ones for size.
# usage: python3 sheet_props.py RENDER_OUT PARKER_FRAME OUT.png      (needs Pillow; the normal python)
import sys, os, json
from PIL import Image, ImageDraw, ImageFont

OUT, PK, DEST = sys.argv[1], sys.argv[2], sys.argv[3]
meta = json.load(open(os.path.join(OUT, 'meta.json'))); spot = meta['spot']
NAMES = [('ball0', '球'), ('duck', '小鸭'), ('bone', '骨头'), ('rope', '绳子'), ('bubbles', '泡泡机'), ('sprinkler', '洒水器'), ('yarn', '毛线球'), ('temari', '手鞠'),
         ('kite', '风筝'), ('giftbox', '礼物盒'), ('dish_sparrow', '碟·麻雀'), ('dish_squirrel', '碟·松鼠'), ('dish_cat', '碟·猫'), ('card', '明信片'), ('twig', '树枝'),
         ('snowman0_0', '雪人 0'), ('snowman1_0', '雪人 1'), ('snowman2_0', '雪人 2'), ('snowman3_0', '雪人 3'), ('snowman3_1', '化了一点'), ('snowman3_2', '快化完'), ('snowmanGone', '化完'),
         ('gift_feather', '羽毛'), ('gift_pinecone', '松果'), ('gift_pebble', '石子'), ('gift_flower', '小花'), ('gift_clover', '四叶草'), ('gift_bluefeather', '蓝羽毛'),
         ('gift_walnut', '核桃'), ('gift_yarnbit', '毛线头'), ('gift_button', '纽扣'), ('gift_goldacorn', '金橡果'), ('gift_bell', '铃铛'),
         ('heart', '爱心'), ('z', 'z'), ('puff', '叹气'), ('sparkle', '闪光')]
cw, ch, cols = 230, 250, 8
rows = (len(NAMES) + 1 + cols - 1) // cols
sheet = Image.new('RGB', (cw * cols, ch * rows), '#eef1f7'); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 22)
except Exception: font = ImageFont.load_default()
S = 0.55            # everything at the same scale (as in the game at Parker's spot), so sizes compare
def cell(i, im, crop, label):
    x, y = (i % cols) * cw, (i // cols) * ch
    dr.rounded_rectangle((x + 6, y + 6, x + cw - 6, y + ch - 6), 14, fill='#f8f9fc')
    gx, gy = x + cw / 2, y + ch - 50                         # the ground point of the spot
    im = im.resize((max(1, int(im.width * S)), max(1, int(im.height * S))))
    sheet.paste(im, (int(gx + (crop[0] - spot[0]) * S), int(gy + (crop[1] - spot[1]) * S)), im)
    dr.text((x + (cw - dr.textlength(label, font=font)) / 2, y + ch - 38), label, fill='#5b3f37', font=font)
pk = Image.open(PK).convert('RGBA'); cell(0, pk, meta['pk']['crop'], '帕克（比大小）')
for i, (n, label) in enumerate(NAMES):
    p = os.path.join(OUT, 'pk_day', f'pp_{n}.png')
    if os.path.exists(p): cell(i + 1, Image.open(p).convert('RGBA'), meta['props'][n], label)
sheet.save(DEST); print('sheet', len(NAMES))
