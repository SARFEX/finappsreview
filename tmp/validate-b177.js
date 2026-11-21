const fs = require('fs');

const schema = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const batch = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b177.json', 'utf8'));

const featureKeys = new Set(schema.features.map(f => f.key));
const problems = [];
let slugSeen = new Set();

function typeCheck(val, type) {
  switch (type) {
    case 'string': case 'text': return typeof val === 'string';
    case 'number': return typeof val === 'number' && !Number.isNaN(val);
    case 'boolean': return typeof val === 'boolean';
    case 'enum': return typeof val === 'string';
    case 'string[]': return Array.isArray(val) && val.every(v => typeof v === 'string');
    default: return false;
  }
}

batch.forEach((rec, i) => {
  const id = rec.name || ('#' + i);
  for (const f of schema.fields) {
    const v = rec[f.key];
    if (v === undefined) { problems.push(`${id}: MISSING field "${f.key}"`); continue; }
    if (v === null) {
      if (f.required) problems.push(`${id}: required "${f.key}" is null`);
      continue;
    }
    if (!typeCheck(v, f.type)) { problems.push(`${id}: "${f.key}" wrong type (expect ${f.type}, got ${typeof v})`); continue; }
    if (f.allowedValues && f.type !== 'string[]' && !f.allowedValues.includes(v)) problems.push(`${id}: "${f.key}"="${v}" not in allowedValues`);
    if (f.type === 'string[]') {
      const empty = v.length === 0;
      if (f.key === 'platforms' && empty) problems.push(`${id}: platforms is EMPTY`);
      for (const el of v) {
        if (f.key === 'features' && !featureKeys.has(el)) problems.push(`${id}: features key "${el}" not in schema features`);
        if (f.key === 'platforms' && !schema.fields.find(x => x.key === 'platforms').allowedValues.includes(el)) problems.push(`${id}: platform "${el}" not allowed`);
        if (f.key === 'supportChannels' && !schema.fields.find(x => x.key === 'supportChannels').allowedValues.includes(el)) problems.push(`${id}: supportChannel "${el}" not allowed`);
        if (f.key === 'audience') {
          const allowedAud = ['физлица','фрилансеры','малый бизнес','средний бизнес','крупный бизнес','инвесторы','бухгалтеры','студенты','пары и семьи'];
          if (!allowedAud.includes(el)) problems.push(`${id}: audience "${el}" outside recommended set`);
        }
      }
    }
  }
  // slug rules
  if (rec.slug && !/^[a-z0-9-]+$/.test(rec.slug)) problems.push(`${id}: slug "${rec.slug}" bad format`);
  if (rec.slug) {
    if (slugSeen.has(rec.slug)) problems.push(`${id}: slug "${rec.slug}" DUPLICATE`);
    slugSeen.add(rec.slug);
  }
  // openSource consistency
  if (rec.openSource === true && !rec.license) problems.push(`${id}: openSource=true without license`);
  if (rec.openSource === true && !rec.sourceUrl) problems.push(`${id}: openSource=true without sourceUrl`);
  if (rec.openSource === false && (rec.license !== null || rec.sourceUrl !== null)) problems.push(`${id}: closed product has license/sourceUrl not null`);
  // status=active for old products (approx heuristic: discontinued ~2 years no release)
  if (rec.status === 'active' && typeof rec.yearLatestRelease === 'number' && rec.yearLatestRelease <= 2024) {
    problems.push(`${id}: status=active but last release ${rec.yearLatestRelease} (>=2y ago)`);
  }
  // priceDetails currency heuristic
  if (typeof rec.priceDetails === 'string' && /\d/.test(rec.priceDetails) && !/[£₹$¥€₺]|USD|AUD|GBP|INR|JPY|TRY|руб|₽|%/.test(rec.priceDetails)) {
    problems.push(`${id}: priceDetails has digits but no currency symbol`);
  }
  // appStoreRating range
  for (const k of ['appStoreRating', 'googlePlayRating']) {
    if (typeof rec[k] === 'number' && (rec[k] < 1 || rec[k] > 5)) problems.push(`${id}: ${k}=${rec[k]} out of 1-5`);
  }
  // audience limit 1-4
  if (Array.isArray(rec.audience) && (rec.audience.length < 1 || rec.audience.length > 4)) problems.push(`${id}: audience size ${rec.audience.length} outside 1-4`);
  // languages non-latin check (informational)
});

console.log('records:', batch.length);
console.log('problems:', problems.length);
problems.forEach(p => console.log(' -', p));
