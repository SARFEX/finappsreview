// Валидатор батча по schema/criteria.json — контролёр b129
const fs = require('fs');
const path = require('path');

const schema = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'schema', 'criteria.json'), 'utf8'));
const batch = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data', 'apps', 'batch-b129.json'), 'utf8'));

const fieldDefs = Object.fromEntries(schema.fields.map(f => [f.key, f]));
const enumFields = ['category', 'pricingModel', 'status', 'cashflowForecast', 'e2eEncryption', 'deviceSync', 'multiUser', 'bankSync', 'dataExport', 'api', 'userScale', 'dataMonetization', 'dataStorage'];
const featureKeys = new Set(schema.features.map(f => f.key));
const platformKeys = new Set(fieldDefs.platforms.allowedValues);
const supportKeys = new Set(fieldDefs.supportChannels.allowedValues);
const problems = [];

function typeOk(val, type) {
  switch (type) {
    case 'string': return typeof val === 'string';
    case 'text': return typeof val === 'string';
    case 'number': return typeof val === 'number' && isFinite(val);
    case 'boolean': return typeof val === 'boolean';
    case 'enum': return typeof val === 'string';
    case 'string[]': return Array.isArray(val) && val.every(v => typeof v === 'string');
    default: return true;
  }
}

batch.forEach((rec, i) => {
  const id = `${i + 1}:${rec.slug || rec.name || '?'}`;
  // 1. required fields
  schema.fields.filter(f => f.required).forEach(f => {
    const v = rec[f.key];
    if (v === undefined) problems.push(`${id} [${f.key}] отсутствует (required)`);
    else if (typeof v === 'string' && v.trim() === '') problems.push(`${id} [${f.key}] пустая строка (required)`);
    else if (v === null) problems.push(`${id} [${f.key}] = null (required)`);
  });
  // 2. types
  schema.fields.forEach(f => {
    const v = rec[f.key];
    if (v === undefined || v === null) return;
    if (!typeOk(v, f.type)) problems.push(`${id} [${f.key}] тип не ${f.type}: ${JSON.stringify(v)}`);
  });
  // 3. unknown fields not in schema
  Object.keys(rec).forEach(k => { if (!fieldDefs[k]) problems.push(`${id} поле [${k}] не из схемы`); });
  // 4. enums
  enumFields.forEach(k => {
    const def = fieldDefs[k];
    const v = rec[k];
    if (v === undefined || v === null) return;
    if (!def.allowedValues.includes(v)) problems.push(`${id} [${k}] вне allowedValues: ${JSON.stringify(v)}`);
  });
  // 5. features / platforms / supportChannels
  (rec.features || []).forEach(f => { if (!featureKeys.has(f)) problems.push(`${id} features вне списка: ${f}`); });
  if (rec.platforms !== undefined && rec.platforms !== null && rec.platforms.length === 0) problems.push(`${id} platforms пустой массив`);
  (rec.platforms || []).forEach(p => { if (!platformKeys.has(p)) problems.push(`${id} platforms вне allowedValues: ${p}`); });
  (rec.supportChannels || []).forEach(s => { if (!supportKeys.has(s)) problems.push(`${id} supportChannels вне allowedValues: ${s}`); });
  // 6. openSource contradiction
  if (rec.openSource === true && !rec.license && !rec.sourceUrl) problems.push(`${id} openSource=true без license и sourceUrl`);
  if (rec.openSource === true && (!rec.license || !rec.sourceUrl)) problems.push(`${id} openSource=true, но license или sourceUrl пуст`);
  if (rec.openSource === false && (rec.license !== null || rec.sourceUrl !== null)) problems.push(`${id} openSource=false, но license/sourceUrl не null`);
  // 7. license/sourceUrl при openSource=false должны быть null (по описанию поля)
  // 8. цены: наличие валюты в priceDetails (эвристика — если есть цифры, нужна валюта/процент)
  if (typeof rec.priceDetails === 'string' && rec.priceDetails !== null) {
    const hasDigits = /\d/.test(rec.priceDetails);
    const hasCurrency = /(€|\$|₽|£|¥|EUR|USD|RUB|GBP|CHF|SEK|NOK|DKK|PLN|CZK|HUF|RON|BGN|HRK|%|процент|бесплат|бесплатно|0 €|каноне|комисси)/i.test(rec.priceDetails);
    if (hasDigits && !hasCurrency) problems.push(`${id} priceDetails содержит цифры без валюты: ${rec.priceDetails.slice(0, 60)}`);
  }
  // 9. описания: кириллица (русский язык)
  ['descriptionShort', 'descriptionLong'].forEach(k => {
    const v = rec[k];
    if (typeof v === 'string' && v.length > 0 && !/[а-яё]/i.test(v)) problems.push(`${id} [${k}] нет кириллицы — возможно не русский`);
  });
  // 10. slug формат
  if (rec.slug && !/^[a-z0-9-]+$/.test(rec.slug)) problems.push(`${id} slug не по формату: ${rec.slug}`);
  // 11. status vs год последнего релиза (давно закрытый с active)
  const thisYear = 2026;
  if (rec.status === 'active' && typeof rec.yearLatestRelease === 'number' && rec.yearLatestRelease <= thisYear - 3) {
    problems.push(`${id} status=active, но последний релиз ${rec.yearLatestRelease} (>=3 лет назад)`);
  }
  // 12. rating диапазоны
  ['appStoreRating', 'googlePlayRating'].forEach(k => {
    const v = rec[k];
    if (typeof v === 'number' && (v < 1 || v > 5)) problems.push(`${id} [${k}] вне 1-5: ${v}`);
  });
  if (typeof rec.ratingsCount === 'number' && rec.ratingsCount < 0) problems.push(`${id} ratingsCount < 0`);
});

// 13. уникальность slug
const seen = {};
batch.forEach(rec => { seen[rec.slug] = (seen[rec.slug] || 0) + 1; });
Object.entries(seen).forEach(([s, n]) => { if (n > 1) problems.push(`slug дублируется: ${s} x${n}`); });

console.log(`Записей: ${batch.length}`);
if (problems.length === 0) {
  console.log('OK: проблем не найдено');
} else {
  console.log(`Проблем: ${problems.length}`);
  problems.forEach(p => console.log(' - ' + p));
}
