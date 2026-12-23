// ================= THE SQUIRREL AT HOME (the user's wish, 2026-12-23) =================
// Once the squirrel lives here (js/homes.js), its days follow Parker's: it sleeps when he sleeps (curled up in its stump),
// and while it's at home and awake it now and then comes out —
//   · into the yard (out of the house door): it hops about, stops, stands up to look round, washes its face, lies flat
//     for a while, nibbles a nut, then goes back in;
//   · in his room (out of its stump): it hops over to the rug, a cushion, beside his bed or the fireplace, lies there,
//     washes, curls up for a nap, then hops home.
// New poses (blender/visitors.py squirrel_life): loaf, curl, groom, stand, scold, dig.
const SQL = { nextOut: 0, roomAt: 0, zAt: 0 };
const SQ_TIMES = { yardEvery: [100, 260], roomEvery: [40, 120], yardStay: [45, 90], roomStay: [30, 70] };
// it sleeps when Parker does (his bedtime, js/habits.js)
function sqAsleep(t = Clock.now()) { const h = new Date(t).getHours(), [a, b] = HABITS.bedtime; return h >= a || h < b; }
const sqPose = p => hasProp3('squirrel_' + p) ? p : 'sit';             // (a pose not loaded yet: sitting)
// what it does next while it's out: [pose, how long] or 'move'
function sqNextBit(where) {
  const warm = typeof fireOn === 'function' && fireOn();
  const w = where === 'yard' ? { move: 3, stand: 2, groom: 1.6, loaf: WX.kind === 'sunny' ? 2.2 : 1, nibble: 1.2, sit: 1 } : { move: 1.6, groom: 1.6, loaf: 2, curl: warm ? 1.4 : 0.8, stand: 0.8, nibble: 1 };
  const k = pickWeighted(w);
  if (k === 'move') return 'move';
  return [k, { stand: [2, 4], groom: [3, 5], loaf: [6, 12], curl: [10, 20], nibble: [2.5, 4], sit: [2, 4] }[k]];
}

// ---------- the yard: an outing (a visit of the one that lives here, from the door) ----------
function sqOutTick() {
  if (!palLives('squirrel') || ROOMV.on || VIS.on || HOUSEFX.on || MOVEIN.on || TT < SQL.nextOut) return;
  SQL.nextOut = TT + rand(SQ_TIMES.yardEvery);
  if (!palAtHome('squirrel') || sqAsleep() || WX.heavy) return;
  startVisit('squirrel', false, { roam: true });
}
// while it's out in the yard: little hops about the lawn between things it does
function sqRoamStay(dt) {
  const V = VIS;
  if (V.play && !V.mv && sqYardPlay(dt)) return;
  if (V.mv) {
    const dx = V.mv.x - V.x, dd = V.mv.d - V.d, step = VIS_SPEED.squirrel * 0.8 * dt;
    if (Math.abs(dx) <= step && Math.abs(dd) <= step) { V.x = V.mv.x; V.d = V.mv.d; V.mv = null; V.poseAt = TT; }
    else { V.x += clamp(dx, -step, step); V.d += clamp(dd, -step * 0.6, step * 0.6); }
    return;
  }
  if (V.play && sqYardPlay(dt)) return;
  if (TT > V.until) return visitorLeave();
  if (sqYardPlay(dt)) return;
  if (TT < V.poseAt) return;
  const b = sqNextBit('yard');
  if (b === 'move') {                                // a few hops to somewhere else on the lawn (not on top of him)
    for (let i = 0; i < 12; i++) {
      const x = clamp(V.x + (Math.random() - 0.5) * 220, YX0 + 10, YX1 - 10), d = clamp(V.d + (Math.random() - 0.5) * 50, YD0 + 4, YD1 - 4);
      if (!P.present || P.inRoom || Math.hypot(x - P.x, (d - P.d) * 1.6) > 70) { V.mv = { x, d }; V.face = Math.sign(x - V.x) || V.face; V.pose = 'sit'; return; }
    }
    V.poseAt = TT + 1; return;
  }
  V.pose = sqPose(b[0]); V.poseAt = TT + rand(b[1]);
  if (Math.random() < 0.25) V.face *= -1;
}

// ---------- his room: out of its stump ----------
function sqRoomSpots() {
  const R = roomR(), out = [], it = decorItems(), add = (x, row, why) => out.push({ x: clamp(x, 44, R.w - 44), row, why });
  for (const r of it) {
    if (r.id === 'rug') add(r.x + (Math.random() - 0.5) * 60, r.row, 'rug');
    if (r.id === 'cushion') add(r.x, r.row, 'cushion');
    if (r.id === 'bed') add(r.x + (Math.random() < 0.5 ? -70 : 70), r.row, 'bed');
    if (r.id === 'fireplace' && typeof fireOn === 'function' && fireOn()) add(r.x + (Math.random() < 0.5 ? -40 : 40), Math.min(roomRows() - 1, r.row + 1), 'fire');
  }
  for (let i = 0; i < 2; i++) add(60 + Math.random() * (R.w - 120), Math.floor(Math.random() * Math.min(3, roomRows())), 'floor');
  return out;
}
function sqRoomTick(dt) {
  if (!ROOMV.on || !palLives('squirrel')) { HOMEV.sq = null; return; }
  const st = decorItems().find(r => r.id === 'sqnest'); if (!st) { HOMEV.sq = null; return; }
  const Q = HOMEV.sq;
  if (!Q) {
    if (sqAsleep()) {                               // asleep in its stump: a little z from the door now and then
      if (palAtHome('squirrel') && TT > SQL.zAt) { SQL.zAt = TT + rand([2.6, 4]); const a = decorAnchor(st, roomGeom()); if (a) fx({ type: 'spr', key: 'fx.z', x: a[0] - ROOMV.cam + 8, y: a[1] - 30 * a[2], vx: 5, vy: -16, life: 1.6, scale: 0.55 }); }
      return;
    }
    if (!SQL.roomAt) SQL.roomAt = TT + rand([8, 20]);
    if (TT < SQL.roomAt || HOMEV.run || !palAtHome('squirrel')) return;
    SQL.roomAt = TT + rand(SQ_TIMES.roomEvery);
    const sp = sqRoomSpots(), t = sp[Math.floor(Math.random() * sp.length)], sx = st.x - 18 * (st.f ? -1 : 1);
    HOMEV.sq = { x: sx, row: st.row, home: { x: sx, row: st.row }, mv: { x: t.x, row: t.row }, why: t.why, phase: 'out', pose: 'sit', poseAt: 0, until: TT + rand(SQ_TIMES.roomStay), face: Math.sign(t.x - sx) || 1, t0: TT };
    SFX.chitter(); parkerNotices(sx, 'tilt');
    return;
  }
  if (Q.ride && P.inRoom) Q.row = clamp(roomRowF(), 0, roomRows() - 1);          // (on his back: in his row)
  if (Q.mv) {                                         // hopping across the floor (and from row to row)
    const dx = Q.mv.x - Q.x, dr = Q.mv.row - Q.row, step = 70 * dt;
    if (Math.abs(dx) <= step && Math.abs(dr) < 0.03) {
      Q.x = Q.mv.x; Q.row = Q.mv.row; Q.mv = null; Q.poseAt = TT;
      if (Q.phase === 'back') { Q.phase = 'dive'; Q.t0 = TT; }
      else if (Q.play) { }
      else if (Q.why === 'fire' || Q.why === 'cushion' || Q.why === 'rug') { Q.pose = sqPose(Q.why === 'fire' && Math.random() < 0.6 ? 'curl' : 'loaf'); Q.poseAt = TT + rand([8, 16]); }
    } else { Q.x += clamp(dx, -step, step); Q.row += clamp(dr, -dt * 1.2, dt * 1.2); }
    return;
  }
  if (Q.phase === 'dive') { if (TT - Q.t0 > 0.5) { HOMEV.sq = null; HOMEV.peekT0 = TT + 0.4; HOMEV.peekAt = TT + 9; } return; }
  if (Q.play && sqRoomPlay(Q, dt)) return;
  if (TT > Q.until) { Q.phase = 'back'; Q.mv = { ...Q.home }; Q.face = Math.sign(Q.home.x - Q.x) || Q.face; Q.pose = 'sit'; return; }
  if (sqRoomPlay(Q, dt)) return;
  if (TT < Q.poseAt) return;
  const b = sqNextBit('room');
  if (b === 'move') { const sp = sqRoomSpots(), t = sp[Math.floor(Math.random() * sp.length)]; Q.mv = { x: t.x, row: t.row }; Q.why = t.why; Q.face = Math.sign(t.x - Q.x) || Q.face; Q.pose = 'sit'; return; }
  Q.pose = sqPose(b[0]); Q.poseAt = TT + rand(b[1]); if (Math.random() < 0.25) Q.face *= -1;
}
// drawn in turn with the room's rows (js/decor.js drawDecorScene)
function drawSqRoom(g) {
  const Q = HOMEV.sq; if (!Q) return;
  const r0 = Math.floor(Q.row), r1 = Math.min(roomRows() - 1, r0 + 1), f = Q.row - r0, k = lerp(ROW_K[r0], ROW_K[r1], f) * 0.95;
  const hop = !!Q.mv, u = (TT * 2.6) % 1, lift = hop && u > 0.35 ? 10 * Math.sin(Math.PI * (u - 0.35) / 0.65) : 0;
  const al = Q.phase === 'dive' ? 1 - clamp((TT - Q.t0) / 0.5) : 1, sk = k * (Q.phase === 'dive' ? 1 - 0.4 * (1 - al) : 1);
  const pose = hop ? (u < 0.35 ? 'hop0' : 'hop1') : Q.phase === 'dive' ? 'nibble' : Q.pose; let y = lerp(g.rows[r0], g.rows[r1], f) - lift;
  const G = Q.play, jump = G && (G.phase === 'up' || G.phase === 'down') ? clamp((TT - G.t0) / 0.45) : 0;
  if (Q.ride || jump) { const t = pkTopAt(P.face > 0 ? 0.4 : 0.6); if (t) { const e = G && G.phase === 'down' ? 1 - jump : Q.ride ? 1 : jump; Q.x = lerp(Q.x, t[0], e); y = lerp(y, t[1] + 2, e) - Math.sin(Math.PI * jump) * 14; } }   // up on his back (from his picture, drawn just before)
  Q.at = [Q.x, y];
  if (ST3.meta && ST3.meta.room && hasProp3('squirrel_' + pose)) { ctx.save(); ctx.globalAlpha *= al; drawPropFoot3(ctx, 'squirrel_' + pose, Q.x, y, room3ParkerAt(0, 0, sk * ROOM_K)[2] * VIS3_K.squirrel, { flip: Q.face < 0 }); ctx.restore(); return; }
  drawSprite(sprite(`visitor.squirrel|${['sit', 'nibble', 'hop0', 'hop1'].includes(pose) ? pose : 'sit'}`), Q.x, y - 2, { sx: Q.face, scale: sk, alpha: al });
}
function sqTick(dt) { sqOutTick(); sqRoomTick(dt); }

// ================= PLAYING WITH PARKER (stage 2, the user's four: chase, a ride on his back, a nap together, a buried nut) =================
// They happen while the squirrel is out (a yard outing or out of its stump) and Parker is there and free, at most one a time.
const SQP = { mound: null };
// the top of his back in the picture just drawn: u = 0 at his tail end … 1 at his head (read from the frame's own pixels)
function pkTopAt(u) {
  const L = ST3.last; if (!L || L.ox == null) return null;
  const img = (L.set || ST3.pkSet || {})[L.n]; if (!img) return null;
  if (!img._top) {
    try { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data;
      const top = new Int32Array(c.width).fill(-1); for (let i = 0; i < c.width; i++) for (let y = 0; y < c.height; y += 1) if (d[(y * c.width + i) * 4 + 3] > 140) { top[i] = y; break; }
      let x0 = 0, x1 = c.width - 1; while (x0 < x1 && top[x0] < 0) x0++; while (x1 > x0 && top[x1] < 0) x1--; img._top = { top, x0, x1 };
    } catch (e) { return null; }
  }
  const T = img._top, ix = Math.round(T.x0 + u * (T.x1 - T.x0)); let iy = T.top[ix]; if (iy < 0) return null;
  const k = L.s / PX3, c = ST3.meta.pk.crop, sp = ST3.meta.spot, lx = -(sp[0] - c[0]) / PX3 * L.s + ix * k, ly = -(sp[1] - c[1]) / PX3 * L.s + iy * k;
  return [L.ox + (L.flip ? -lx : lx), L.oy + ly];
}
const parkerNapping = () => /^(nap|sleep|sunnap)$/.test(P.mode) || (typeof dozing === 'function' && dozing());
const parkerLying = () => /^(lie|lieride)$/.test(P.mode) || (P.mode === 'sigh' && P.data.lie) || (P.mode === 'sidelie' && !dozing());
function sqPlayPick(inRoom) {
  if (!P.present || !!P.inRoom !== inRoom || P.pack || P.hold || P.carrying) return null;
  if (parkerNapping()) return Math.random() < 0.7 ? 'nap' : null;
  if (parkerLying()) return Math.random() < 0.65 ? 'ride' : null;
  if (!inRoom && parkerFree()) { const u = Math.random(); return u < 0.4 ? 'chase' : u < 0.8 ? 'bury' : null; }
  return null;
}
const sqHop = () => { SFX.pop && SFX.pop(); };

// ---------- in the yard ----------
function sqYardStart(k) {
  const V = VIS, G = V.play = { k, phase: 'go', t0: TT }; V.played = true;
    const s = depthScale(P.d);
    if (k === 'chase') V.mv = { x: clamp(P.x + (Math.sign(V.x - P.x) || 1) * 62 * s, YX0, YX1), d: clamp(P.d, YD0, YD1) };
    else if (k === 'ride' || k === 'nap') V.mv = { x: clamp(P.x - P.face * 34 * s, YX0, YX1), d: clamp(P.d - (k === 'nap' ? 8 : 2), YD0, YD1) };
    else { let best = null; for (let i = 0; i < 16; i++) { const x = clamp(P.x + (Math.random() < 0.5 ? -1 : 1) * rand([80, 150]), YX0 + 20, YX1 - 20), d = clamp(P.d + rand([-20, 20]), YD0 + 6, YD1 - 6); if (spotFree(x, d)) { best = { x, d }; break; } } if (!best) { V.play = null; return false; } V.mv = best; }
    V.face = Math.sign(V.mv.x - V.x) || V.face; V.pose = 'sit'; V.until = Math.max(V.until, TT + 40);
    return true;
}
// (from sqRoamStay, while it's out in the yard) returns true while a game is on
function sqYardPlay(dt) {
  const V = VIS; let G = V.play;
  if (!G) {
    if (V.played || TT < V.poseAt || Math.random() > 0.45) return false;
    const k = sqPlayPick(false); if (!k) return false;
    return sqYardStart(k);
  }
  if (V.mv) return true;                            // (still hopping there: sqRoamStay moves it)
  const end = (pose = 'stand') => { V.play = null; V.ride = false; V.pose = sqPose(pose); V.poseAt = TT + 2; V.until = Math.max(V.until, TT + 8); };
  if (G.k === 'chase') {
    if (G.phase === 'go') { G.phase = 'tease'; G.t0 = TT; V.face = Math.sign(P.x - V.x) || 1; V.pose = sqPose('scold'); SFX.chitter();
      if (parkerFree()) faceThen(Math.sign(V.x - P.x) || P.face, () => setMode('sqbow', 1.8)); return true; }
    if (G.phase === 'tease' && TT - G.t0 > 1.8) {    // and it's off! he goes after it (the ball-stealing chase, without the ball)
      if (!P.present || P.inRoom || !/^(sqbow|sit|wag|look)$/.test(P.mode)) { end('groom'); return true; }
      G.phase = 'run'; V.steal = 'chase'; V.phase = 'run'; V.runEnd = TT + rand([8, 12]); stealNext(); setMode('sqchase', null); SFX.pop(); return true; }
    return true;
  }
  if (G.k === 'ride') {
    if (G.phase === 'go') { if (!parkerLying()) { end(); return true; } G.phase = 'up'; G.t0 = TT; setMode('lieride', rand([14, 22])); sqHop(); return true; }
    if (G.phase === 'up') { if (TT - G.t0 > 0.45) { G.phase = 'on'; G.t0 = TT; V.ride = true; V.pose = sqPose('loaf'); V.poseAt = TT + rand([3, 5]); } return true; }
    if (G.phase === 'on') {
      if (P.mode !== 'lieride' || !P.present || P.inRoom) { G.phase = 'down'; G.t0 = TT; sqHop(); return true; }
      if (TT > V.poseAt) { V.pose = sqPose(['loaf', 'nibble', 'sit', 'groom', 'loaf'][Math.floor(Math.random() * 5)]); V.poseAt = TT + rand([3, 6]); }
      V.until = Math.max(V.until, TT + 5); return true;
    }
    if (G.phase === 'down') { if (TT - G.t0 > 0.45) { V.ride = false; V.x = clamp(P.x - P.face * 44 * depthScale(P.d), YX0, YX1); V.d = clamp(P.d - 4, YD0, YD1); end('groom'); if (P.present && !P.inRoom && /^(sit|lie|look|sigh)$/.test(P.mode)) setMode('wag', HABITS.reactionTime.wag); } return true; }
  }
  if (G.k === 'nap') {
    if (G.phase === 'go') { if (!parkerNapping()) { end(); return true; } G.phase = 'curl'; V.pose = sqPose('curl'); V.face = P.face; return true; }
    if (parkerNapping() && P.present && !P.inRoom) { V.until = Math.max(V.until, TT + 6); if (TT > (G.zAt || 0)) { G.zAt = TT + rand([2.4, 3.6]); fx({ type: 'spr', key: 'fx.z', x: V.x + 6, y: Y(V.d) - 18 * depthScale(V.d), vx: 4, vy: -14, life: 1.5, scale: 0.5 }); } return true; }
    end('stand'); V.poseAt = TT + 1.6; return true;          // he woke up: up it gets, and washes its face after
  }
  if (G.k === 'bury') {
    const M = SQP.mound;
    if (G.phase === 'go') { G.phase = 'dig'; G.t0 = TT; V.pose = sqPose('dig'); V.face = Math.random() < 0.5 ? 1 : -1; return true; }
    if (G.phase === 'dig') {
      if (Math.random() < dt * 5) sqDust(V.x + 10 * V.face * depthScale(V.d), V.d);
      if (TT - G.t0 > 2.6) { SQP.mound = { x: V.x + 10 * V.face * depthScale(V.d), d: V.d - 1, nut: false }; G.phase = 'away'; V.mv = { x: clamp(V.x + (Math.sign(V.x - P.x) || 1) * 90, YX0, YX1), d: V.d }; V.face = Math.sign(V.mv.x - V.x) || 1; }
      return true;
    }
    if (G.phase === 'away') {                         // it sits a little way off, looking the other way, very innocent
      G.phase = 'wait'; G.t0 = TT; V.pose = sqPose('stand'); V.face = Math.sign(M.x - V.x) * -1 || 1;
      if (parkerFree()) { const side = Math.sign(M.x - P.x) || 1; goTo(clamp(M.x - 40 * side, YX0, YX1), clamp(M.d, YD0, YD1), () => faceThen(side, () => setMode('sniff', 2.2, { next: () => { digHere(); G.pdig = true; } }))); G.parker = true; }
      return true;
    }
    if (G.phase === 'wait') {
      const found = G.pdig && P.mode !== 'dig', late = TT - G.t0 > (G.parker ? 16 : 6);
      if (found || late) {                             // the nut pops out (Parker dug it up, or it digs it up itself)
        M.nut = true; SFX.pop(); fx({ type: 'glow', x: M.x, y: Y(M.d) - 6, life: 0.7, r: 22, rgb: '255,240,200' });
        G.phase = 'rush'; V.mv = { x: clamp(M.x + (Math.sign(V.x - M.x) || 1) * 22, YX0, YX1), d: M.d }; V.face = Math.sign(M.x - V.x) || 1;
        if (found && P.present && !P.inRoom) setMode('tilt', HABITS.reactionTime.tilt + 0.6);
      }
      return true;
    }
    if (G.phase === 'rush') { G.phase = 'scold'; G.t0 = TT; V.pose = sqPose('scold'); V.face = G.pdig ? Math.sign(P.x - V.x) || 1 : V.face; if (G.pdig) SFX.chitter(); return true; }
    if (G.phase === 'scold' && TT - G.t0 > (G.pdig ? 2.4 : 0.6)) { SQP.mound = null; end('nibble'); V.poseAt = TT + 3; return true; }
    return true;
  }
  return false;
}
function sqDust(x, d) { const col = WX.look === 'snow' ? '#f4f7fb' : WX.look === 'autumn' ? '#d9c08a' : '#c9b08a', s = depthScale(d); fx({ type: 'spr', key: `fx.dust|${col}|${Math.random() < 0.5 ? 0 : 1}`, x, y: Y(d) - 2, vx: (Math.random() - 0.5) * 50 * s, vy: -30 - Math.random() * 20, g: 160, life: 0.5, rot: Math.random() }); }
// where it sits on his back (from his picture, drawn just before it): [x, lift above its own spot on the lawn]
function sqRidePoint() { const t = pkTopAt(P.face > 0 ? 0.4 : 0.6); if (!t) return null; return [t[0], Y(VIS.d) - t[1] - 2]; }
// the buried nut: a little mound in the snow / earth, then the nut on top once it's dug up
function sqItems(items) { if (SQP.mound && !ROOMV.on) items.push({ d: SQP.mound.d, sqm: true }); }
function drawSqMound(ctx) {
  const M = SQP.mound; if (!M) return; const s = depthScale(M.d), x = M.x, y = Y(M.d);
  const col = WX.look === 'snow' ? '#eef2f8' : WX.look === 'autumn' ? '#b89868' : '#a88a64';
  ctx.save(); ctx.fillStyle = 'rgba(60,50,60,0.12)'; ctx.beginPath(); ctx.ellipse(x, y + 1, 13 * s, 4 * s, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(x, y - 2 * s, 11 * s, 5 * s, 0, Math.PI, 0); ctx.ellipse(x, y - 2 * s, 11 * s, 2.5 * s, 0, 0, Math.PI); ctx.fill();
  if (M.nut) { ctx.fillStyle = '#a8703f'; ctx.beginPath(); ctx.ellipse(x + 2 * s, y - 7 * s, 4 * s, 4.8 * s, 0.2, 0, TAU); ctx.fill(); ctx.fillStyle = '#6e4426'; ctx.beginPath(); ctx.ellipse(x + 2 * s, y - 10.5 * s, 4.4 * s, 2.2 * s, 0.2, 0, TAU); ctx.fill(); }
  ctx.restore();
}

// ---------- in his room: a ride on his back, a nap beside him ----------
function sqRoomPlay(Q, dt) {
  let G = Q.play;
  if (!G) {
    if (Q.played || Math.random() > 0.5) return false;
    const k = sqPlayPick(true); if (!k) return false;
    G = Q.play = { k, phase: 'go' }; Q.played = true; Q.until = Math.max(Q.until, TT + 30);
    const row = clamp(Math.round(roomRowF()), 0, roomRows() - 1);
    Q.mv = { x: P.x - P.face * (k === 'nap' ? 46 : 30), row }; Q.face = Math.sign(Q.mv.x - Q.x) || Q.face; Q.pose = 'sit'; Q.why = 'play';
    return true;
  }
  if (Q.mv) return true;
  const end = (pose = 'stand') => { Q.play = null; Q.ride = false; Q.pose = sqPose(pose); Q.poseAt = TT + 2; Q.until = Math.max(Q.until, TT + 8); };
  if (G.k === 'ride') {
    if (G.phase === 'go') { if (!parkerLying() || !P.inRoom) { end(); return true; } G.phase = 'up'; G.t0 = TT; setMode('lieride', rand([14, 22])); sqHop(); return true; }
    if (G.phase === 'up') { if (TT - G.t0 > 0.45) { G.phase = 'on'; Q.ride = true; Q.pose = sqPose('loaf'); Q.poseAt = TT + rand([3, 5]); } return true; }
    if (G.phase === 'on') {
      if (P.mode !== 'lieride' || !P.inRoom || !P.present) { G.phase = 'down'; G.t0 = TT; sqHop(); return true; }
      if (TT > Q.poseAt) { Q.pose = sqPose(['loaf', 'nibble', 'sit', 'groom', 'loaf'][Math.floor(Math.random() * 5)]); Q.poseAt = TT + rand([3, 6]); }
      Q.until = Math.max(Q.until, TT + 5); return true;
    }
    if (G.phase === 'down') { if (TT - G.t0 > 0.45) { Q.ride = false; Q.x = clamp(P.x - P.face * 44, 44, roomR().w - 44); end('groom'); } return true; }
  }
  if (G.k === 'nap') {
    if (G.phase === 'go') { if (!parkerNapping()) { end(); return true; } G.phase = 'curl'; Q.pose = sqPose('curl'); Q.face = P.face; if (P.onBed) Q.ride = true; return true; }
    if (parkerNapping() && P.inRoom && P.present) { Q.until = Math.max(Q.until, TT + 6); if (TT > (G.zAt || 0)) { G.zAt = TT + rand([2.4, 3.6]); if (Q.at) fx({ type: 'spr', key: 'fx.z', x: Q.at[0] - ROOMV.cam + 6, y: Q.at[1] - 16, vx: 4, vy: -14, life: 1.5, scale: 0.5 }); } return true; }
    end('stand'); Q.poseAt = TT + 1.6; return true;
  }
  return false;
}
// the chase without the ball: it dashes from spot to spot just out of his reach; at the end it stands up and chatters at him
function sqChaseRun(dt) {
  const dx = VIS.tx - VIS.x, dd = VIS.td - VIS.d, L = Math.hypot(dx, dd), step = 118 * dt;
  const caught = P.mode === 'sqchase' && Math.hypot(P.x - VIS.x, (P.d - VIS.d) * 1.6) < 40;
  if (L <= step || caught) { if (L <= step) { VIS.x = VIS.tx; VIS.d = VIS.td; if (TT > VIS.runEnd) return sqChaseEnd(); } stealNext(); if (caught) SFX.chitter(); }
  else { VIS.x += dx / L * step; VIS.d += dd / L * step; if (Math.abs(dx) > 1) VIS.face = Math.sign(dx); }
}
function sqChaseEnd() {
  VIS.steal = null; VIS.phase = 'stay'; VIS.play = null; VIS.pose = sqPose('scold'); VIS.poseAt = TT + 2.2; VIS.until = Math.max(VIS.until, TT + 10); SFX.chitter();
  if (P.mode === 'sqchase') { VIS.face = Math.sign(P.x - VIS.x) || 1; faceThen(Math.sign(VIS.x - P.x) || P.face, () => setMode('wag', HABITS.reactionTime.wag + 0.8)); }
}
