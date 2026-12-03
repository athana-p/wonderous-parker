// every note in js/notes.js must match the md character for character
const fs = require('fs');
const md = fs.readFileSync(process.argv[2], 'utf8');
const rows = md.split('\n').filter(l => /^\| \d\d \|/.test(l)).map(l => l.split('|').slice(1, -1).map(c => c.trim()));
eval(fs.readFileSync(process.argv[3], 'utf8') + '; global.NOTES = NOTES;');
let bad = 0;
for (const [n, cat, unlock, zh, en] of rows) { const x = NOTES.find(o => o.id === +n); if (!x || x.zh !== zh || x.en !== en || x.cat !== cat || x.unlock !== unlock) { bad++; console.log('MISMATCH', n); } }
console.log(NOTES.length === rows.length && !bad ? `✓ all ${rows.length} notes identical to the source` : `✗ ${bad} mismatches, ${NOTES.length} notes vs ${rows.length} rows`);
