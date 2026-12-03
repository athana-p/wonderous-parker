// Pixel check for art changes: run the game deterministically and fingerprint everything it draws.
//   node tools/artcheck.js <gameDir> <out.json> [shotDir]
// Run it on the version before a change and on the version after; tools/artdiff.js compares the two files.
// Everything is made repeatable: fixed clock, seeded Math.random, frames stepped by hand.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const DIR = path.resolve(process.argv[2] || '.'), OUT = process.argv[3] || 'artcheck.json', SHOTS = process.argv[4];
if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });

// old sprite family → art id (the list was introduced in "art list" stage 1; older versions use the left-hand names)
const FAM = { sit: 'parker.sit', bow: 'parker.bow', belly: 'parker.belly', trot: 'parker.trot', stand: 'parker.stand', door: 'parker.door', bat: 'parker.bat', tug: 'parker.tug', nosepush: 'parker.nosepush', sniff: 'parker.sniff', look: 'parker.look', lie: 'parker.lie', shake: 'parker.shake', flat: 'parker.flat',
  bird: 'visitor.sparrow', ncat: 'visitor.cat', sq: 'visitor.squirrel', item: 'item', gift: 'gift', giftbox: 'prop.giftbox', dand: 'prop.dandelion', kite: 'prop.kite', kitebow: 'prop.kitebow', snowman: 'prop.snowman',
  dust: 'fx.dust', confetti: 'fx.confetti', puff: 'fx.puff', heart: 'fx.heart', z: 'fx.z', petal: 'fx.petal', drop: 'fx.drop', flake: 'fx.flake', seed: 'fx.seed' };

const CONFIGS = [   // [name, date (local), season, weather, query]
  ['summer-sunny-day', [2026, 6, 14, 14, 0], 'summer', 'sunny', ''],
  ['spring-wind-morning', [2026, 3, 10, 9, 0], 'spring', 'wind', ''],
  ['winter-snow-day', [2026, 0, 12, 11, 0], 'winter', 'snow', ''],
  ['autumn-rain-dusk', [2026, 9, 20, 17, 30], 'autumn', 'rain', ''],
  ['autumn-fog-morning', [2026, 9, 21, 7, 0], 'autumn', 'fog', ''],
  ['summer-cloudy-night', [2026, 6, 15, 21, 0], 'summer', 'cloudy', ''],
];

const init = ([date, season, kind]) => {
  // --- a clock we control
  const RealDate = Date; let now = new RealDate(...date).getTime(); const t0 = now;
  window.__clock = { step(ms) { now += ms; }, get now() { return now; } };
  class FakeDate extends RealDate { constructor(...a) { if (a.length) super(...a); else super(now); } static now() { return now; } }
  window.Date = FakeDate;
  performance.now = () => now - t0;
  // --- seeded randomness
  let seed = 20261117; Math.random = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  // --- frames stepped by hand; no idle warm-up, no timers firing on their own schedule
  let raf = null; window.requestAnimationFrame = cb => { raf = cb; return 1; };
  window.requestIdleCallback = () => 0;
  window.__frame = () => { now += 1000 / 30; const cb = raf; raf = null; if (cb) cb(now - t0); };
  localStorage.setItem('wonderous-parker-debug', '1');
  localStorage.setItem('wonderous-parker-wx', JSON.stringify({ season, kind }));
};

// runs in the page: fingerprint helpers
const pageLib = (FAM) => {
  window.__hash = (cv) => { if (!cv || !cv.width) return 'empty'; let d; try { d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; } catch (e) { return 'tainted'; } let h = 2166136261; for (let i = 0; i < d.length; i++) { h ^= d[i]; h = Math.imul(h, 16777619); } return (h >>> 0).toString(16) + ':' + cv.width + 'x' + cv.height; };
  const NEW = typeof ART !== 'undefined';
  window.__key = (old) => { if (!NEW) return old; const a = old.split('|'); if (a[0] === 'item') return 'item.' + a[1] + '|' + a.slice(2).join('|'); if (a[0] === 'gift') return 'gift.' + a[1]; if (a[0] === 'bird') return FAM.bird + '|' + a[1]; a[0] = FAM[a[0]] || a[0]; return a.join('|'); };
  window.__old = (k) => { if (!NEW) return k; const a = k.split('|'); if (a[0].startsWith('item.')) return ['item', a[0].slice(5), ...a.slice(1)].join('|'); if (a[0].startsWith('gift.')) return 'gift|' + a[0].slice(5); const f = Object.keys(FAM).find(o => FAM[o] === a[0]); a[0] = f || a[0]; return a.join('|'); };
  window.__sprite = (old) => sprite(__key(old));
  // which entries of the art list get used at all (only versions that have the list)
  window.__used = {};
  if (NEW) { const mark = (id) => { __used[String(id).split('|')[0]] = 1; }; for (const fn of ['sprite', 'draw', 'paint', 'layer', 'kept', 'puppet', 'card']) { const o = ART[fn]; if (o) ART[fn] = function (id, ...a) { mark(fn === 'card' ? 'card.' + id : id); return o.call(ART, id, ...a); }; }
    for (const id in ART.list) { const e = ART.list[id]; if (e.kind === 'part') { const d = e.draw; e.draw = (...a) => { __used[id] = 1; return d(...a); }; } } }
  // every sprite the game asks for from now on
  window.__seen = {};
  const orig = window.sprite; window.sprite = (k) => { __seen[__old(k)] = 1; return orig(k); };
};

async function boot(browser, cfg) {
  const [name, date, season, kind, q] = cfg;
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.addInitScript(init, [date, season, kind]);
  await page.goto('file://' + DIR + '/index.html' + q);
  await page.waitForFunction(() => typeof boot === 'function' && typeof S !== 'undefined' && S && typeof LAY !== 'undefined' && LAY);
  await page.evaluate(pageLib, FAM);
  await page.evaluate(() => { for (let i = 0; i < 3; i++) __frame(); const dbg = document.getElementById('dbg'); if (dbg) dbg.hidden = true; });
  return { page, errs };
}

(async () => {
  const browser = await chromium.launch(), R = { frames: {}, layers: {}, sprites: {}, panels: {}, cards: {}, misc: {}, errors: {} };
  const keysFile = path.join(__dirname, 'sprite-keys.json');
  const known = fs.existsSync(keysFile) ? Object.values(JSON.parse(fs.readFileSync(keysFile, 'utf8'))).flat() : [];

  // ---- 1. the yard in six weathers: scripted play, a fingerprint of the screen every 10 frames
  for (const cfg of CONFIGS) {
    const name = cfg[0], { page, errs } = await boot(browser, cfg);
    R.layers[name] = await page.evaluate(() => { const o = {}; for (const k of ['sky', 'yard', 'fore', 'mul', 'scr']) o[k] = __hash(LAY[k].c); LAY.clouds.forEach((c, i) => o['cloud' + i] = __hash(c.c)); return o; });
    const log = await page.evaluate((cfgName) => {
      const out = [], did = {}, act = (n, f) => { try { f(); did[n] = 'ok'; } catch (e) { did[n] = 'ERR ' + e.message; } };
      S.seenHint = true; hideToast();
      for (const it of ITEMS) if (it.cat === 'toy' && !S.toys.includes(it.id)) { S.toys.push(it.id); S.toyPos[it.id] = { ...TOY_SPOTS[it.id] }; }
      S.gifts = [['feather', 70, 120], ['pinecone', 130, 200], ['pebble', 250, 110], ['flower', 320, 190], ['clover', 190, 100]].map(([kind, x, d], i) => ({ id: 900 + i, kind, from: 'cat', dand: 0, x, d, at: 1 }));
      for (let i = 0; i < 1500; i++) {
        if (i === 30) act('tapParker', () => tapParker());
        if (i === 50) act('collect', () => { if (S.field[0]) { S.field[0].kind = 'yellow'; collect(S.field[0]); } });
        if (i === 60) act('collect-puff', () => { if (S.field[0]) { S.field[0].kind = 'puff'; collect(S.field[0]); } });
        if (i === 1010) act('leaf-chase', () => { if (P.present && WX.kind === 'wind') { Object.assign(CHASE, { on: true, leaving: false, x: P.x + 30, y0: V.H - P.d - 40, y: V.H - P.d - 40, vx: 104, vy: 0, rot: 0, i: 1, season: WX.season }); setMode('chase', 3, { dir: 1 }); } });
        if (i === 90) act('bubbles', () => playToy('bubbles'));
        if (i === 200) act('throw', () => { const t = S.toyPos.ball; const [bx, by] = [t.x, V.H - t.d - 11]; ballGrab(bx, by, 1); ballFollow(bx + 10, by - 40); __clock.step(60); ballFollow(bx + 30, by - 120); ballThrow(); });
        if (i === 330) act('visit-cat', () => { VIS.on = false; startVisit('cat', true); });
        if (i === 480) act('rope', () => { const e = ropeEnds(); ropeGrab(e[0][0], e[0][1], 2); });
        if (i === 560) act('rope-release', () => ropeRelease());
        if (i === 620) act('kite', () => playToy('kite'));
        if (i === 640) act('kite-drag', () => { if (KITE.on) { kiteGrab(KITE.x, KITE.y, 3); kiteMove(120, 200); } });
        if (i === 720) act('kite-up', () => { if (KITE.on) kiteUp(); });
        if (i === 740) act('sprinkler', () => playToy('sprinkler'));
        if (i === 760) act('rainbow', () => { if (SPRINK.on) SPRINK.rainbow = { t0: TT, x: S.toyPos.sprinkler.x, d: S.toyPos.sprinkler.d }; });
        if (i === 820) act('visit-squirrel', () => { VIS.on = false; startVisit('squirrel', true); });
        if (i === 900) act('yarn', () => playToy('yarn'));
        if (i === 960) act('snowman', () => { if (S.snowman) { snowmanTap(S.snowman.x, V.H - S.snowman.d - 10); } });
        if (i === 975) act('snowman2', () => { if (S.snowman) snowmanTap(S.snowman.x, V.H - S.snowman.d - 10); });
        if (i === 990) act('snowman3', () => { if (S.snowman) snowmanTap(S.snowman.x, V.H - S.snowman.d - 10); });
        if (i === 1040) act('visit-sparrow', () => { VIS.on = false; startVisit('sparrow', true); });
        if (i === 1080) act('say', () => { S.homeSay = { dest: 'paris', friend: null }; });
        if (i === 1120) act('mail', () => { S.mail.push({ dest: 'paris', at: Date.now() }); });
        if (i === 1160) act('belly', () => setMode('belly', 3, { nextHeart: TT + 0.3 }));
        if (i === 1220) act('temari', () => playToy('temari'));
        if (i === 1300) act('inhouse', () => { if (P.present) goInHouse(6); });
        if (i === 1380) act('pack-leave', () => { S.pack.food = 'onigiri'; S.leaveAt = Clock.now(); });
        __frame();
        if (i % 10 === 9) out.push(__hash(cv));
      }
      return { out, did, mode: P.mode };
    }, name);
    R.frames[name] = log.out; R.misc['did-' + name] = log.did;
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + '.png') });
    R.misc['seen-' + name] = await page.evaluate(() => Object.keys(__seen).sort());
    R.misc['used-' + name] = await page.evaluate(() => Object.keys(__used));
    R.errors[name] = errs;
    for (const k of R.misc['seen-' + name]) if (!known.includes(k)) known.push(k);
    console.log(name, 'frames', log.out.length, 'sprites seen', R.misc['seen-' + name].length, 'errors', errs.length, Object.entries(log.did).filter(([, v]) => v !== 'ok').map(([k, v]) => k + ':' + v).join(' '));
    await page.close();
  }

  // ---- 2. every sprite the game has ever asked for: picture and shadow
  {
    const { page, errs } = await boot(browser, CONFIGS[0]);
    for (const k of ['bow|pant|0.25', 'bow|pant|-0.2', 'item|simit|0.85', 'item|teaglass|1', 'item|gift|1', 'item|lantern|1', 'item|croissant|1', 'item|bouquet|1.6', 'item|card|0.5', 'item|twig|0.8', 'sit|happy|0|0.1|0|twig', 'sit|happy|0|0.1|0|simit', 'sit|calm|0|0|sn', 'trot|2|pack', 'door|sleepy|0.8', 'door|calm|0', 'ncat|swat', 'sq|nibble', 'snowman|0|0', 'snowman|1|0', 'snowman|2|5']) if (!known.includes(k)) known.push(k);
    R.sprites = await page.evaluate((keys) => { const o = {}; for (const k of keys) { try { const s = __sprite(k); o[k] = [__hash(s.img), __hash(s.sh), s.w, s.h, s.ox, s.oy, !!s.stick].join(' '); } catch (e) { o[k] = 'ERR ' + e.message; } } return o; }, known.sort());
    console.log('sprites', Object.keys(R.sprites).length, 'bad', Object.values(R.sprites).filter(v => v.startsWith('ERR')).length);

    // ---- 3. postcards, front and back, and the versions with a friend
    R.cards = await page.evaluate(() => { const o = {}, postcardCanvas = (typeof ART !== 'undefined' && ART.card) ? (...a) => ART.card(...a) : window.postcardCanvas; for (const id of POSTCARDS.map(p => p.id)) for (const side of ['front', 'back']) { try { o[id + '.' + side] = __hash(postcardCanvas(id, side, 0.5, 2026)); } catch (e) { o[id + '.' + side] = 'ERR ' + e.message; } }
      for (const f of FRIENDS) { try { o[f.place + '.front+' + f.id] = __hash(postcardCanvas(f.place, 'front', 0.5, 2026, f.id)); o[f.place + '.back+' + f.id] = __hash(postcardCanvas(f.place, 'back', 0.5, 2026, f.id)); } catch (e) { o[f.place + '+' + f.id] = 'ERR ' + e.message; } } return o; });
    console.log('cards', Object.keys(R.cards).length);

    // ---- 4. the panels: every canvas in each one (icons, shelf, album, friends, gifts)
    await page.evaluate(() => {
      S.seenHint = true; hideToast(); S.dandelions = 99;
      for (const it of ITEMS) { if (it.cat === 'toy') { if (!S.toys.includes(it.id)) { S.toys.push(it.id); S.toyPos[it.id] = { ...TOY_SPOTS[it.id] }; } } else S.inv[it.id] = 2; }
      S.shelf = DESTS.map(d => ({ id: d.id, at: 1 }));
      for (const d of DESTS) { S.album[d.id] = 1; S.albumSolo[d.id] = true; }
      for (const f of FRIENDS) { S.friends[f.id] = { metAt: 1, place: f.place, count: 2, card: true }; S.albumFriend[f.place] = f.id; }
      for (const f of FESTIVALS) S.festAlbum[f.id] = [2026];
      S.giftBox = { feather: 2, pinecone: 1, pebble: 1, flower: 3, clover: 1 }; S.visits = { sparrow: 3, cat: 2, squirrel: 1 };
      S.mail = [{ dest: 'paris', at: Date.now() }];
    });
    const snap = async (name, fn) => {
      await page.evaluate(fn); await page.waitForTimeout(1600);
      R.panels[name] = await page.evaluate(() => [...document.querySelectorAll('canvas')].filter(c => c.id !== 'game' && c !== window.cv).map(c => __hash(c)));
      if (SHOTS) await page.screenshot({ path: path.join(SHOTS, 'panel-' + name + '.png') });
    };
    await snap('bar', () => { });
    await snap('shop', () => openPanel('shop'));
    await snap('pack', () => { closePanel(); openPanel('pack'); });
    await snap('mail', () => { closePanel(); openPanel('mail'); });
    await snap('shelf', () => { closePanel(); openPanel('shelf'); });
    await snap('shelf-partial', () => { closePanel(); const all = S.shelf; S.shelf = all.slice(0, 5).map((x, i) => ({ ...x, isNew: i === 0 })); openPanel('shelf'); S.shelf = all; });
    await snap('gifts', () => { closePanel(); openPanel('gifts'); });
    await snap('album-places', () => { closePanel(); UI.tab = 'places'; openPanel('album'); });
    await snap('album-days', () => { UI.tab = 'fests'; renderPanel(); });
    await snap('album-friends', () => { UI.tab = 'friends'; renderPanel(); });
    await snap('album-view', () => { UI.tab = 'places'; UI.view = 'istanbul'; renderPanel(); });
    R.misc.share = await page.evaluate(async () => { const blob = await cardBlob('paris', 2026, true, null); const im = await createImageBitmap(blob); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; c.getContext('2d').drawImage(im, 0, 0); return __hash(c); });
    R.panels.tabs = await page.evaluate(() => [...document.querySelectorAll('#panelBody .tabs button')].map(b => b.textContent));
    console.log('panels', Object.keys(R.panels).length, Object.entries(R.panels).map(([k, v]) => k + ':' + v.length).join(' '));
    R.misc['used-static'] = await page.evaluate(() => Object.keys(__used));
    R.misc.artIds = await page.evaluate(() => typeof ART !== 'undefined' ? Object.keys(ART.list) : []);
    R.errors.static = errs;
    await page.close();
  }
  fs.writeFileSync(OUT, JSON.stringify(R));
  console.log('→', OUT, 'errors:', JSON.stringify(R.errors));
  await browser.close();
})();
