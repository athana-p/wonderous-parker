# A design sheet of Parker's twelve outfits for the user to look at before the big render: each in four of his frames
# (render_variants.py parts=pk tods=day frames=sit0,walk2,walkf2,lie0,stiff fits=… into ROOT/fit_{id}).
# usage: python3 sheet_outfits.py ROOT DEST
import sys, os
from PIL import Image, ImageDraw, ImageFont
ROOT, DEST = sys.argv[1], sys.argv[2]
FITS = [('happi', '祭典法被'), ('thai', '泰式丝绸小背心'), ('breton', '巴黎海魂衫'), ('sweater', '瑞士雪花毛衣'), ('pharaoh', '法老头巾'), ('penguin', '企鹅小斗篷'),
        ('flower', '台湾大花布背心'), ('hanten', '冬日半缠棉袄'), ('songkran', '泼水节花衬衫'), ('raincoat', '小黄雨衣'), ('tiedye', '大理扎染小斗篷'), ('bluecloth', '蓝印花布小褂')]
FR = ['sit0', 'walk2', 'walkf2', 'lie0', 'stiff']
S = 1.0; cw, ch, top = 240, 250, 40; bw = cw * len(FR) + 20
try: font = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 26)
except Exception: font = ImageFont.load_default()
sheet = Image.new('RGB', (bw * 2 + 10, (ch + top + 10) * 6 + 10), '#eef1f7'); dr = ImageDraw.Draw(sheet)
for i, (fid, name) in enumerate(FITS):
    x0, y0 = 10 + (i % 2) * bw, 10 + (i // 2) * (ch + top + 10)
    dr.rounded_rectangle((x0, y0, x0 + bw - 14, y0 + ch + top), 14, fill='#f8f9fc')
    dr.text((x0 + 14, y0 + 6), name, fill='#5b3f37', font=font)
    for j, f in enumerate(FR):
        p = os.path.join(ROOT, 'fit_' + fid, 'pk_day', f'pk_{f}.png')
        if not os.path.exists(p): continue
        im = Image.open(p).convert('RGBA'); bb = im.getchannel('A').point(lambda a: 255 if a > 200 else 0).getbbox(); im = im.crop((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4))   # Parker, not his shadow
        k = min(S, (cw - 10) / im.width, (ch - 10) / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        sheet.paste(im, (int(x0 + 6 + j * cw + (cw - im.width) / 2), int(y0 + top + ch - im.height)), im)
sheet.save(DEST); print('sheet', sheet.size)
