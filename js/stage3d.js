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
const CAM3 = { x: 0, goal: 0, min: -200, max: 200, PAR: 0.55 };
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
  if (!P.present || ROOMV.on) { CAM3.x += (CAM3.goal - CAM3.x) * (1 - Math.exp(-3 * dt)); return; }
  const sx = P.x - CAM3.x, edge = 110;
  if (sx < edge) CAM3.goal = P.x - edge; else if (sx > SCENE_W - edge) CAM3.goal = P.x - (SCENE_W - edge);
  CAM3.goal = clamp(CAM3.goal, CAM3.min, CAM3.max);
  CAM3.x += (CAM3.goal - CAM3.x) * (1 - Math.exp(-3.5 * dt));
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
function parkerFrame3(dr) {
  const k = dr.key, f = Math.floor((TT - P.t0) * 12), wag = Math.floor(TT * 6) % 4, blink = /\|blink\|/.test(k + '|');
  const base = k.split('|')[0].replace('parker.', ''), expr = k.split('|')[1] || '';
  if (/^(trot|run|gallop)$/.test(base)) return { n: 'walk' + (Math.floor(TT * 10) % 8), flip: dr.sx < 0 };
  if (/^(lie|belly|flat|pant|stiff)$/.test(base) || /sleep|nap|stir|sunnap|catsun|chew|roll/.test(P.mode)) {
    if (/sleepy|sleep/.test(expr) || /^(sleep|nap|sunnap|catsun)$/.test(P.mode)) return { n: 'sleep' + (Math.floor(TT / 1.6) % 2), flip: P.face < 0 };
    return { n: 'lie' + (Math.floor(TT * 4) % 2), flip: P.face < 0 };
  }
  if (base === 'sit') {
    if (expr === 'happy') return { n: 'happy' + (Math.floor(TT * 8) % 2), flip: P.face < 0 };
    return { n: blink ? 'blink' : 'sit' + (Math.floor(TT * 4) % 2), flip: P.face < 0 };
  }
  if (base === 'door') return null;                 // he's indoors, peeking: nothing in the yard
  return { n: blink ? 'blink' : 'idle' + wag, flip: P.face < 0 };       // stand, look, sniff, bow, shake, tug...: standing for now
}
function drawParker3(ctx, dr, alpha = 1, scaleMul = 1) {
  const set = ST3.pkSet, fr = parkerFrame3(dr); if (!set || !fr) return false;
  const img = set[fr.n] || set.idle0; if (!img) return false;
  const s = depthScale(P.d) * scaleMul, c = ST3.meta.pk.crop, spot = ST3.meta.spot;
  const ax = (spot[0] - c[0]) / PX3 * s, ay = (spot[1] - c[1]) / PX3 * s, w = img.width / PX3 * s, h = img.height / PX3 * s;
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
