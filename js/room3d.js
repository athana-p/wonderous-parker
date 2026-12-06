// ================= HIS ROOM IN 3D (the cabin and the big house, inside) =================
// The rendered room (blender/room.py, render_room.py) laid over the paper room's own layout, so everything the room code
// knows still fits: the door, the windows, the three floor rows, where things stand and hang. Put together like this:
//   outside: one picture behind the whole house — the 3D sky (gradient, the sun or moon by the real time, clouds) and the
//            yard's far trees — seen through both windows and over the roof (so there is only ever one sun); the yard's
//            lawn or snow under the house
//   the back wall (the wallpaper you chose) → the floor → the shell (attic, roof, side walls, window frames, curtains,
//   door frame, lamp) → the door (shut or open) → the furniture and Parker, row by row (js/decor.js drawDecorScene)
// Pictures: img3d/room{2|3}_{tod}/ (shell, wall_*, floor_*, door0/1) and img3d/room_{tod}/f_*.webp (the furniture, the
// same for both houses); where each goes: meta.room. Until they have come, the paper room is drawn.
const ROOM3 = { sets: {}, furn: {}, cur: null, old: null, fadeT0: 0, OUTY: 210, PAR: 0.5 };
const room3Meta = lv => ST3.meta && ST3.meta.room && ST3.meta.room[lv];
// load a house's room for a time of day (all its walls and floors: they are small), and the furniture lit for it
function room3Load(lv, tod) {
  const key = lv + '_' + tod, m = room3Meta(lv); if (!m || ROOM3.sets[key]) return ROOM3.sets[key];
  const set = ROOM3.sets[key] = { key, lv, tod, wall: {}, floor: {}, ready: false };
  const dir = `room${lv}_${tod}/`, L = n => load3(dir + n + '.webp');
  const jobs = [L('shell').then(i => { set.shell = i; }), L('door0').then(i => { set.door0 = i; }), L('door1').then(i => { set.door1 = i; })];
  for (const k of ['base', 'stripe', 'gingham', 'paw']) jobs.push(L('wall_' + k).then(i => { set.wall[k] = i; }));
  for (const k of ['base', 'herring', 'checker', 'terra']) jobs.push(L('floor_' + k).then(i => { set.floor[k] = i; }));
  set.done = Promise.all(jobs.concat([room3FurnLoad(tod)])).then(() => { set.ready = true; });
  return set;
}
function room3FurnLoad(tod) {
  if (ROOM3.furn[tod]) return ROOM3.furn[tod].done;
  const F = ROOM3.furn[tod] = {}, names = Object.keys((ST3.meta.room || {}).furn || {});
  F.done = Promise.all(names.map(n => load3(`room_${tod}/f_${n}.webp`).then(i => { F[n] = i; })));
  return F.done;
}
// the set to draw now (the time of day changing: the old one stays until the new one has come, then fades into it)
function room3Set() {
  const lv = Math.max(2, houseLevel()), tod = ST3.tod || TOD || 'day', want = room3Load(lv, tod);
  if (!want) return null;
  if (want.ready && ROOM3.cur !== want) { ROOM3.old = ROOM3.cur && ROOM3.cur.lv === lv ? ROOM3.cur : null; ROOM3.cur = want; ROOM3.fadeT0 = TT; }
  return ROOM3.cur && ROOM3.cur.lv === lv && ROOM3.cur.ready ? ROOM3.cur : null;
}
const room3Fade = () => ROOM3.old ? clamp((TT - ROOM3.fadeT0) / FADE3) : 1;
// warm the room's pictures up once the yard is in (so the first time you go in it's there)
function room3Preload() { portrait3Load(); if (houseLevel() >= 2 && ST3.meta && ST3.meta.room) room3Load(Math.max(2, houseLevel()), ST3.tod || TOD || 'day'); }

// ---------- drawing ----------
// outside the house: the sky and the far trees, moving slower than the room as you slide it; the lawn under the house
function room3Outside(ctx, g, R) {
  const set = ST3.cur; if (!set) return;
  const w = ST3.meta.size[0] / PX3, h = ST3.meta.size[1] / PX3, top = V.H - h + ROOM3.OUTY - g.lift, sk = ST3.sky[set.tod];
  const keep = CAM3.x; CAM3.x = (ROOMV.cam - (R.w - SCENE_W) / 2) * ROOM3.PAR;          // (the sky's own parallax reads CAM3.x)
  ctx.save();
  ctx.fillStyle = set.sky; ctx.fillRect(0, 0, SCENE_W, V.H);
  if (sk && sk.sky) { ctx.drawImage(sk.sky, -200, top, w, h + 1); drawSky3(ctx, sk, set.tod, top); }
  if (set.far) ctx.drawImage(set.far, -200 - CAM3.x * CAM3.PAR, top, w, h);
  if (WX && WX.kind === 'fog') drawFog3(ctx, top);
  stage3dWeather(ctx);                                                              // grey weather out there; inside stays cosy
  const gy = g.F1 + 10; ctx.beginPath(); ctx.rect(0, gy, SCENE_W, V.H - gy); ctx.clip();   // the lawn (or snow) under the house: the front of the yard
  ctx.drawImage(set.near, -200 - CAM3.x, V.H - h, w, h);
  ctx.restore();
  CAM3.x = keep;
}
// the room's own layers for one set, in room coordinates (the caller has moved to the room's slide)
function room3Layers(ctx, set, g, R, alpha) {
  const m = room3Meta(set.lv), px = m.px, x0 = -16, y0 = g.F1 - 532, look = S.roomLook || {};
  const at = (img, c) => { if (img) ctx.drawImage(img, x0 + c[0] / px, y0 + c[1] / px, img.width / px, img.height / px); };
  ctx.save(); ctx.globalAlpha *= alpha;
  at(set.wall[look.wall || 'base'] || set.wall.base, m.crops.wall);
  at(set.floor[look.floor || 'base'] || set.floor.base, m.crops.floor);
  at(set.shell, m.crops.shell);
  at(TT < ROOMV.doorOpenUntil ? set.door1 : set.door0, m.crops.door);
  ctx.restore();
}
// a piece of furniture at its place (a = decorAnchor: x, y, size), the way the paper one was drawn; false: not rendered
function drawFurn3(r, a, k = 1, rot = 0, alpha = 1) {
  const id = r.id.replace(':', '_');                                                // (a souvenir 'sv:fuji' is the picture 'sv_fuji')
  const F = ROOM3.cur && ROOM3.furn[ROOM3.cur.tod], fm = ST3.meta && ST3.meta.room && ST3.meta.room.furn && ST3.meta.room.furn[id];
  const img = F && F[id]; if (!img || !fm) return false;
  const old = ROOM3.old && ROOM3.furn[ROOM3.old.tod] && ROOM3.furn[ROOM3.old.tod][id], f = old ? room3Fade() : 1;
  const px = ST3.meta.room[ROOM3.cur.lv].px, s = a[2] * k, flip = r.f && !(DECOR[r.id] && DECOR[r.id].noFlip);
  if (r.id === 'frame') frameCard3(r, a, s);                                         // the postcard behind the frame's window
  const dx = (fm.crop[0] - fm.at[0]) / px * s, dy = (fm.crop[1] - fm.at[1]) / px * s;
  ctx.save(); ctx.translate(a[0], a[1]); if (rot) ctx.rotate(rot); if (flip) ctx.scale(-1, 1);
  const a0 = ctx.globalAlpha * alpha;
  if (old && f < 1) { ctx.globalAlpha = a0; ctx.drawImage(old, dx, dy, old.width / px * s, old.height / px * s); }
  ctx.globalAlpha = a0 * f; ctx.drawImage(img, dx, dy, img.width / px * s, img.height / px * s);
  ctx.restore();
  return true;
}
function frameCard3(r, a, s) {
  const [x, y, w, h] = FRAME_WIN;
  if (!r.pc) { ctx.save(); ctx.fillStyle = '#efe2c8'; ctx.fillRect(a[0] + x * s, a[1] + y * s, w * s, h * s); ctx.restore(); return; }
  const [id, yr, fr] = r.pc.split('~');
  try { ctx.drawImage(ART.card(id, 'front', 0.25, yr ? +yr : undefined, fr || undefined), a[0] + x * s, a[1] + y * s, w * s, h * s); } catch (e) { }
}
// Parker indoors: his yard frames, sized for the floor row he's in (the room's camera sees him from nearly the same height)
function room3ParkerAt(sx, sy, k) {
  const m = ST3.meta.room, s = k / ROOM_K * m.K_MID / (ST3.meta.cam.f / SPOT_D3 / PX3), tod = ST3.tod || TOD;
  // at night his frames are moonlit (bluish, faded, hardly a shadow): indoors under the lamps he wears the warm evening ones
  // (loaded the first time he's indoors at night; until then the night ones)
  return [sx, sy, s, null, tod === 'night' ? { set: pkLoad3('dusk'), tod: 'dusk' } : null];
}
// the whole room (instead of the paper one) — false until its pictures have come
function drawRoom3() {
  const set = room3Set(); if (!set || !ST3.cur || !ST3.pkSet) return false;
  const R = roomR(), g = roomGeom(), cam = ROOMV.cam;
  ctx.setTransform(cv.width / SCENE_W, 0, 0, cv.width / SCENE_W, 0, 0);
  room3Outside(ctx, g, R);
  ctx.save(); ctx.translate(-cam, 0);
  const f = room3Fade();
  if (ROOM3.old && f < 1) room3Layers(ctx, ROOM3.old, g, R, 1);
  else ROOM3.old = ROOM3.old && f < 1 ? ROOM3.old : null;
  room3Layers(ctx, set, g, R, ROOM3.old ? f : 1);
  drawDecorScene(g, R, () => {
    const dr = parkerDrawing(), [sx, sy, k] = roomParkerScreen(), x = sx + cam;
    if ((ST3.tod || TOD) === 'night') ART.draw('live.shadow.parker', ctx, x, sy + 1, (isLying() ? 64 : 46) * k, 6 * k, 0.55 / (1 + dr.lift / 34));   // (under the lamps: a soft shadow right under him)
    if (!drawParker3(ctx, dr, 1, 1, [P.pack && 'pack'].filter(Boolean), room3ParkerAt(x, sy, k))) drawSprite(sprite(dr.key), x, sy - dr.lift, { sx: dr.sx, scale: k });
  });
  if (noteOnBed()) { const a = decorAnchor(decorBed(), g); drawNoteAt(ctx, a[0] + 28, a[1] - 14, a[2]); }      // a note waiting on his bed
  const L = LAY;
  if (L.p.lamp) for (const r of decorItems()) if (r.id === 'floorlamp') { const a = decorAnchor(r, g); if (a) ART.draw('live.lampGlow', ctx, a[0], a[1] - DECOR.floorlamp.glow * a[2], L.p.lamp * 0.6); }
  ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, SCENE_W, g.C - (R.level === 3 ? 110 : 124)); ctx.clip(); ART.draw('live.weather', ctx, WX, V.H, TT, V.res); ctx.restore();   // rain and snow over the roof
  drawFX();
  return true;
}

// ---------- the little visitors' pictures on their page (js/ui.js renderPals): their rendered selves, in daylight ----------
const PORTRAIT3 = { sparrow: 'sparrow0', cat: 'cat_sit', squirrel: 'squirrel_nibble' }, PORT3 = {};
function portrait3Load() {
  if (!ST3.meta || !ST3.meta.props) return;
  for (const k in PORTRAIT3) if (!PORT3[k] && ST3.meta.props[PORTRAIT3[k]]) { PORT3[k] = 'loading'; load3(`pk_day/pp_${PORTRAIT3[k]}.webp`).then(i => { PORT3[k] = i; }, () => { PORT3[k] = null; }); }
}
// a size × size picture of one of them (null until loaded: the paper one is used); dim: not met yet (a grey shadow)
function portrait3(k, size, dim) {
  const im = PORT3[k]; if (!im || im === 'loading') return null;
  if (!im._box) {                                   // where it is in its picture
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height).data; let x0 = c.width, y0 = c.height, x1 = 0, y1 = 0;
    for (let y = 0; y < c.height; y++) for (let i = 0; i < c.width; i++) if (d[(y * c.width + i) * 4 + 3] > 40) { if (i < x0) x0 = i; if (i > x1) x1 = i; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    im._box = x1 > x0 ? [x0, y0, x1 - x0 + 1, y1 - y0 + 1] : [0, 0, im.width, im.height];
  }
  const [bx, by, bw, bh] = im._box, dpr = Math.min(2, window.devicePixelRatio || 1), c = document.createElement('canvas');
  c.width = c.height = size * dpr; c.style.width = c.style.height = size + 'px';
  const x = c.getContext('2d'), s = size * dpr * 0.9 / Math.max(bw, bh);
  if (dim) { x.globalAlpha = 0.22; x.filter = 'grayscale(1)'; }
  x.drawImage(im, bx, by, bw, bh, (size * dpr - bw * s) / 2, (size * dpr - bh * s) / 2, bw * s, bh * s);
  return c;
}
