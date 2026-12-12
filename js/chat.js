// ================= PARKER SAYS A FEW WORDS (2026-12-07, the user's idea) =================
// Now and then, when he's free, he looks at you, tilts his head and says something small in a bubble over his head —
// like chatting at home: curious about you, about the time of day, the weather, the season (and a festival on its days).
// Never anything that makes you feel bad (no "you haven't been here for ages"). Lines the user gave are used as written; no "你那边" (the user: just ask *you*), and a few small doggy thoughts.
// Each line: [zh, en], in groups; a group's `when` says if it fits right now. The last lines said are kept (S.chatRecent)
// so the same one doesn't come back soon.
const CHAT = {
  curious: { w: 3, lines: [
    ['你在干什么呀？', 'What are you up to?'],
    ['你今天做了些什么呀？', 'What did you do today?'],
    ['我闻到你冰箱里食物的味道了。', 'I can smell the food in your fridge.'],
    ['你在听什么呀？', 'What are you listening to?'],
    ['你为什么总是那么忙？我什么都不做就可以很快乐。', 'Why are you always so busy? I can be happy doing nothing at all.'],
    ['你今天开心吗？', 'Are you having a nice day?'],
    ['你在看我吗？嘿嘿。', 'Are you looking at me? Hehe.'],
    ['我们一起发会儿呆吧。', "Let's just sit here for a bit, together."],
    ['你有没有发现，晒太阳的时候，时间会变慢？', 'Have you noticed that time slows down when you lie in the sun?'],
    ['你吃过饭了吗？', 'Have you eaten yet?'],
    ['为什么要等到周末才休息呀？我每天都在休息。', 'Why wait for the weekend to rest? I rest every day.'],
    ['你今天有没有看到好看的云？', 'Did you see any nice clouds today?'],
    ['你喜欢什么颜色呀？我喜欢草的颜色。', 'What colour do you like? I like the colour of grass.'],
    ['你也有喜欢的玩具吗？', 'Do you have a favourite toy too?'],
    ['你有没有闻过下雨前的味道？', 'Have you ever smelled the air just before it rains?'],
    ['想不通的事情，先闻一闻，再睡一觉。', "When I can't figure something out, I sniff it, then I sleep on it."],
    ['你是不是在忙呀？我在这儿陪你。', "Are you busy? I'll keep you company."],
    ['你会不会也想当一会儿小狗？', 'Would you like to be a little dog, just for a while?'],
    ['你今天走了很多路吗？', 'Did you walk a lot today?'],
    ['如果你有尾巴，现在会摇吗？', 'If you had a tail, would it be wagging now?'],
    ['你今天有没有好好吃饭，好好发呆？', 'Did you eat well today, and daydream a little?'],
    ['你明天想做什么呀？', 'What would you like to do tomorrow?'],
  ] },
  time: { w: 2.5, lines: [
    ['早呀！', 'Morning!', h => h >= 5 && h < 9],
    ['草上都是露水，凉凉的。', 'The grass is all dewy and cool.', h => h >= 5 && h < 9],
    ['早上的空气最好闻了。', 'Morning air smells the best.', h => h >= 5 && h < 10],
    ['今天要做什么呢？', 'What shall we do today?', h => h >= 6 && h < 11],
    ['太阳慢慢爬上来了。', 'The sun is climbing up slowly.', h => h >= 6 && h < 10],
    ['中午啦，你吃饭了吗？', "It's noon — have you had lunch?", h => h >= 11 && h < 14],
    ['肚子有点饿了……', "I'm a little bit hungry…", h => h >= 11 && h < 13],
    ['下午好想睡觉呀。', 'Afternoons make me so sleepy.', h => h >= 13 && h < 17],
    ['影子变长了一点。', 'The shadows are getting a bit longer.', h => h >= 14 && h < 18],
    ['天快黑啦。', "It's almost dark.", h => h >= 17 && h < 19],
    ['闻到谁家在做晚饭了。', 'Someone is cooking dinner somewhere.', h => h >= 17 && h < 20],
    ['晚霞好好看。', 'Look at the sunset.', h => h >= 17 && h < 19],
    ['星星出来了。', 'The stars are out.', h => h >= 19 || h < 5],
    ['晚上好安静呀。', "It's so quiet at night.", h => h >= 19 || h < 5],
    ['今天过得怎么样？', 'How was your day?', h => h >= 18 && h < 23],
    ['嗯……还不睡吗？', 'Mm… not sleeping yet?', h => h >= 22 || h < 5],
    ['我陪你一会儿。', "I'll stay up with you a while.", h => h >= 22 || h < 5],
    ['好困呀……', "So sleepy…", h => h >= 21 || h < 5],
    ['今天是周末吗？我觉得是。', "Is it the weekend? I think it is.", (h, d) => d === 0 || d === 6],
    ['周末的味道，懒懒的。', 'Weekends smell lazy.', (h, d) => d === 0 || d === 6],
    ['又是新的一周啦。', "A brand new week.", (h, d) => d === 1 && h < 14],
    ['明天就是周末了吗？', 'Is it the weekend tomorrow?', (h, d) => d === 5],
  ] },
  weather: { w: 2, lines: [
    ['今天太阳好好。', 'The sun is lovely today.', x => x.kind === 'sunny' && x.tod !== 'night'],
    ['晒得背上暖暖的。', 'My back is all warm from the sun.', x => x.kind === 'sunny' && /morning|day/.test(x.tod)],
    ['云好厚呀，像棉花。', 'The clouds are so thick, like cotton.', x => x.kind === 'cloudy'],
    ['云在慢慢跑。', 'The clouds are drifting along.', x => x.kind === 'cloudy' || x.kind === 'sunny'],
    ['下雨啦，我们在家待着吧。', "It's raining — let's stay home.", x => x.kind === 'rain'],
    ['雨点打在屋檐上，嗒嗒嗒。', 'Pitter-patter on the roof.', x => x.kind === 'rain'],
    ['我喜欢雨的味道。', 'I like the smell of rain.', x => x.kind === 'rain'],
    ['雨好大……还好有屋檐。', 'Such heavy rain… good thing there\'s a roof.', x => x.kind === 'rain' && x.heavy],
    ['风好大，耳朵都吹歪了。', 'So windy my ears are blown sideways.', x => x.kind === 'wind'],
    ['叶子都飞起来了！', 'The leaves are flying!', x => x.kind === 'wind'],
    ['风里有好多味道。', 'The wind is full of smells.', x => x.kind === 'wind'],
    ['雾好大，我都看不清篱笆了。', "So foggy I can't see the fence.", x => x.kind === 'fog'],
    ['雾里湿湿的，像在云里面。', "It's damp in the fog, like being inside a cloud.", x => x.kind === 'fog'],
    ['下雪啦！', "It's snowing!", x => x.kind === 'snow'],
    ['雪落在鼻子上，凉凉的。', 'Snow on my nose — cold!', x => x.kind === 'snow'],
    ['我们来堆雪人吧？', 'Shall we build a snowman?', x => x.kind === 'snow'],
    ['好热……我要趴着不动。', "So hot… I'm going to lie still.", x => x.hot],
    ['想喝冰冰的水。', 'I want some icy water.', x => x.hot],
  ] },
  season: { w: 2, lines: [
    ['花开了，到处都香香的。', 'Flowers everywhere — it smells so sweet.', s => s === 'spring'],
    ['有花瓣落在我头上了吗？', 'Is there a petal on my head?', s => s === 'spring'],
    ['春天的草软软的。', 'Spring grass is so soft.', s => s === 'spring'],
    ['蒲公英又长出来啦。', 'The dandelions are back.', s => s === 'spring'],
    ['知了一直在叫。', "The cicadas won't stop singing.", s => s === 'summer'],
    ['夏天的晚上有萤火虫。', 'Summer nights have fireflies.', s => s === 'summer'],
    ['想泡在凉凉的水里。', 'I want to sit in cool water.', s => s === 'summer'],
    ['向日葵比我还高。', 'The sunflowers are taller than me.', s => s === 'summer'],
    ['叶子变红了。', 'The leaves are turning red.', s => s === 'autumn'],
    ['踩落叶沙沙响，好好玩。', 'Crunchy leaves are the best.', s => s === 'autumn'],
    ['秋天的风有点凉了。', 'The autumn wind is getting cool.', s => s === 'autumn'],
    ['南瓜好大！', 'Look how big the pumpkins are!', s => s === 'autumn'],
    ['好冷呀，鼻子都凉了。', "Brr, my nose is cold.", s => s === 'winter'],
    ['呼出来的气是白的。', 'My breath is all white.', s => s === 'winter'],
    ['冬天最适合窝着了。', 'Winter is for curling up.', s => s === 'winter'],
    ['天冷了，你要穿暖和一点哦。', "It's cold now — wrap up warm.", s => s === 'winter'],
  ] },
  festival: { w: 5, lines: [
    ['今天是好日子！', "Today's a special day!", f => !!f.bday],
    ['气球飘呀飘。', 'The balloons are bobbing.', f => !!f.bday],
    ['圣诞快乐！', 'Merry Christmas!', f => f.xmas],
    ['树上的灯一闪一闪的。', 'The lights on the tree are twinkling.', f => f.xmas],
    ['新年好呀！', 'Happy New Year!', f => f.cny],
    ['门口贴了红红的对联。', 'There are red couplets by the door.', f => f.cny],
  ] },
};
// pick a line that fits now (and wasn't said lately): [zh, en] with a key
function chatPick() {
  const d = new Date(Clock.now()), h = d.getHours(), dow = d.getDay(), x = { kind: WX.kind, heavy: WX.heavy, hot: WX.hot, tod: currentTod() };
  const f = typeof festToday === 'function' ? festToday() : {}, recent = S.chatRecent || [];
  const fits = (g, l) => !l[2] || (g === 'time' ? l[2](h, dow) : g === 'weather' ? l[2](x) : g === 'season' ? l[2](WX.season) : g === 'festival' ? l[2](f) : true);
  const groups = {};
  for (const g in CHAT) {
    const ls = CHAT[g].lines.map((l, i) => [g + i, l]).filter(([k, l]) => fits(g, l)), fresh = ls.filter(([k]) => !recent.includes(k));
    if (ls.length) groups[g] = { w: CHAT[g].w * (g === 'weather' && !/sunny|cloudy/.test(x.kind) ? 1.6 : 1), ls: fresh.length ? fresh : ls };
  }
  let u = Math.random() * Object.values(groups).reduce((a, g) => a + g.w, 0), pick = null;
  for (const g in groups) { u -= groups[g].w; if (u <= 0) { pick = groups[g]; break; } }
  pick = pick || Object.values(groups)[0]; if (!pick) return null;
  const [k, l] = pick.ls[Math.floor(Math.random() * pick.ls.length)];
  S.chatRecent = [k, ...recent.filter(r => r !== k)].slice(0, 24);
  return LANG === 'en' ? l[1] : l[0];
}
// he looks at you, tilts his head, says it
const CHATV = { el: null, until: 0, raf: 0 };
function chatSay() {
  const text = chatPick(); if (!text) return false;
  P.chatAt = TT; writeSave(S);
  setMode('tilt', HABITS.chatTilt);
  setTimeout(() => chatShow(text), 450);
  return true;
}
function chatShow(text, secs, kind) {         // kind: 'dream' (talking in his sleep), 'short' (a sneeze)
  if (!P.present || P.pack) return;
  const el = CHATV.el || (CHATV.el = document.getElementById('chat')); if (!el) return;
  el.textContent = text; el.className = 'chat' + (kind ? ' ' + kind : ''); CHATV.until = performance.now() + (secs || HABITS.chatShow) * 1000;
  cancelAnimationFrame(CHATV.raf); chatFrame();
}
function chatFrame() {
  const el = CHATV.el, gone = performance.now() > CHATV.until || !P.present || P.pack || (typeof UI !== 'undefined' && UI.panel) || ROOMV.trans || (!!P.inRoom !== !!ROOMV.on);
  if (gone) { el.classList.add('hidden'); return; }
  const [x, y] = parkerCenter(), r = cv.getBoundingClientRect(), sx = P.inRoom ? x : x - CAM3.x, s = P.inRoom ? ROOM_K : depthScale(P.d);
  el.style.left = (sx / SCENE_W * r.width) + 'px'; el.style.top = ((y - 52 * s) / V.H * r.height) + 'px';      // over his head
  CHATV.raf = requestAnimationFrame(chatFrame);
}
// may he say something now? (free, awake or keeping you company, not too soon after the last time)
const chatReady = () => TT >= (P.chatAt || -1e9) + HABITS.chatGap && P.present && !P.pack;

// ---------- little idle things (2026-12-07, the first batch: no new pictures) ----------
// a sneeze (his head-shake frames, a puff, 啊嚏), gazing at the sky (from behind, now and then a thought about it),
// bringing you his ball and waiting for a throw (if you don't, never mind), and talking in his sleep
const IDLE_LINES = {
  achoo: ['啊嚏！', 'Achoo!'],
  afterSneeze: [['……有人在想我吗？', '…is someone thinking of me?', () => true], ['……是蒲公英。', '…dandelion fluff.', s => s === 'spring'], ['……花粉吧。', '…pollen, probably.', s => s === 'spring'],
    ['……草好痒。', '…the grass tickles.', s => s === 'summer'], ['……落叶的灰。', '…leaf dust.', s => s === 'autumn'], ['……有点冷。', '…a bit chilly.', s => s === 'winter']],
  sky: [['那朵云像一根骨头。', 'That cloud looks like a bone.', x => /sunny|cloudy|wind/.test(x.kind) && /morning|day/.test(x.tod)],
    ['那朵云像一只猫。', 'That cloud looks like a cat.', x => /sunny|cloudy|wind/.test(x.kind) && /morning|day/.test(x.tod)],
    ['鸟飞得好高呀。', 'The birds fly so high.', x => x.kind !== 'rain' && x.tod !== 'night'],
    ['天好蓝。', 'The sky is so blue.', x => x.kind === 'sunny' && /morning|day/.test(x.tod)],
    ['云要飘到哪里去呀？', 'Where are the clouds going?', x => /sunny|cloudy|wind/.test(x.kind) && x.tod !== 'night'],
    ['雨是从哪里来的呢？', 'Where does rain come from?', x => x.kind === 'rain'],
    ['天灰灰的。', 'The sky is all grey.', x => /rain|cloudy|fog/.test(x.kind) && x.tod !== 'night'],
    ['雪是云掉下来的毛吗？', "Is snow the clouds' fluff falling off?", x => x.kind === 'snow'],
    ['天变成橘子色了。', 'The sky has turned orange.', x => x.tod === 'dusk' && x.kind !== 'rain'],
    ['星星好多呀。', 'So many stars.', x => x.tod === 'night' && /sunny|wind/.test(x.kind)],
    ['月亮跟着我走。', 'The moon follows me around.', x => x.tod === 'night' && x.kind !== 'rain']],
  dream: [['嗯……鸡肉干……', 'Mm… jerky…'], ['……球……别跑……', "…ball… don't run…"], ['呼……', 'Zzz…'], ['……还要……再吃一个……', '…just… one more…'],
    ['……蒲公英……好多……', '…so many… dandelions…'], ['……麻雀……别飞……', "…sparrow… don't go…"], ['……嘿嘿……', '…hehe…'], ['……好软……', '…so soft…']],
  invite: [['要不要一起玩？', 'Wanna play?'], ['扔一下嘛……', 'Throw it? Just once?'], ['球！球！', 'Ball! Ball!']],
};
const pickLine = ls => { const l = ls[Math.floor(Math.random() * ls.length)]; return LANG === 'en' ? l[1] : l[0]; };
function skyNow() { return { kind: WX.kind, tod: currentTod() }; }
// a sneeze: breathe in, shake, puff — and sometimes a thought after
function sneeze() { setMode('sneeze', HABITS.sneezeTime); }
function sneezeHit() {                      // (from updateParker, partway in)
  const [hx, hy] = parkerCenter(), s = P.inRoom ? ROOM_K : depthScale(P.d);
  fx({ type: 'spr', key: 'fx.puff', x: hx + 30 * P.face * s, y: hy + 8 * s, vx: 30 * P.face, vy: -10, life: 0.7, scale: 0.6 });
  SFX.sneeze(); chatShow(pickLine([IDLE_LINES.achoo]), 1.2, 'short');
}
function sneezeDone() {
  if (Math.random() < 0.45) { const ls = IDLE_LINES.afterSneeze.filter(l => l[2](WX.season)); setTimeout(() => chatShow(pickLine(ls)), 300); }
  setMode('sit', rand([4, 8]));
}
// gazing at the sky: he turns his back to us and looks up a while
function skyGaze() {
  setMode('skygaze', rand(HABITS.gazeTime));
  if (Math.random() < 0.5) { const ls = IDLE_LINES.sky.filter(l => l[2](skyNow())); if (ls.length) setTimeout(() => { if (P.mode === 'skygaze') chatShow(pickLine(ls)); }, 1800); }
}
// his ball: he goes for it, brings it to where you're looking, drops it and waits (js/game.js fetchReturn / fetchDrop)
function bringBall() {
  const t = S.toyPos.ball, side = Math.sign(t.x - P.x) || P.face; FETCH.invite = true;
  goTo(clamp(t.x - 34 * side, YX0, YX1), clamp(t.d, YD0, YD1), () => faceThen(side, () => { P.hold = 'ball'; SFX.pop(); FETCH.viewX = CAM3.x + SCENE_W / 2; setMode('pickup', 0.35); }));
}
function inviteSay() { setTimeout(() => { if (P.mode === 'waitthrow') chatShow(pickLine(IDLE_LINES.invite)); }, 600); }
// talking in his sleep: now and then, a small dreamy bubble
function dreamTick() {
  if ((!/^(sleep|nap|inhouse)$/.test(P.mode) && !dozing()) || !P.present) { P.dreamAt = 0; return; }
  if (!P.dreamAt) { P.dreamAt = TT + rand(HABITS.dreamGap) * 0.5; return; }
  if (TT < P.dreamAt || performance.now() < CHATV.until) return;
  P.dreamAt = TT + rand(HABITS.dreamGap); chatShow(pickLine(typeof duckInBed === 'function' && duckInBed() && Math.random() < 0.5 ? IDEA_LINES.duckSleep : IDLE_LINES.dream), 3.2, 'dream');
}

// ---------- idle batch two (2026-12-08): new rendered poses — lying down (chin on paws, on his side, belly up), rubbing his head with a paw, digging ----------
// Only while his pictures for them are in, and (until his clothes have them too) when he's wearing nothing, carrying nothing.
function idle2Ok(pose) {
  const fr = ST3.ready && ST3.meta && ST3.meta.pk && ST3.meta.pk.frames, on = S.wardrobe && S.wardrobe.on;
  if (!fr || !fr[pose + '0'] || P.pack || P.hold || P.carrying) return false;      // (not with a postcard in his mouth either)
  return !on || !!(ST3.meta.fits && ST3.meta.fits[on] && ST3.meta.fits[on][pose + '0']);
}
// lying down for a good while, more and more at ease (user, 2026-12-08): his chin on his front paws, then over onto his
// side, then belly up fast asleep with his head on its side — sometimes he stays at the first or the second
function sideLie() {
  const fr = ST3.meta.pk.frames, all = ['chin', 'side', 'up'].filter(k => fr[(k === 'up' ? 'upside' : k) + '0']);
  const u = Math.random(), n = Math.min(all.length, u < 0.3 ? 1 : u < 0.65 ? 2 : 3), stages = all.slice(0, n), T = HABITS.lieStages;
  let t = TT; const at = stages.map(k => (t += rand(T[k]), t));
  setMode('sidelie', t - TT, { stages, at, twitchAt: TT + rand([6, 14]) });
}
// on his side or belly up he's dozing (user, 2026-12-08): Zs, sleep-talk, a tap only makes him stir
const dozing = () => P.mode === 'sidelie' && lieStage() !== 'chin';
function lieStage() { const d = P.data; if (!d.stages) return 'side'; let i = 0; while (i < d.at.length - 1 && TT > d.at[i]) i++; return d.stages[i]; }
function scratchEar() { setMode('scratch', HABITS.scratchTime); }
function digHere() { setMode('dig', HABITS.digTime, { kickAt: TT }); }
function digKick() {                         // what his front paws throw back: earth, or snow
  const s = depthScale(P.d), x = P.x + 34 * P.face * s, y = Y(P.d) - 2, col = WX.look === 'snow' ? '#f4f7fb' : WX.look === 'autumn' ? '#d9c08a' : '#d8c9a4';
  for (let i = 0; i < 2; i++) fx({ type: 'spr', key: `fx.dust|${col}|${i}`, x: x + (Math.random() - 0.5) * 8, y, vx: -P.face * (40 + Math.random() * 50), vy: -40 - Math.random() * 30, g: 160, life: 0.55, rot: Math.random() * 3 });
}
// (from updateParker) the twitch while lying on his side, the earth flying while he digs
function idle2Tick() {
  if (P.mode === 'sidelie' && lieStage() === 'side' && TT > P.data.twitchAt) { P.data.twitchUntil = TT + 0.35; P.data.twitchAt = TT + rand([8, 16]); }
  if (P.mode === 'dig' && TT > P.data.kickAt) { P.data.kickAt = TT + 0.22; digKick(); if (Math.random() < 0.3) SFX.pat(); }
}
// his frame in these (js/stage3d.js parkerFrame3)
function idle2Frame(m, flip) {
  const alt = (n, rate) => Math.floor(TT * rate) % n;
  if (m === 'sidelie') { const st = lieStage(), stir = TT < (P.data.stirUntil || 0); return st === 'chin' ? { n: 'chin' + alt(2, 0.5), flip } : st === 'up' ? { n: 'upside' + alt(2, stir ? 6 : 0.5), flip } : { n: TT < (P.data.twitchUntil || 0) ? 'sidetwitch' : 'side' + alt(2, 0.6), flip }; }
  if (m === 'scratch') return { n: 'scratch' + alt(2, 9), flip };
  if (m === 'dig') return { n: 'dig' + alt(2, 6), flip };
  return null;
}
