// Screenshot a dev page: node tools/shot.js <page relative to project> <out.png> [width] [height] [dsf]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [pg, out, w = 1600, h = 1200, dsf = 1] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dsf });
  page.on('pageerror', e => { console.error('[pageerror]', e.message); process.exitCode = 1; });
  page.on('console', m => console.log('[page]', m.text()));
  await page.goto('file://' + path.resolve(__dirname, '..', pg));
  await page.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
})();
