# One-off repair for the Parker frames rendered before render_variants.py hid the yard near his spot: three paw prints of
# the snow trail lay next to it and darkened the shadow catcher, so every frame carried three little dark dots that
# walked around with him. The dots sit on the same pixels in every frame (same camera, same crop), so: find them from
# all frames together, then fill each one in from the shadow just around it (only where it is shadow, not Parker).
# usage: python3 fix_prints.py IMG3D_DIR      (needs Pillow + numpy; rewrites the pk_*/pk_*.webp files in place)
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter

D = sys.argv[1]
files = [f for f in sorted(glob.glob(os.path.join(D, 'pk_*', 'pk_*.webp')))]
def load(f): return np.array(Image.open(f).convert('RGBA')).astype(np.int32)
def bumps(a):                       # dark pixels whose alpha stands above the smoothed shadow around them
    med = np.array(Image.fromarray(a[:, :, 3].astype(np.uint8)).filter(ImageFilter.MedianFilter(11))).astype(np.int32)
    return (a[:, :, :3].mean(2) < 90) & (a[:, :, 3] - med > 12)
count = None
for f in files:
    b = bumps(load(f)).astype(np.int32); count = b if count is None else count + b
def grow(m, r):
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1)); return np.array(im) > 0
spots = grow(count > len(files) * 0.15, 2)          # on in many frames: the prints, not Parker's own shading
# split into blobs so each is filled from its own surroundings
lab = np.zeros(spots.shape, np.int32); n = 0
for y, x in zip(*np.nonzero(spots)):
    if lab[y, x]: continue
    n += 1; st = [(y, x)]; lab[y, x] = n
    while st:
        cy, cx = st.pop()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < spots.shape[0] and 0 <= nx < spots.shape[1] and spots[ny, nx] and not lab[ny, nx]: lab[ny, nx] = n; st.append((ny, nx))
print('spots', n, int(spots.sum()), 'px')
def smooth_fill(alpha, fill, keep):
    # the shadow fades across a spot, so fill it smoothly from its edges (repeated averaging of the neighbours, a
    # Laplace fill); pixels of Parker himself (`keep` False) don't count as neighbours
    v = alpha.astype(np.float64); v[fill] = 0; w = keep.astype(np.float64)
    for _ in range(400):
        s = np.zeros_like(v); c = np.zeros_like(v)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s += np.roll(v * w, (dy, dx), (0, 1)); c += np.roll(w, (dy, dx), (0, 1))
        v[fill] = (s[fill] / np.maximum(c[fill], 1e-6))
    return np.clip(np.round(v), 0, 255).astype(np.int32)
for f in files:
    a = load(f); dark = a[:, :, :3].mean(2) < 90
    fill = spots & dark
    if fill.any():
        a[:, :, 3] = smooth_fill(a[:, :, 3], fill, dark | (a[:, :, 3] == 0))
        a[fill, :3] = 0                                   # the shadow is plain black; its strength is all in the alpha
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(f, 'WEBP', quality=88, method=6)
print('fixed', len(files))
