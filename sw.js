// Offline play: cache the game's own files; serve from cache first, refresh in the background.
// Bump CACHE when files change so players get the new version.
const CACHE = 'wonderous-parker-v58';
const ASSETS = ['./', 'index.html', 'manifest.webmanifest', 'css/style.css',
  'js/paper.js', 'js/art.js', 'js/bg.js', 'js/parker.js', 'js/strings.js', 'js/postcards.js', 'js/items.js', 'js/festivals.js', 'js/props.js', 'js/outfits.js', 'js/friends.js', 'js/visitors.js', 'js/yard.js', 'js/house.js', 'js/weather.js', 'js/fx.js', 'js/uiart.js',
  'js/habits.js', 'js/music.js', 'js/audio.js', 'js/save.js', 'js/world.js', 'js/ui.js', 'js/upgrade.js', 'js/room.js', 'js/decor.js', 'js/furn.js', 'js/notes.js', 'js/book.js', 'js/homes.js', 'js/stage3d.js', 'js/room3d.js', 'js/fest3d.js', 'js/chat.js', 'js/ideas.js', 'js/surprise.js', 'js/craft.js', 'js/warmth.js', 'js/squirrel.js', 'js/morefurn.js', 'js/welcome.js', 'js/game.js',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png'];
// (cache: 'reload': straight from the server, never the browser's own short-lived copy, or a new version could be filled with old files)
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('wonderous-parker-v') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });   // only our own old caches: other sites on this domain keep theirs
// The 3D pictures (img3d/) live in a cache of their own that a new version doesn't wipe: the game asks for each with its
// fingerprint (?r=, blender/stamp_rev.py), so a picture that was rendered again has a new address and is the only one
// fetched; the same address is always the same picture, so it's used as it is. meta.json (which says the fingerprints)
// always comes from the server when there is one.
const IMGS = 'wonderous-parker-img';
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const img = u.pathname.includes('/img3d/');
  if (img && u.pathname.endsWith('/meta.json')) {
    e.respondWith(caches.open(IMGS).then(c => fetch(new Request(e.request, { cache: 'no-cache' })).then(r => { if (r.ok) c.put(u.pathname, r.clone()); return r; }).catch(() => c.match(u.pathname).then(h => h || Response.error()))));
    return;
  }
  if (img) {
    e.respondWith(caches.open(IMGS).then(async c => {
      const hit = await c.match(e.request); if (hit) return hit;
      const r = await fetch(e.request);
      if (r.ok && u.search) { const keep = r.clone(); c.delete(u.origin + u.pathname, { ignoreSearch: true }).then(() => c.put(e.request, keep)); }   // (the old picture at this place goes)
      return r;
    }));
    return;
  }
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    const req = e.request.mode === 'navigate' ? e.request : new Request(e.request, { cache: 'no-cache' });     // (ask the server whether it changed)
    const net = fetch(req).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
