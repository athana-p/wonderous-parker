// Screenshot the game: node tools/play.js "index.html?tod=day" out.png [w=390] [h=844] [dsf=2] [advanceSecs=0] [clearSave=1]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [pg, out, w = 390, h = 844, dsf = 2, adv = 0, clear = 1] = process.argv.slice(2);
  const b = await chromium.launch(), ctx = await b.newContext({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dsf });
  const p = await ctx.newPage(); let err = 0;
  p.on('pageerror', e => { console.error('[pageerror]', e.message); err = 1; }); p.on('console', m => console.log('[page]', m.text()));
  const url = 'file://' + path.resolve(__dirname, '..', pg.split('?')[0]) + (pg.includes('?') ? '?' + pg.split('?')[1] : '');
  await p.goto(url); if (+clear) { await p.evaluate(() => localStorage.clear()); await p.reload(); }
  await p.waitForFunction(() => window.READY === true, null, { timeout: 30000 });
  await p.waitForTimeout(2500);
  if (+adv) await p.evaluate(s => window.__advance(s), +adv);
  await p.screenshot({ path: out }); await b.close(); process.exitCode = err;
})();
