// ================= THE 3D STAGE (wonderous-parker) =================
// The yard is a picture rendered in Blender (blender/render_variants.py): two screens wide, in two layers (far: sky,
// clouds, trees beyond the fence; near: the yard), for each season look and time of day. Parker is a set of rendered
// frames, lit for each time of day.
// The game keeps its own coordinates: x across (scene units, the middle screen is 0..400) and d = how far up the
// screen from the bottom. Because a point on the snow and its place on the picture are the same thing, every
// position, tap test and walk of the game works on the picture as it is; what changes is how much smaller things
// are farther away (the real camera's perspective, depthScale) and that the view pans (CAM3.x).

const IMG3D = 'img3d/';
const ST3 = { meta: null, img: {}, pk: {}, peek: {}, fit: {}, sky: {}, cur: null, old: null, fadeT0: 0, skyTop: '#a9b8e0', ready: false };
const CAM3 = { x: 0, goal: 0, min: -200, max: 200, PAR: 0.55, pan: null, holdUntil: 0, back: null };
const FADE3 = 5;                    // seconds: one time of day turns softly into the next (sky, yard, house, Parker)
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
// (?r= is the picture's fingerprint from meta.rev (blender/stamp_rev.py): the service worker keeps pictures between
//  versions and only a changed fingerprint is fetched again)
function rev3(src) { const i = src.lastIndexOf('/'), r = ST3.meta && ST3.meta.rev && ST3.meta.rev[i < 0 ? src : src.slice(0, i)]; return r ? '?r=' + r : ''; }
function load3(src) { return new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = IMG3D + src + rev3(src); }); }
async function stage3dInit() {
  ST3.meta = await (await fetch(IMG3D + 'meta.json', { cache: 'no-cache' })).json();       // (never an old copy: it says which pictures exist)
  PX3 = ST3.meta.size[0] / 2 / SCENE_W;
  const spot = ST3.meta.spot; SPOT_D_SCENE = (ST3.meta.size[1] - spot[1]) / PX3; SPOT_D3 = depth3(SPOT_D_SCENE);
  layoutHouses3(); placeFixedToys3();
  ST3.ready = true; stage3dLook();
}
// the yard's look: winter (snow) or the season (a season not rendered yet shows spring); the houses have no summer / autumn pictures of their own
const lookName3 = () => { const s = WX && (WX.look === 'snow' || WX.season === 'winter') ? 'winter' : (WX && WX.season) || 'spring', t = TOD || 'day';
  return ST3.meta && !(ST3.meta.variants || []).includes(`${s}_${t}`) ? `spring_${t}` : `${s}_${t}`; };
const houseKey3 = key => key.replace(/^(summer|autumn)_/, 'spring_');
// (re)load the pictures for the season and time of day; cross-fade from the old ones
async function stage3dLook() {
  if (!ST3.ready || !WX || !TOD) return;
  const key = lookName3(), tod = TOD; if (ST3.cur && ST3.cur.key === key) return;
  if (ST3.loading === key) return; ST3.loading = key;
  const first = !ST3.cur, pkSet = pkLoad3(tod);
  if (!ST3.img[key]) {
    const [far, near, sk] = await Promise.all([load3(`${key}_far.webp`), load3(`${key}_near.webp`), skyLoad3(tod)]);
    ST3.img[key] = { key, tod, far, near, sky: skyTopOf(sk ? sk.sky : far), house: {} };
  }
  if (!first) await pkSet.done;          // a new time of day: he keeps the old light until all of the new frames are here
  await loadHouses3(key, tod);
  if (ST3.loading !== key) return;
  // (opening the game: the yard shows as soon as it's here; his frames fill in as they arrive)
  ST3.loading = null; ST3.old = ST3.cur; ST3.cur = ST3.img[key]; ST3.fadeT0 = TT;
  ST3.pkOld = ST3.pkSet && ST3.pkSet !== pkSet ? ST3.pkSet : null; ST3.todOld = ST3.tod; ST3.pkSet = pkSet; ST3.tod = tod;
  if (S.wardrobe && S.wardrobe.on) fitSet3(S.wardrobe.on, tod);                      // what he's wearing, next
  pkSet.done.then(() => setTimeout(() => { for (const k of ['ball', 'card']) fitSet3(k, tod); room3Preload(); }, 2000));   // the ball / card in his mouth, and his room (js/room3d.js): later, when all else is in
}
// his frames for a time of day: the set object at once (it fills in as pictures arrive), .done when they all have
function pkLoad3(tod) {
  if (ST3.pk[tod]) return ST3.pk[tod];
  const set = ST3.pk[tod] = {}, names = Object.keys(ST3.meta.pk.frames), puffs = [...Array((ST3.meta.puff || {}).n || 0).keys()];
  const order = ['idle0', 'sit0', ...names.filter(n => n !== 'idle0' && n !== 'sit0')];          // (the ones he's most likely in first)
  Object.defineProperty(set, 'done', { enumerable: false, value: Promise.all([...order.map(n => load3(`pk_${tod}/pk_${n}.webp`).then(i => { set[n] = i; })), load3(`pk_${tod}/dandy.webp`).then(i => { set.dandy = i; }),
    ...puffs.map(i => load3(`pk_${tod}/puff${i}.webp`).then(im => { set['puff' + i] = im; })),
    ...Object.keys(ST3.meta.props || {}).map(n => load3(`pk_${tod}/pp_${n}.webp`).then(im => { set['pp_' + n] = im; }))]) });
  return set;
}
function skyTopOf(img) {            // the colour at the very top of the sky, to fill a phone taller than the picture
  if (!img) return '#a9b8e0';
  try { const c = document.createElement('canvas'); c.width = 4; c.height = 4; const x = c.getContext('2d'); x.drawImage(img, img.width / 2 - 2, 0, 4, 4, 0, 0, 4, 4); const d = x.getImageData(1, 1, 1, 1).data; return `rgb(${d[0]},${d[1]},${d[2]})`; } catch (e) { return '#a9b8e0'; }
}

// the sky of a time of day (render_variants.py parts=sky): its gradient, the clouds, the sun or the moon and a star
function skyLoad3(tod) {
  const m = ST3.meta && ST3.meta.sky; if (!m) return Promise.resolve(null);
  if (ST3.sky[tod]) return ST3.sky[tod].ready;
  const set = ST3.sky[tod] = { clouds: [], tint: {} }, night = tod === 'night';
  set.ready = Promise.all([load3(`sky_${tod}.webp`).then(i => { set.sky = i; }), ...m.clouds.map((a, i) => load3(`cloud${i}_${tod}.webp`).then(im => { set.clouds[i] = im; })),
    ...(night ? ['moon', 'star'] : ['sun']).map(n => load3(`${n}_${tod}.webp`).then(im => { set[n] = im; }))]).then(() => set);
  return set.ready;
}

// ---------- the camera follows Parker when he nears an edge of the view ----------
function stage3dCamera(dt) {
  track3(dt);
  if (CAM3.pan && CAM3.pan.moved) return;                                    // your finger has the view
  if (!P.present || ROOMV.on) { CAM3.x += (CAM3.goal - CAM3.x) * (1 - Math.exp(-3 * dt)); return; }
  if (TT < CAM3.holdUntil) return;                                            // just let go: stay a moment
  if (CAM3.back != null) { CAM3.goal = CAM3.back; CAM3.back = null; }        // then back to the view from before the drag
  const ball = typeof FETCH !== 'undefined' && FETCH.follow && S.toyPos.ball;               // a thrown ball: the view goes with it
  if (ball && !/^(fetch|waitthrow|pickup)$/.test(P.mode) && Math.hypot(BALL.vx, BALL.vd) < 5 && BALL.z <= 0) FETCH.follow = false;   // (nobody after it)
  const tx = ball && FETCH.follow ? ball.x : P.x;
  const sx = tx - CAM3.goal, edge = 110;                                      // (where the view is heading, so a slide back isn't cut short)
  if (sx < edge) CAM3.goal = tx - edge; else if (sx > SCENE_W - edge) CAM3.goal = tx - (SCENE_W - edge);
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
  const w = ST3.meta.size[0] / PX3, h = ST3.meta.size[1] / PX3, top = V.H - h, sk = ST3.sky[set.tod];
  ctx.save(); ctx.globalAlpha = alpha;
  if (top > 0) { ctx.fillStyle = set.sky; ctx.fillRect(0, 0, SCENE_W, top + 2); }
  if (sk && sk.sky) { ctx.drawImage(sk.sky, -200, top, w, h + 1); drawSky3(ctx, sk, set.tod, top); }
  if (set.far) ctx.drawImage(set.far, -200 - CAM3.x * CAM3.PAR, top, w, h);
  if (WX && WX.kind === 'fog') drawFog3(ctx, top);
  ctx.drawImage(set.near, -200 - CAM3.x, top, w, h);
  drawFestBack3(ctx, set);                                      // a birthday's balloons, behind the house (js/fest3d.js)
  if (!HOUSEFX.on) drawHouse3(ctx, set, houseLevel());          // (while a new one goes up, drawHouseBuild3 draws it)
  ctx.restore();
}
// ---------- the sky: stars, the sun or moon by the real time, clouds drifting (more and greyer as the weather turns) ----------
const SKY3 = { PAR: 0.3, band: [300, 700], fence: 960,                         // (picture px: where clouds float; the fence line, for the fog)
  clouds: { sunny: 4, cloudy: 9, rain: 11, wind: 6, fog: 3, snow: 8 },
  tint: { cloudy: ['#8f96a4', 0.32], rain: ['#5e6574', 0.5], heavy: ['#4f5562', 0.62], snow: ['#a9b0bd', 0.28], fog: ['#e8ecf0', 0.35] } };
const skyHour3 = () => { const d = new Date(Clock.now()); return d.getHours() + d.getMinutes() / 60; };
// a copy of a sky picture washed with a colour (grey clouds), kept
function tinted3(set, img, key) {
  const t = SKY3.tint[key]; if (!t || !img) return img;
  const k = img.src + key; if (set.tint[k]) return set.tint[k];
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d');
  x.drawImage(img, 0, 0); x.globalCompositeOperation = 'source-atop'; x.globalAlpha = t[1]; x.fillStyle = t[0]; x.fillRect(0, 0, c.width, c.height);
  return (set.tint[k] = c);
}
function drawSky3(ctx, sk, tod, top) {
  const m = ST3.meta.sky, kind = WX ? WX.kind : 'sunny', oc = (WX && WX.heavy ? 0.72 : OVERCAST[kind]) || 0, sx = -CAM3.x * SKY3.PAR;
  const at = (img, a, x, y, s = 1) => ctx.drawImage(img, x - a[0] / PX3 * s, y - a[1] / PX3 * s, img.width / PX3 * s, img.height / PX3 * s);
  const a0 = ctx.globalAlpha;
  if (tod === 'night' && oc < 0.4 && sk.star) {           // stars, twinkling (a few felt ones, many tiny)
    for (let i = 0; i < 46; i++) {
      const x = -200 + hash1(i, 71) * 800 + sx * 0.5, y = top + (60 + hash1(i, 73) * 560) / PX3, tw = 0.55 + 0.45 * Math.sin(TT * (0.8 + hash1(i, 79)) + i * 2.1);
      ctx.globalAlpha = a0 * tw * (1 - oc);
      if (i % 4 === 0) at(sk.star, m.star.night, x, y, 0.45 + 0.45 * hash1(i, 83));
      else { ctx.fillStyle = '#fff4d2'; ctx.beginPath(); ctx.arc(x, y, 0.7 + 0.7 * hash1(i, 89), 0, TAU); ctx.fill(); }
    }
    ctx.globalAlpha = a0;
  }
  if (typeof surpriseSky === 'function') surpriseSky(ctx, top, sx, tod);         // a rainbow after rain, shooting stars (behind the sun and the clouds: js/surprise.js)
  // the sun from 5:00 (rising, left) to 19:00 (setting, right); the moon from 19:00 to 5:00
  const hr = skyHour3(), night = tod === 'night', u = night ? (((hr - 19) % 24) + 24) % 24 / 10 : clamp((hr - 5) / 14), body = night ? sk.moon : sk.sun;
  if (body && oc < 0.5) {
    const lo = 760, hi = 330, x = lerp(-40, 440, u) + sx, y = top + (lo - (lo - hi) * Math.pow(Math.sin(Math.PI * clamp(u)), 0.6)) / PX3;   // (low in the morning and at dusk: behind the treetops)
    const full = night && typeof fullMoon === 'function' && (fullMoon() || SUR.moonForce), ms = full ? 1.4 : 1;       // the real full moon: bigger, with a soft halo (js/surprise.js)
    if (full) { const g = ctx.createRadialGradient(x, y, 4, x, y, 70); g.addColorStop(0, 'rgba(255,248,215,0.35)'); g.addColorStop(1, 'rgba(255,248,215,0)'); ctx.fillStyle = g; ctx.fillRect(x - 70, y - 70, 140, 140); }
    ctx.globalAlpha = a0 * (oc ? 0.55 : 1); at(body, night ? m.moon.night : m.sun[tod], x, y, ms); ctx.globalAlpha = a0;
  }
  const n = SKY3.clouds[kind] || 4, speed = kind === 'wind' ? 9 : 2.2, tk = WX && WX.heavy ? 'heavy' : kind;
  for (let i = 0; i < n; i++) {
    const img = sk.clouds[i % sk.clouds.length]; if (!img) continue;
    const span = 980, v = speed * (0.7 + 0.6 * hash1(i, 61)), x = -290 + ((hash1(i, 53) * span + v * TT) % span) + sx;
    const y = top + lerp(SKY3.band[0], SKY3.band[1], (i * 0.37 + hash1(i, 59) * 0.5) % 1) / PX3, s = 0.75 + 0.45 * hash1(i, 67);
    at(tinted3(sk, img, tk), m.clouds[i % m.clouds.length], x, y, s);
  }
}
// fog: the far trees fade into it (the drifting fog banks over the yard are the paper ones: js/weather.js)
function drawFog3(ctx, top) {
  const fy = top + SKY3.fence / PX3, g = ctx.createLinearGradient(0, top, 0, fy + 20);
  g.addColorStop(0, 'rgba(232,236,240,0.3)'); g.addColorStop(1, 'rgba(232,236,240,0.6)');
  ctx.fillStyle = g; ctx.fillRect(-200, top, 800, fy - top + 20);
}
// grey weather: the whole yard (and him) a little dimmer and greyer, over everything drawn in it (js/game.js drawScene)
function stage3dWeather(ctx) {
  if (!ST3.cur || !WX) return;
  const oc = (WX.heavy ? 0.72 : OVERCAST[WX.kind]) || 0; if (!oc) return;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = oc * (WX.kind === 'fog' ? 0.35 : 0.6); ctx.fillStyle = WX.kind === 'rain' ? '#aab0be' : '#c8ccd6'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.globalCompositeOperation = 'saturation'; ctx.globalAlpha = oc * 0.45; ctx.fillStyle = '#808080'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.restore();
}

// how far the change to a new time of day has got (1 = done)
function fade3() { return ST3.old ? clamp((TT - ST3.fadeT0) / FADE3) : 1; }
function drawBackground3(ctx) {
  if (!ST3.cur) { ctx.fillStyle = '#b9c2e6'; ctx.fillRect(0, 0, SCENE_W, V.H); return; }
  const fade = fade3();
  if (ST3.old && fade < 1) {
    // the old look, then the new one put together on its own and faded in whole (layer by layer, the house would go see-through)
    drawYard3(ctx, ST3.old, 1);
    if (!ST3.buf || ST3.buf.width !== cv.width || ST3.buf.height !== cv.height) { ST3.buf = document.createElement('canvas'); ST3.buf.width = cv.width; ST3.buf.height = cv.height; }
    const b = ST3.buf.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, cv.width, cv.height); b.setTransform(ctx.getTransform());
    drawYard3(b, ST3.cur, 1);
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = fade; ctx.drawImage(ST3.buf, 0, 0); ctx.restore();
  } else { ST3.old = null; ST3.pkOld = null; ST3.todOld = null; ST3.buf = null; drawYard3(ctx, ST3.cur, 1); }
  if (HOUSEFX.on) drawHouseBuild3(ctx);
}
// warm breathing glows on the windows, door and lamps (dusk and night; faint in the morning)
function drawGlows3(ctx) {
  const k = { morning: 0.3, day: 0, dusk: 0.9, night: 1 }[TOD] || 0; if (!k || !ST3.meta) return;
  const top = V.H - ST3.meta.size[1] / PX3, h = !HOUSEFX.on || HOUSEFX.popped ? HOUSE3[houseLevel()] : null;
  [...ST3.meta.glows, ...((h && h.glows) || [])].forEach(([x, y, r = 30], i) => {
    const br = 0.32 * k * (1 + 0.12 * Math.sin(TT * 1.6 + i));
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
function walkDir3() { const ax = Math.abs(MOVE3.vx), ad = Math.abs(MOVE3.vd) * 1.8, vd = P.inRoom ? -MOVE3.vd : MOVE3.vd; return ad > ax && ad > 8 ? (vd < 0 ? 'walkf' : 'walkb') : 'walk'; }     // (indoors a smaller d is further back: the other way round)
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
  if (m === 'skygaze') return { n: 'walkb0', flip: false };
  if (/^(sidelie|scratch|dig)$/.test(m)) { const i2 = idle2Frame(m, flip); if (i2 && ST3.meta.pk.frames[i2.n]) return i2; }      // idle batch two (js/chat.js)                  // gazing at the sky: his back to us (no look-up frame yet)
  if (base === 'sit') {
    if (expr === 'yawn') return { n: 'yawn', flip };
    if (expr === 'happy') return { n: (dr.lift > 4 ? 'happy' : 'sithappy') + alt(2, 8), flip };      // in the air: the standing ^^ frames
    if (expr === 'content') return { n: 'sitcontent', flip };
    if (expr === 'sleepy') return { n: 'sitsleepy', flip };
    if (expr === 'blink') return { n: 'sitblink', flip };
    return { n: 'sit' + alt(2, /wag|arrive|gift|pose|expect|waitthrow|askwait/.test(m) ? 7 : 2), flip };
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
  if (base === 'stiff') return { n: 'stiff', flip, shiver: Math.floor(TT * 6) % 2 ? 0.7 : -0.7 };     // frozen stiff in new clothes, trembling
  if (base === 'sill' && ST3.meta.pk.frames.sill0) {                        // at the window, from behind: up on his hind legs, paws on the wall
    const wag = +parts[2] || 0, look = +parts[3] || 0;                     // (the tail swinging, or the head turned to follow something)
    return { n: look < -0.2 ? 'sillL' : look > 0.2 ? 'sillR' : wag > 0 ? 'sill1' : 'sill0', flip: false };
  }
  return { n: blink ? 'blink' : 'idle' + alt(4, 6), flip };              // standing (and, until its frames are in, at the window)
}
// where a point of the current frame is in the yard (anchors are measured on the renders: blender/render_variants.py)
function anchor3(which) {
  const L = ST3.last, A = ST3.meta && ST3.meta.pk.anchors; if (!L || !A || !A[L.n]) return null;
  const a = A[L.n][which], spot = ST3.meta.spot;
  return [P.x + (a[0] - spot[0]) / PX3 * L.s * (L.flip ? -1 : 1), Y(P.d) + (a[1] - spot[1]) / PX3 * L.s - L.lift];
}
// ---------- the yard's things (render_variants.py parts=props): toys, gift box, snowman, dishes, gifts, held things, little effects ----------
function propImg3(n, set = ST3.pkSet) { return set && set['pp_' + n]; }
const hasProp3 = n => !!(propImg3(n) && ST3.meta.props && ST3.meta.props[n]);
// a prop standing on the snow at (x, d); k: bigger or smaller than its render; lift: off the ground
function drawProp3(ctx, n, x, d, o = {}) { return drawPropFoot3(ctx, n, x, Y(d) - (o.lift || 0), depthScale(d) * (o.k || 1), o); }
// the same with its foot at (x, y) and scale s (perched up on something: the sparrow, the nest)
function drawPropFoot3(ctx, n, x, y, s, o = {}) {
  const img = propImg3(n), c = ST3.meta && ST3.meta.props && ST3.meta.props[n]; if (!img || !c) return false;
  const spot = ST3.meta.spot, ax = (spot[0] - c[0]) / PX3 * s, ay = (spot[1] - c[1]) / PX3 * s, w = img.width / PX3 * s, h = img.height / PX3 * s;
  const old = propImg3(n, ST3.pkOld), f = old ? fade3() : 1, a = o.alpha == null ? 1 : o.alpha;
  ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.flip) ctx.scale(-1, 1);
  if (old && f < 1) { ctx.globalAlpha = a; ctx.drawImage(old, -ax, -ay, w, h); }
  ctx.globalAlpha = a * f; ctx.drawImage(img, -ax, -ay, w, h); ctx.restore();
  return true;
}
// where the thing itself is in its picture (its middle), worked out once from the picture
function propMid3(img) {
  if (img._mid) return img._mid;
  try {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height).data; let x0 = c.width, y0 = c.height, x1 = 0, y1 = 0;
    for (let y = 0; y < c.height; y += 2) for (let i = 0; i < c.width; i += 2) if (d[(y * c.width + i) * 4 + 3] > 60) { if (i < x0) x0 = i; if (i > x1) x1 = i; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    img._mid = x1 > x0 ? [(x0 + x1) / 2, (y0 + y1) / 2, x1 - x0] : [img.width / 2, img.height / 2, img.width];
  } catch (e) { img._mid = [img.width / 2, img.height / 2, img.width]; }
  return img._mid;
}
// a prop with its middle at (x, y): held in his mouth, or floating (hearts, z…); s = its scale
function drawPropAt3(ctx, n, x, y, s, o = {}) {
  const img = propImg3(n); if (!img) return false;
  const m = propMid3(img), w = img.width / PX3 * s, h = img.height / PX3 * s, old = propImg3(n, ST3.pkOld), f = old ? fade3() : 1, a = o.alpha == null ? 1 : o.alpha;
  ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot); if (o.flip) ctx.scale(-1, 1);
  const dx = -m[0] / PX3 * s, dy = -m[1] / PX3 * s;
  if (old && f < 1) { ctx.globalAlpha = a; ctx.drawImage(old, dx, dy, w, h); }
  ctx.globalAlpha = a * f; ctx.drawImage(img, dx, dy, w, h); ctx.restore();
  return true;
}
// a floating effect drawn where the paper one was (fx.heart / fx.z / fx.puff / fx.flake), about `size` scene units across
function drawFxProp3(ctx, key, x, y, o) {
  const [k0, a1, a2] = key.split('|');
  const n = { 'fx.heart': 'heart', 'fx.z': 'z', 'fx.puff': 'puff', 'fx.flake': 'flake0', 'fx.seed': 'seed', 'fx.petal': 'petal', 'fx.drop': 'drop',
    'fx.dust': (a1 === '#f4f7fb' ? 'kick_snow' : 'kick_soil') + (+a2 || 0) }[k0], img = n && propImg3(n); if (!img) return false;     // (fx.dust|colour|size: what his paws kick up)
  const size = { heart: 15, z: 16, puff: 24, flake0: 7, seed: 9, petal: 7, drop: 6, kick_snow0: 7, kick_snow1: 9, kick_soil0: 5.5, kick_soil1: 7 }[n] * (o.scale || 1), s = size / (propMid3(img)[2] / PX3);
  return drawPropAt3(ctx, n, x, y, s, { alpha: (o.alpha == null ? 1 : o.alpha) * (n.startsWith('kick_soil') ? 0.8 : 1), rot: o.rot });     // (the earth a bit see-through: a light scuff, not clods)
}
// what he holds in his mouth: the side-on picture when he is side-on, the front one when he faces us; walking away it is
// hidden behind his head (drawn before him)
function heldView3(n) { return /^walkb/.test(n) ? 'back' : /^(walk\d|sniff|look|bat|tug|nosepush|bow|stretch)/.test(n) ? 'side' : 'front'; }
function heldItems3(dr) {
  const out = new Set(), m = P.mode;
  if (P.hold === 'twig' && m !== 'twigput') out.add('twig');
  if (P.hold === 'ball' && !/^(sit|present|wag|tilt|sigh)$/.test(m)) out.add('ball');
  if (P.carrying && m !== 'gift') out.add('card');
  const h = held3(dr.key); if (h) out.add(h);
  return [...out];
}
// how big each thing is in his mouth (its render is already drawn bigger than life)
const HELD3_K = { ball: 0.5, card: 0.55, twig: 0.65, duck: 0.5, bone: 0.6, rope: 0.6 };
// and on the snow: the toys a little smaller than their renders, so the ones near the front don't loom
const TOY3_K = { ball: 0.78, duck: 0.5, bone: 0.8, rope: 0.58, bubbles: 0.78, yarn: 0.74, temari: 0.76, sprinkler: 0.8, kite: 0.8 };   // (the duck as big as in his mouth: user, 2026-12-04)
const DISH3_K = 0.55;
// the small visitors (blender/visitors.py): the sparrow, its nest and the move-in presents are rendered twice their size
const VIS3_K = { cat: 1, squirrel: 1, sparrow: 0.9, nest: 1, mg: 1 };
const visName3 = key => { const [a, b] = key.replace('visitor.', '').split('|'); return a === 'sparrow' ? 'sparrow' + b : a + '_' + b; };
// scene units per Blender metre at the depth of row d
const BU3 = d => ST3.meta ? ST3.meta.cam.f / SPOT_D3 / PX3 * depthScale(d) : 100;                // the visitors' snack dishes: a saucer, not a plate he could sit on
function drawHeld3(ctx, items, view) {
  const mouth = anchor3('mouth'); if (!mouth || !items.length) return false;
  const flip = !!(ST3.last && ST3.last.flip);
  for (const it of items) {
    const s = depthScale(P.d) * (HELD3_K[it] || 0.6);
    const n = it === 'ball' ? 'ball' + (Math.floor((((BALL.rot % TAU) + TAU) % TAU) / (TAU / 8)) % 8) : `held_${it}_${view === 'side' ? 's' : 'f'}`;
    if (!drawPropAt3(ctx, n, mouth[0] + 3 * s * (flip ? -1 : 1), mouth[1] + 4 * s, s, { flip: view === 'side' && flip, rot: (it === 'ball' ? 0 : 0.08) * (flip ? -1 : 1) })) return false;
  }
  return true;
}
// a thing the paper drawing holds in his mouth (the rendered frames don't have it, so it is drawn at the mouth)
const HELD3 = ['card', 'ball', 'twig', 'duck', 'rope'];       // (and the bone while he chews, lying)
function held3(key) { const a = key.split('|'); return a[0] === 'parker.sit' && HELD3.includes(a[5]) ? a[5] : a[0] === 'parker.lie' && a[3] === 'bone' ? 'bone' : null; }
function parkerCenter3() { const h = anchor3('head'); return h ? [h[0], (h[1] + Y(P.d) - ST3.last.lift) / 2] : null; }
function drawParker3(ctx, dr, alpha = 1, scaleMul = 1, extra = [], at = null) {      // extra: more layers over him (the pack, the ball or card in his mouth); at: [x, y, size, tint, { set, tod }] (indoors)
  const fr = parkerFrame3(dr), ov = at && at[4] && at[4].set && at[4].set.idle0 ? at[4] : null;   // (another time of day's frames: indoors at night)
  const set = ov ? ov.set : ST3.pkSet; if (!set || !fr) { ST3.last = null; return !!(set && !fr); }
  const img = set[fr.n] || set.idle0; if (!img) { ST3.last = null; return true; }      // (his first frames still on the way: a moment without him)
  const s = (at ? at[2] : depthScale(P.d)) * scaleMul, c = ST3.meta.pk.crop, spot = ST3.meta.spot;
  const ax = (spot[0] - c[0]) / PX3 * s, ay = (spot[1] - c[1]) / PX3 * s, w = img.width / PX3 * s, h = img.height / PX3 * s;
  ST3.last = { n: set[fr.n] ? fr.n : 'idle0', flip: fr.flip, s, lift: dr.lift, set, ox: at ? at[0] : P.x, oy: (at ? at[1] : Y(P.d)) - dr.lift };   // (ox, oy: where he stands in it: js/squirrel.js reads his back)
  const old = !ov && ST3.pkOld && (ST3.pkOld[fr.n] || ST3.pkOld.idle0), f = old ? fade3() : 1;
  const n = ST3.last.n, layers = [S.wardrobe && S.wardrobe.on, ...extra].filter(Boolean);
  const lay = tod => layers.map(k => fitSet3(k, tod)).filter(q => q && q[n]).map(q => q[n]);
  ctx.save(); ctx.translate((at ? at[0] : P.x) + (fr.shiver || 0) * s, (at ? at[1] : Y(P.d)) - dr.lift);
  if (fr.flip) ctx.scale(-1, 1);
  const tint = at && at[3], put = (ims, a) => {                // tint: [colour, amount] (indoors at night: the lamp's warm light on him)
    ctx.globalAlpha = a; if (!tint) { for (const im of ims) ctx.drawImage(im, -ax, -ay, w, h); return; }
    const c = ST3.tintCv || (ST3.tintCv = document.createElement('canvas')), W = ims[0].width, H = ims[0].height;
    if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
    const x = c.getContext('2d'); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.clearRect(0, 0, W, H); for (const im of ims) x.drawImage(im, 0, 0, W, H);
    x.globalCompositeOperation = 'source-atop'; x.globalAlpha = tint[1]; x.fillStyle = tint[0]; x.fillRect(0, 0, W, H);
    ctx.drawImage(c, -ax, -ay, w, h);
  };
  if (old && f < 1) put([old, ...lay(ST3.todOld)], alpha);   // lit the old way, the new light fading in over it
  put([img, ...lay(ov ? ov.tod : ST3.tod)], alpha * f);                     // his clothes, then the pack, then what's in his mouth
  ctx.restore();
  return true;
}
// his clothes (render_variants.py layer=1): for each of his frames, the outfit and the harness over it, cut where he hides
// them; the set for an outfit and time of day loads the first time it's wanted (until then he's drawn without it).
// The pack and the ball / card in his mouth are layers the same way (for the frames he carries them in).
const layerReady3 = (k, n) => !!(ST3.meta && ST3.meta.fits && ST3.meta.fits[k] && ST3.meta.fits[k][n] && (fitSet3(k, ST3.tod) || {})[n]);
function fitSet3(fit, tod) {
  const F = ST3.meta && ST3.meta.fits && ST3.meta.fits[fit]; if (!F || !tod) return null;
  const k = tod + '/' + fit; if (k in ST3.fit) return ST3.fit[k];
  ST3.fit[k] = null; const set = {};
  Promise.all(Object.keys(F).map(n => load3(`pk_${tod}/fit_${fit}/${n}.webp`).then(i => { if (i) set[n] = i; }))).then(() => { ST3.fit[k] = set; });
  return null;
}
// a rendered dandelion (the fluffy puffs are still the paper ones for now)
function drawDandy3(ctx, f, grow, sw) {
  if (f.kind === 'puff') return hasProp3('dandypuff') && drawProp3(ctx, 'dandypuff', f.x, f.d, { k: 0.2 + 0.8 * grow, rot: sw, alpha: Math.min(1, grow * 3) });   // gone to seed (blender/bits.py)
  const img = ST3.pkSet && ST3.pkSet.dandy; if (!img) return false;
  const s = depthScale(f.d) * (0.2 + 0.8 * grow), c = ST3.meta.dandy.crop, spot = ST3.meta.spot;
  const ax = (spot[0] - c[0]) / PX3 * s, ay = (spot[1] - c[1]) / PX3 * s;
  const old = ST3.pkOld && ST3.pkOld.dandy, k = old ? fade3() : 1, a = Math.min(1, grow * 3), w = img.width / PX3 * s, h = img.height / PX3 * s;
  ctx.save(); ctx.translate(f.x, Y(f.d)); ctx.rotate(sw);
  if (old && k < 1) { ctx.globalAlpha = a; ctx.drawImage(old, -ax, -ay, w, h); }
  ctx.globalAlpha = a * k; ctx.drawImage(img, -ax, -ay, w, h); ctx.restore();
  return true;
}

// ---------- the house: a layer of its own over the yard (render_variants.py parts=house), one picture per look ----------
// HOUSE3[level] = the house's numbers from meta.json, in picture px: crop (top-left of its picture), box (its outline:
// left, top, right, base), door (the snow in front of it), peekAt / peekCrop (Parker peeking out), ridge, glows
const HOUSE3 = {};
const px2x = p => p / PX3 - 200, px2d = p => (ST3.meta.size[1] - p) / PX3, px2y = p => V.H - px2d(p);
async function loadHouses3(key, tod) {
  const set = ST3.img[key], lv = houseLevel(), want = [lv, lv + 1].filter(l => l <= HOUSE_MAX && HOUSE3[l]);     // this one and the next (ready for an upgrade)
  await Promise.all(want.map(async l => {
    if (!set.house[l]) set.house[l] = await load3(`house${l}_${houseKey3(key)}.webp`);
    const pk = `${l}_${tod}`;
    if (!ST3.peek[pk]) { const [open, sleep] = await Promise.all([load3(`peek${l}_${tod}/peek_open.webp`), load3(`peek${l}_${tod}/peek_sleep.webp`)]); ST3.peek[pk] = { open, sleep }; }
  }));
}
// draw a house's picture; sx, sy squash and stretch it about the middle of its base (the upgrade's pop). Each season's picture
// has its own corner (the snow on the winter roof makes it taller)
function drawHouse3(ctx, set, lv, sx = 1, sy = 1, alpha = 1) {
  const img = set && set.house && set.house[lv], m = HOUSE3[lv]; if (!img || !m || alpha <= 0) return;
  const top = V.H - ST3.meta.size[1] / PX3, c = (m.crops && m.crops[set.key.startsWith('winter') ? 'winter' : 'spring']) || m.crop, bx = (m.box[0] + m.box[2]) / 2 / PX3 - 200 - CAM3.x, by = top + m.box[3] / PX3;
  ctx.save(); ctx.globalAlpha *= alpha;
  if (sx !== 1 || sy !== 1) { ctx.translate(bx, by); ctx.scale(sx, sy); ctx.translate(-bx, -by); }
  ctx.drawImage(img, c[0] / PX3 - 200 - CAM3.x, top + c[1] / PX3, img.width / PX3, img.height / PX3);
  houseDeco3(ctx, set, lv, c[0] / PX3 - 200 - CAM3.x, top + c[1] / PX3);      // a festival's wreath / couplets and lanterns (js/fest3d.js)
  ctx.restore();
}
// Parker napping just inside his door, his head out (awake: peeking at you; otherwise eyes shut)
function drawPeek3(ctx, awake) {
  const lv = houseLevel(), m = HOUSE3[lv], pick = tod => { const st = tod && ST3.peek[`${lv}_${tod}`]; return st && (awake ? st.open : st.sleep); };
  const img = pick(ST3.tod || TOD), old = ST3.todOld ? pick(ST3.todOld) : null, k = old ? fade3() : 1; if (!img || !m) return false;
  const breath = awake ? 0 : 0.6 * Math.sin(TT * 2.1);                        // a slow breath while he sleeps
  const at = im => ctx.drawImage(im, px2x(m.peekCrop[0]), px2y(m.peekCrop[1]) - breath, im.width / PX3, im.height / PX3 + breath);
  ctx.save(); if (old && k < 1) at(old); ctx.globalAlpha *= k; at(img); ctx.restore();
  return true;
}
function peekCenter3() { const m = HOUSE3[houseLevel()]; return m ? [px2x(m.peekAt[0]), px2y(m.peekAt[1]) - 24] : null; }

// the house's places, worked out from where it stands in the picture (the door, its outline); applied by applyHouse
function layoutHouses3() {
  const MH = ST3.meta.houses || {};
  for (const lv of [1, 2, 3]) {
    const m = MH[lv]; if (!m) continue; HOUSE3[lv] = m;
    const dx = px2x(m.door[0]), dd = px2d(m.door[1]), x0 = px2x(m.box[0]), x1 = px2x(m.box[2]), base = px2d(m.box[3]), tall = (m.box[3] - m.box[1]) / PX3;
    Object.assign(HOUSES[lv], {
      door: { x: dx, d: dd }, baseD: base,
      shelter: [dx + (lv === 1 ? 62 : 44), dd - 4],        // out of the rain, just beside the door
      shade: [x1 + 24, base - 22], bed: [dx - 34, dd - 8], giftbox: { x: x1 - 20, d: base - 16 },
      bowl: [193, 279], eat: [160, 272], lamp: { x: -137, d: 300, post: true },
      stones: [], path: dx, porch: [dx - 26, dx + 26],
      tap: [x0, x1, tall, 6], perches: [[x0 + 10, x0 + 36]], perchD: base - 4, ridgePerch: true, top: V.H - base - tall,
      tour: [[x0 - 18, base - 16, 1, 'sniff'], [dx, dd - 4, 1, 'look'], [(dx + x1) / 2 + 20, base - 18, 1, 'look'], [x1 + 24, base - 14, -1, 'sniff']],
    });
  }
  applyHouse(houseLevel());
}
// the paper house's helpers, pointed at the rendered houses
{
  const paperApply = applyHouse;
  applyHouse = function (lv) { paperApply(lv); const h = houseAt(lv); if (h.baseD) HOUSE.d = h.baseD; };
  houseRidgePoint = function (lv, u) {          // on the ridge itself: the tiles in spring, the snow on them in winter (measured in Blender)
    const m = HOUSE3[lv]; if (!m) return [200, Y(300)];
    const L = m.perch && (m.perch[lookName3().startsWith('winter') ? 'winter' : 'spring'] || m.perch.spring);
    if (!L || L.length < 2) return [px2x(lerp(m.ridge[0][0], m.ridge[1][0], u)), px2y(lerp(m.ridge[0][1], m.ridge[1][1], u)) - 3];
    const f = clamp(u) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(f)), t = f - i;
    return [px2x(lerp(L[i][0], L[i + 1][0], t)), px2y(lerp(L[i][1], L[i + 1][1], t)) + 1];
  };
  nestAt = function () {                        // under the right-hand eave of the cottage, on the wall
    const m = HOUSE3[3]; if (!m) return [300, Y(300)];
    return [px2x(m.box[2] - 110), px2y(m.box[1] + 340)];
  };
  roofY = function (x) {                         // far rain lands on the roof: across the house's outline, its top edge
    const m = HOUSE3[houseLevel()]; if (!m || x < px2x(m.box[0]) || x > px2x(m.box[2])) return null;
    return px2y(m.box[1]) + 6;
  };
}

// ---------- a new house: a puff of dust swallows the old one, a few knocks inside, and the new one pops up ----------
const HB3 = { poof: 0.35, pop: 2.7, settle: 0.6, after: 1.2 };       // seconds
function startHouseBuild3(from, to) {
  const A = HOUSE3[from], B = HOUSE3[to], r = rng(900 + to);
  const x0 = Math.min(A.box[0], B.box[0]), x1 = Math.max(A.box[2], B.box[2]), y0 = Math.min(A.box[1], B.box[1]), y1 = Math.max(A.box[3], B.box[3]);
  const N = 18, puffs = [...Array(N)].map((_, i) => {             // three rows, bottom to top, the top one narrower
    const row = i % 3, u = (Math.floor(i / 3) + 0.5) / (N / 3), w = [1, 0.9, 0.6][row];
    return { x: lerp(x0, x1, 0.5 + (u - 0.5) * w + (r() - 0.5) * 0.06), y: lerp(y1, y0, [0.1, 0.45, 0.78][row] + (r() - 0.5) * 0.08),
      s: [1.15, 1.05, 0.9][row] * (0.85 + r() * 0.3), k: i % 3, ph: r() * 6.3, delay: r() * 0.18, out: (u - 0.5) * 2 };
  });
  Object.assign(HOUSEFX, { popped: false, events: {}, puffs: puffs.sort((a, b) => a.y - b.y) });       // (lower puffs drawn last, in front)
  const lv = to, key = ST3.cur && ST3.cur.key; if (key) loadHouses3(key, TOD);        // (normally there already)
}
function popScale3(v) {            // squash and stretch as it lands: up tall, a little squash, settle
  const K = [[0, 0.55, 0], [0.16, 0.9, 1.16], [0.3, 1.08, 0.9], [0.44, 0.97, 1.04], [0.58, 1, 1]];
  if (v >= 0.58) return [1, 1];
  for (let i = 1; i < K.length; i++) if (v <= K[i][0]) { const a = K[i - 1], b = K[i], u = smooth((v - a[0]) / (b[0] - a[0])); return [lerp(a[1], b[1], u), lerp(a[2], b[2], u)]; }
  return [1, 1];
}
function drawHouseBuild3(ctx) {
  const set = ST3.cur, F = HOUSEFX, E = F.events, top = V.H - ST3.meta.size[1] / PX3;
  if (!F.puffs) startHouseBuild3(F.from, F.to);
  let t = TT - F.t0;
  if (t > HB3.pop && !(set && set.house[F.to])) { F.t0 = TT - HB3.pop; t = HB3.pop; }      // the new picture isn't here yet: keep knocking
  const once = (k, fn) => { if (!E[k]) { E[k] = true; fn(); } };
  // the old house: a little squash, then gone into the dust
  if (t < 0.9) { const u = clamp(t / HB3.poof), q = Math.sin(Math.PI * u) * 0.08; drawHouse3(ctx, set, F.from, 1 + q * 0.6, 1 - q, t < 0.5 ? 1 : 1 - (t - 0.5) / 0.4); }
  if (t >= HB3.poof) once('poof', () => SFX.poof());
  [0.95, 1.3, 1.62, 1.98, 2.3].forEach((k, i) => { if (t >= k) once('k' + i, () => { SFX.knock(i); const p = F.puffs[(i * 4 + 2) % F.puffs.length];
    fx({ type: 'spr', key: `fx.confetti|${['#c99d74', '#f5c04a', '#e2a679'][i % 3]}`, x: px2x(p.x) + (i % 2 ? 14 : -14), y: top + p.y / PX3 - 16, vx: (i % 2 ? 40 : -40), vy: -70, g: 160, rot: 0, vr: 6, life: 0.7 }); }); });
  // the dust: puffs swell, churn while the knocking goes on, then scatter and fade as it pops
  const pk = ST3.pkSet, s0 = depthScale(px2d((HOUSE3[F.to] || HOUSE3[F.from]).box[3])) * 1.3, c = ST3.meta.puff && ST3.meta.puff.crop;
  if (pk && c) for (const p of F.puffs) {
    const img = pk['puff' + p.k]; if (!img) continue;
    const a = t - HB3.poof - p.delay; if (a < 0) continue;
    const grow = a < 0.4 ? 1 - (1 - a / 0.4) ** 3 : 1, v = t - HB3.pop, gone = v > 0 ? clamp(v / 0.5) : 0;
    const sc = s0 * p.s * (0.3 + 0.7 * grow) * (1 + 0.06 * Math.sin(TT * 5 + p.ph)) * (1 + 0.35 * gone), alpha = 1 - gone * gone;
    const x = px2x(p.x) - CAM3.x + Math.sin(TT * 3 + p.ph) * 3 + p.out * 60 * gone, y = top + p.y / PX3 + Math.cos(TT * 2.6 + p.ph) * 2 - 14 * gone;
    const w = img.width / PX3 * sc, h = img.height / PX3 * sc;
    ctx.save(); ctx.globalAlpha = alpha; ctx.drawImage(img, x - w / 2, y - h * 0.62, w, h); ctx.restore();
  }
  // the new one pops up out of the dust (in front of it, as the dust scatters)
  if (t >= HB3.pop) {
    once('pop', () => { F.popped = true; SFX.boing(); });
    const [sx, sy] = popScale3(t - HB3.pop); drawHouse3(ctx, set, F.to, sx, sy);
  }
  if (t > HB3.pop + 0.5) once('glow', () => {            // done: a warm glow, a music-box phrase, a few hearts (as before)
    SFX.gift(true); const m = HOUSE3[F.to], cx = px2x((m.box[0] + m.box[2]) / 2), cy = top + (m.box[1] + m.box[3]) / 2 / PX3;
    fx({ type: 'glow', x: cx, y: cy, life: 1.6, r: 150, rgb: '255,236,170' });
    for (let i = 0; i < 4; i++) fx({ type: 'spr', key: 'fx.heart', x: cx - 60 + i * 40, y: cy - 30, vy: -30, delay: i * 0.15, sway: i, life: 1.4 });
  });
  if (t > HB3.pop + HB3.settle + HB3.after) finishHouseBuild();
}
{
  const paperStart = startHouseBuild;
  startHouseBuild = function (from, to) {                // the paper pieces aren't needed: build the 3D way
    if (!HOUSE3[from] || !HOUSE3[to]) return paperStart(from, to);
    if (ROOMV.on) leaveRoomNow();
    if (VIS.on && VIS.kind === 'sparrow') visitorLeave();
    if (LAY) LAY.old = null;
    applyHouse(to); tidyField();
    Object.assign(HOUSEFX, { on: true, from, to, t0: TT, look: null, puffs: null, popped: false, events: {}, old: [], new: [] });
    startHouseBuild3(from, to);
    if (!P.present) return;
    if (P.mode === 'inhouse' || P.mode === 'goin') { P.x = 280; P.d = 190; P.face = -1; setMode('expect', 99); return; }
    if (/sleep|nap/.test(P.mode)) return;
    if (P.hold) dropHeld();
    goTo(clamp(P.x, 250, 360), clamp(P.d, 170, 220), () => faceThen(-1, () => setMode('expect', 99)));
  };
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
// where the toys go when you get them, on the wide yard; the three that stay put once set down (bubble machine, kite,
// sprinkler) have places of their own, and saves that had them in the middle are moved there (user, 2026-12-04):
// the bubble machine in the far left quarter, the kite lying on the snow left of the house, the sprinkler on the right
const FIXED3 = { bubbles: { x: -125, d: 208 }, kite: { x: -38, d: 250 }, sprinkler: { x: 440, d: 192 } };
Object.assign(TOY_SPOTS, { ball: { x: 230, d: 200 }, duck: { x: 60, d: 205 }, bone: { x: 120, d: 232 }, yarn: { x: 385, d: 232 }, rope: { x: 330, d: 215 }, temari: { x: 150, d: 190 } }, FIXED3);
function placeFixedToys3() {
  for (const k in FIXED3) if (S.toys.includes(k)) S.toyPos[k] = { ...FIXED3[k] };
  // the others stay where they were left, but not in front of the yard (the cut-paper yard's spots were lower down)
  S.toys.forEach(k => { const t = S.toyPos[k]; if (!t || FIXED3[k]) return; if (t.d < YD0 && TOY_SPOTS[k]) Object.assign(t, TOY_SPOTS[k]); t.x = clamp(t.x, YX0, YX1); t.d = clamp(t.d, YD0, YD1); });   // (to its own spot, so they don't pile up)
}
// the yarn's red thread on the snow: a soft round strand with a shadow and a sheen, like the rendered yarn ball
function drawYarnThread3(ctx, pts) {
  const line = (w, col, dy) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y + dy) : ctx.moveTo(x, y + dy)); ctx.stroke(); };
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  line(3.6, 'rgba(60,40,70,0.16)', 1.6); line(3, '#c63d46', 0); line(1.1, 'rgba(255,170,175,0.75)', -0.7);
  ctx.restore();
}
const rollFrame3 = rot => Math.floor((((rot % TAU) + TAU) % TAU) / (TAU / 8)) % 8;
// where he and the things on the snow may be: the yard in front of the house, both screens
const YARD3 = { x0: -150, x1: 550, d0: 150, d1: 266 };
const YX0 = -140, YX1 = 540, YD0 = 166, YD1 = 262;          // where he walks and things lie (a little inside YARD3)
