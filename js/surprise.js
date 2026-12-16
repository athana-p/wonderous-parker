// ================= LITTLE SURPRISES ON ORDINARY DAYS (2026-12-12, the user's idea) =================
// Things that turn up now and then, with no festival needed. Nothing announces them and nothing is lost by missing one
// (another will come): a rainbow after rain, shooting stars at night (more on the nights of the real meteor showers),
// a little treasure he sometimes digs up, a castle-shaped balloon drifting over the yard about once a week, and on the
// nights the moon is really full, a bigger moon — and a soft little howl.
const SUR = { meteor: null, nextMeteor: 0, balloon: null, howlAt: 0, seenMeteor: 0, openAt: 0 };
addEventListener('visibilitychange', () => { if (!document.hidden) SUR.openAt = TT; });     // (coming back to the game counts as opening it)
const SUR_LINES = {
  rainbow: [['彩虹！', 'A rainbow!'], ['雨停了，有彩虹。', 'The rain stopped — there is a rainbow.']],
  meteor: [['啊，流星！', 'Oh, a shooting star!']],
  wish: [['我许了个愿……是关于鸡肉干的。', "I made a wish… it's about jerky."], ['我许愿明天也是好天气。', 'I wished for nice weather tomorrow.'], ['我许愿……嘘，不能说。', "I made a wish… shh, it's a secret."],
    ['我许愿你天天都开心。', 'I wished for you to be happy every day.'], ['我许愿蒲公英长满院子。', 'I wished for dandelions all over the yard.']],
  meteorDream: [['……流星……', '…shooting star…']],
  dig: [['挖到宝了！', 'Treasure!'], ['咦？土里有东西！', "Huh? There's something in the dirt!"]],
  balloon: [['城堡气球！', 'A castle balloon!'], ['好想够到它……', 'I wish I could reach it…']],
  balloonBye: [['啊……飞走了。', 'Oh… it flew away.'], ['再见～', 'Bye-bye~']],
  howl: ['嗷呜～', 'Awoo~'],
};
const pickS = ls => { const l = ls[Math.floor(Math.random() * ls.length)]; return LANG === 'en' ? l[1] : l[0]; };
const awakeFree = () => P.present && !P.pack && !P.inRoom && !/^(sleep|nap|stir|inhouse|goin|sidelie|packup|departLook|arrive|gift|fetch|pickup|present|tug|askwait)$/.test(P.mode);

// ---------- a rainbow, after rain: noon to two o'clock after a rainy morning, half past six to half past eight after a rainy evening ----------
function rainbowAlpha(t = Clock.now()) {
  if (SUR.rainbowForce) return 1;
  const d = new Date(t), h = d.getHours() + d.getMinutes() / 60, now = WX ? WX.kind : 'sunny';
  if (/rain|snow|fog/.test(now)) return 0;
  let a = 0, b = 0;
  if (h >= 12 && h < 14) { a = 12; b = 14; } else if (h >= 6.5 && h < 8.5) { a = 6.5; b = 8.5; } else return 0;
  const before = weatherAt(new Date(d.getFullYear(), d.getMonth(), a === 12 ? d.getDate() : d.getDate() - 1, a === 12 ? 11 : 18, 0).getTime(), true);     // (the morning before noon; the evening before the morning)
  if (before.kind !== 'rain') return 0;
  return clamp((h - a) / 0.1) * clamp((b - h) / 0.5);                          // fading in over six minutes, out over the last half hour
}
function drawRainbow3(ctx, top, sx, al) {
  const cols = ['#f4a3a8', '#f7c08a', '#f6e08a', '#a9dca0', '#9cc8ec', '#b6a6e6'], x0 = 230 + sx * 0.6, y0 = top + 820 / PX3, R = 300, w = 9;
  ctx.save(); ctx.globalAlpha *= 0.42 * al; ctx.lineWidth = w + 0.5;
  cols.forEach((c, i) => { ctx.strokeStyle = c; ctx.beginPath(); ctx.arc(x0, y0, R - i * w, Math.PI, TAU); ctx.stroke(); });
  ctx.restore();
}

// ---------- shooting stars ----------
const SHOWERS = ['01-03', '04-22', '05-05', '08-12', '10-21', '11-17', '12-13'];       // the nights of the year's big meteor showers (the evening's date)
function showerNight(t = Clock.now()) {
  const d = new Date(t - (new Date(t).getHours() < 12 ? 864e5 : 0)), k = String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  const k2 = String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate() - 1).padStart(2, '0');
  return SHOWERS.includes(k) || SHOWERS.includes(k2);          // (the night of and the night after)
}
function meteorTick(clearNight) {
  if (!clearNight) { SUR.meteor = null; return; }
  if (!SUR.nextMeteor) SUR.nextMeteor = TT + rand(showerNight() ? [6, 20] : [40, 140]);
  if (TT > SUR.nextMeteor && !SUR.meteor) {
    const dir = Math.random() < 0.5 ? 1 : -1;
    SUR.meteor = { x: 60 + Math.random() * 280, y: 40 + Math.random() * 120, vx: dir * (220 + Math.random() * 80), vy: 90 + Math.random() * 40, t0: TT, life: 0.9, wished: false };
    SUR.nextMeteor = TT + rand(showerNight() ? [12, 40] : [90, 300]);
    if (awakeFree() && Math.random() < 0.3 && performance.now() > CHATV.until) setTimeout(() => chatShow(pickS(SUR_LINES.meteor), 2.5), 500);
  }
  if (SUR.meteor && TT - SUR.meteor.t0 > SUR.meteor.life + 0.8) SUR.meteor = null;
}
function meteorAt(m, u) { return [m.x + m.vx * u, m.y + m.vy * u]; }
function drawMeteor3(ctx, top) {                // (screen coordinates: the sky doesn't pan with the yard, only drifts)
  const m = SUR.meteor; if (!m) return; const u = TT - m.t0; if (u > m.life) return;
  const [hx, hy] = meteorAt(m, u), [tx, ty] = meteorAt(m, Math.max(0, u - 0.28)), a = Math.sin(Math.PI * u / m.life);
  const g = ctx.createLinearGradient(tx, top + ty, hx, top + hy); g.addColorStop(0, 'rgba(255,248,220,0)'); g.addColorStop(1, `rgba(255,248,220,${0.9 * a})`);
  ctx.save(); ctx.strokeStyle = g; ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(tx, top + ty); ctx.lineTo(hx, top + hy); ctx.stroke();
  ctx.fillStyle = `rgba(255,252,236,${a})`; ctx.beginPath(); ctx.arc(hx, top + hy, 2.2, 0, TAU); ctx.fill(); ctx.restore();
  SUR.top = top;
}
function meteorTap(x, y) {                       // tap it while it's (just) there: he makes a wish
  const m = SUR.meteor; if (!m || m.wished) return false; const u = Math.min(TT - m.t0, m.life), [hx, hy] = meteorAt(m, u), sxp = x - CAM3.x, sy = y - (SUR.top || 0);
  const [ax, ay] = meteorAt(m, 0), L = Math.hypot(hx - ax, hy - ay) || 1, t = clamp(((sxp - ax) * (hx - ax) + (sy - ay) * (hy - ay)) / (L * L)), px = ax + (hx - ax) * t, py = ay + (hy - ay) * t;
  if (Math.hypot(sxp - px, sy - py) > 34) return false;
  m.wished = true; fx({ type: 'glow', x, y, life: 0.8, r: 50, rgb: '255,246,210' }); SFX.pop();
  if (!P.present) return true;
  if (/^(sleep|nap|inhouse|sidelie)$/.test(P.mode)) chatShow(pickS(SUR_LINES.meteorDream), 3, 'dream');
  else { if (awakeFree()) setMode('tilt', HABITS.chatTilt); setTimeout(() => chatShow(pickS(SUR_LINES.wish), 5), 500); }
  return true;
}

// ---------- the full moon (the real one) ----------
function moonPhase(t = Clock.now()) { return (((t - Date.UTC(2000, 0, 6, 18, 14)) / 864e5 / 29.530588853) % 1 + 1) % 1; }      // 0 new … 0.5 full
const fullMoon = (t) => Math.abs(moonPhase(t) - 0.5) < 0.034;                // (the night of the full moon, about a day either side)
function howlTick(clearNight) {
  if (!clearNight || !fullMoon() || TT < SUR.howlAt || !awakeFree() || performance.now() < CHATV.until) return;
  SUR.howlAt = TT + rand([300, 600]);
  if (Math.random() < 0.5) return;
  skyGazeHowl();
}
function skyGazeHowl() { setMode('skygaze', 4.5); setTimeout(() => { if (P.mode === 'skygaze') { chatShow(LANG === 'en' ? SUR_LINES.howl[1] : SUR_LINES.howl[0], 3); SFX.howl(); } }, 1400); }

// ---------- a little treasure he digs up (js/game.js: the end of a dig), at most once a day ----------
function digFind() {
  const k = dateKey(Clock.now()); if (S.digFound === k || Math.random() > 0.3) return false;
  S.digFound = k; const s = depthScale(P.d);
  dropGift({ kind: Math.random() < 0.5 ? 'pebble' : 'button', from: 'dig', dand: 0 }, clamp(P.x + 34 * P.face * s, YX0, YX1), P.d, Clock.now()); writeSave(S);
  setTimeout(() => chatShow(pickS(SUR_LINES.dig), 3.5), 300); SFX.pop();
  return true;
}

// ---------- the castle balloon: about once a week, by day, it drifts over the yard ----------
function balloonDay(t = Clock.now()) {          // one day in each week, as the song days but its own (never the same rule)
  const d = new Date(t), n = Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5, w = Math.floor((n + 3) / 7);
  let h = (w * 2246822519) >>> 0; h = (h ^ (h >>> 13)) >>> 0; h = Math.imul(h, 3266489917) >>> 0; h = (h ^ (h >>> 16)) >>> 0;
  return (n + 3) - w * 7 === h % 7;
}
function balloonTick(dt) {
  const B = SUR.balloon;
  if (!B) {
    const hr = new Date(Clock.now()).getHours(), k = dateKey(Clock.now());
    if ((SUR.balloonForce || (balloonDay() && hr >= 9 && hr < 17 && !/rain|snow/.test(WX.kind))) && S.balloonSeen !== k && !ROOMV.on && propImg3('castleballoon')) {     // (only once its picture for this time of day is in)
      // no waiting (the user, 2026-12-16): on its day, open the game and it's already up there, drifting over the yard;
      // if the game was already open when 9 o'clock came, it drifts in from the edge instead of popping up mid-sky
      const dir = Math.random() < 0.5 ? 1 : -1, open = TT - SUR.openAt < 20 && !SUR.balloonForce;
      SUR.balloon = { dir, x: open ? CAM3.x + SCENE_W * (dir > 0 ? 0.3 : 0.7) : dir > 0 ? CAM3.x - 80 : CAM3.x + SCENE_W + 80, y: V.H - 660, t0: TT, gone: 0, seen: false };
      SUR.balloonForce = false; S.balloonSeen = k; writeSave(S);
    }
    return;
  }
  B.x += B.dir * (B.gone ? 70 : 16) * dt; B.y += (B.gone ? -60 : 0) * dt;
  if (!B.seen && awakeFree() && Math.abs(B.x - (CAM3.x + SCENE_W / 2)) < 160) {              // he spots it: runs under it, jumps for it
    B.seen = true; P.want = null;
    goTo(clamp(B.x + B.dir * 30, YX0, YX1), clamp(P.d, YD0, YD1), () => { setMode('hop', HABITS.reactionTime.hop); SFX.pop(); setTimeout(() => chatShow(pickS(SUR_LINES.balloon), 3), 300); });
  }
  if (B.x < CAM3.x - 300 || B.x > CAM3.x + SCENE_W + 300 || B.y < -200) SUR.balloon = null;
}
function drawBalloon(ctx) {
  const B = SUR.balloon; if (!B) return; const im = typeof propImg3 === 'function' && propImg3('castleballoon'); if (!im) return;
  const bob = Math.sin((TT - B.t0) * 1.3) * 6, sway = Math.sin((TT - B.t0) * 0.9) * 0.06, x = B.x, y = B.y + bob, [mx, my, mw] = propMid3(im), w = 92, s = w / mw;
  ctx.save(); ctx.strokeStyle = 'rgba(120,110,120,0.7)'; ctx.lineWidth = 0.9; ctx.beginPath();
  const sy0 = y + (im.height - my) * s * 0.92; ctx.moveTo(x, sy0); ctx.quadraticCurveTo(x - B.dir * 14, sy0 + 40, x - B.dir * 6 + Math.sin(TT * 1.7) * 4, sy0 + 80); ctx.stroke();     // its string, trailing
  ctx.translate(x, y); ctx.rotate(sway); ctx.drawImage(im, -mx * s, -my * s, im.width * s, im.height * s); ctx.restore();
  B.box = [x - w / 2, y - my * s, x + w / 2, y + (im.height - my) * s];
}
function balloonTap(x, y) {
  const B = SUR.balloon; if (!B || B.gone || !B.box) return false; const b = B.box;
  if (x < b[0] - 10 || x > b[2] + 10 || y < b[1] - 10 || y > b[3] + 10) return false;
  B.gone = TT; SFX.pop(); if (P.present && awakeFree()) setTimeout(() => chatShow(pickS(SUR_LINES.balloonBye), 3), 400);
  return true;
}

// ---------- each frame (js/game.js loop), the sky (js/stage3d.js drawSky3), taps ----------
function surpriseTick(dt) {
  const night = currentTod() === 'night', clear = night && WX && /sunny|wind/.test(WX.kind) && !ROOMV.on;
  meteorTick(clear); howlTick(clear); balloonTick(dt);
  if (rainbowAlpha() > 0.6 && !SUR.rainbowSaid && awakeFree() && performance.now() > CHATV.until) { SUR.rainbowSaid = true; skyGaze0(); }
}
function skyGaze0() { setMode('skygaze', 5); setTimeout(() => { if (P.mode === 'skygaze') chatShow(pickS(SUR_LINES.rainbow), 3.5); }, 1400); }
function surpriseSky(ctx, top, sx, tod) {
  const ra = rainbowAlpha(); if (ra > 0) drawRainbow3(ctx, top, sx, ra);
  if (tod === 'night') drawMeteor3(ctx, top);
}
function surpriseTap(x, y) { return balloonTap(x, y) || meteorTap(x, y); }
