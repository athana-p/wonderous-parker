// Offline play: cache the game's own files; serve from cache first, refresh in the background.
// Bump CACHE when files change so players get the new version.
const CACHE = 'wonderous-parker-v10';
const ASSETS = ['./', 'index.html', 'manifest.webmanifest', 'css/style.css',
  'js/paper.js', 'js/art.js', 'js/bg.js', 'js/parker.js', 'js/strings.js', 'js/postcards.js', 'js/items.js', 'js/festivals.js', 'js/props.js', 'js/outfits.js', 'js/friends.js', 'js/visitors.js', 'js/yard.js', 'js/house.js', 'js/weather.js', 'js/fx.js', 'js/uiart.js',
  'js/habits.js', 'js/music.js', 'js/audio.js', 'js/save.js', 'js/world.js', 'js/ui.js', 'js/upgrade.js', 'js/room.js', 'js/decor.js', 'js/furn.js', 'js/notes.js', 'js/book.js', 'js/homes.js', 'js/stage3d.js', 'js/welcome.js', 'js/game.js',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png'];
// (cache: 'reload': straight from the server, never the browser's own short-lived copy, or a new version could be filled with old files)
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('wonderous-parker-v') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });   // only our own old caches: other sites on this domain keep theirs
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    const req = e.request.mode === 'navigate' ? e.request : new Request(e.request, { cache: 'no-cache' });     // (ask the server whether it changed)
    const net = fetch(req).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
