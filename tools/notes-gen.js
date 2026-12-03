// read the notes table from the md exactly as written, write js/notes.js
const fs = require('fs');
const md = fs.readFileSync(process.argv[2], 'utf8'), out = process.argv[3];
const rows = md.split('\n').filter(l => /^\| \d\d \|/.test(l)).map(l => l.split('|').slice(1, -1).map(c => c.trim()));
if (rows.length !== 60) throw new Error('expected 60 rows, got ' + rows.length);
// unlock conditions, by note number (from the "Unlock" column)
const NEED = { 31: { friends: ['cat', 'kinako'] }, 32: { place: 'fuji' }, 33: { friends: ['fennec'] }, 34: { place: 'chiangmai' }, 35: { place: 'pai' }, 36: { place: 'krabi' }, 37: { place: 'floatingmarket' },
  38: { friends: ['peafowl'] }, 39: { place: 'fushimi' }, 40: { place: 'guilin' }, 41: { place: 'swiss' }, 42: { place: 'furano' }, 43: { place: 'tekapo' }, 44: { place: 'istanbul' }, 45: { friends: ['kinako'] } };
const lines = rows.map(([n, cat, unlock, zh, en]) => {
  const id = +n, need = NEED[id] || null;
  if ((unlock === '—') !== !need) throw new Error('unlock mismatch on ' + n + ': ' + unlock);
  return `  { id: ${id}, cat: ${JSON.stringify(cat)}, need: ${JSON.stringify(need)}, unlock: ${JSON.stringify(unlock)},\n    zh: ${JSON.stringify(zh)},\n    en: ${JSON.stringify(en)} },`;
});
fs.writeFileSync(out, `// ================= DATA: "Parker Sees the World" — the little notes he leaves for you =================
// The texts are final (zh + en) and used exactly as written: never reword them here.
// To add notes later, append entries with new ids; ids must never change or be reused (saves remember them).
//   cat   smell = seeing the world with his nose · humans = a dog's view of people · travel = seen on his trips · wisdom = a dog's wisdom
//   need  null = can appear from the start; { place } = once he has been there; { friends: [...] } = once he has met them all
//   unlock  the condition as written in the source table (for reference only)
const NOTES = [
${lines.join('\n')}
];
const NOTE = Object.fromEntries(NOTES.map(n => [n.id, n]));
`);
console.log('wrote', rows.length, 'notes;', Object.keys(NEED).length, 'with conditions');
