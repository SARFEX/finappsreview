import fs from 'node:fs';

const crit = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const batch = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b123.json', 'utf8'));

const fieldMap = new Map(crit.fields.map(f => [f.key, f]));
const featureKeys = new Set(crit.features.map(f => f.key));
const problems = [];
const slugs = new Map();

const CUR = /[₽$€£¥₩₫₱]|IDR|PHP|SGD|USD|SG\$|S\$|RUB|EUR|VND|MYR|THB|AUD|HKD|USD|MXN|BRL|UAH|KZT/i;

function isNum(v) { return typeof v === 'number' && Number.isFinite(v); }

batch.forEach((rec, i) => {
  const id = rec.name || `#${i}`;
  // required fields present and not null
  for (const f of crit.fields) {
    const v = rec[f.key];
    if (f.required && (v === undefined || v === null || v === '')) {
      problems.push(`${id}: required field "${f.key}" missing/null`);
    }
    if (v === undefined) {
      problems.push(`${id}: field "${f.key}" absent (schema has key)`);
      continue;
    }
    // convention: null = "нет надёжных данных" — allowed for any non-required field
    if (v === null && !f.required) continue;
    switch (f.type) {
      case 'string':
      case 'text':
        if (typeof v !== 'string') problems.push(`${id}: "${f.key}" type expected ${f.type}, got ${typeof v}`);
        break;
      case 'number':
        if (!isNum(v)) problems.push(`${id}: "${f.key}" type expected number, got ${typeof v} (${JSON.stringify(v)})`);
        break;
      case 'boolean':
        if (typeof v !== 'boolean') problems.push(`${id}: "${f.key}" type expected boolean, got ${typeof v}`);
        break;
      case 'enum':
        if (typeof v !== 'string' || !f.allowedValues.includes(v)) {
          problems.push(`${id}: "${f.key}" value ${JSON.stringify(v)} not in allowedValues`);
        }
        break;
      case 'string[]':
        if (!Array.isArray(v) || !v.every(x => typeof x === 'string')) {
          problems.push(`${id}: "${f.key}" expected string[]`);
        } else if (v.length === 0 && f.required) {
          problems.push(`${id}: "${f.key}" empty array (required)`);
        }
        break;
    }
    if (f.allowedValues && Array.isArray(v)) {
      for (const item of v) if (!f.allowedValues.includes(item)) problems.push(`${id}: "${f.key}" item ${JSON.stringify(item)} not in allowedValues`);
    }
  }
  // extra keys not in schema
  for (const k of Object.keys(rec)) if (!fieldMap.has(k)) problems.push(`${id}: unknown extra key "${k}"`);

  // slug format & uniqueness
  if (typeof rec.slug === 'string') {
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(rec.slug)) problems.push(`${id}: slug "${rec.slug}" violates a-z0-9-hyphen`);
    if (slugs.has(rec.slug)) problems.push(`${id}: duplicate slug "${rec.slug}" with ${slugs.get(rec.slug)}`);
    slugs.set(rec.slug, id);
  }
  // openSource consistency
  if (rec.openSource === true && (!rec.license || !rec.sourceUrl)) {
    problems.push(`${id}: openSource=true but license/sourceUrl missing`);
  }
  if (rec.openSource === false && (rec.license != null || rec.sourceUrl != null)) {
    problems.push(`${id}: openSource=false but license/sourceUrl not null`);
  }
  // priceDetails currency heuristic: digits present, no currency token, and not percent-only
  if (typeof rec.priceDetails === 'string' && /\d/.test(rec.priceDetails)) {
    const percentOnly = !/\d\s*(₽|\$|€|IDR|PHP|SGD|USD|VND|MYR|S\$|₫|₱)/i.test(rec.priceDetails) && /%/.test(rec.priceDetails);
    const hasCur = CUR.test(rec.priceDetails);
    if (!hasCur && !percentOnly) problems.push(`${id}: priceDetails has digits but no currency token -> ${rec.priceDetails.slice(0, 60)}`);
  }
  // features subset
  if (Array.isArray(rec.features)) for (const f of rec.features) if (!featureKeys.has(f)) problems.push(`${id}: feature "${f}" not in schema features`);
  // appStoreRating / googlePlayRating range
  for (const k of ['appStoreRating', 'googlePlayRating']) {
    if (isNum(rec[k]) && !(rec[k] >= 1 && rec[k] <= 5)) problems.push(`${id}: ${k}=${rec[k]} out of 1..5`);
  }
  // year sanity
  for (const k of ['yearCreated', 'yearLatestRelease']) {
    if (isNum(rec[k]) && !(rec[k] >= 1990 && rec[k] <= 2026)) problems.push(`${id}: ${k}=${rec[k]} implausible`);
  }
  // russian descriptions heuristic
  for (const k of ['descriptionShort', 'descriptionLong']) {
    if (typeof rec[k] === 'string' && !/[а-яё]/i.test(rec[k])) problems.push(`${id}: ${k} has no Cyrillic (not Russian?)`);
  }
  // known marketing copy markers
  for (const k of ['descriptionShort', 'descriptionLong']) {
    if (typeof rec[k] === 'string' && /(best|№1|#1|leading|терминалы оплаты|самый лучший)/i.test(rec[k])) problems.push(`${id}: ${k} may contain marketing superlative -> check`);
  }
});

console.log(`records: ${batch.length}`);
console.log(problems.length ? problems.map(p => '  - ' + p).join('\n') : 'no mechanical problems found');
