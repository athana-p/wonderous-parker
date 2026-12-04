// ================= THE 3D STAGE (wonderous-parker) =================
// The yard is a picture rendered in Blender (blender/render_variants.py): two screens wide, in two layers (far: sky,
// clouds, trees beyond the fence; near: the yard), for each season look and time of day. Parker is a set of rendered
// frames, lit for each time of day.
// The game keeps its own coordinates: x across (scene units, the middle screen is 0..400) and d = how far up the
// screen from the bottom. Because a point on the snow and its place on the picture are the same thing, every
// position, tap test and walk of the game works on the picture as it is; what changes is how much smaller things
// are farther away (the real camera's perspective, depthScale) and that the view pans (CAM3.x).

const IMG3D = 'img3d/';
const ST3 = { meta: null, img: {}, pk: {}, cur: null, old: null, fadeT0: 0, skyTop: '#a9b8e0', ready: false };
const CAM3 = { x: 0, goal: 0, min: -200, max: 200, PAR: 0.55, pan: null, holdUntil: 0, back: null };
const PAN3 = { slop: 8, hold: 3 };          // a finger moved this many px is a drag, not a tap; after a drag the view waits this many seconds, then slides back to him
let PX3 = 1.95;                     // picture px per scene unit (the picture's 780 px of one screen = 400 units); set from meta

// ---------- the camera of the renders: ground point <-> place on the picture ----------
function cam3() { const m = ST3.meta.cam; return { f: m.f, y: m.y, h: m.z, p: m.pitch * Math.PI / 180 }; }
// how far from the camera the snow is at height d (picture rows below the middle are the ground)
function depth3(d) {
  const c = cam3(), H = ST3.meta.size[1], v = H - d * PX3, q = (H / 2 - v) / c.f, cs = Math.cos(c.p), sn = Math.sin(c.p);
  const ry = -c.h * (cs - q * sn) / (q * cs + sn);
  return Math.max(2.5, ry * cs - c.h * sn);
}
// Parker's frames were rendered at this distance: things there are drawn at their own size
let SPOT_D3 = 6.28, SPOT_D_SCENE = 204;
function depthScale(d) { return ST3.meta ? SPOT_D3 / depth3(d) : 1; }

// ---------- loading ----------
function load3(src) { return new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = IMG3D + src; }); }
async function stage3dInit() {
  ST3.meta = await (await fetch(IMG3D + 'meta.json')).json();
  PX3 = ST3.meta.size[0] / 2 / SCENE_W;
  const spot = ST3.meta.spot; SPOT_D_SCENE = (ST3.meta.size[1] - spot[1]) / PX3; SPOT_D3 = depth3(SPOT_D_SCENE);
  ST3.ready = true; stage3dLook();
}
const lookName3 = () => `${WX && (WX.look === 'snow' || WX.season === 'winter') ? 'winter' : 'spring'}_${TOD || 'day'}`;
// (re)load the pictures for the season and time of day; cross-fade from the old ones
async function stage3dLook() {
  if (!ST3.ready || !WX || !TOD) return;
  const key = lookName3(), tod = TOD; if (ST3.cur && ST3.cur.key === key) return;
  if (ST3.loading === key) return; ST3.loading = key;
  if (!ST3.img[key]) { const [far, near] = await Promise.all([load3(`${key}_far.webp`), load3(`${key}_near.webp`)]); ST3.img[key] = { key, far, near, sky: skyTopOf(far) }; }
  if (!ST3.pk[tod]) {
    const set = {}, names = Object.keys(ST3.meta.pk.frames);
    await Promise.all([...names.map(n => load3(`pk_${tod}/pk_${n}.webp`).then(i => { set[n] = i; })), load3(`pk_${tod}/dandy.webp`).then(i => { set.dandy = i; })]);
    ST3.pk[tod] = set;
  }
  if (ST3.loading !== key) return;
  ST3.loading = null; ST3.old = ST3.cur; ST3.cur = ST3.img[key]; ST3.pkSet = ST3.pk[tod]; ST3.fadeT0 = TT;
}
function skyTopOf(img) {            // the colour at the very top of the sky, to fill a phone taller than the picture
  if (!img) return '#a9b8e0';
  try { const c = document.createElement('canvas'); c.width = 4; c.height = 4; const x = c.getContext('2d'); x.drawImage(img, img.width / 2 - 2, 0, 4, 4, 0, 0, 4, 4); const d = x.getImageData(1, 1, 1, 1).data; return `rgb(${d[0]},${d[1]},${d[2]})`; } catch (e) { return '#a9b8e0'; }
}

// ---------- the camera follows Parker when he nears an edge of the view ----------
function stage3dCamera(dt) {
  track3(dt);
  if (CAM3.pan && CAM3.pan.moved) return;                                    // your finger has the view
  if (!P.present || ROOMV.on) { CAM3.x += (CAM3.goal - CAM3.x) * (1 - Math.exp(-3 * dt)); return; }
  if (TT < CAM3.holdUntil) return;                                            // just let go: stay a moment
  if (CAM3.back != null) { CAM3.goal = CAM3.back; CAM3.back = null; }        // then back to the view from before the drag
  const sx = P.x - CAM3.goal, edge = 110;                                     // (where the view is heading, so a slide back isn't cut short)
  if (sx < edge) CAM3.goal = P.x - edge; else if (sx > SCENE_W - edge) CAM3.goal = P.x - (SCENE_W - edge);
  CAM3.goal = clamp(CAM3.goal, CAM3.min, CAM3.max);
  CAM3.x += (CAM3.goal - CAM3.x) * (1 - Math.exp(-(TT < CAM3.holdUntil + 3 ? 1.8 : 3.5) * dt));   // after a drag: a gentle slide back to him
}
// dragging the view with a finger (from a press that didn't land on anything else); `tap` runs instead if it never moved
function pan3Start(e, tap) { CAM3.pan = { id: e.pointerId, cx: e.clientX, cam0: CAM3.x, moved: false, tap }; try { cv.setPointerCapture(e.pointerId); } catch (err) { } }
function pan3Move(e) {
  const pn = CAM3.pan; if (!pn || e.pointerId !== pn.id) return false;
  const dx = e.clientX - pn.cx; if (!pn.moved && Math.abs(dx) < PAN3.slop) return true;
  pn.moved = true; CAM3.x = CAM3.goal = clamp(pn.cam0 - dx / cv.getBoundingClientRect().width * SCENE_W, CAM3.min, CAM3.max);
  return true;
}
function pan3End(e, cancel) {
  const pn = CAM3.pan; if (!pn || (e && e.pointerId !== pn.id)) return false;
  CAM3.pan = null;
  if (pn.moved) { CAM3.holdUntil = TT + PAN3.hold; CAM3.back = pn.cam0; } else if (!cancel && pn.tap) pn.tap();
  return true;
}

// ---------- drawing the yard ----------
function drawYard3(ctx, set, alpha) {
  if (!set || !set.near) return;
  const w = ST3.meta.size[0] / PX3, h = ST3.meta.size[1] / PX3, top = V.H - h;
  ctx.save(); ctx.globalAlpha = alpha;
  if (top > 0) { ctx.fillStyle = set.sky; ctx.fillRect(0, 0, SCENE_W, top + 2); }
  if (set.far) ctx.drawImage(set.far, -200 - CAM3.x * CAM3.PAR, top, w, h);
  ctx.drawImage(set.near, -200 - CAM3.x, top, w, h);
  ctx.restore();
}
function drawBackground3(ctx) {
  if (!ST3.cur) { ctx.fillStyle = '#b9c2e6'; ctx.fillRect(0, 0, SCENE_W, V.H); return; }
  const fade = ST3.old ? clamp((TT - ST3.fadeT0) / 1.2) : 1;
  if (ST3.old && fade < 1) drawYard3(ctx, ST3.old, 1); else ST3.old = null;
  drawYard3(ctx, ST3.cur, fade);
}
// warm breathing glows on the windows, door and lamps (dusk and night; faint in the morning)
function drawGlows3(ctx) {
  const k = { morning: 0.3, day: 0, dusk: 0.9, night: 1 }[TOD] || 0; if (!k || !ST3.meta) return;
  const top = V.H - ST3.meta.size[1] / PX3;
  ST3.meta.glows.forEach(([x, y], i) => {
    const r = [42, 42, 34, 26, 18, 34][i] || 30, br = 0.32 * k * (1 + 0.12 * Math.sin(TT * 1.6 + i));
    ART.draw('fx.glow', ctx, x / PX3 - 200, top + y / PX3, r, '255,206,140', br);
  });
}

// ---------- Parker: his paper pose (parkerDrawing) tells us which rendered frame to show ----------
// which way he is walking: across (side frames), toward the camera or away (from how he actually moved)
const MOVE3 = { x: null, d: 0, vx: 0, vd: 0 };
function track3(dt) {
  if (MOVE3.x == null || dt <= 0) { MOVE3.x = P.x; MOVE3.d = P.d; return; }
  const k = 1 - Math.exp(-10 * dt);
  MOVE3.vx += ((P.x - MOVE3.x) / dt - MOVE3.vx) * k; MOVE3.vd += ((P.d - MOVE3.d) / dt - MOVE3.vd) * k; MOVE3.x = P.x; MOVE3.d = P.d;
}
function walkDir3() { const ax = Math.abs(MOVE3.vx), ad = Math.abs(MOVE3.vd) * 1.8; return ad > ax && ad > 8 ? (MOVE3.vd < 0 ? 'walkf' : 'walkb') : 'walk'; }
function parkerFrame3(dr) {
  const parts = dr.key.split('|'), base = parts[0].replace('parker.', ''), expr = parts[1] || '', m = P.mode;
  const flip = (dr.sx || P.face) < 0, alt = (n, rate) => Math.floor(TT * rate) % n;
  const blink = TT > P.blinkAt && TT < P.blinkAt + 2 / 12;
  if (base === 'door' || m === 'inhouse') return null;                       // indoors, peeking out: not in the yard
  if (base === 'trot' || base === 'gallop') {
    const dir = walkDir3(), rate = P.data && P.data.slow ? 6 : 11;
    return { n: dir + alt(8, rate), flip: dir === 'walk' ? flip : MOVE3.vx < -4 };
  }
  if (m === 'turn') return { n: 'turn', flip: false };
  if (base === 'sit') {
    if (expr === 'yawn') return { n: 'yawn', flip };
    if (expr === 'happy') return { n: (dr.lift > 4 ? 'happy' : 'sithappy') + alt(2, 8), flip };      // in the air: the standing ^^ frames
    if (expr === 'content') return { n: 'sitcontent', flip };
    if (expr === 'sleepy') return { n: 'sitsleepy', flip };
    if (expr === 'blink') return { n: 'sitblink', flip };
    return { n: 'sit' + alt(2, /wag|arrive|gift|pose|expect|waitthrow/.test(m) ? 7 : 2), flip };
  }
  if (base === 'lie') {
    if (expr === 'sleepy') return { n: 'sleep' + alt(2, 0.7), flip };
    if (expr === 'happy') return { n: 'belly' + alt(2, 6), flip };          // rolling: belly up between the turns
    return { n: 'lie' + alt(2, expr === 'pant' ? 5 : 2), flip };
  }
  if (base === 'belly') return { n: 'belly' + alt(2, 5), flip };
  if (base === 'flat') return { n: 'flat' + alt(2, 2), flip };
  if (base === 'bow') return { n: 'bow' + alt(2, 5), flip };
  if (base === 'stretch') return { n: 'stretch', flip };
  if (base === 'shake') return { n: 'shake' + alt(2, 10), flip };
  if (base === 'bat') return { n: parts[1] === '1' ? 'bat0' : 'bat1', flip };
  if (base === 'tug') return { n: 'tug' + (parts[1] === '1' ? 1 : 0), flip };
  if (base === 'nosepush') return { n: 'nosepush' + alt(2, 4), flip };
  if (base === 'sniff') return { n: 'sniff' + alt(2, 4), flip };
  if (base === 'look') return { n: 'look' + (parts[1] === '1' ? 1 : 0), flip };
  return { n: blink ? 'blink' : 'idle' + alt(4, 6), flip };              // standing (and the moves still to come: stiff, sill)
}
// where a point of the current frame is in the yard (anchors are measured on the renders: blender/render_variants.py)
function anchor3(which) {
  const L = ST3.last, A = ST3.meta && ST3.meta.pk.anchors; if (!L || !A || !A[L.n]) return null;
  const a = A[L.n][which], spot = ST3.meta.spot;
  return [P.x + (a[0] - spot[0]) / PX3 * L.s * (L.flip ? -1 : 1), Y(P.d) + (a[1] - spot[1]) / PX3 * L.s - L.lift];
}
// a thing the paper drawing holds in his mouth (the rendered frames don't have it, so it is drawn at the mouth)
const HELD3 = ['card', 'ball', 'twig', 'duck', 'rope'];
function held3(key) { const a = key.split('|'); return a[0] === 'parker.sit' && HELD3.includes(a[5]) ? a[5] : a[0] === 'parker.lie' && a[3] === 'bone' ? 'bone' : null; }
function parkerCenter3() { const h = anchor3('head'); return h ? [h[0], (h[1] + Y(P.d) - ST3.last.lift) / 2] : null; }
function drawParker3(ctx, dr, alpha = 1, scaleMul = 1) {
  const set = ST3.pkSet, fr = parkerFrame3(dr); if (!set || !fr) { ST3.last = null; return !!(set && !fr); }
  const img = set[fr.n] || set.idle0; if (!img) return false;
  const s = depthScale(P.d) * scaleMul, c = ST3.meta.pk.crop, spot = ST3.meta.spot;
  const ax = (spot[0] - c[0]) / PX3 * s, ay = (spot[1] - c[1]) / PX3 * s, w = img.width / PX3 * s, h = img.height / PX3 * s;
  ST3.last = { n: set[fr.n] ? fr.n : 'idle0', flip: fr.flip, s, lift: dr.lift };
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(P.x, Y(P.d) - dr.lift);
  if (fr.flip) ctx.scale(-1, 1);
  ctx.drawImage(img, -ax, -ay, w, h); ctx.restore();
  return true;
}
// a rendered dandelion (the fluffy puffs are still the paper ones for now)
function drawDandy3(ctx, f, grow, sw) {
  const img = ST3.pkSet && ST3.pkSet.dandy; if (!img || f.kind === 'puff') return false;
  const s = depthScale(f.d) * (0.2 + 0.8 * grow), c = ST3.meta.dandy.crop, spot = ST3.meta.spot;
  const ax = (spot[0] - c[0]) / PX3 * s, ay = (spot[1] - c[1]) / PX3 * s;
  ctx.save(); ctx.globalAlpha = Math.min(1, grow * 3); ctx.translate(f.x, Y(f.d)); ctx.rotate(sw); ctx.drawImage(img, -ax, -ay, img.width / PX3 * s, img.height / PX3 * s); ctx.restore();
  return true;
}

// ---------- where things are in the rendered yard (scene units; see the README for how they were measured) ----------
// one cottage for every house level for now; the doghouse and the cabin come later
(function layout3() {
  const H3 = { door: { x: 119, d: 286 }, shelter: [150, 288], shade: [205, 280], giftbox: { x: 250, d: 284 }, bowl: [193, 279], eat: [160, 272], bed: [96, 276],
    lamp: { x: -137, d: 300, post: true }, stones: [], path: 119, porch: [78, 160], tap: [29, 273, 222, 6], perches: [[200, 230]], top: 220,
    tour: [[44, 282, 1, 'sniff'], [119, 280, 1, 'look'], [205, 279, 1, 'look'], [262, 283, -1, 'sniff']] };
  for (const lv of [1, 2, 3]) Object.assign(HOUSES[lv], H3);
  HOUSE.d = 305; MAILBOX.x = 345; MAILBOX.d = 289; LAMP.x = -137; LAMP.d = 300;
})();
// where he and the things on the snow may be: the yard in front of the house, both screens
const YARD3 = { x0: -150, x1: 550, d0: 150, d1: 266 };
const YX0 = -140, YX1 = 540, YD0 = 166, YD1 = 262;          // where he walks and things lie (a little inside YARD3)
