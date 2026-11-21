// Structural validation of batch-b090.json against schema/criteria.json
const fs = require('fs');
const path = require('path');

const root = 'D:/Projects/finance-apps-directory';
const schema = JSON.parse(fs.readFileSync(path.join(root, 'schema/criteria.json'), 'utf8'));
const batch = JSON.parse(fs.readFileSync(path.join(root, 'data/apps/batch-b090.json'), 'utf8'));

const enumFields = {};
for (const f of schema.fields) if (f.allowedValues) enumFields[f.key] = f.allowedValues;
const featureKeys = new Set(schema.features.map(f => f.key));
const platformValues = enumFields['platforms'];
const supportValues = enumFields['supportChannels'];

const typeOf = v => {
  if (v === null) return 'null';
  if (Array.isArray(v)) return 'array';
  return typeof v;
};
const expectedType = f => {
  switch (f.type) {
    case 'string': return 'string';
    case 'text': return 'string';
    case 'number': return 'number';
    case 'boolean': return 'boolean';
    case 'enum': return 'string';
    case 'string[]': return 'array';
    default: return '?';
  }
};

const problems = [];
const records = batch;
console.log('records:', records.length);

const slugs = new Set();
const fieldKeys = schema.fields.map(f => f.key);

for (const [i, r] of records.entries()) {
  const tag = `[${i}] ${r.name || '(no name)'}`;
  // missing / extra fields
  for (const k of fieldKeys) if (!(k in r)) problems.push(`${tag}: MISSING field ${k}`);
  for (const k of Object.keys(r)) if (!fieldKeys.includes(k)) problems.push(`${tag}: EXTRA field ${k}`);
  // required fields
  for (const f of schema.fields) {
    if (f.required && (r[f.key] === undefined || r[f.key] === null || r[f.key] === ''))
      problems.push(`${tag}: REQUIRED empty ${f.key} = ${JSON.stringify(r[f.key])}`);
  }
  // types + enums
  for (const f of schema.fields) {
    const v = r[f.key];
    if (v === null || v === undefined) continue;
    const et = expectedType(f);
    let ok = typeOf(v) === et;
    if (ok && et === 'array') ok = v.every(x => typeof x === 'string');
    if (ok && et === 'number') ok = Number.isFinite(v);
    if (!ok) problems.push(`${tag}: TYPE ${f.key} expected ${f.type}, got ${JSON.stringify(v).slice(0, 80)}`);
    if (ok && f.type === 'enum' && enumFields[f.key] && !enumFields[f.key].includes(v))
      problems.push(`${tag}: ENUM ${f.key} value "${v}" not in allowedValues`);
  }
  // slug
  if (r.slug && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(r.slug)) problems.push(`${tag}: SLUG invalid "${r.slug}"`);
  if (r.slug) { if (slugs.has(r.slug)) problems.push(`${tag}: SLUG duplicate "${r.slug}"`); slugs.add(r.slug); }
  // websites
  if (r.website && !/^https:\/\//.test(r.website)) problems.push(`${tag}: WEBSITE not https: ${r.website}`);
  // features subset
  if (Array.isArray(r.features)) for (const f of r.features)
    if (!featureKeys.has(f)) problems.push(`${tag}: FEATURE not in list: "${f}"`);
  // platforms subset
  if (Array.isArray(r.platforms)) {
    if (r.platforms.length === 0) problems.push(`${tag}: PLATFORMS empty`);
    for (const p of r.platforms) if (!platformValues.includes(p)) problems.push(`${tag}: PLATFORM invalid: "${p}"`);
  }
  if (Array.isArray(r.supportChannels)) for (const c of r.supportChannels)
    if (!supportValues.includes(c)) problems.push(`${tag}: SUPPORT channel invalid: "${c}"`);
  // openSource consistency
  if (r.openSource === true && !r.sourceUrl && !r.license)
    problems.push(`${tag}: openSource=true without license and sourceUrl`);
  if (r.openSource === false && (r.license || r.sourceUrl))
    problems.push(`${tag}: openSource=false but license/sourceUrl set (${r.license}, ${r.sourceUrl})`);
  // ratings ranges
  for (const k of ['appStoreRating', 'googlePlayRating']) {
    if (typeof r[k] === 'number' && (r[k] < 1 || r[k] > 5)) problems.push(`${tag}: RATING ${k} out of 1-5: ${r[k]}`);
  }
  // years sanity
  for (const k of ['yearCreated', 'yearLatestRelease']) {
    if (typeof r[k] === 'number' && (r[k] < 1980 || r[k] > 2026)) problems.push(`${tag}: YEAR ${k} suspicious: ${r[k]}`);
  }
  // priceDetails currency heuristic: if it contains digits+price-like patterns but no currency symbol/code
  if (typeof r.priceDetails === 'string') {
    const pd = r.priceDetails;
    const hasPriceDigits = /(^|[^\d])\d+([.,]\d+)?/.test(pd) && /(₹|\$|€|£|₽|USD|EUR|INR|RUB|GBP)/.test(pd) === false;
    const mentionsNoPricing = /не публик|по запрос|contact sales|quote/i.test(pd);
    if (hasPriceDigits && !mentionsNoPricing) problems.push(`${tag}: PRICE no currency and not "not published": "${pd.slice(0, 60)}"`);
  }
  // category unknown flag
  if (r.category === 'unknown') console.log(`NOTE ${tag}: category=unknown`);
  // verificationNotes currently
  if (r.verificationNotes) console.log(`NOTE ${tag}: has existing verificationNotes`);
}

console.log('---PROBLEMS---');
if (problems.length === 0) console.log('none');
else problems.forEach(p => console.log(p));
