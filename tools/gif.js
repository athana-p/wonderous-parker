// node tools/gif.js dev/trot.html out.gif [frames=48] [w=720] [h=360]  (page must expose window.frame(f) at 24 fps)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const { execSync } = require('child_process');
(async () => {
  const [pg, out, n = 48, w = 720, h = 360] = process.argv.slice(2);
  const dir = fs.mkdtempSync(path.join(path.dirname(path.resolve(out)), 'f'));
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error(e.message));
  await p.goto('file://' + path.resolve(__dirname, '..', pg)); await p.waitForFunction(() => window.READY);
  for (let f = 0; f < +n; f++) { await p.evaluate(f => window.frame(f), f); await p.locator('canvas').screenshot({ path: `${dir}/${String(f).padStart(3, '0')}.png` }); }
  await b.close();
  execSync(`ffmpeg -y -loglevel error -framerate 24 -i ${dir}/%03d.png -vf "split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer" ${out}`);
  fs.rmSync(dir, { recursive: true });
})();
