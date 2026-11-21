// QC validator for batch-b032 against schema/criteria.json
import { readFileSync } from 'node:fs';

const schema = JSON.parse(readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const batch = JSON.parse(readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b032.json', 'utf8'));

const fields = schema.fields;
const featureKeys = new Set(schema.features.map(f => f.key));
const fieldByKey = new Map(fields.map(f => [f.key, f]));

const problems = [];
const warn = (slug, msg) => problems.push(`[${slug}] ${msg}`);

for (const rec of batch) {
  const slug = rec.slug || `#${rec.name}`;

  for (const k of Object.keys(rec)) {
    if (!fieldByKey.has(k)) warn(slug, `unknown key "${k}" not in schema`);
  }
  for (const f of fields) {
    if (f.required && (rec[f.key] === undefined || rec[f.key] === null)) {
      warn(slug, `required field "${f.key}" is missing/null`);
    }
  }
  for (const f of fields) {
    const v = rec[f.key];
    if (v === undefined || v === null) continue;
    switch (f.type) {
      case 'string':
      case 'text':
        if (typeof v !== 'string' || v.trim() === '') warn(slug, `"${f.key}" should be non-empty string, got ${JSON.stringify(v)}`);
        break;
      case 'number':
        if (typeof v !== 'number' || !Number.isFinite(v)) warn(slug, `"${f.key}" should be number, got ${JSON.stringify(v)}`);
        break;
      case 'boolean':
        if (typeof v !== 'boolean') warn(slug, `"${f.key}" should be boolean, got ${JSON.stringify(v)}`);
        break;
      case 'enum':
        if (typeof v !== 'string' || !f.allowedValues.includes(v)) warn(slug, `"${f.key}" value ${JSON.stringify(v)} not in allowedValues`);
        break;
      case 'string[]':
        if (!Array.isArray(v) || v.some(x => typeof x !== 'string' || x.trim() === '')) warn(slug, `"${f.key}" should be string[] of non-empty strings, got ${JSON.stringify(v)}`);
        break;
    }
  }
  for (const key of ['platforms', 'supportChannels']) {
    const f = fieldByKey.get(key);
    const v = rec[key];
    if (Array.isArray(v)) {
      for (const item of v) if (!f.allowedValues.includes(item)) warn(slug, `${key}: "${item}" not in allowedValues`);
    }
  }
  if (Array.isArray(rec.features)) {
    for (const ft of rec.features) if (!featureKeys.has(ft)) warn(slug, `features: "${ft}" is not a known feature key`);
  }
  if (typeof rec.slug === 'string' && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(rec.slug)) warn(slug, `slug "${rec.slug}" not lowercase-latin-hyphen`);
  if (rec.openSource === true) {
    if (!rec.license) warn(slug, 'openSource=true but license missing/null');
    if (!rec.sourceUrl) warn(slug, 'openSource=true but sourceUrl missing/null');
  } else if (rec.openSource === false) {
    if (rec.license != null) warn(slug, `openSource=false but license=${JSON.stringify(rec.license)}`);
    if (rec.sourceUrl != null) warn(slug, `openSource=false but sourceUrl=${JSON.stringify(rec.sourceUrl)}`);
  }
  if (Array.isArray(rec.platforms) && rec.platforms.length === 0) warn(slug, 'platforms is empty array');
  const currencyRe = /\$|€|₽|£|\bUSD\b|\bEUR\b|\bRUB\b|\bGBP\b/;
  if (typeof rec.priceDetails === 'string' && /\d/.test(rec.priceDetails) && !currencyRe.test(rec.priceDetails)) {
    warn(slug, `priceDetails mentions digits without currency: "${rec.priceDetails}"`);
  }
  for (const yk of ['yearCreated', 'yearLatestRelease']) {
    const v = rec[yk];
    if (typeof v === 'number' && (v < 1970 || v > 2026)) warn(slug, `${yk}=${v} out of plausible range`);
  }
  for (const rk of ['appStoreRating', 'googlePlayRating']) {
    const v = rec[rk];
    if (typeof v === 'number' && (v < 1 || v > 5)) warn(slug, `${rk}=${v} outside 1..5`);
  }
  if (rec.status === 'active' && typeof rec.yearLatestRelease === 'number' && rec.yearLatestRelease <= 2023) {
    warn(slug, `status=active but yearLatestRelease=${rec.yearLatestRelease} (older than ~2 years)`);
  }
  const cyrRe = /[\u0400-\u04FF]/;
  const marketingRe = /(лучший в мире|#1|number one|революцион|непревзойдён|непревзойден|лидирующ)/i;
  for (const dk of ['descriptionShort', 'descriptionLong']) {
    const v = rec[dk];
    if (typeof v === 'string') {
      if (!cyrRe.test(v)) warn(slug, `${dk} has no Cyrillic — likely not Russian`);
      if (marketingRe.test(v)) warn(slug, `${dk} contains marketing superlatives`);
    }
  }
  const audSet = ['физлица', 'фрилансеры', 'малый бизнес', 'средний бизнес', 'крупный бизнес', 'инвесторы', 'бухгалтеры', 'студенты', 'пары и семьи'];
  if (Array.isArray(rec.audience)) {
    for (const a of rec.audience) if (!audSet.includes(a)) warn(slug, `audience "${a}" outside recommended set`);
  }
  if (typeof rec.pricingUrl === 'string' && rec.pricingUrl && !/^https?:\/\//.test(rec.pricingUrl)) warn(slug, 'pricingUrl not absolute http(s) URL');
  if (typeof rec.website === 'string' && rec.website && !/^https?:\/\//.test(rec.website)) warn(slug, 'website not absolute http(s) URL');
}

const seen = new Map();
for (const rec of batch) {
  if (seen.has(rec.slug)) warn(rec.slug, `duplicate slug with record ${seen.get(rec.slug)}`);
  seen.set(rec.slug, rec.name);
}

console.log(`Records checked: ${batch.length}`);
if (problems.length === 0) {
  console.log('RESULT: OK — no schema/consistency problems found');
} else {
  console.log(`RESULT: ${problems.length} problem(s):`);
  for (const p of problems) console.log('  - ' + p);
}
