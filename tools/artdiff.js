// Compare two fingerprint files from tools/artcheck.js:  node tools/artdiff.js before.json after.json
const fs = require('fs');
const A = JSON.parse(fs.readFileSync(process.argv[2])), B = JSON.parse(fs.readFileSync(process.argv[3]));
let bad = 0, total = 0;
const cmp = (name, a, b) => {
  const ka = Object.keys(a || {}), kb = Object.keys(b || {}), miss = ka.filter(k => !(k in (b || {}))), extra = kb.filter(k => !(k in (a || {})));
  let diff = [];
  for (const k of ka) if (k in (b || {})) { total++; if (JSON.stringify(a[k]) !== JSON.stringify(b[k])) diff.push(k); }
  bad += diff.length + miss.length;
  console.log(name.padEnd(10), 'same', ka.length - diff.length - miss.length, '/', ka.length, diff.length ? ' DIFFERENT: ' + diff.slice(0, 12).join(', ') : '', miss.length ? ' MISSING: ' + miss.slice(0, 12).join(', ') : '', extra.length ? ' (new: ' + extra.length + ')' : '');
};
for (const cfg of Object.keys(A.frames)) {
  const a = A.frames[cfg], b = (B.frames || {})[cfg] || []; let first = -1;
  for (let i = 0; i < a.length; i++) { total++; if (a[i] !== b[i]) { if (first < 0) first = i; bad++; } }
  console.log(('frames ' + cfg).padEnd(30), first < 0 ? 'all ' + a.length + ' the same' : 'DIFFERENT from frame ' + (first * 10 + 9) + ' (' + a.filter((h, i) => h !== b[i]).length + ' of ' + a.length + ')');
}
for (const cfg of Object.keys(A.layers)) cmp('layers ' + cfg.slice(0, 12), A.layers[cfg], (B.layers || {})[cfg]);
cmp('sprites', A.sprites, B.sprites); cmp('cards', A.cards, B.cards); cmp('panels', A.panels, B.panels);
for (const k of Object.keys(A.misc)) if (k.startsWith('seen-') || k.startsWith('did-') || k === 'share') { total++; if (JSON.stringify(A.misc[k]) !== JSON.stringify((B.misc || {})[k])) { bad++; console.log(k, 'DIFFERENT'); } }
const errs = Object.values(B.errors || {}).flat();
console.log(bad ? `\n✗ ${bad} of ${total} fingerprints differ` : `\n✓ all ${total} fingerprints identical`, errs.length ? ' page errors: ' + errs.slice(0, 5).join(' | ') : '');
process.exit(bad ? 1 : 0);
