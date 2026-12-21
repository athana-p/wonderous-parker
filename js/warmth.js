// ================= WARM THINGS FOR WINTER (the user's wish, 2026-12-21) =================
// · a little fire bowl in the yard by the fence: it comes every winter (December–February) and goes in spring; in winter
//   it is always lit (stronger at dusk and night, and when it snows). Now and then he goes and lies down by it.
// · a fireplace for his room (the furniture shop): it is always there once bought, and burns in winter; a glow on the
//   floor in front of it at dusk and night; now and then he lies down in front of it. At Christmas (20–26 December) a red
//   stocking hangs from its mantel; small things can stand on the mantel.
// The pictures: blender/warmth.py (firepit, flame0-5: yard props) and blender/furniture.py (fireplace, fpstocking).
const WARM = { sparks: [], nextSpark: 0 };
const FIRE3 = { x: 436, d: 252 };                 // the fire bowl's spot on the lawn: by the fence, right of the mailbox
const FIRE_RIM3 = 0.3;                            // its rim, metres up (blender/warmth.py FIRE_RIM): the flames stand on it
const N_FLAMES3 = 6;
const fireOn = () => !!(WX && WX.season === 'winter');
const yardFire = () => fireOn() && hasProp3('firepit');
// how strongly it burns: a little more in the evening and when it snows
function fireK() { const t = currentTod(); return ({ morning: 0.75, day: 0.6, dusk: 1, night: 1.1 }[t] || 0.8) + (WX && WX.kind === 'snow' ? 0.15 : 0); }
const flameFrame = (ph = 0) => 'flame' + (Math.floor(TT * 7 + ph) % N_FLAMES3);
const flicker = (ph = 0) => 0.82 + 0.1 * Math.sin(TT * 9.3 + ph) + 0.08 * Math.sin(TT * 23.1 + ph * 2);

// ---------- the yard ----------
function fireItems(items) { if (yardFire()) items.push({ d: FIRE3.d, fire: true }); }
function drawFire3(ctx) {
  const { x, d } = FIRE3, s = depthScale(d), bu = BU3(d), k = fireK(), tod = currentTod(), dark = /dusk|night/.test(tod);
  if (dark) ART.draw('fx.glow', ctx, x, Y(d) - 4, 120 * s, '255,170,90', 0.32 * k * flicker());        // warm light on the snow round it
  drawProp3(ctx, 'firepit', x, d);
  const fy = Y(d) - FIRE_RIM3 * 0.92 * bu;
  ART.draw('fx.glow', ctx, x, fy - 0.2 * bu, 70 * s, '255,190,110', (dark ? 0.55 : 0.28) * k * flicker(1));
  drawPropFoot3(ctx, flameFrame(), x, fy, s * (0.92 + 0.08 * k));
  for (const p of WARM.sparks) { const a = clamp(1 - p.t / p.life); ART.draw('fx.glow', ctx, p.x, p.y, 4 * s + 2, '255,200,120', a * 0.9); }
}
function warmTick(dt) {
  if (!yardFire() || ROOMV.on) { WARM.sparks.length = 0; return; }
  if (TT > WARM.nextSpark) {                       // a spark now and then, drifting up and out
    const s = depthScale(FIRE3.d), bu = BU3(FIRE3.d);
    WARM.sparks.push({ x: FIRE3.x + (Math.random() - 0.5) * 0.2 * bu, y: Y(FIRE3.d) - (FIRE_RIM3 + 0.3) * bu, vx: (Math.random() - 0.5) * 16 * s, vy: -(26 + Math.random() * 20) * s, t: 0, life: 1.2 + Math.random() * 0.8 });
    WARM.nextSpark = TT + 0.25 + Math.random() * 0.6 / fireK();
  }
  for (const p of WARM.sparks) { p.t += dt; p.x += (p.vx + Math.sin(TT * 4 + p.life * 9) * 8) * dt; p.y += p.vy * dt; }
  WARM.sparks = WARM.sparks.filter(p => p.t < p.life);
}
// keep the lawn round it clear (dandelions, gifts, toys)
const nearFire3 = (x, d, r = 58) => yardFire() && Math.hypot(FIRE3.x - x, (FIRE3.d - d) * 1.6) < r;
// he goes and lies down beside it, facing the warmth (a nap like the one in the sun: tap him and he rolls belly-up)
function warmUp() { return goTo(FIRE3.x - 76, clamp(FIRE3.d - 6, YD0, YD1), () => faceThen(1, () => { setMode('sunnap', rand(HABITS.warm.time)); warmSay(); })); }
function warmSay() { if (Math.random() < 0.35 && typeof chatShow === 'function') chatShow(T(ROOMV.on ? 'warm.room' : 'warm.yard'), 4); }

// ---------- his room: the fireplace ----------
const FIREBOX = { x: 0, y: 10, w: 46, h: 40 };   // the opening, paper units from its foot (blender/furniture.py FIREBOX)
const MANTEL_TOP = 104;
function drawFireplaceFire(r, a, k = 1) {
  if (!fireOn()) return;
  const s = a[2] * k, img = propImg3(flameFrame(r.x * 0.01)); if (!img) return;
  const fx0 = a[0] + FIREBOX.x * s, fy = a[1] - (FIREBOX.y + 3) * s, h = FIREBOX.h * 0.86 * s, w = img.width / img.height * h;
  ART.draw('fx.glow', ctx, fx0, fy - h * 0.35, 40 * s, '255,180,100', 0.45 * flicker(2));
  const m = propMid3(img);                          // (its foot: the bottom of the flame in the picture)
  ctx.drawImage(img, fx0 - m[0] / img.width * w, fy - h, w, h);
}
// at dusk and night the floor in front of it glows and flickers
function drawFireplaceGlow(g) {
  if (!fireOn() || !/dusk|night/.test(currentTod())) return;
  for (const r of decorItems()) if (r.id === 'fireplace') { const a = decorAnchor(r, g); if (a) ART.draw('fx.glow', ctx, a[0], a[1] - 18 * a[2], 150 * a[2], '255,170,90', 0.3 * flicker(3)); }
}
// the Christmas stocking hanging from the mantel (20–26 December)
function drawFireplaceStocking(r, a, k = 1) {
  if (!(typeof festToday === 'function' && festToday().xmas)) return;
  drawFurn3({ id: 'fpstocking' }, [a[0] + 28 * a[2] * k * (r.f ? -1 : 1), a[1] - (MANTEL_TOP - 6) * a[2] * k, a[2] * k * 0.9]);
}
function fireplaceSpot() { return decorItems().find(r => r.id === 'fireplace'); }
// he lies down on the floor in front of it (the row in front, if there is one)
function roomWarmUp() {
  const r = fireplaceSpot(); if (!r) return false;
  const row = Math.min(roomRows() - 1, r.row + 1);
  roomGo(roomFreeX(r.x + (Math.random() < 0.5 ? -74 : 74), row), row, () => faceThen(Math.random() < 0.5 ? 1 : -1, () => { setMode('sunnap', rand(HABITS.warm.time)); warmSay(); }));
  return true;
}

// ---------- the paper picture of the fireplace (before the rendered one has come) ----------
ART.def('furn.fireplace', { group: 'furn', box: { w: 112, h: 108, ox: 56, oy: 98 }, stick: false, note: 'a red brick fireplace with a wooden mantel (small things stand on it, 104 up); origin on the floor under its middle', draw: c => {
  fp(c, rectP(-46, -100, 92, 100), '#c8664a', { sh: 0.16 });
  for (let row = 0; row < 12; row++) for (let i = 0; i < 7; i++) piece(c, rectP(-46 + i * 14 + (row % 2) * 7, -96 + row * 8, 12, 6), row % 3 ? '#bf5c42' : '#d07452', { mul: 0.3 });
  fp(c, rectP(-26, -52, 52, 44), '#efe4d2', { sh: 0.1 }); fp(c, rectP(-23, -50, 46, 40), '#2a2024', { sh: 0 });
  fp(c, rectP(-52, -106, 104, 7), '#a8703f', { sh: 0.14 }); fp(c, rectP(-52, -4, 104, 4), '#e6d8c2', { sh: 0.1 });
} });
