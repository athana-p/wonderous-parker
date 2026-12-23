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
  if (V.mv) {
    const dx = V.mv.x - V.x, dd = V.mv.d - V.d, step = VIS_SPEED.squirrel * 0.8 * dt;
    if (Math.abs(dx) <= step && Math.abs(dd) <= step) { V.x = V.mv.x; V.d = V.mv.d; V.mv = null; V.poseAt = TT; }
    else { V.x += clamp(dx, -step, step); V.d += clamp(dd, -step * 0.6, step * 0.6); }
    return;
  }
  if (TT > V.until) return visitorLeave();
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
  if (Q.mv) {                                         // hopping across the floor (and from row to row)
    const dx = Q.mv.x - Q.x, dr = Q.mv.row - Q.row, step = 70 * dt;
    if (Math.abs(dx) <= step && Math.abs(dr) < 0.03) {
      Q.x = Q.mv.x; Q.row = Q.mv.row; Q.mv = null; Q.poseAt = TT;
      if (Q.phase === 'back') { Q.phase = 'dive'; Q.t0 = TT; }
      else if (Q.why === 'fire' || Q.why === 'cushion' || Q.why === 'rug') { Q.pose = sqPose(Q.why === 'fire' && Math.random() < 0.6 ? 'curl' : 'loaf'); Q.poseAt = TT + rand([8, 16]); }
    } else { Q.x += clamp(dx, -step, step); Q.row += clamp(dr, -dt * 1.2, dt * 1.2); }
    return;
  }
  if (Q.phase === 'dive') { if (TT - Q.t0 > 0.5) { HOMEV.sq = null; HOMEV.peekT0 = TT + 0.4; HOMEV.peekAt = TT + 9; } return; }
  if (TT > Q.until) { Q.phase = 'back'; Q.mv = { ...Q.home }; Q.face = Math.sign(Q.home.x - Q.x) || Q.face; Q.pose = 'sit'; return; }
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
  const pose = hop ? (u < 0.35 ? 'hop0' : 'hop1') : Q.phase === 'dive' ? 'nibble' : Q.pose, y = lerp(g.rows[r0], g.rows[r1], f) - lift;
  if (ST3.meta && ST3.meta.room && hasProp3('squirrel_' + pose)) { ctx.save(); ctx.globalAlpha *= al; drawPropFoot3(ctx, 'squirrel_' + pose, Q.x, y, room3ParkerAt(0, 0, sk * ROOM_K)[2] * VIS3_K.squirrel, { flip: Q.face < 0 }); ctx.restore(); return; }
  drawSprite(sprite(`visitor.squirrel|${['sit', 'nibble', 'hop0', 'hop1'].includes(pose) ? pose : 'sit'}`), Q.x, y - 2, { sx: Q.face, scale: sk, alpha: al });
}
function sqTick(dt) { sqOutTick(); sqRoomTick(dt); }
