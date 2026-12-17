// ================= MADE FROM HIS FRIENDS' GIFTS (the user's idea, 2026-12-17) =================
// The gifts the visitors leave (js/visitors.js GIFTS) used to just sit in the gift box. Now, when enough of one kind has
// come, he makes something with them: 20 of a kind, then 40. Nothing is used up — the gift box keeps counting (they are
// presents from friends; the user and I agreed they should never go down). He tells you the next time you're both about.
//   feathers   20 → a little feather scarf          40 → a feather cape              (the wardrobe)
//   flowers    20 → a jug of dried flowers (shelf)  40 → a basket of dried flowers   (his room)
//   pine cones 20 → a string of pine cones (wall)   40 → a pine-cone wreath (wall)
//   pebbles    20 → three pebbles painted as the sparrow, the squirrel and the cat (shelf)
//              40 → a pebble picture: Parker and his three friends (wall)
// (A pebble cairn and a path of stepping stones in the yard were tried first; the user didn't like them: not pretty, and the
// path would sit wrong under him when he lies on it. Everything stays in the room and the wardrobe.)
const CRAFT = {
  feather: [[20, 'featherscarf', 'fit'], [40, 'feathercape', 'fit']],
  flower: [[20, 'driedflowers', 'furn'], [40, 'flowerbasket', 'furn']],
  pinecone: [[20, 'pinestring', 'furn'], [40, 'pinewreath', 'furn']],
  pebble: [[20, 'paintedpebbles', 'furn'], [40, 'pebbleart', 'furn']],
};
const CRAFT_FURN = ['driedflowers', 'flowerbasket', 'pinestring', 'pinewreath', 'paintedpebbles', 'pebbleart'];
const CRAFT_LINES = {
  featherscarf: ['我用大家送的羽毛做了一条小围脖！放进衣柜啦。', 'I made a little scarf out of all the feathers everyone gave me! It\'s in the wardrobe.'],
  feathercape: ['羽毛攒了好多好多，我又做了一件羽毛斗篷！也在衣柜里。', 'So many feathers now — I made a feather cape too! It\'s in the wardrobe.'],
  driedflowers: ['我把小花晾干了，插了一小罐，摆在屋里啦。', 'I dried the little flowers and put them in a jug in my room.'],
  flowerbasket: ['干花太多啦，我装了满满一篮！', 'There were so many dried flowers, I filled a whole basket!'],
  pinestring: ['我把松果串成了一串，挂在墙上了。', 'I strung the pine cones together and hung them on the wall.'],
  pinewreath: ['这次我用松果编了一个花环！', 'This time I made a wreath out of pine cones!'],
  paintedpebbles: ['我把最圆的三颗石头画成了麻雀、松鼠和小猫！', 'I painted the three roundest pebbles as the sparrow, the squirrel and the cat!'],
  pebbleart: ['我用小石头拼了一幅画，上面有我，还有大家！', 'I made a picture out of pebbles — it\'s me and everyone!'],
  later: ['先收着，等有了房间就摆出来。', 'I\'ll keep it till I have a room to put it in.'],
};
const craftKey = (kind, n) => kind + n;
const craftMade = (kind, n) => !!(S.craft && S.craft[craftKey(kind, n)]);
// the next thing he's working towards with this kind (null when both are made)
function craftNext(kind) { for (const t of CRAFT[kind]) if (!craftMade(kind, t[0])) return t; return null; }

// ---------- making it ----------
function craftUnlock(kind, n, id, where) {
  S.craft = S.craft || {}; S.craft[craftKey(kind, n)] = Date.now();
  if (where === 'fit') {
    if (!S.wardrobe.owned.includes(id)) S.wardrobe.owned.push(id);
    if (!S.furn.wardrobe) { S.furn.wardrobe = 1; if (houseLevel() >= 2) furnBought('wardrobe'); }
    writeSave(S); return 'fit';
  }
  S.furn[id] = Math.max(1, S.furn[id] || 0);
  if (houseLevel() < 2) { writeSave(S); return 'later'; }
  decorEnsure();                                                  // (sets each new one out: decorEnsure → craftPlace)
  writeSave(S); if (typeof DECO !== 'undefined' && DECO.on) renderTray();
  return 'placed';
}
function craftPlace() {                                           // (from decorEnsure) each thing he's made, set out once where there's room
  for (const id of CRAFT_FURN) if (S.furn[id] && !S.decor.seen[id]) {
    S.decor.seen[id] = true; if (placedCount(id)) continue;
    const kind = decorDef(id).kind;
    markFresh(kind === 'small' ? autoPlaceSmall(id) : kind === 'floor' ? autoPlaceFloor(id) : autoPlaceFurn(id));
  }
}
// what's ready to be made (enough gifts, not made yet): the first one, in the order above
function craftDue() {
  for (const kind in CRAFT) for (const [n, id, where] of CRAFT[kind]) if (!craftMade(kind, n) && (S.giftBox[kind] || 0) >= n) return { kind, n, id, where };
  return null;
}
// each frame (the main loop): when one is due and he's free, he makes it and tells you
// (not in the first few seconds of opening the game; and when an old save has several ready at once, one a minute, not all in a row)
const CRAFTV = { at: 8 };
function craftTick() {
  if (TT < CRAFTV.at) return; CRAFTV.at = TT + 2;
  const c = craftDue(); if (!c) return;
  if (!P.present || S.trip || (typeof UI !== 'undefined' && UI.panel) || ROOMV.trans || performance.now() < CHATV.until || (typeof IDEAS !== 'undefined' && IDEAS.cur)) return;
  if (!/^(sit|lie|look|sniff|sigh|wag|idle|trot|walk)$/.test(P.mode)) return;
  const res = craftUnlock(c.kind, c.n, c.id, c.where);
  setMode('wag', HABITS.reactionTime.wag); SFX.gift(true);
  const [x, y] = parkerCenter(); fx({ type: 'glow', x, y: y - 20, life: 1.2, r: 70, rgb: '255,236,170' });
  const line = L2(CRAFT_LINES[c.id]) + (res === 'later' ? (LANG === 'en' ? ' ' : '') + L2(CRAFT_LINES.later) : '');
  setTimeout(() => chatShow(line, 7), 400);
  S.giftNew = true; writeSave(S); CRAFTV.at = TT + 60;
}

// ---------- the gift box: how far each one has got ----------
function renderCraft(body) {
  body.append(el('h3', 'sub', T('ui.gifts.craft')));
  body.append(el('p', 'note', T('ui.gifts.craftNote')));
  const list = el('div', 'craft-list');
  for (const kind in CRAFT) {
    const have = S.giftBox[kind] || 0, row = el('div', 'craft-row');
    row.append(pic3Into(paperIcon(40, x => ART.paint('gift.' + kind, x), ART.get('gift.' + kind).box, 1.4), [propPic3('gift_' + kind)], { fit: 0.8 }));
    const mid = el('div', 'craft-mid'), steps = el('div', 'craft-steps');
    mid.append(el('div', 'craft-name', T('gift.' + kind) + '　' + T('ui.gifts.count', LANG, { n: have })));
    for (const [n, id, where] of CRAFT[kind]) {
      const done = craftMade(kind, n), st = el('div', 'craft-step' + (done ? ' done' : ''));
      const name = done ? T(where === 'fit' ? 'fit.' + id : 'decor.' + id) : '？';
      st.append(el('span', 'craft-n', n), el('span', 'craft-what', name));
      if (!done) { const bar = el('div', 'craft-bar'), fill = el('div', 'craft-fill'); fill.style.width = Math.min(100, have / n * 100) + '%'; bar.append(fill); st.append(bar); }
      steps.append(st);
    }
    mid.append(steps); row.append(mid); list.append(row);
  }
  body.append(list);
}

// ---------- the paper versions (the 3D pictures replace them once they're in: js/room3d.js) ----------
// the feather clothes
function featherOne(c, x, y, a, len, col) {
  c.save(); c.translate(x, y); c.rotate(a);
  fp(c, ell(0, len / 2, len * 0.28, len / 2), col, { sh: 0.12 }); piece(c, ell(0, len * 0.82, len * 0.24, len * 0.2), '#e4d2b8', { mul: 0.2 });
  c.strokeStyle = '#efe4d2'; c.lineWidth = 1; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, len); c.stroke(); c.restore();
}
function featherNeck(c, g, pose) {
  const [nx, ny] = g.neck, w = pose === 'sit' ? 40 : 22, cols = ['#b8987a', '#a8865f', '#cdb394', '#c2a27e'];
  for (let i = 0; i <= 10; i++) { const u = i / 10, x = nx - w + 2 * w * u, y = ny - 10 + 14 * 4 * u * (1 - u); featherOne(c, x, y, (0.5 - u) * 0.9, 16, cols[i % 4]); }
  fp(c, circ(nx + 4, ny + 6, 4), '#d9583a', { sh: 0.1 });
}
function featherCapeTorso(c, g, region) {
  piece(c, rectP(-200, -300, 400, 400), '#b8987a', { mul: 0.4, scr: 0.1 });
  const cols = ['#b8987a', '#a8865f', '#cdb394', '#c2a27e'];
  for (let j = 0; j < 9; j++) for (let i = 0; i < 18; i++) { const x = -160 + i * 18 + (j % 2) * 9, y = -170 + j * 16; fp(c, ell(x, y, 8, 10), cols[(i + j) % 4], { sh: 0.08 }); piece(c, ell(x, y + 6, 6, 3), '#dcc6a6', { mul: 0.2 }); }
  edge(c, region, 4, '#8a6a4e');
}
function featherEar(c, view) { c.save(); if (view === 'side') c.translate(-24, -52); else c.translate(-36, -50); featherOne(c, 0, 0, Math.PI - 0.5, 22, '#b8987a'); c.restore(); }
OUTFITS.featherscarf = { neck: featherNeck };
OUTFITS.feathercape = { torso: featherCapeTorso, neck: featherNeck, head: featherEar };
GIFT_OUTFITS.push('featherscarf', 'feathercape');
for (const id of ['featherscarf', 'feathercape']) ART.def('outfit.' + id, { group: 'outfit', box: BOX_SIT, k: K_DOG, draw: c => drawSitB(c, 'happy', 0.1, { outfit: id }), note: 'him in it, sitting (made from the feathers his friends brought)' });

// the room's things (paper boxes match the 3D ones: blender/furniture.py CATALOG)
function dryFlower(c, x, y, r, col) { for (let k = 0; k < 5; k++) { const a = k / 5 * 6.283; fp(c, circ(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.75), col, { sh: 0.06 }); } fp(c, circ(x, y, r * 0.55), '#e9b949', { sh: 0.05 }); }
function bouquet(c, bx, by, n, h, spread) {
  const cols = ['#d9a0a6', '#a98ad8', '#e8c77a', '#f3e6cc', '#e0b08a'];
  for (let i = 0; i < n; i++) { const a = (i / (n - 1) - 0.5) * spread, tx = bx + Math.sin(a) * h * 0.6, ty = by - Math.cos(a) * h * (0.85 + (i % 3) * 0.07);
    c.save(); c.strokeStyle = '#8f9a5e'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(bx, by); c.quadraticCurveTo(bx + (tx - bx) * 0.3, by - h * 0.5, tx, ty); c.stroke(); c.restore();
    dryFlower(c, tx, ty, 3.6, cols[(i * 3) % 5]); }
}
function pineCone(c, x, y, k) { for (let i = 0; i < 5; i++) fp(c, ell(x, y + 2 + i * 2.6 * k, (4.2 - Math.abs(i - 1.5) * 0.8) * k, 1.8 * k), i % 2 ? '#9a643a' : '#b27a48', { sh: 0.08 }); }
ART.def('furn.driedflowers', { group: 'furn', box: { w: 48, h: 60, ox: 24, oy: 56 }, stick: false, note: 'a little cream jug of dried flowers (made from 20 flowers); origin under its middle', draw: c => {
  bouquet(c, 0, -20, 9, 30, 1.3); fp(c, union(ell(0, -9, 9, 9), ell(0, -18, 5.5, 4)), '#f4ead8', { sh: 0.12 }); piece(c, rectP(-9, -11, 18, 2), '#6f9ccf', { mul: 0.2 });
} });
ART.def('furn.flowerbasket', { group: 'furn', box: { w: 88, h: 72, ox: 44, oy: 64 }, stick: false, note: 'a wicker basket brimming with dried flowers (made from 40 flowers)', draw: c => {
  bouquet(c, 0, -18, 15, 42, 2.0); fp(c, poly([[-21, -24], [21, -24], [17, 0], [-17, 0]]), '#c9955a', { sh: 0.15 });
  for (let k = 0; k < 4; k++) piece(c, rectP(-20 + k, -20 + k * 5, 40 - 2 * k, 1.6), '#b07a42', { mul: 0.2 });
} });
ART.def('furn.pinestring', { group: 'furn', box: { w: 84, h: 42, ox: 42, oy: 6 }, stick: false, note: 'a string of pine cones across the wall (made from 20 pine cones); origin = between its two nails', draw: c => {
  c.save(); c.strokeStyle = '#c9a77a'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(-38, 4); c.quadraticCurveTo(0, 26, 38, 4); c.stroke();
  for (const [x, d] of [[-28, 5], [-18, 10], [-8, 7], [2, 12], [12, 6], [22, 9], [31, 5]]) { const top = 4 + 9 * (1 - (x / 38) ** 2); c.beginPath(); c.moveTo(x, top); c.lineTo(x, top + d); c.stroke(); pineCone(c, x, top + d, 1); }
  c.restore(); for (const sx of [-38, 38]) fp(c, circ(sx, 4, 1.8), '#5b4a40');
} });
ART.def('furn.pinewreath', { group: 'furn', box: { w: 56, h: 62, ox: 28, oy: 4 }, stick: false, note: 'a pine-cone wreath with a red bow (made from 40 pine cones); origin = its nail', draw: c => {
  c.save(); c.strokeStyle = '#7a8a52'; c.lineWidth = 8; c.beginPath(); c.arc(0, 34, 20, 0, 6.283); c.stroke(); c.restore();
  for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283; pineCone(c, Math.cos(a) * 20, 30 + Math.sin(a) * 20, 0.8); }
  for (let i = 0; i < 4; i++) { const a = i / 4 * 6.283 + 0.9; dryFlower(c, Math.cos(a) * 17, 34 + Math.sin(a) * 17, 3, ['#d9a0a6', '#a98ad8', '#e8c77a', '#f3e6cc'][i]); }
  fp(c, ell(-5, 13, 5, 3.5), '#d9483a'); fp(c, ell(5, 13, 5, 3.5), '#d9483a'); fp(c, circ(0, 13, 2.6), '#c83a2e'); fp(c, circ(0, 0, 1.8), '#5b4a40');
} });
ART.def('furn.paintedpebbles', { group: 'furn', box: { w: 60, h: 26, ox: 30, oy: 22 }, stick: false, note: 'three pebbles painted as the sparrow, the squirrel and the cat (made from 20 pebbles)', draw: c => {
  for (const [x, col, r] of [[-17, '#d9b48a', 7.5], [0, '#d98a4a', 8], [17, '#f0a35a', 7.5]]) { fp(c, ell(x, -r, r, r), col, { sh: 0.15 }); for (const sx of [-1, 1]) fp(c, circ(x + sx * 2.2, -r - 1.5, 0.9), '#3a2c28'); }
  fp(c, ell(-17, -6, 1.3, 0.9), '#f0913a'); fp(c, ell(0.5, -4.5, 3.3, 3.4), '#f6e2c2'); fp(c, rectP(12.4, -4.5, 9.2, 1.4), '#4f8fd6');
} });
ART.def('furn.pebbleart', { group: 'furn', box: { w: 78, h: 64, ox: 39, oy: 2 }, stick: false, note: 'a pebble picture in a frame: Parker and his three friends (made from 40 pebbles); origin = its nail', draw: c => {
  fp(c, rectP(-38, 6, 76, 56), '#b57a4a', { sh: 0.15 }); fp(c, rectP(-33, 11, 66, 46), '#efe4cf');
  for (let i = 0; i < 18; i++) fp(c, ell(-31 + i * 3.6, 47, 1.9, 1.3), i % 2 ? '#8fb26a' : '#7aa35a');
  for (const [x, col, k] of [[-24, '#c89a6c', 0.8], [-10, '#d98a4a', 0.9], [5, '#fbf8f2', 1.1], [21, '#f0a35a', 0.9]]) { fp(c, ell(x, 39, 6 * k, 6 * k), col, { sh: 0.12 }); fp(c, ell(x + 1, 28, 5 * k, 4.5 * k), col, { sh: 0.12 }); }
  fp(c, circ(0, 0, 1.8), '#5b4a40');
} });
