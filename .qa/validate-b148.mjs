// QA validator for batch-b148.json against schema/criteria.json
import { readFileSync } from 'node:fs';

const schema = JSON.parse(readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const batch = JSON.parse(readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b148.json', 'utf8'));

const fields = schema.fields;
const featureKeys = new Set(schema.features.map(f => f.key));

const problems = [];
const seenSlugs = new Map();

function checkVal(rec, f, v, idx) {
  const id = rec.slug || rec.name || `#${idx}`;
  const loc = `${id}.${f.key}`;
  // required check
  if (f.required && (v === undefined)) {
    problems.push(`${loc}: MISSING (required)`);
    return;
  }
  if (v === undefined) return; // optional absent -> ok (we treat undefined as null-equivalent? no, flag type if null mismatched)
  if (v === null) return; // null allowed for optional; for required also flag below
  if (f.required && v === null) problems.push(`${loc}: required field is null`);

  switch (f.type) {
    case 'string':
    case 'text':
      if (typeof v !== 'string') problems.push(`${loc}: expected string, got ${typeof v} (${JSON.stringify(v)})`);
      break;
    case 'number': {
      if (typeof v !== 'number' || Number.isNaN(v)) problems.push(`${loc}: expected number, got ${JSON.stringify(v)}`);
      break;
    }
    case 'boolean':
      if (typeof v !== 'boolean') problems.push(`${loc}: expected boolean, got ${JSON.stringify(v)}`);
      break;
    case 'enum':
      if (!f.allowedValues.includes(v)) problems.push(`${loc}: value ${JSON.stringify(v)} not in allowedValues`);
      break;
    case 'string[]': {
      if (!Array.isArray(v)) { problems.push(`${loc}: expected string[], got ${typeof v}`); break; }
      if (v.length === 0 && f.key === 'platforms') problems.push(`${loc}: EMPTY platforms array`);
      v.forEach((el, i) => {
        if (typeof el !== 'string') problems.push(`${loc}[${i}]: not a string: ${JSON.stringify(el)}`);
        else if (f.allowedValues && !f.allowedValues.includes(el)) problems.push(`${loc}[${i}]: ${JSON.stringify(el)} not in allowedValues`);
      });
      break;
    }
  }
  // feature keys membership
  if (f.key === 'features' && Array.isArray(v)) {
    v.forEach((el, i) => { if (!featureKeys.has(el)) problems.push(`${id}.features[${i}]: "${el}" NOT in schema feature list`); });
  }
}

batch.forEach((rec, idx) => {
  // extra keys not in schema
  for (const k of Object.keys(rec)) {
    if (!fields.find(f => f.key === k)) problems.push(`${rec.slug || idx}: UNKNOWN FIELD "${k}"`);
  }
  for (const f of fields) checkVal(rec, f, rec[f.key], idx);
  // slug format
  if (typeof rec.slug === 'string' && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(rec.slug)) {
    problems.push(`${rec.slug}: slug format invalid (must be a-z, 0-9, hyphens)`);
  }
  // slug uniqueness
  if (seenSlugs.has(rec.slug)) problems.push(`${rec.slug}: DUPLICATE slug (also in ${seenSlugs.get(rec.slug)})`);
  else seenSlugs.set(rec.slug, idx);
  // logical contradictions
  if (rec.openSource === true && !rec.license) problems.push(`${rec.slug}: openSource=true without license`);
  if (rec.openSource === true && !rec.sourceUrl) problems.push(`${rec.slug}: openSource=true without sourceUrl`);
  if (rec.openSource === false && (rec.license != null || rec.sourceUrl != null)) problems.push(`${rec.slug}: openSource=false but license/sourceUrl filled`);
  if (rec.priceDetails && !/[$£€₽]|руб|беспл|Free|free|запрос|quote|contact/i.test(rec.priceDetails)) {
    problems.push(`${rec.slug}: priceDetails without currency marker: ${rec.priceDetails}`);
  }
});

console.log(`Batch: ${batch.length} records`);
console.log(batch.map(r => `- ${r.slug}`).join('\n'));
console.log('\n--- PROBLEMS ---');
console.log(problems.length ? problems.join('\n') : 'none');
