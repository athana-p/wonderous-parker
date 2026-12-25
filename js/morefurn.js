// ================= MORE TO ARRANGE (the user's wish, 2026-12-25) =================
// Eleven more things for his room — a rocking chair, a beanbag (he naps on it), a little piano (tap it: a few notes), a globe,
// a stack of suitcases, a toy chest, a potted orange tree; on the wall a world map (a red flag on every place he's been), his
// portrait (painted in whatever he's wearing), bunting, a cork board (three of his postcards pinned on it) — and four more
// wallpapers and floors. The pictures: blender/furniture.py, blender/room.py; the paper ones below are only for before they come.

// ---------- the paper pictures (boxes match blender/furniture.py CATALOG) ----------
const PF = (id, box, note, draw) => ART.def('furn.' + id, { group: 'furn', box, stick: false, note, draw });
PF('rockingchair', { w: 64, h: 96, ox: 32, oy: 88 }, 'a wooden rocking chair with a blanket over its back', c => {
  for (const sx of [-1, 1]) fp(c, slab([sx * 22, -4], [sx * 20, -92], 4), '#b8834f', { sh: 0.12 });
  const r = new Path2D(); r.moveTo(-30, -2); r.quadraticCurveTo(0, 6, 30, -2); c.save(); c.strokeStyle = '#a5743f'; c.lineWidth = 4; c.stroke(r); c.restore();
  fp(c, rectP(-24, -44, 48, 6), '#c99358', { sh: 0.12 }); fp(c, rectP(-18, -88, 36, 40), '#f8eedc', { sh: 0.1 }); for (const y of [-78, -62]) piece(c, rectP(-18, y, 36, 5), '#e86e60', { mul: 0.3 });
});
PF('beanbag', { w: 96, h: 50, ox: 48, oy: 42 }, 'a slouchy felt beanbag', c => { fp(c, union(ell(0, -16, 46, 16), ell(0, -32, 32, 16)), '#e2a95a', { sh: 0.16 }); });
PF('toypiano', { w: 88, h: 70, ox: 44, oy: 62 }, 'a little red upright piano (small things on top, 64 up)', c => {
  fp(c, rectP(-38, -64, 76, 58), '#d85a52', { sh: 0.16 }); fp(c, rectP(-36, -34, 72, 6), '#fbf8f0', { sh: 0 }); for (let k = 0; k < 9; k++) piece(c, rectP(-32 + k * 7, -34, 3, 4), '#3a2e2e', { mul: 0.3 });
});
PF('globe', { w: 56, h: 86, ox: 28, oy: 78 }, 'a globe on a wooden stand', c => { fp(c, rectP(-2, -40, 4, 38), '#a8703f', { sh: 0.1 }); fp(c, ell(0, -3, 16, 4), '#a8703f', { sh: 0.1 }); fp(c, circ(0, -60, 22), '#78b4de', { sh: 0.14 }); piece(c, ell(-6, -64, 9, 7), '#bed696', { mul: 0.3 }); });
PF('suitcases', { w: 76, h: 64, ox: 38, oy: 56 }, 'three suitcases stacked (small things on top)', c => { fp(c, rectP(-34, -22, 68, 22), '#8a5a3c', { sh: 0.14 }); fp(c, rectP(-28, -42, 56, 20), '#4f7fa8', { sh: 0.12 }); fp(c, rectP(-22, -58, 44, 16), '#c9824a', { sh: 0.12 }); });
PF('toychest', { w: 84, h: 66, ox: 42, oy: 58 }, 'a toy chest, lid open, toys peeping out', c => { fp(c, rectP(-36, -40, 72, 40), '#7fb0c8', { sh: 0.16 }); fp(c, circ(-16, -44, 8), '#e8604c', { sh: 0.1 }); fp(c, circ(18, -46, 6), '#f5d04a', { sh: 0.1 }); });
PF('orangetree', { w: 72, h: 112, ox: 36, oy: 104 }, 'a potted orange tree', c => {
  fp(c, poly([[-15, 0], [15, 0], [19, -26], [-19, -26]]), '#c97a52', { sh: 0.16 }); fp(c, rectP(-2, -70, 4, 44), '#7a5236', { sh: 0.1 }); fp(c, circ(0, -84, 26), '#4f8a4a', { sh: 0.16 });
  for (const [x, y] of [[-12, -80], [10, -90], [14, -74], [-4, -98]]) fp(c, circ(x, y, 4), '#f39a2a', { sh: 0 });
});
PF('worldmap', { w: 96, h: 64, ox: 48, oy: 6 }, 'a framed world map (red flags where he has been)', c => { fp(c, rectP(-46, 4, 92, 54), '#7a5236', { sh: 0.16 }); fp(c, rectP(-42, 8, 84, 46), '#d6e8ee', { sh: 0 }); });
PF('portrait', { w: 56, h: 68, ox: 28, oy: 8 }, 'his portrait in an oval gold frame', c => { fp(c, ell(0, 30, 26, 32), '#d9a84a', { sh: 0.16 }); fp(c, ell(0, 30, 20, 25), '#ba9882', { sh: 0 }); });
PF('bunting', { w: 104, h: 28, ox: 52, oy: 6 }, 'a string of felt pennants', c => { const cols = ['#e8604c', '#f5c04a', '#7fb0c8', '#8fcf9a', '#f3a6b8']; for (let k = 0; k < 9; k++) fp(c, poly([[-48 + k * 11, 0], [-38 + k * 11, 0], [-43 + k * 11, 14]]), cols[k % 5], { sh: 0.08 }); });
PF('corkboard', { w: 72, h: 58, ox: 36, oy: 6 }, 'a cork board with postcards pinned on it', c => { fp(c, rectP(-35, 3, 70, 50), '#b57a4a', { sh: 0.16 }); fp(c, rectP(-32, 6, 64, 44), '#cea06c', { sh: 0 }); });

// ---------- the world map: a little red flag on every place he's been ----------
const WORLDMAP_WIN = [-42, 8, 84, 46];                  // the map itself, from the nail (blender/furniture.py): lon −180…180, lat 80…−60
const PLACE_LL = {                                       // [longitude, latitude] of every place his postcards come from
  chiangmai: [99, 18.8], pai: [98.4, 19.4], krabi: [98.9, 8.1], floatingmarket: [99.9, 13.5], inthanon: [98.5, 18.6], fuji: [138.7, 35.4], fushimi: [135.8, 35],
  guilin: [110.3, 25.3], swiss: [8, 46.6], furano: [142.4, 43.3], dunhuang: [94.7, 40.1], tekapo: [170.5, -44], istanbul: [29, 41], egypt: [31.1, 30], hoian: [108.3, 15.9],
  bali: [115.2, -8.4], venice: [12.3, 45.4], santorini: [25.4, 36.4], holland: [4.6, 51.9], paris: [2.35, 48.9], kenya: [35, -1.4], antarctica: [-62, -58],
  jiufen: [121.8, 25.1], nara: [135.8, 34.7], watarun: [100.5, 13.7], queenstown: [168.7, -45], sunmoonlake: [120.9, 23.9], kamakura: [139.6, 35.3], erhai: [100.2, 25.6],
  suzhou: [120.6, 31.3], shifen: [121.8, 25], okinawa: [127.7, 26.2], ayutthaya: [100.6, 14.4], westlake: [120.2, 30.3], lijiang: [100.2, 26.9], wuzhen: [120.5, 30.8],
  milford: [167.9, -44.7], whitetemple: [99.8, 19.8], hobbiton: [175.7, -37.9], alishan: [120.8, 23.5], shirakawa: [136.9, 36.3], waitomo: [175.1, -38.3], yuanyang: [102.8, 23.1],
};
function drawMapFlags(r, a, k) {
  const s = a[2] * k, [mx, my, mw, mh] = WORLDMAP_WIN, been = Object.keys(S.album || {}).filter(id => S.album[id] && PLACE_LL[id]);
  for (const id of been) {
    const [lon, lat] = PLACE_LL[id], x = a[0] + (mx + (lon + 180) / 360 * mw) * s, y = a[1] + (my + (80 - lat) / 140 * mh) * s;
    ctx.save(); ctx.strokeStyle = '#5a4a40'; ctx.lineWidth = 0.6 * s; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y - 5 * s); ctx.stroke();
    ctx.fillStyle = '#e2463c'; ctx.beginPath(); ctx.moveTo(x, y - 5 * s); ctx.lineTo(x + 3.2 * s, y - 4 * s); ctx.lineTo(x, y - 3 * s); ctx.fill();
    ctx.fillStyle = 'rgba(60,40,40,0.35)'; ctx.beginPath(); ctx.arc(x, y, 0.7 * s, 0, TAU); ctx.fill(); ctx.restore();
  }
}
// ---------- his portrait: Parker painted in the oval, in what he has on ----------
const PORTRAIT_WIN = [0, 30, 20, 25];                    // the oval from the nail: middle x, y down, half-width, half-height
const PORTRAIT = { key: null, cv: null };
function portraitCanvas() {
  const fit = (S.wardrobe && S.wardrobe.on) || '', key = fit + '|' + LANG; if (PORTRAIT.key === key && PORTRAIT.cv) return PORTRAIT.cv;
  const W = 160, H = 200, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d');
  const g = c.createRadialGradient(W / 2, H * 0.4, 10, W / 2, H / 2, H * 0.6); g.addColorStop(0, '#e8d2b8'); g.addColorStop(1, '#a8826c'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  try { pcParker(c, 1, BOX_SIT, 0.62, p => drawSitB(p, 'content', 0.1, { outfit: fit || null, headRot: -0.05 }), W * 0.48, H * 0.98); } catch (e) { }
  PORTRAIT.key = key; PORTRAIT.cv = cv; return cv;
}
function drawPortrait(r, a, k) {
  const s = a[2] * k, [ox, oy, rx, ry] = PORTRAIT_WIN, cx = a[0] + ox * s, cy = a[1] + oy * s, cv = portraitCanvas();
  ctx.save(); ctx.beginPath(); ctx.ellipse(cx, cy, rx * s, ry * s, 0, 0, TAU); ctx.clip(); ctx.drawImage(cv, cx - rx * s, cy - ry * s, rx * 2 * s, ry * 2 * s);
  ctx.fillStyle = 'rgba(255,240,210,0.08)'; ctx.fillRect(cx - rx * s, cy - ry * s, rx * 2 * s, ry * 2 * s); ctx.restore();       // (a little varnish)
}
// ---------- the cork board: three of his postcards pinned on it (the latest places, festivals or friends) ----------
const CORK_WIN = [-32, 6, 64, 44];
function corkCards() {
  const out = [];
  for (const id of Object.keys(S.album || {}).filter(id => S.album[id]).slice(-3)) out.push([id]);
  for (const f of Object.keys(S.festAlbum || {})) if (out.length < 3 && S.festAlbum[f].length) out.push([festCard(f), S.festAlbum[f].slice(-1)[0]]);
  return out.slice(0, 3);
}
function drawCorkCards(r, a, k) {
  const s = a[2] * k, [bx, by] = CORK_WIN, spots = [[-16, 20, -0.12], [12, 18, 0.1], [-2, 38, 0.04]], cards = corkCards();
  cards.forEach(([id, year], i) => {
    let cv; try { cv = postcardCanvas(id, 'front', 1, year); } catch (e) { return; }
    const [dx, dy, rot] = spots[i], x = a[0] + dx * s, y = a[1] + dy * s, w = 22 * s, h = 15 * s;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = 'rgba(60,40,30,0.25)'; ctx.fillRect(-w / 2 + 0.8 * s, -h / 2 + 1 * s, w, h);
    ctx.fillStyle = '#fffaf0'; ctx.fillRect(-w / 2 - 0.8 * s, -h / 2 - 0.8 * s, w + 1.6 * s, h + 1.6 * s); ctx.drawImage(cv, -w / 2, -h / 2, w, h);
    ctx.fillStyle = ['#e2463c', '#3f8fd0', '#f5c04a'][i]; ctx.beginPath(); ctx.arc(0, -h / 2 + 1.2 * s, 1.4 * s, 0, TAU); ctx.fill(); ctx.restore();
  });
  void bx; void by;
}
// (called from drawDecorScene with the thing's anchor)
function drawFurnOverlay(r, a, k = 1) {
  if (r.id === 'worldmap') drawMapFlags(r, a, k);
  else if (r.id === 'portrait') drawPortrait(r, a, k);
  else if (r.id === 'corkboard') drawCorkCards(r, a, k);
}
// ---------- the little piano: tap it and it plays a few notes ----------
const PIANO_TUNES = [[523, 587, 659, 523], [659, 784, 880, 784], [392, 523, 659, 784], [784, 659, 523, 392]];
function pianoPlay() {
  if (!SFX.ok()) return; const t = SFX.ctx.currentTime, tune = PIANO_TUNES[Math.floor(Math.random() * PIANO_TUNES.length)];
  tune.forEach((f, i) => { SFX.tone(f, t + i * 0.18, { type: 'triangle', a: 0.005, d: 0.5, v: 0.1 }); SFX.tone(f * 2, t + i * 0.18, { d: 0.25, v: 0.025 }); });
}
function pianoTap(r) {
  pianoPlay(); ROOMV.wiggle = { uid: r.uid, t0: TT };
  const a = decorAnchor(r, roomGeom()); if (a) for (let i = 0; i < 3; i++) fx({ type: 'spr', key: 'fx.note', x: a[0] - ROOMV.cam + (i - 1) * 12, y: a[1] - 70 * a[2] - i * 6, vx: (i - 1) * 6, vy: -22, sway: i, life: 1.4, delay: i * 0.18, scale: 0.8 });
  if (P.inRoom && P.present && /^(sit|lie|look|sniff|sigh|wag)$/.test(P.mode)) faceThen(Math.sign(r.x - P.x) || P.face, () => setMode('tilt', HABITS.reactionTime.tilt + 0.4));   // he turns to listen
}

// ---------- the new wallpapers and floors: their patterns for the paper room and the shop's swatches ----------
const LOOK_NEW = { wall: ['daisy', 'starry', 'bones', 'clouds'], floor: ['oak', 'cocoa', 'hex', 'plaid'] };
const LOOK_TILE = {};
function lookTile(kind, st) {
  const key = kind + '_' + st; if (LOOK_TILE[key] !== undefined) return LOOK_TILE[key] || null;
  LOOK_TILE[key] = null; load3(`looks/${key}.webp`).then(i => { LOOK_TILE[key] = i || false; });
  return null;
}
for (const kind in LOOK_NEW) for (const st of LOOK_NEW[kind]) lookTile(kind, st);   // (tiny: fetch them now)
// fill a rectangle with one of the new patterns (k: how big a tile is on screen)
function lookFill(c, kind, st, x, y, w, h, k = 0.5) {
  const im = lookTile(kind, st); if (!im) return false;
  const pat = c.createPattern(im, 'repeat'); if (!pat) return false;
  if (pat.setTransform) pat.setTransform(new DOMMatrix([k, 0, 0, k, x, y]));
  c.save(); c.fillStyle = pat; c.fillRect(x, y, w, h); c.restore(); return true;
}
