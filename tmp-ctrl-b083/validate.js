// Контролёрская валидация батча b083 по схеме criteria.json (только чтение).
const fs = require('fs');
const path = require('path');

const root = 'D:/Projects/finance-apps-directory';
const criteria = JSON.parse(fs.readFileSync(path.join(root, 'schema/criteria.json'), 'utf8'));
const batch = JSON.parse(fs.readFileSync(path.join(root, 'data/apps/batch-b083.json'), 'utf8'));

const fields = criteria.fields;
const featuresAllowed = new Set(criteria.features.map(f => f.key));
const problems = [];
const warnings = [];

function isStr(v) { return typeof v === 'string'; }
function isNum(v) { return typeof v === 'number' && Number.isFinite(v); }

for (const [i, rec] of batch.entries()) {
  const tag = `#${i + 1} ${rec.name || '(no name)'}`;
  const recKeys = Object.keys(rec);

  // 1. Отсутствующие / лишние ключи
  for (const f of fields) {
    if (!(f.key in rec)) problems.push(`${tag}: отсутствует поле схемы "${f.key}"`);
  }
  const schemaKeys = new Set(fields.map(f => f.key));
  for (const k of recKeys) {
    if (!schemaKeys.has(k)) problems.push(`${tag}: лишнее поле "${k}" (нет в схеме)`);
  }

  for (const f of fields) {
    const v = rec[f.key];
    const t = f.type;
    if (v === null || v === undefined) {
      if (f.required) problems.push(`${tag}: обязательное поле "${f.key}" = ${v === undefined ? 'undefined' : 'null'}`);
      continue;
    }
    if (t === 'string' || t === 'text') {
      if (!isStr(v)) problems.push(`${tag}: "${f.key}" должен быть строкой, получено ${typeof v}`);
      else if (f.required && v.trim() === '') problems.push(`${tag}: "${f.key}" пустая строка (required)`);
    } else if (t === 'enum') {
      if (!isStr(v)) problems.push(`${tag}: "${f.key}" должен быть строкой-enum, получено ${typeof v}`);
      else if (f.allowedValues && !f.allowedValues.includes(v)) problems.push(`${tag}: "${f.key}"="${v}" вне allowedValues`);
    } else if (t === 'boolean') {
      if (typeof v !== 'boolean') problems.push(`${tag}: "${f.key}" должен быть boolean, получено ${typeof v}`);
    } else if (t === 'number') {
      if (!isNum(v)) problems.push(`${tag}: "${f.key}" должен быть числом, получено ${typeof v}`);
    } else if (t === 'string[]') {
      if (!Array.isArray(v)) problems.push(`${tag}: "${f.key}" должен быть массивом строк`);
      else {
        if (v.some(x => !isStr(x))) problems.push(`${tag}: "${f.key}" содержит не-строку`);
        if (v.length === 0 && ['platforms'].includes(f.key)) problems.push(`${tag}: "${f.key}" пустой массив`);
      }
    }
    // allowedValues для отдельных массивов
    if (Array.isArray(v) && f.allowedValues) {
      for (const x of v) {
        if (!f.allowedValues.includes(x)) problems.push(`${tag}: "${f.key}" значение "${x}" вне allowedValues`);
      }
    }
  }

  // 2. slug
  if (isStr(rec.slug) && !/^[a-z0-9-]+$/.test(rec.slug)) problems.push(`${tag}: slug "${rec.slug}" не подходит под a-z0-9-`);

  // 3. features ⊆ списка схемы
  if (Array.isArray(rec.features)) {
    for (const fkey of rec.features) {
      if (!featuresAllowed.has(fkey)) problems.push(`${tag}: feature "${fkey}" отсутствует в списке features схемы`);
    }
  }

  // 4. openSource противоречия
  if (rec.openSource === true && (rec.license == null || rec.sourceUrl == null)) {
    problems.push(`${tag}: openSource=true без license/sourceUrl`);
  }
  if (rec.openSource === false && (rec.license != null || rec.sourceUrl != null)) {
    warnings.push(`${tag}: openSource=false, но license/sourceUrl != null (по схеме для закрытых — null)`);
  }

  // 5. Числовые диапазоны
  if (isNum(rec.yearCreated) && (rec.yearCreated < 1990 || rec.yearCreated > 2026)) warnings.push(`${tag}: yearCreated=${rec.yearCreated} вне правдоподобного диапазона`);
  if (isNum(rec.yearLatestRelease) && rec.yearLatestRelease > 2026) problems.push(`${tag}: yearLatestRelease=${rec.yearLatestRelease} больше текущего 2026`);
  if (isNum(rec.yearCreated) && isNum(rec.yearLatestRelease) && rec.yearLatestRelease < rec.yearCreated) problems.push(`${tag}: yearLatestRelease < yearCreated`);
  if (isNum(rec.appStoreRating) && (rec.appStoreRating < 1 || rec.appStoreRating > 5)) problems.push(`${tag}: appStoreRating вне 1-5`);
  if (isNum(rec.googlePlayRating) && (rec.googlePlayRating < 1 || rec.googlePlayRating > 5)) problems.push(`${tag}: googlePlayRating вне 1-5`);
  if (isNum(rec.ratingsCount) && (!Number.isInteger(rec.ratingsCount) || rec.ratingsCount < 0)) problems.push(`${tag}: ratingsCount=${rec.ratingsCount} не целое/отрицательное`);

  // 6. Цены без валюты: ищем число, рядом с которым нет валюты/%
  if (isStr(rec.priceDetails)) {
    const re = /(\d+(?:[.,]\d+)?)(\s*(?:₽|\$|€|£|₩|₫|Rp|USD|EUR|JPY|IDR|VND|KRW|%|руб|тыс|млн|раз|лет|года|г))?/g;
    let m;
    while ((m = re.exec(rec.priceDetails)) !== null) {
      if (!m[2]) warnings.push(`${tag}: priceDetails содержит число "${m[1]}" без валюты/контекста: "…${rec.priceDetails.slice(Math.max(0, m.index - 25), m.index + m[1].length + 15)}…"`);
    }
  }

  // 7. Описания по-русски
  for (const k of ['descriptionShort', 'descriptionLong']) {
    if (isStr(rec[k]) && !/[а-яё]/i.test(rec[k])) problems.push(`${tag}: ${k} не содержит кириллицы (не по-русски)`);
  }
  if (isStr(rec.descriptionShort) && rec.descriptionShort.length < 80) warnings.push(`${tag}: descriptionShort короче 80 символов (${rec.descriptionShort.length})`);
  if (isStr(rec.descriptionLong) && rec.descriptionLong.length < 200) warnings.push(`${tag}: descriptionLong короче 200 символов (${rec.descriptionLong.length})`);

  // 8. status=active при старом последнем релизе
  if (rec.status === 'active' && isNum(rec.yearLatestRelease) && rec.yearLatestRelease < 2024) {
    warnings.push(`${tag}: status=active, но последний релиз ${rec.yearLatestRelease} (старше 2 лет)`);
  }
}

// 9. Уникальность slug
const slugCount = {};
for (const rec of batch) slugCount[rec.slug] = (slugCount[rec.slug] || 0) + 1;
for (const [s, c] of Object.entries(slugCount)) if (c > 1) problems.push(`slug "${s}" повторяется ${c} раз`);

console.log(`Записей: ${batch.length}`);
console.log(`\n=== ПРОБЛЕМЫ (${problems.length}) ===`);
for (const p of problems) console.log(' - ' + p);
console.log(`\n=== ПРЕДУПРЕЖДЕНИЯ (${warnings.length}) ===`);
for (const w of warnings) console.log(' - ' + w);
