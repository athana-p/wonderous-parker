# After rendering: soften each sprite's shadow toward the edges of its crop, so no hard edge shows on the snow.
# usage: python3 fade_edges.py IMG_DIR      (needs Pillow; run with the normal python, not the bpy one)
import sys, glob, os
from PIL import Image

def fade(path, band=48):
    im = Image.open(path).convert('RGBA'); w, h = im.size; px = im.load()
    for y in range(h):
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y)
            if d >= band: continue
            r, g, b, a = px[x, y]
            if a == 0: continue
            k = d / band; k = k * k * (3 - 2 * k)
            px[x, y] = (r, g, b, int(a * k))
    im.save(path, optimize=True)

for p in sorted(glob.glob(os.path.join(sys.argv[1], 'pk_*.png')) + glob.glob(os.path.join(sys.argv[1], 'dandy.png'))):
    fade(p); print('faded', os.path.basename(p))
