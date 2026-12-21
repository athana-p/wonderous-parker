// ================= FESTIVALS: real dates, fixed in this table =================
// Window: from 3 days before a festival's first day to 7 days after its last day (birthdays: from the day itself). Inside it, Parker gives you
// that festival's card once per year — by mail if he's travelling, in person (a card in his mouth) if he's home.
const FEST_WINDOW = { before: 3, after: 7 };
const FESTIVALS = [
  // Loy Krathong: full moon of the 12th Thai lunar month. 2026 from the owner; 2027–2029 = the astronomical full moon
  // in Thai time (same rule gives the known 2025-11-05 and 2026-11-24) — NOT yet checked against an official source.
  { id: 'loykrathong', dates: { 2026: ['2026-11-24', '2026-11-25'], 2027: ['2027-11-14'], 2028: ['2028-11-02'], 2029: ['2029-11-21'] } },
  // Dongzhi: the day the sun reaches 270° (China time), worked out from the sun's position
  { id: 'dongzhi', dates: { 2026: ['2026-12-22'], 2027: ['2027-12-22'], 2028: ['2028-12-21'], 2029: ['2029-12-21'], 2030: ['2030-12-22'] } },
  { id: 'christmas', every: ['12-25'] },
  { id: 'newyear', every: ['01-01'] },
  { id: 'cny', dates: { 2027: ['2027-02-06'], 2028: ['2028-01-26'], 2029: ['2029-02-13'], 2030: ['2030-02-03'] } },
  // around the world, round 3 (2026-12-21). Holi = the day after the Phalguna full moon's evening, Diwali = the Kartika new moon's evening (India time), checked against the moon
  { id: 'valentine', every: ['02-14'] },
  // the Chinese year, round 2 (2026-12-21). Lunar dates converted with the lunardate tables; Qingming like Dongzhi, from the sun (15°)
  { id: 'yuanxiao', dates: { 2027: ['2027-02-20'], 2028: ['2028-02-09'], 2029: ['2029-02-27'], 2030: ['2030-02-17'] } },
  { id: 'holi', dates: { 2027: ['2027-03-22'], 2028: ['2028-03-11'], 2029: ['2029-03-01'], 2030: ['2030-03-20'] } },
  { id: 'easter', dates: { 2027: ['2027-03-28'], 2028: ['2028-04-16'], 2029: ['2029-04-01'], 2030: ['2030-04-21'] } },
  { id: 'aprilfools', every: ['04-01'] },
  { id: 'qingming', dates: { 2027: ['2027-04-05'], 2028: ['2028-04-04'], 2029: ['2029-04-04'], 2030: ['2030-04-05'] } },
  { id: 'songkran', every: ['04-13', '04-15'] },
  { id: 'children', every: ['06-01'] },
  { id: 'duanwu', dates: { 2027: ['2027-06-09'], 2028: ['2028-05-28'], 2029: ['2029-06-16'], 2030: ['2030-06-05'] } },
  { id: 'qixi', dates: { 2027: ['2027-08-08'], 2028: ['2028-08-26'], 2029: ['2029-08-16'], 2030: ['2030-08-05'] } },
  { id: 'zhongqiu', dates: { 2027: ['2027-09-15'], 2028: ['2028-10-03'], 2029: ['2029-09-22'], 2030: ['2030-09-12'] } },
  { id: 'chongyang', dates: { 2027: ['2027-10-08'], 2028: ['2028-10-26'], 2029: ['2029-10-16'], 2030: ['2030-10-05'] } },
  { id: 'halloween', every: ['10-31'] },
  { id: 'diwali', dates: { 2027: ['2027-10-29'], 2028: ['2028-10-17'], 2029: ['2029-11-05'], 2030: ['2030-10-26'] } },
  { id: 'thanks', dates: { 2027: ['2027-11-25'], 2028: ['2028-11-23'], 2029: ['2029-11-22'], 2030: ['2030-11-28'] } },
  // family birthdays: the card comes on the day itself (not before), any time in the week after.
  // (in the album every special day shows only a "?" until its first card has come)
  { id: 'bday-parker', every: ['11-13'], window: { before: 0, after: 7 }},
  { id: 'bday-sister', every: ['05-02'], window: { before: 0, after: 7 }},
  { id: 'bday-mom', every: ['01-25'], window: { before: 0, after: 7 }},
];
const festCard = id => 'fest-' + id;
function festDays(f, year) { return f.dates ? f.dates[year] || null : f.every.map(md => `${year}-${md}`); }
function dayStart(s) { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d).getTime(); }
// every festival whose window contains `now` (Christmas and New Year overlap), as { id, year }
function activeFestivals(now) {
  const y = new Date(now).getFullYear(), out = [];
  for (const f of FESTIVALS) for (const yr of [y - 1, y, y + 1]) {
    const ds = festDays(f, yr); if (!ds) continue;
    const w = f.window || FEST_WINDOW, a = dayStart(ds[0]) - w.before * 864e5, b = dayStart(ds[ds.length - 1]) + (w.after + 1) * 864e5;
    if (now >= a && now < b) out.push({ id: f.id, year: yr });
  }
  return out;
}
// ---- the days he stays home, whatever is in his bag (the user's wish, 2026-12-06): the three birthdays, Christmas Day
// and Chinese New Year's Eve. Packed food just waits in the bag: he sets off the next morning. On such a day he says so,
// sweetly (rolling over, "don't wanna go out today~"); a trip that would still be going on that day is cut short so he
// is home by 7 that morning.
const STAY_FESTS = ['bday-parker', 'bday-sister', 'bday-mom', 'christmas'];
const dateKey = t => { const d = new Date(t); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
function stayDayAt(t) {
  const k = dateKey(t), y = new Date(t).getFullYear();
  for (const id of STAY_FESTS) { const ds = festDays(FESTIVALS.find(f => f.id === id), y); if (ds && ds.includes(k)) return id; }
  for (const yr of [y, y + 1]) { const ds = festDays(FESTIVALS.find(f => f.id === 'cny'), yr); if (ds && dateKey(dayStart(ds[0]) - 12 * 3600000) === k) return 'cnyeve'; }   // (the day before the first day)
  return null;
}
// a time not on a stay day: the morning (06:00–08:00) after the stay day(s) it falls on
function notOnStayDay(t) {
  if (!stayDayAt(t)) return t;
  const d = new Date(t); d.setHours(12, 0, 0, 0); while (stayDayAt(d.getTime())) d.setDate(d.getDate() + 1);
  d.setHours(6, 0, 0, 0); return d.getTime() + Math.random() * 2 * 3600000;
}
// the start of the first stay day after `a` and before `b` (null if none)
function stayDayBetween(a, b) {
  const d = new Date(a); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + 1);
  for (; d.getTime() < b; d.setDate(d.getDate() + 1)) if (stayDayAt(d.getTime() + 12 * 3600000)) return d.getTime();
  return null;
}
// the first day of a festival in a given year (debug: jump there)
function festFirstDay(id, year) { const ds = festDays(FESTIVALS.find(f => f.id === id), year); return ds ? dayStart(ds[0]) : null; }
