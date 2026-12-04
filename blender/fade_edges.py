# After rendering: soften each sprite's shadow toward the edges of its crop, so no hard edge shows on the snow.
# usage: python3 fade_edges.py IMG_DIR [pattern band]      (needs Pillow; run with the normal python, not the bpy one)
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

# optional: a file pattern and a band width, e.g. the house layers: python3 fade_edges.py OUT 'house*.png' 90
pats = [sys.argv[2]] if len(sys.argv) > 2 else ['pk_*.png', 'dandy.png']; band = int(sys.argv[3]) if len(sys.argv) > 3 else 48
for p in sorted(sum((glob.glob(os.path.join(sys.argv[1], q)) for q in pats), [])):
    fade(p, band); print('faded', os.path.basename(p))
