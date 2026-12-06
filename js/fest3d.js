// ================= FESTIVAL DAYS IN THE YARD (the user's wishes, 2026-12-06) =================
// Birthdays (Parker's, big sister's, Mommy's), on the day: a row of letter balloons — each character IS a balloon — floating
//   over the house, their strings hanging down to the fence behind it (the house hides some of them); a paper confetti
//   cannon by the door that goes off every 30–60 s (or when you tap it): streamers and confetti fly up, flutter down,
//   lie on the snow a while and fade.
// Christmas, 20–26 December: a little decorated tree beside the house (its lights twinkle), a stocking of presents by the
//   mailbox, a wreath on the door; snow on the 24th and 25th; on the 25th he wears his Christmas outfit (a present: it
//   stays in his wardrobe; the next day he goes back to what he had on).
// Spring Festival, New Year's Eve to the Lantern Festival: couplets, the banner, an upside-down 福 and two red lanterns.
// (He stays home on the birthdays, Christmas Day and New Year's Eve: js/festivals.js, js/world.js.)
// The pictures: the balloons, cannon, tree and stocking are yard props (blender/festive.py, pk_{tod}/pp_*); the door
// decorations are drawn over the house's picture (deco_{xmas|cny}{level}_{tod}.webp, meta.houses[level].deco).
const FEST3 = { bits: [], nextPop: 0, deco: {}, BALLOON_K: 2.0 };
const md = t => { const d = new Date(t); return [d.getMonth() + 1, d.getDate()]; };
// what's on today
function festToday(t = Clock.now()) {
  const [m, d] = md(t), y = new Date(t).getFullYear(), k = dateKey(t);
  let bday = null;
  for (const id of ['bday-parker', 'bday-sister', 'bday-mom']) { const ds = festDays(FESTIVALS.find(f => f.id === id), y); if (ds && ds.includes(k)) bday = id; }
  let cny = false;
  for (const yr of [y - 1, y, y + 1]) { const ds = festDays(FESTIVALS.find(f => f.id === 'cny'), yr); if (!ds) continue; const a = dayStart(ds[0]) - 864e5, b = dayStart(ds[0]) + 15 * 864e5; if (t >= a && t < b) cny = true; }   // 除夕 … 元宵
  return { bday, xmas: m === 12 && d >= 20 && d <= 26, xmasDay: m === 12 && d === 25, snow: m === 12 && (d === 24 || d === 25), cny };
}

// ---------- birthday balloons ----------
// the greeting, a character (or letter) per balloon; picture names in blender/festive.py GLYPHS
const BALLOON_TEXT = {
  zh: { 'bday-parker': ['gou', 'zai', 'zai2', 'sheng', 'ri', 'kuai', 'le'], 'bday-sister': ['jie', 'jie2', 'sheng', 'ri', 'kuai', 'le'], 'bday-mom': ['ma', 'mi', 'sheng', 'ri', 'kuai', 'le'] },
  en: ['H', 'A', 'P', 'P', 'Y', 'B', 'D', 'A', 'Y'],
};
// the fence behind the house: where on the lawn it stands (the yard's d) and the height of its top rail
function fenceD3() {
  if (FEST3.fenceD != null) return FEST3.fenceD;
  // (blender/yard.py: the fence stands 15.4 m in front of the camera; search the ground this side of the horizon, where the
  // distance only grows with d)
  let hi = 0; while (hi < 1200 && depth3(hi + 5) > depth3(hi)) hi += 5;
  let lo = 0; const want = 15.4 * Math.cos(cam3().p);
  for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; if (depth3(mid) < want) lo = mid; else hi = mid; }
  return (FEST3.fenceD = (lo + hi) / 2);
}
// drawn after the yard and before the house (so the house stands in front of the strings): screen x = yard x - CAM3.x
function drawFestBack3(ctx, set) {
  const f = festToday(); if (!f.bday || !ST3.meta) return;
  const keys = LANG === 'zh' ? BALLOON_TEXT.zh[f.bday] : BALLOON_TEXT.en; if (!keys.every(k => propImg3('glyph_' + k))) return;
  const h = HOUSE3[houseLevel()], dF = fenceD3(), s = depthScale(dF) * FEST3.BALLOON_K, bu = BU3(dF);
  const tieY = Y(dF) - 0.62 * bu, roof = h ? px2y(h.box[1]) : Y(dF) - 260;
  const cx = h ? (px2x(h.box[0]) + px2x(h.box[2])) / 2 : 200, gap = 0.62 * bu * FEST3.BALLOON_K, n = keys.length, wind = WX && WX.kind === 'wind' ? 2.5 : 1;
  const H = [0, 22, 8, 30, 4, 26, 12, 34, 6];                       // a little higher or lower each, so they don't stand in a line
  const at = keys.map((k, i) => {
    const x = cx + (i - (n - 1) / 2) * gap, bob = Math.sin(TT * 1.3 + i * 1.7) * 4, sway = Math.sin(TT * 0.9 + i * 2.3) * 0.06 * wind;
    return { k, x: x + Math.sin(TT * 0.7 + i) * 2 * wind, y: roof - 30 - H[i % H.length] + bob, rot: sway };
  });
  ctx.save(); ctx.strokeStyle = 'rgba(110,98,88,0.75)'; ctx.lineWidth = 0.7;
  for (const b of at) {                                             // each string hangs down to the fence's top rail, tied a little to one side
    const tx = b.x + (b.x - cx) * 0.08, bx = b.x - CAM3.x, by = b.y;
    ctx.beginPath(); ctx.moveTo(bx, by); ctx.quadraticCurveTo(bx + Math.sin(TT * 1.1 + b.x) * 5, (by + tieY) / 2, tx - CAM3.x, tieY); ctx.stroke();
  }
  ctx.restore();
  for (const b of at) drawPropFoot3(ctx, 'glyph_' + b.k, b.x - CAM3.x, b.y, s, { rot: b.rot });
}

// ---------- the confetti cannon, the tree, the stocking: things standing on the lawn (sorted with the rest) ----------
function festSpots() {
  const h = HOUSE3[houseLevel()], f = festToday(), out = [];
  if (f.bday) out.push({ id: 'cannon', x: DOOR.x + (houseLevel() === 1 ? 74 : 58), d: DOOR.d + 6, k: 1.0 });
  if (f.xmas && h) out.push({ id: 'xtree', x: px2x(h.box[0]) - 22, d: (HOUSES[houseLevel()].baseD || DOOR.d) - 14, k: 1.0 });
  if (f.xmas) out.push({ id: 'stocking', x: MAILBOX.x - 34, d: MAILBOX.d - 8, k: 1.0 });
  return out.filter(o => hasProp3(o.id));
}
function festItems(items) { for (const s of festSpots()) items.push({ d: s.d, fest: s }); }
function drawFestItem(ctx, s) {
  drawProp3(ctx, s.id, s.x, s.d, { k: s.k });
  if (s.id === 'xtree') {                                           // its fairy lights twinkle (a soft glow here and there)
    const sc = depthScale(s.d), bu = BU3(s.d), k = { morning: 0.35, day: 0.25, dusk: 0.8, night: 1 }[TOD] || 0.4, base = Y(s.d);
    for (let i = 0; i < 16; i++) {
      const z = 0.35 + hash1(i, 211) * 1.3, r = 0.68 * (1 - (z - 0.3) / 1.55), x = s.x + (hash1(i, 223) * 2 - 1) * r * bu * 0.9, y = base - z * bu;
      const tw = Math.max(0, Math.sin(TT * (1.3 + hash1(i, 227)) + i * 2.1));
      if (tw > 0.2) ART.draw('fx.glow', ctx, x, y, 7 * sc + 4, '255,226,150', tw * k * 0.8);
    }
  }
}
// fire: streamers and confetti up out of the cannon
function festPop(s = festSpots().find(o => o.id === 'cannon')) {
  if (!s) return;
  const bu = BU3(s.d), top = 0.66 * bu, cols = ['#f28aa8', '#f5c04a', '#7fb0e8', '#8fd0a8', '#f2846a', '#b49ae0', '#fbf3e4'];
  for (let i = 0; i < 46; i++) {
    const a = -Math.PI / 2 + (Math.random() - 0.5) * 1.1, v = (240 + Math.random() * 200) * depthScale(s.d);
    FEST3.bits.push({ x: s.x, d: s.d + (Math.random() - 0.5) * 30, z: top, vx: Math.cos(a) * v, vz: -Math.sin(a) * v, rot: Math.random() * 6, vr: (Math.random() - 0.5) * 14,
      ph: Math.random() * 6, col: cols[i % cols.length], kind: i % 5 === 0 ? 'ribbon' : 'chip', land: 0 });
  }
  SFX.pop(); setTimeout(() => SFX.flutter && SFX.flutter(0.5), 120);
  fx({ type: 'glow', x: s.x, y: Y(s.d) - top, life: 0.5, r: 26, rgb: '255,240,200' });
}
function festTick(dt) {
  const f = festToday();
  if (f.bday && TT > FEST3.nextPop) { if (FEST3.nextPop) festPop(); FEST3.nextPop = TT + 30 + Math.random() * 30; }
  for (const b of FEST3.bits) {
    if (b.land) { b.land += dt; continue; }
    b.vz -= 260 * dt * depthScale(b.d); b.vx *= Math.pow(0.35, dt); if (b.vz < -40) b.vz = -40 - Math.random() * 6;   // paper: it floats down
    b.x += (b.vx + Math.sin(TT * 3 + b.ph) * 18) * dt; b.z += b.vz * dt; b.rot += b.vr * dt;
    if (b.z <= 0) { b.z = 0; b.land = 0.001; }
  }
  FEST3.bits = FEST3.bits.filter(b => b.land < 5);                  // lying there a while, then gone
  xmasOutfitTick();
}
function drawFestConfetti(ctx) {
  for (const b of FEST3.bits) {
    const s = depthScale(b.d), x = b.x, y = Y(b.d) - b.z, a = b.land ? clamp(1 - (b.land - 2.5) / 2.5) : 1;
    ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(b.land ? b.ph : b.rot); ctx.fillStyle = b.col; ctx.strokeStyle = b.col;
    if (b.kind === 'chip') { ctx.scale(1, b.land ? 0.45 : Math.abs(Math.cos(b.rot * 1.3)) * 0.9 + 0.1); ctx.fillRect(-5 * s, -3.5 * s, 10 * s, 7 * s); }
    else { ctx.lineWidth = 3 * s; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-13 * s, 0); ctx.bezierCurveTo(-5 * s, -9 * s, 5 * s, 9 * s, 13 * s, b.land ? 0 : -3 * s); ctx.stroke(); }
    ctx.restore();
  }
}
// tapping the cannon sets it off
function festTap(x, y) {
  const s = festSpots().find(o => o.id === 'cannon'); if (!s) return null;
  const dd = Math.hypot(x - s.x, (y - (Y(s.d) - 0.35 * BU3(s.d))) * 0.8); if (dd > 30 * depthScale(s.d) + 10) return null;
  return [dd, () => { festPop(s); FEST3.nextPop = TT + 30 + Math.random() * 30; return true; }];
}

// ---------- the door decorations: over the house's picture ----------
function houseDeco3(ctx, set, lv, x0, y0) {
  const f = festToday(), kind = f.cny ? 'cny' : f.xmas ? 'xmas' : null, m = HOUSE3[lv];
  if (!kind || !m || !m.deco || !m.deco[kind] || !set.key.startsWith('winter')) return;
  const key = `${kind}${lv}_${set.tod}`;
  if (!FEST3.deco[key]) { FEST3.deco[key] = 'loading'; load3(`deco_${key}.webp`).then(i => { FEST3.deco[key] = i; }, () => { FEST3.deco[key] = null; }); return; }
  const img = FEST3.deco[key]; if (!img || img === 'loading') return;
  const c = m.deco[kind], hc = (m.crops && m.crops.winter) || m.crop;
  ctx.drawImage(img, x0 + (c[0] - hc[0]) / PX3, y0 + (c[1] - hc[1]) / PX3, img.width / PX3, img.height / PX3);
}

// ---------- his Christmas outfit: on for Christmas Day (a present he keeps), back to what he wore the day after ----------
function xmasOutfitTick() {
  if (!S.wardrobe || S.trip || !P.present) return;
  const now = Clock.now(), f = festToday(now), y = new Date(now).getFullYear(), X = S.xmasFit;
  if (f.xmasDay && (!X || X.year !== y)) {
    if (!S.wardrobe.owned.includes('santa')) S.wardrobe.owned.push('santa');
    if (!S.furn.wardrobe) { S.furn.wardrobe = 1; furnBought('wardrobe'); }
    S.xmasFit = { year: y, prev: S.wardrobe.on || null, back: false }; S.wardrobe.on = 'santa'; S.wardrobe.sealUntil = 0; writeSave(S);
    toastText(T('fest.xmasFit'), 4200); return;
  }
  if (X && !X.back && !f.xmasDay && now > new Date(X.year, 11, 25).getTime()) {      // the next day: back to what he had on (if he's still in it)
    if (S.wardrobe.on === 'santa') S.wardrobe.on = X.prev; X.back = true; writeSave(S);
  }
}
