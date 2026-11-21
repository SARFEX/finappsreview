// Controller check for batch-b151 against schema/criteria.json
const fs = require('fs');
const path = require('path');

const criteria = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'schema', 'criteria.json'), 'utf8'));
const batch = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'apps', 'batch-b151.json'), 'utf8'));

const fieldByKey = Object.fromEntries(criteria.fields.map(f => [f.key, f]));
const featureKeys = new Set(criteria.features.map(f => f.key));
const supportChannelKeys = new Set(fieldByKey.supportChannels.allowedValues);

const REQUIRED = criteria.fields.filter(f => f.required).map(f => f.key);
const STRING_FIELDS = criteria.fields.filter(f => f.type === 'string').map(f => f.key);
const TEXT_FIELDS = criteria.fields.filter(f => f.type === 'text').map(f => f.key);
const NUMBER_FIELDS = criteria.fields.filter(f => f.type === 'number').map(f => f.key);
const BOOL_FIELDS = criteria.fields.filter(f => f.type === 'boolean').map(f => f.key);
const ARRAY_FIELDS = criteria.fields.filter(f => f.type === 'string[]').map(f => f.key);
const ENUM_FIELDS = criteria.fields.filter(f => f.type === 'enum').map(f => f.key);

const problems = [];
const recs = new Map();
const slugs = new Map();

batch.forEach((r, i) => {
  const id = r.slug || r.name || `#${i}`;
  recs.set(id, r);
  const p = (msg) => problems.push(`[${id}] ${msg}`);

  // required fields present & non-null/non-empty
  for (const k of REQUIRED) {
    const v = r[k];
    if (v === undefined) p(`required field '${k}' MISSING`);
    else if (v === null) p(`required field '${k}' is null`);
    else if (typeof v === 'string' && v.trim() === '') p(`required field '${k}' is empty string`);
  }

  // unknown extra keys
  const extra = Object.keys(r).filter(k => !(k in fieldByKey));
  if (extra.length) p(`extra keys not in schema: ${extra.join(', ')}`);

  // type checks
  for (const k of STRING_FIELDS) {
    const v = r[k];
    if (v === undefined) { p(`field '${k}' absent (use null)`); continue; }
    if (v === null) continue;
    if (typeof v !== 'string') p(`field '${k}' must be string|null, got ${typeof v}`);
  }
  for (const k of NUMBER_FIELDS) {
    const v = r[k];
    if (v === undefined) { p(`field '${k}' absent`); continue; }
    if (v === null) continue;
    if (typeof v !== 'number' || !Number.isFinite(v)) p(`field '${k}' must be number|null, got ${JSON.stringify(v)}`);
  }
  for (const k of BOOL_FIELDS) {
    const v = r[k];
    if (v === undefined) { p(`field '${k}' absent`); continue; }
    if (typeof v !== 'boolean') p(`field '${k}' must be boolean, got ${JSON.stringify(v)}`);
  }
  for (const k of ARRAY_FIELDS) {
    const v = r[k];
    if (v === undefined) { p(`field '${k}' absent`); continue; }
    if (v === null) continue;
    if (!Array.isArray(v)) { p(`field '${k}' must be string[]|null, got ${typeof v}`); continue; }
    v.forEach((el, j) => { if (typeof el !== 'string' || el.trim() === '') p(`field '${k}[${j}]' not a non-empty string: ${JSON.stringify(el)}`); });
  }
  for (const k of ENUM_FIELDS) {
    const v = r[k];
    if (v === undefined) { p(`field '${k}' absent`); continue; }
    if (v === null) continue;
    const allowed = fieldByKey[k].allowedValues || [];
    if (allowed.length && !allowed.includes(v)) p(`field '${k}'='${v}' not in allowedValues [${allowed.join(', ')}]`);
  }

  // platform list vs allowedValues
  if (Array.isArray(r.platforms)) {
    const allowed = fieldByKey.platforms.allowedValues;
    r.platforms.forEach(pl => { if (!allowed.includes(pl)) p(`platform '${pl}' not in allowedValues`); });
    if (r.platforms.length === 0) p(`platforms is empty`);
  }

  // features subset
  if (Array.isArray(r.features)) {
    r.features.forEach(f => { if (!featureKeys.has(f)) p(`feature '${f}' not in schema features list`); });
  }
  // support channels subset
  if (Array.isArray(r.supportChannels)) {
    r.supportChannels.forEach(c => { if (!supportChannelKeys.has(c)) p(`supportChannel '${c}' not in allowedValues`); });
  }

  // slug format & uniqueness
  if (typeof r.slug === 'string') {
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(r.slug)) p(`slug '${r.slug}' not lowercase a-z/0-9/hyphen`);
    if (slugs.has(r.slug)) p(`duplicate slug '${r.slug}' (also in ${slugs.get(r.slug)})`);
    slugs.set(r.slug, id);
  }

  // openSource contradictions
  if (r.openSource === true) {
    if (!r.license) p(`openSource=true but license empty/null`);
    if (!r.sourceUrl) p(`openSource=true but sourceUrl empty/null`);
  }
  if (r.openSource === false && (r.license != null || r.sourceUrl != null)) {
    p(`openSource=false but license/sourceUrl filled (schema: null for closed products)`);
  }

  // ratings sanity
  for (const k of ['appStoreRating', 'googlePlayRating']) {
    const v = r[k];
    if (typeof v === 'number' && (v < 1 || v > 5)) p(`${k}=${v} outside 1..5`);
  }
  // years sanity
  const NOW = 2026;
  for (const k of ['yearCreated', 'yearLatestRelease']) {
    const v = r[k];
    if (typeof v === 'number' && (v < 1980 || v > NOW)) p(`${k}=${v} implausible (1980..${NOW})`);
  }
  // price currency heuristic: digits in priceDetails must co-occur with a currency token
  if (typeof r.priceDetails === 'string' && /\d/.test(r.priceDetails)) {
    const cur = /(\$|€|£|₽|₴|zł|Kč|R\$|USD|EUR|GBP|CZK|BRL|PLN|RUB|UAH|руб|₺|CHF|¥|kr\b)/i.test(r.priceDetails);
    const noPrice = /по запрос|contact|не публик/i.test(r.priceDetails);
    if (!cur && !noPrice) p(`priceDetails has digits but no recognizable currency token: "${r.priceDetails}"`);
  }
  // description language sanity: must contain Cyrillic
  for (const k of ['descriptionShort', 'descriptionLong']) {
    if (typeof r[k] === 'string' && !/[а-яё]/i.test(r[k])) p(`${k} has no Cyrillic (must be Russian)`);
  }
  // marketing-copy heuristics
  for (const k of ['descriptionShort', 'descriptionLong']) {
    const s = typeof r[k] === 'string' ? r[k] : '';
    if (/(лучший|самый|№1|#1|leader|ведущ|идеальн|уникальн|непревзойд)/i.test(s)) p(`${k} possibly contains marketing superlatives: check wording`);
  }
});

console.log(`records: ${batch.length}`);
console.log(`problems: ${problems.length}`);
problems.forEach(x => console.log(' - ' + x));
