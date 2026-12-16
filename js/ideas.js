// ================= HIS OWN IDEAS ABOUT HIS ROOM (2026-12-12, the user's idea) =================
// He lives in the room too, so now and then he has an idea about it:
//  · he changes the postcard in a frame himself — the one thing he does without asking (the user: he changes it, it stays
//    changed) — and tells you why the next time you're both there;
//  · he asks, with 好呀 / 下次吧: to put out a souvenir or a piece of furniture still in the tray, to change to a wallpaper or
//    floor you already have (never anything you'd have to buy), to push his cushion over by the window (only if a cushion is
//    out in his room);
//  · his duck (no asking — the user, 2026-12-12): going in to sleep for the night he takes it in with him; it waits on his
//    bed, and is by his chin when he sleeps there; in the morning he brings it back out to the yard;
//  · he has a favourite spot in his room he keeps going back to.
// 下次吧 is always fine: "嗯！那下次～", and that idea waits a good while before he brings it up again.
const IDEAS = { askAt: -1e9, cur: null, el: null, raf: 0 };
const IDEA_LINES = {
  sv: ['能把我从「{place}」带回来的{name}摆出来吗？', 'Could we put out the {name} I brought back from {place}?'],
  furn: ['那个{name}可以放出来吗？{why}', 'Could we put the {name} out? {why}'],
  why: { bookcase: ['我想在旁边躺着。', "I'd like to lie next to it."], plant: ['我想闻闻叶子。', "I'd like to sniff its leaves."], rug: ['我想在上面打滚。', "I'd like to roll on it."],
    cushion: ['我想趴上去。', "I'd like to lie on it."], floorlamp: ['晚上亮亮的多好。', "It's nice when it glows at night."], lowtable: ['可以把东西摆在上面。', 'Things could sit on it.'],
    clock: ['我想听它嘀嗒嘀嗒。', "I'd like to hear it tick."], tapestry: ['墙上会好看的。', 'It would look nice on the wall.'], frame: ['可以挂我的明信片！', 'It could hold one of my postcards!'],
    shelfS: ['可以摆我的纪念品。', 'My souvenirs could go on it.'], shelfL: ['可以摆我的纪念品。', 'My souvenirs could go on it.'], _: ['我想看看它。', "I'd like to look at it."] },
  look: ['我想换成「{name}」看看，好不好？', "Could we try the {name}? Just to see?"],
  lookWarm: ['冬天了，换成暖暖的「{name}」好不好？', "It's winter — how about the warm {name}?"],
  cushionSun: ['我想把坐垫挪到窗户边晒太阳，可以吗？', 'Can I push my cushion over by the window, to lie in the sun?'],
  cushion: ['我想把坐垫挪到窗户边，趴着看外面，可以吗？', 'Can I push my cushion over by the window, to look outside?'],
  yes: ['好呀', 'Sure'], no: ['下次吧', 'Next time'],
  thanks: [['谢谢！', 'Thank you!'], ['嘿嘿，好开心。', 'Hehe, yay.'], ['太好啦！', 'Hooray!']],
  later: [['嗯！那下次～', 'Okay! Next time~'], ['好吧，那下次再说～', "Alright, another time~"]],
  noRoom: ['好像没地方放了……那先放着吧。', "There's no room for it… it can wait."],
  duckSleep: [['有小鸭陪着，好暖和。', "It's cosy with my duck."], ['……小鸭……嘿嘿……', '…duckie… hehe…']],
  fav: [['这里最舒服了。', "This is the comfiest spot."], ['我最喜欢待在这儿。', 'I like it best right here.']],
  favWin: [['从这里看出去最好看。', 'The view is best from here.']],
  pcSwap: ['我把相框里的照片换成「{name}」啦。{why}', 'I changed the postcard in the frame to {name}. {why}'],
  pcWhy: { friend: ['因为这张里有我的好朋友！', "My friend is in this one!"], latest: ['这是我最近去的地方，想天天看到。', "It's where I went last — I want to see it every day."],
    rare: ['那个地方好难去的，我要挂起来。', "That place was so hard to get to — it deserves the wall."], fest: ['那天好开心，我想一直记得。', 'That was such a happy day. I want to remember it.'],
    any: [['这张里的我笑得最好看。', "I'm smiling the best in this one."], ['看到这张，就想起那天的风。', 'This one reminds me of the wind that day.'], ['我就是更喜欢这张！', 'I just like this one more!']] },
};
const L2 = l => LANG === 'en' ? l[1] : l[0];
const fill = (s, o) => s.replace(/\{(\w+)\}/g, (m, k) => o[k] != null ? o[k] : m);
const IDEA_DAY = 864e5;

// ---------- the postcard he chooses himself ----------
function pcCandidates() {                      // the cards he could put up: ones he has that aren't in a frame yet
  const up = new Set(decorItems().filter(r => r.id === 'frame' && r.pc).map(r => r.pc));
  return frameCards().filter(c => !up.has(c));
}
function pcWhy(pc) {                           // why he likes it (and how much: the weight he picks it by)
  const [id, , fr] = pc.split('~'), d = DESTS.find(x => x.id === id);
  if (fr || id.startsWith('meet-')) return ['friend', 3];
  if (id === S.lastDest) return ['latest', 3];
  if (id.startsWith('fest-')) return ['fest', 1.5];
  if (d && d.rare) return ['rare', 2];
  return ['any', 1];
}
function pcSwapTick() {                        // now and then (every week or two), when the time comes and he's home
  if (houseLevel() < 2 || !P.present || P.pack) return;
  const now = Clock.now(); if (!S.pcSwapAt) { S.pcSwapAt = now + rand([7, 14]) * IDEA_DAY; writeSave(S); return; }
  if (now < S.pcSwapAt || S.pcNote) return;
  const frames = decorItems().filter(r => r.id === 'frame'), cands = pcCandidates();
  S.pcSwapAt = now + rand([7, 14]) * IDEA_DAY;
  if (!frames.length || !cands.length) { writeSave(S); return; }
  const scored = cands.map(c => [c, ...pcWhy(c)]), tot = scored.reduce((a, s) => a + s[2], 0); let u = Math.random() * tot, pick = scored[0];
  for (const s of scored) { u -= s[2]; if (u <= 0) { pick = s; break; } }
  const fr = frames[Math.floor(Math.random() * frames.length)];
  fr.pc = pick[0]; S.decor.custom = true; markFresh(fr);
  const why = IDEA_LINES.pcWhy[pick[1]], w = Array.isArray(why[0]) ? why[Math.floor(Math.random() * why.length)] : why;
  S.pcNote = { name: frameCardName(pick[0]), why: w }; writeSave(S);
}
function pcNoteTick() {                        // he tells you, the next time you're both about
  const n = S.pcNote; if (!n || !P.present || P.pack || (typeof UI !== 'undefined' && UI.panel) || ROOMV.trans || performance.now() < CHATV.until || IDEAS.cur) return;
  if (!/^(sit|lie|look|sniff|sigh|wag|idle|trot)$/.test(P.mode)) return;
  S.pcNote = null; writeSave(S);
  setMode('tilt', HABITS.chatTilt); setTimeout(() => chatShow(fill(L2(IDEA_LINES.pcSwap), { name: n.name, why: L2(n.why) }), 8), 450);
}

// ---------- asking you ----------
function ideaNo(key) { return (S.askNo || {})[key] && Clock.now() - S.askNo[key] < HABITS.askLater * IDEA_DAY; }
function ideaList() {                          // what he could ask for right now (each with its own check)
  const out = [], inRoom = ROOMV.on && P.inRoom;
  if (inRoom) {
    const tray = decorTray();
    for (const t of tray) {
      if (t.id.startsWith('sv:')) { const id = t.id.slice(3), k = 'sv:' + id; if (!ideaNo(k)) out.push({ key: k, text: fill(L2(IDEA_LINES.sv), { place: T('pc.' + id + '.name'), name: T('sv.' + id) }), yes: () => ideaPlace(t.id) }); }
      else if (DECOR[t.id] && !/sqnest|catbed|wardrobe|bed/.test(t.id)) { const k = 'furn:' + t.id; if (!ideaNo(k)) out.push({ key: k, text: fill(L2(IDEA_LINES.furn), { name: T(DECOR[t.id].name), why: L2(IDEA_LINES.why[t.id] || IDEA_LINES.why._) }), yes: () => ideaPlace(t.id) }); }
    }
    for (const kind of ['wall', 'floor']) for (const st of LOOKS[kind]) {          // only ones you already have
      if (st === lookOn(kind) || !lookOwned(kind, st) || st === 'base') continue;
      const k = 'look:' + kind + ':' + st; if (ideaNo(k)) continue;
      const warm = WX.season === 'winter' && kind === 'floor' && st === 'terra';
      out.push({ key: k, text: fill(L2(warm ? IDEA_LINES.lookWarm : IDEA_LINES.look), { name: T('look.' + kind + '.' + st) }), yes: () => setLook(kind, st) });
    }
    const cu = decorItems().find(r => r.id === 'cushion'), spot = cu && cushionSpot(cu);          // a cushion that's out in his room, and room for it by a window
    if (cu && spot && !ideaNo('cushion')) out.push({ key: 'cushion', text: L2(WX.kind === 'sunny' && /morning|day/.test(currentTod()) ? IDEA_LINES.cushionSun : IDEA_LINES.cushion), yes: () => cushionPush(cu, spot) });
  }
  return out;
}
const duckInYard = () => S.toys.includes('duck') && !!S.toyPos.duck && !S.duckIn && P.hold !== 'duck';     // he has his duck, and it's out in the yard
const ideaReady = () => TT >= IDEAS.askAt + HABITS.askGap && !IDEAS.cur && P.present && !P.pack && !(typeof UI !== 'undefined' && UI.panel);
function ideaAsk() {
  const ls = ideaList(); if (!ls.length) return false;
  const it = ls[Math.floor(Math.random() * ls.length)]; IDEAS.askAt = TT; IDEAS.cur = it;
  setMode('askwait', HABITS.askWait);
  const el = IDEAS.el || (IDEAS.el = document.getElementById('ask'));
  el.querySelector('.ask-text').textContent = it.text; document.getElementById('askYes').textContent = L2(IDEA_LINES.yes); document.getElementById('askNo').textContent = L2(IDEA_LINES.no);
  el.classList.remove('hidden'); cancelAnimationFrame(IDEAS.raf); ideaFrame();
  return true;
}
function ideaFrame() {
  const el = IDEAS.el; if (!IDEAS.cur) { el.classList.add('hidden'); return; }
  if (!P.present || (typeof UI !== 'undefined' && UI.panel) || ROOMV.trans || (!!P.inRoom !== !!ROOMV.on)) { ideaEnd(false, true); return; }
  const [x, y] = parkerCenter(), r = cv.getBoundingClientRect(), sx = P.inRoom ? x : x - CAM3.x, s = P.inRoom ? ROOM_K : depthScale(P.d);
  el.style.left = (sx / SCENE_W * r.width) + 'px'; el.style.top = ((y - 52 * s) / V.H * r.height) + 'px';
  IDEAS.raf = requestAnimationFrame(ideaFrame);
}
function ideaEnd(yes, quiet) {               // your answer (or none: you weren't looking — that's fine too)
  const it = IDEAS.cur; if (!it) return; IDEAS.cur = null; IDEAS.el.classList.add('hidden');
  if (yes) { SFX.pop(); it.yes(); if (P.mode === 'askwait') setMode('wag', HABITS.reactionTime.wag); setTimeout(() => chatShow(L2(IDEA_LINES.thanks[Math.floor(Math.random() * 3)])), 300); }
  else { S.askNo = S.askNo || {}; S.askNo[it.key] = Clock.now() - (quiet ? (HABITS.askLater - 1) * IDEA_DAY : 0); if (P.mode === 'askwait') setMode('sit', rand([3, 6])); if (!quiet) setTimeout(() => chatShow(L2(IDEA_LINES.later[Math.floor(Math.random() * 2)])), 300); }
  writeSave(S);
}
function ideaPlace(id) {                     // put it out where there's room (the shop's way), and he goes to have a look
  const r = autoPlaceFurn(id); if (!r) { setTimeout(() => chatShow(L2(IDEA_LINES.noRoom)), 1600); return; }
  S.decor.custom = true; markFresh(r); writeSave(S);
}
// the cushion by a window: a free spot in its own row, beside one of the windows (the floor right under them stays clear)
function cushionSpot(cu) {
  const R = roomR(), g = roomGeom();
  for (const w of R.windows) for (const dx of [110, -110, 140, -140]) {
    const x = w.x + dx; if (Math.abs(x - cu.x) < 60 || x < 40 || x > R.w - 40) continue;
    if (decorValid({ uid: cu.uid, id: 'cushion', x, row: cu.row }, g, R)) return { x, row: cu.row };
  }
  return null;
}
function cushionPush(cu, spot) {             // he walks round behind it and nudges it over, then lies down on it
  const side = Math.sign(spot.x - cu.x) || 1;
  roomGo(clamp(cu.x - 50 * side, 44, roomR().w - 44), cu.row, () => faceThen(side, () => { IDEAS.push = { cu, off: cu.x - P.x, to: spot.x }; setMode('trot', null, { x: spot.x - 50 * side, d: P.d, speed: 26, then: () => {
    IDEAS.push = null; cu.x = spot.x; S.decor.custom = true; writeSave(S); roomBed('lie', cu); } }); }));
}
function ideasPushTick() { if (IDEAS.push && P.mode === 'trot') IDEAS.push.cu.x = P.x + IDEAS.push.off; else if (IDEAS.push) IDEAS.push = null; }     // (every frame, from js/room.js roomTick: the cushion going along in front of his nose)
addEventListener('visibilitychange', () => { if (!document.hidden) IDEAS.pcAt = 0; });     // back to the game: look at once, no waiting
function ideasTick() {                       // (every frame, from the main loop, whatever he's doing) the postcard; his note about it — due while the game
                                             //  was closed, he changes it the moment you open it (the user, 2026-12-16: no waiting about)
  if (TT > (IDEAS.pcAt || 0)) { IDEAS.pcAt = TT + 20; pcSwapTick(); }
  pcNoteTick();
}

// ---------- his duck: in with him for the night, out again in the morning ----------
// going in to sleep (js/game.js pickNext, 'sleep' inside): first he fetches his duck from the yard and carries it in
function duckCarryIn(dur) {
  const t = S.toyPos.duck, side = Math.sign(t.x - P.x) || 1;
  if (P.hold && P.hold !== 'duck') dropHeld();
  goTo(clamp(t.x - 36 * side, YX0, YX1), clamp(t.d, YD0, YD1), () => faceThen(side, () => { P.hold = 'duck'; SFX.pop();
    goTo(DOOR.x, DOOR.d - 14, () => { P.hold = null; S.duckIn = true; writeSave(S); setMode('goin', 0.5, { dur }); }); }));
}
// up again and in the yard, his duck still inside: in he pops, and out he comes with it in his mouth, and puts it down
function duckBringOut() {
  if (P.mode !== 'inhouse') return goInHouse(1.2);
  P.hold = 'duck'; comeOut(() => { dropHeld(); S.duckIn = false; writeSave(S); setMode('sit', rand([3, 6])); });
}
// his duck on the bed by itself (he's elsewhere): a, the bed's anchor (decorAnchor: x, y, size)
function drawDuckOnBed(ctx, a) {
  const im = typeof propImg3 === 'function' && propImg3('duck'); if (!im) return;
  const [mx, my, mw] = propMid3(im), w = 28 * a[2], s = w / mw;
  ctx.drawImage(im, a[0] + 30 * a[2] - mx * s, a[1] - 14 * a[2] - my * s - (im.height * s) * 0.15, im.width * s, im.height * s);
}

// ---------- his duck in bed with him, and his favourite spot ----------
const duckInBed = () => S.duckIn && P.inRoom && P.onBed && typeof roomSpot === 'function' && roomSpot() && roomSpot().id === 'bed' && /^(sleep|nap|lie|stir|sidelie)$/.test(P.mode);
function drawDuckBed(ctx, x, y, k) {         // beside him on his bed (x, y: his spot on the screen, k: his size)
  const im = typeof propImg3 === 'function' && propImg3('duck'); if (!im) return;
  const [mx, my, mw] = propMid3(im), w = 28 * k, s = w / mw, dx = x + 60 * k * P.face;      // (tucked under his chin on the rim of the bed, facing him)
  ctx.save(); ctx.translate(dx, y + 2 * k); if (P.face < 0) ctx.scale(-1, 1);      // (the duck looks left in its picture)
  ctx.drawImage(im, -mx * s, -my * s - (im.height * s) * 0.15, im.width * s, im.height * s); ctx.restore();
}
function favSpot() {                         // the place in this room he likes best: chosen once, chosen again if it's gone
  const lv = Math.max(2, houseLevel()), R = roomR(); S.favSpot = S.favSpot || {};
  let f = S.favSpot[lv]; if (f && f.uid && !decorByUid(f.uid)) f = null;
  if (!f) {
    const opts = [...R.windows.map(w => ({ x: w.x - 20, row: 0, win: true })), ...decorItems().filter(r => /bookcase|plant|rug|floorlamp|lowtable|wardrobe/.test(r.id)).map(r => ({ uid: r.uid, x: r.x + 60, row: r.row }))];
    f = opts[Math.floor(Math.random() * opts.length)] || null; S.favSpot[lv] = f; writeSave(S);
  }
  return f;
}
function goFav() {
  const f = favSpot(); if (!f) return false; const r = f.uid && decorByUid(f.uid), x = roomFreeX(clamp(r ? r.x + 60 : f.x, 44, roomR().w - 44), f.row);
  roomGo(x, f.row, () => { setMode('sit', rand([8, 16])); if (Math.random() < 0.35) setTimeout(() => { if (P.mode === 'sit') { const ls = f.win ? IDEA_LINES.favWin : IDEA_LINES.fav; chatShow(L2(ls[Math.floor(Math.random() * ls.length)])); } }, 1200); });
  return true;
}
