// Schema validator for batch-b164.json
const fs = require('fs');
const path = require('path');

const schema = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const batch = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b164.json', 'utf8'));

const fields = schema.fields;
const featureKeys = new Set(schema.features.map(f => f.key));
const problems = [];

function typeCheck(val, type, rec, key) {
  const where = `[${rec.name || '?'}] ${key}`;
  switch (type) {
    case 'string':
    case 'text':
      if (val !== null && typeof val !== 'string') problems.push(`${where}: ожидался string, получен ${typeof val} (${JSON.stringify(val)})`);
      break;
    case 'number':
      if (val !== null && typeof val !== 'number') problems.push(`${where}: ожидался number, получен ${typeof val} (${JSON.stringify(val)})`);
      break;
    case 'boolean':
      if (typeof val !== 'boolean') problems.push(`${where}: ожидался boolean, получен ${typeof val}`);
      break;
    case 'enum':
      if (val !== null && !rec.__fieldAllowed[key].includes(val)) problems.push(`${where}: значение "${val}" вне allowedValues`);
      break;
    case 'string[]':
      if (val === null) break;
      if (!Array.isArray(val)) { problems.push(`${where}: ожидался массив строк`); break; }
      if (val.length === 0) problems.push(`${where}: ПУСТОЙ массив`);
      val.forEach(v => {
        if (typeof v !== 'string') problems.push(`${where}: элемент не строка: ${JSON.stringify(v)}`);
        if (rec.__fieldAllowed[key] && !rec.__fieldAllowed[key].includes(v)) problems.push(`${where}: элемент "${v}" вне allowedValues`);
      });
      break;
  }
}

batch.forEach((rec, i) => {
  const name = rec.name || `#${i}`;
  // field presence
  const recKeys = Object.keys(rec);
  const schemaKeys = fields.map(f => f.key);
  schemaKeys.forEach(k => {
    if (!(k in rec)) problems.push(`[${name}] отсутствует поле ${k}`);
  });
  recKeys.forEach(k => {
    if (!schemaKeys.includes(k)) problems.push(`[${name}] лишнее поле ${k}`);
  });
  // allowed values map
  rec.__fieldAllowed = {};
  fields.forEach(f => { if (f.allowedValues) rec.__fieldAllowed[f.key] = f.allowedValues; });

  fields.forEach(f => {
    if (!(f.key in rec)) return;
    typeCheck(rec[f.key], f.type, rec, f.key);
  });

  // slug format
  if (rec.slug && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(rec.slug)) problems.push(`[${name}] slug "${rec.slug}" не соответствует a-z0-9 и дефисам`);
  // features subset
  if (Array.isArray(rec.features)) rec.features.forEach(f => { if (!featureKeys.has(f)) problems.push(`[${name}] feature "${f}" вне списка схемы`); });
  // openSource consistency
  if (rec.openSource === true && !rec.license && !rec.sourceUrl) problems.push(`[${name}] openSource=true, но нет ни license, ни sourceUrl`);
  if (rec.openSource === false && (rec.license !== null || rec.sourceUrl !== null)) problems.push(`[${name}] openSource=false, но license/sourceUrl не null`);
  // ratings ranges
  ['appStoreRating', 'googlePlayRating'].forEach(k => {
    if (typeof rec[k] === 'number' && (rec[k] < 1 || rec[k] > 5)) problems.push(`[${name}] ${k}=${rec[k]} вне диапазона 1-5`);
  });
  // currency in priceDetails for non-free
  if (rec.priceDetails && rec.pricingModel !== 'free' && rec.priceDetails !== null) {
    if (!/[$€₽₹₴]|AUD|USD|EUR|CAD|INR|руб|₣|£|лари|дин|R\$|MX\$|C\$/.test(rec.priceDetails)) problems.push(`[${name}] priceDetails без валюты: "${rec.priceDetails}"`);
  }
  // years sanity
  ['yearCreated', 'yearLatestRelease'].forEach(k => {
    if (typeof rec[k] === 'number' && (rec[k] < 1990 || rec[k] > 2026)) problems.push(`[${name}] ${k}=${rec[k]} вне правдоподобного диапазона`);
  });
  delete rec.__fieldAllowed;
});

console.log(`Записей: ${batch.length}`);
const slugs = batch.map(r => r.slug);
const dup = slugs.filter((s, i) => slugs.indexOf(s) !== i);
if (dup.length) problems.push(`Дубликаты slug: ${dup.join(', ')}`);
if (problems.length) {
  console.log('ПРОБЛЕМЫ:');
  problems.forEach(p => console.log(' - ' + p));
} else {
  console.log('Проблем не найдено.');
}
