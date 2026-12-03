# After rendering: turn the PNGs into WebP (much smaller for phones), keeping transparency. Removes the PNGs it converted.
# usage: python3 pack_webp.py IMG_DIR       (needs Pillow; the normal python)
import sys, os, glob
from PIL import Image
d = sys.argv[1]
for p in sorted(glob.glob(os.path.join(d, '*.png'))):
    im = Image.open(p); q = 82 if os.path.basename(p) == 'yard_far.png' else 88
    out = p[:-4] + '.webp'; im.save(out, 'WEBP', quality=q, method=6)
    print(os.path.basename(out), os.path.getsize(p) // 1024, '->', os.path.getsize(out) // 1024, 'KB'); os.remove(p)
