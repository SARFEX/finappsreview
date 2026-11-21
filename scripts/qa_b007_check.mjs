// QA check for batch-b007.json against schema/criteria.json
// Usage: node scripts/qa_b007_check.mjs
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const schema = JSON.parse(readFileSync(join(root, 'schema', 'criteria.json'), 'utf8'));
const batch = JSON.parse(readFileSync(join(root, 'data', 'apps', 'batch-b007.json'), 'utf8'));

const fieldTypes = Object.fromEntries(schema.fields.map(f => [f.key, f]));
const featureKeys = new Set(schema.features.map(f => f.key));
const errors = [];
const warns = [];

function typeCheck(key, v, spec, slug) {
  if (v === null || v === undefined) {
    if (spec.required) errors.push(`${slug}: required field ${key} is null/missing`);
    return;
  }
  if (spec.type === 'string' || spec.type === 'text') {
    if (typeof v !== 'string') errors.push(`${slug}: ${key} expected string, got ${typeof v}`);
  } else if (spec.type === 'number') {
    if (typeof v !== 'number' || Number.isNaN(v)) errors.push(`${slug}: ${key} expected number, got ${typeof v}`);
  } else if (spec.type === 'boolean') {
    if (typeof v !== 'boolean') errors.push(`${slug}: ${key} expected boolean, got ${typeof v}`);
  } else if (spec.type === 'enum') {
    if (spec.allowedValues && !spec.allowedValues.includes(v)) errors.push(`${slug}: ${key}='${v}' not in allowedValues`);
  } else if (spec.type === 'string[]') {
    if (!Array.isArray(v)) { errors.push(`${slug}: ${key} expected string[]`); return; }
    for (const item of v) {
      if (typeof item !== 'string') { errors.push(`${slug}: ${key} has non-string item ${JSON.stringify(item)}`); continue; }
      if (spec.allowedValues && !spec.allowedValues.includes(item)) errors.push(`${slug}: ${key} item '${item}' not in allowedValues`);
    }
  }
}

for (const [i, rec] of batch.entries()) {
  const slug = rec.slug || `#idx${i}`;
  // presence + type checks
  for (const [key, spec] of Object.entries(fieldTypes)) {
    if (!(key in rec)) { if (spec.required) errors.push(`${slug}: missing required field ${key}`); else warns.push(`${slug}: optional field ${key} absent`); continue; }
    typeCheck(key, rec[key], spec, slug);
  }
  // extra keys not in schema
  const known = new Set(Object.keys(fieldTypes));
  for (const k of Object.keys(rec)) if (!known.has(k)) errors.push(`${slug}: unknown key '${k}' not in schema`);
  // slug format
  if (rec.slug && !/^[a-z0-9-]+$/.test(rec.slug)) errors.push(`${slug}: slug violates a-z0-9-`);
  // website url
  if (rec.website && !/^https?:\/\//.test(rec.website)) errors.push(`${slug}: website not a URL`);
  // platforms non-empty
  if (Array.isArray(rec.platforms) && rec.platforms.length === 0) errors.push(`${slug}: platforms is empty array`);
  // features subset
  if (Array.isArray(rec.features)) for (const f of rec.features) if (!featureKeys.has(f)) errors.push(`${slug}: feature '${f}' not in schema features`);
  // openSource consistency
  if (rec.openSource === true && !rec.sourceUrl) errors.push(`${slug}: openSource=true but sourceUrl empty`);
  if (rec.openSource === true && !rec.license) errors.push(`${slug}: openSource=true but license empty`);
  if (rec.openSource === false && (rec.license || rec.sourceUrl)) errors.push(`${slug}: openSource=false but license/sourceUrl set`);
  // price with currency
  if (typeof rec.priceDetails === 'string') {
    const m = rec.priceDetails.match(/\d+([.,]\d+)?/g);
    if (m && !/[$€₽£]|руб|USD|EUR|RUB|₸|₴|долл/i.test(rec.priceDetails)) errors.push(`${slug}: priceDetails has numbers without currency: "${rec.priceDetails}"`);
  }
  // year sanity
  for (const yk of ['yearCreated', 'yearLatestRelease']) {
    if (typeof rec[yk] === 'number' && (rec[yk] < 1990 || rec[yk] > 2026)) errors.push(`${slug}: ${yk}=${rec[yk]} out of plausible range`);
  }
  if (typeof rec.yearCreated === 'number' && typeof rec.yearLatestRelease === 'number' && rec.yearLatestRelease < rec.yearCreated) {
    errors.push(`${slug}: yearLatestRelease < yearCreated`);
  }
}

// slug uniqueness
const seen = new Map();
for (const rec of batch) {
  if (seen.has(rec.slug)) errors.push(`duplicate slug ${rec.slug}`);
  seen.set(rec.slug, true);
}

console.log(`records: ${batch.length}`);
console.log(`ERRORS (${errors.length}):`);
for (const e of errors) console.log('  [E] ' + e);
console.log(`WARNINGS (${warns.length}):`);
const uniqW = [...new Set(warns)];
for (const w of uniqW) console.log('  [W] ' + w);
