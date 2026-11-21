// QC validation of batch-b043.json against schema/criteria.json
const fs = require('fs');
const path = require('path');

const schema = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const batch = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b043.json', 'utf8'));

const fields = schema.fields;
const featureKeys = new Set(schema.features.map(f => f.key));
const problems = [];

function isStr(v) { return typeof v === 'string'; }
function isNum(v) { return typeof v === 'number' && Number.isFinite(v); }
function isStrArr(v) { return Array.isArray(v) && v.every(isStr); }

batch.forEach((rec, i) => {
  const id = rec.name || `#${i}`;
  // 1. all schema fields present as keys
  for (const f of fields) {
    if (!(f.key in rec)) {
      problems.push(`${id}: отсутствует поле '${f.key}' (required=${f.required})`);
    }
  }
  // no unknown extra keys
  const schemaKeys = new Set(fields.map(f => f.key));
  for (const k of Object.keys(rec)) {
    if (!schemaKeys.has(k)) problems.push(`${id}: лишнее поле '${k}'`);
  }
  for (const f of fields) {
    const v = rec[f.key];
    if (v === null || v === undefined) {
      if (f.required && (v === undefined || v === null)) {
        problems.push(`${id}: required-поле '${f.key}' = ${v === undefined ? 'undefined' : 'null'}`);
      }
      continue;
    }
    switch (f.type) {
      case 'string': if (!isStr(v)) problems.push(`${id}: '${f.key}' должен быть string, получен ${typeof v}`); break;
      case 'text': if (!isStr(v)) problems.push(`${id}: '${f.key}' должен быть text(string), получен ${typeof v}`); break;
      case 'number': if (!isNum(v)) problems.push(`${id}: '${f.key}' должен быть number, получен ${typeof v}`); break;
      case 'boolean': if (typeof v !== 'boolean') problems.push(`${id}: '${f.key}' должен быть boolean, получен ${typeof v}`); break;
      case 'enum': if (!f.allowedValues.includes(v)) problems.push(`${id}: '${f.key}'='${v}' вне allowedValues`); break;
      case 'string[]':
        if (!isStrArr(v)) problems.push(`${id}: '${f.key}' должен быть string[]`);
        else if (f.allowedValues) {
          for (const item of v) if (!f.allowedValues.includes(item)) problems.push(`${id}: '${f.key}' содержит '${item}' вне allowedValues`);
        }
        if (Array.isArray(v) && v.length === 0 && f.key === 'platforms') problems.push(`${id}: platforms пустой`);
        break;
    }
  }
  // 2. features keys must be in schema features
  if (Array.isArray(rec.features)) {
    for (const fkey of rec.features) {
      if (!featureKeys.has(fkey)) problems.push(`${id}: features='${fkey}' нет в списке features схемы`);
    }
  }
  // 3. contradictions
  if (rec.openSource === true && !rec.license) problems.push(`${id}: openSource=true без license`);
  if (rec.openSource === true && !rec.sourceUrl) problems.push(`${id}: openSource=true без sourceUrl`);
  if (rec.openSource === false && (rec.license || rec.sourceUrl)) problems.push(`${id}: openSource=false, но задан license/sourceUrl`);
  if (isStr(rec.priceDetails) && rec.priceDetails.length > 0 && !/(\$|€|£|₽|руб|USD|EUR|GBP|RUB|бесплатн|Free|free|contact|paid|0)/.test(rec.priceDetails)) {
    problems.push(`${id}: priceDetails без явной валюты/цены: "${rec.priceDetails.slice(0, 60)}"`);
  }
  if (rec.license && rec.openSource !== true) problems.push(`${id}: license указана при openSource!=true`);
  // year sanity vs 2026
  if (isNum(rec.yearCreated) && (rec.yearCreated < 1990 || rec.yearCreated > 2026)) problems.push(`${id}: yearCreated=${rec.yearCreated} вне диапазона`);
  if (isNum(rec.yearLatestRelease) && rec.yearLatestRelease > 2026) problems.push(`${id}: yearLatestRelease=${rec.yearLatestRelease} в будущем`);
  if (isNum(rec.appStoreRating) && (rec.appStoreRating < 1 || rec.appStoreRating > 5)) problems.push(`${id}: appStoreRating=${rec.appStoreRating} вне 1-5`);
  if (isNum(rec.googlePlayRating) && (rec.googlePlayRating < 1 || rec.googlePlayRating > 5)) problems.push(`${id}: googlePlayRating=${rec.googlePlayRating} вне 1-5`);
});

// slug uniqueness & format
const seen = new Map();
for (const rec of batch) {
  if (isStr(rec.slug)) {
    if (seen.has(rec.slug)) problems.push(`дубликат slug: ${rec.slug}`);
    seen.set(rec.slug, rec.name);
    if (!/^[a-z0-9-]+$/.test(rec.slug)) problems.push(`${rec.name}: slug '${rec.slug}' не по формату a-z0-9-`);
  }
}

console.log(`Записей в батче: ${batch.length}`);
console.log(problems.length ? problems.join('\n') : 'Проблем не найдено.');
