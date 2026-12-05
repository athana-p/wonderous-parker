# Fingerprint the game's pictures, so phones keep them between versions and fetch again only what changed.
# usage: python3 blender/stamp_rev.py [IMG_DIR]       (default img3d; run it after any change to the pictures, before committing)
# meta.rev[group] = 8 hex digits from the bytes of the group's files. A group is a folder (pk_day/, pk_day/fit_happi/ ...)
# or, for a file straight in img3d, the file itself. The game asks for img3d/<file>?r=<rev>; the service worker keeps the
# pictures in a cache of their own (not wiped by a new version), so a new rev is a new address and is the only thing fetched.
import sys, os, json, hashlib
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'img3d')
groups = {}
for root, dirs, files in os.walk(D):
    dirs.sort()
    for f in sorted(files):
        if f == 'meta.json' or not f.endswith(('.webp', '.png', '.jpg')): continue
        rel = os.path.relpath(os.path.join(root, f), D).replace(os.sep, '/')
        key = rel.rsplit('/', 1)[0] if '/' in rel else rel
        h = groups.setdefault(key, hashlib.md5()); h.update(rel.encode()); h.update(open(os.path.join(root, f), 'rb').read())
mp = os.path.join(D, 'meta.json'); m = json.load(open(mp))
old = m.get('rev', {}); m['rev'] = {k: h.hexdigest()[:8] for k, h in sorted(groups.items())}
json.dump(m, open(mp, 'w'))
changed = [k for k in m['rev'] if old.get(k) != m['rev'][k]]
print(len(m['rev']), 'groups,', len(changed), 'changed' + (': ' + ', '.join(changed[:12]) + (' ...' if len(changed) > 12 else '') if changed else ''))
