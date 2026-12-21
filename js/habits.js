// ================= PARKER'S HABITS (edit me) =================
// Everything about how Parker behaves at home lives here, so his personality can be tuned without touching
// the game code. Durations are in seconds. Weights are relative.
//
// Who he is (from his family):
//  - sighs when he's happy                         → 'sigh' (idle, after being tapped, after a belly rub)
//  - loves belly rubs                              → hold or rub on him: he rolls over, paws up; lets out a sigh after
//  - runs over to nose-boop hair being blow-dried  → when you gather a fluffy puff, he trots over to boop the flying seeds
//  - loves playing ball                            → stage 2: ball toy (shop)
//  - shakes his plush toy side to side             → stage 2: plush toy (shop)
//  - comes running at the sound of a plastic bag   → stage 2: opening the shop / backpack brings him over
//  - weather (stage 3): watches the rain from under the eave (and dashes out, gets wet, shakes off), naps in the
//    sun then rolls belly-up, chases a blown leaf or petal, snaps at snowflakes (snow on his nose, paw prints),
//    lies flat in the shade on a hot summer afternoon, wanders slowly sniffing in the fog
const HABITS = {
  // what he does next when he's free, per time of day
  idle: {
    // (calmer since 2026-12-07, the user: he'd seemed restless — more sitting, lying and looking about, a little chat with you)
    morning: { sit: 3, trot: 3, sniff: 2, look: 2, lie: 1.5, nap: 0.5, sigh: 1, inhouse: 0.25, yawn: 0.4, stretch: 0.3, chat: 1 },
    day:     { sit: 3.5, trot: 2, sniff: 2, look: 2.5, lie: 3, nap: 1.2, sigh: 1.2, inhouse: 0.35, yawn: 0.3, stretch: 0.25, chat: 1 },
    dusk:    { sit: 4, trot: 1.5, sniff: 1, look: 2.5, lie: 3.5, nap: 1.2, sigh: 1.5, inhouse: 0.4, yawn: 0.6, stretch: 0.25, chat: 1 },
    evening: { sit: 3, lie: 3.5, look: 2, sniff: 1, trot: 0.8, sigh: 2, nap: 1.2, inhouse: 0.5, yawn: 0.9, stretch: 0.2, chat: 0.9 },   // 19:00–22:00: night sky, but he's still up
    company: { sit: 3, lie: 3, sigh: 2, look: 1, yawn: 1, chat: 1.2 },        // woken up at night to keep you company: stays close
    night:   { sleep: 1 },            // from bedtime he goes to his door and sleeps
  },
  bedtime: [22, 5],                    // he sleeps from 22:00 to 05:00 (real time)
  inHouseFrom: 23,                     // 22:00–23:00 he sleeps by his door; from 23:00 in his house, his face in the doorway (rain: inside all night) (user, 2026-12-07)
  duration: { inhouse: [40, 90], sit: [8, 16], sniff: [2, 4], look: [3, 6], lie: [14, 28], nap: [15, 30], sleep: [60, 120], chew: [8, 14], eat: [3, 5], pant: [14, 22] },
  trotSpeed: 62,                       // scene units per second
  blinkEvery: [2.5, 5],                // a blink now and then while his eyes are open
  // tapped while awake: one of these (never the same twice in a row)
  reactions: ['wag', 'tilt', 'hop'],
  reactionTime: { wag: 1.6, tilt: 1.5, hop: 1.0 },
  sighAfterHappy: 0.5,                 // chance of a contented sigh once a happy moment ends
  sighTime: 2.4,                       // breathe in… (held) …and out
  bellyRub: { hold: 0.55, rubDistance: 40, endTime: 0.5 },   // press this long, or rub this far, to start
  fluffChase: 0.8,                     // chance he runs over to boop the seeds of a puff you gathered
  // toys he owns join his free-time choices (not at night), plus a snack at his bowl. All his toys together get toyShare
  // of a pick whatever he owns (more toys: more to choose from, not more playing); after a game he rests a while.
  toyShare: { morning: 2.6, day: 2, dusk: 1.4, night: 0.7 },
  restAfterPlay: [150, 300],           // seconds of taking it easy after a game: toys and trotting much less likely, lying about more
  chatGap: 150,                        // at least this many seconds between his little chats with you (js/chat.js)
  chatTilt: 2.4, chatShow: 5,          // his head-tilt as he says it; how long the bubble stays
  // little idle things (js/chat.js): how likely among his free-time choices (awake), and how long
  idleExtra: { sneeze: 0.25, gaze: { morning: 0.9, day: 0.9, dusk: 1.1, night: 0.9 }, bring: { morning: 0.7, day: 0.6, dusk: 0.4, night: 0 } },
  idle2: { side: { morning: 0.6, day: 1.2, dusk: 1.4, night: 1.6 }, scratch: 0.4, dig: 0.4 },     // the second batch (rendered poses): lying on his side, scratching, digging
  askGap: 900, askLater: 3, askWait: 15,  // his ideas (js/ideas.js): at least 15 min between questions; after 下次吧 that one waits 3 days; he waits 15 s for an answer
  lieStages: { chin: [12, 25], side: [15, 30], up: [20, 40] }, scratchTime: 2.2, digTime: 2.6,     // seconds in each stage of lying down (js/chat.js sideLie)
  sneezeTime: 1.1, gazeTime: [5, 9], dreamGap: [70, 160],      // dreamGap: seconds between the words he mumbles in his sleep
  toys: { ball: 2.5, duck: 2, bone: 1.5, yarn: 2.2, temari: 2.2, rope: 1.8 },
  eat: 0.8,                            // a snack at his bowl
  ropeShake: 2.4,                      // shaking the rope he won, side to side
  yarnRounds: 3,                       // paw-swats at the yarn ball before he's done
  temariTime: [7, 11],                 // seconds of nosing the temari ball around
  ballRounds: 3,                       // pushes of the ball before he flops down for a sigh
  // throw and fetch (you drag the ball and let go)
  fetchSpeed: 112,                     // he runs faster after a thrown ball
  waitThrow: 12,                       // seconds he sits wagging, waiting for the next throw
  fetchTire: 6,                        // after this many throws he lies down to catch his breath (pant), then wants to play again
  shakeTime: 2.4,                      // shaking the plush duck side to side
  expectTime: 6,                       // sitting in front of you after hearing the bag
  // tapped while asleep: he stirs, sighs, and keeps sleeping
  stirTime: 1.4,
  // napping inside his doghouse (only his face shows in the doorway): rain makes it likely, any time a small chance.
  // Any toy you play with brings him out; tap him and he opens an eye; tap a few times quickly and he comes out to you.
  wakeTaps: 3,                         // tap him this many times quickly while he sleeps and he gets up to keep you company
  companyTime: 150,                    // …for this many seconds, then back to bed
  // weather: extra free-time choices on top of the usual ones; `calm` scales the usual ones (not at night)
  weather: {
    rain:  { add: { inhouse: 6, shelter: 3, splash: 1.2 }, calm: 0.25 },   // mostly a nap inside his house; or under the eave watching; now and then a dash out
    sunny: { add: { sunbathe: 1.6 }, calm: 1 },                // a nap in the sun, then belly-up (morning and day only)
    wind:  { add: { chase: 2.6 }, calm: 0.8 },                 // chases a leaf or petal blowing past
    snow:  { add: { snap: 2.6, snowwalk: 2.2 }, calm: 0.6 },   // snaps at flakes; walks about leaving paw prints
    hot:   { add: { flat: 5 }, calm: 0.35 },                    // hot summer afternoon: flat out in the shade
    fog:   { add: { fogsniff: 4.5 }, calm: 0.4 },              // wanders slowly, sniffing
    cloudy: { add: {}, calm: 1 },
  },
  warm: { yard: { morning: 0.9, day: 0.6, dusk: 1.4, evening: 1.4, night: 1.4 }, room: 1.6, time: [14, 26] },   // lying by the fire in winter (js/warmth.js): how often, how long
  wxTime: { shelter: [10, 20], wet: [2.5, 4], shakeOff: 1.3, sunnap: [10, 18], sunbelly: 4.5, chase: [2.4, 3.4], snap: 2.6, flat: [14, 24] },
  slowSpeed: 24,                       // walking in the fog
  chaseSpeed: 108,                     // after a blown leaf
  noseSnow: 9,                         // seconds the snow stays on his nose
  giftSniff: 1.2,
  snowmanSniff: 0.8,
  bubbleCatch: 0.6,                    // chance a jump at a bubble actually gets it
  sprinklerTime: 25,                   // seconds the sprinkler runs after you turn it on
  sprinkPlay: [7, 11],                 // seconds of jumping about in the spray before he runs out to shake                   // the snowman you built: he goes to sniff it now and then
  // the neighbour's cat comes by while he's home: they say hello (nose boop / he play-bows, she pats his nose / sit side by side)
  catPlay: { boop: 3, bow: 2, side: 2 }, catPlayChance: 0.8,                      // a visitor's gift lying in the yard: he goes over to sniff it (stage 4)
  // in his room (house plan stage 6): what he picks when he's free indoors, and how long things last
  //   window: up on his hind legs, paws on the sill, watching the weather · rug: a roll on the rug · bed: a lie-down / nap on his bed or a cushion
  //   catnap: a nap beside the cat in her bed (when she's in) · catsniff: a sniff at her empty bed (when she's out)
  room: { pick: { ask: 0.8, fav: 1.0, chat: 0.9, walk: 3, sniff: 2.4, sit: 1.6, bed: 1.6, window: 1.5, rug: 1.3, sigh: 0.5, catnap: 1.4, catsniff: 0.5, yawn: 0.5, stretch: 0.3, strut: 0.4 }, sill: [5, 9], roll: 3.6, peekLook: 0.6 },
  // dress-up step 2: new clothes take some getting used to (he freezes until you play with him, or for about 10 minutes);
  // a yawn now and then (more in the evening, three times as often in the hour before bed, and often right after a nap); a stretch
  // when he gets up from a nap; a little catwalk to show off his clothes — out a few steps, a pose, back again (not often)
  seal: { minutes: 10, hold: 6 }, yawnTime: 1.9, stretchTime: 2.6, afterNap: { yawn: 0.4, stretch: 0.4 }, yawnBeforeBed: 3, spinEvery: [240, 420], strut: { dist: 110, speed: 46, pose: 1.4 },
  printEvery: 13,                      // a paw print every this many scene units walked in snow
};

