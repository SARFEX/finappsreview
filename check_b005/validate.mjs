import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const ROOT = 'D:/Projects/finance-apps-directory';
const schema = JSON.parse(readFileSync(join(ROOT, 'schema/criteria.json'), 'utf8'));
const batch = JSON.parse(readFileSync(join(ROOT, 'data/apps/batch-b005.json'), 'utf8'));

const byKey = Object.fromEntries(schema.fields.map(f => [f.key, f]));
const featureKeys = new Set(schema.features.map(f => f.key));
const problems = [];

function checkField(rec, idx, key, val) {
  const def = byKey[key];
  if (!def) { problems.push(`[${idx} ${rec.slug}] неизвестное поле схемы: ${key}`); return; }
  if (val === null || val === undefined) {
    if (def.required) problems.push(`[${idx} ${rec.slug}] required поле ${key} = ${val}`);
    return;
  }
  switch (def.type) {
    case 'string':
    case 'text':
      if (typeof val !== 'string') problems.push(`[${idx} ${rec.slug}] ${key}: ожидался string, получен ${typeof val}`);
      break;
    case 'boolean':
      if (typeof val !== 'boolean') problems.push(`[${idx} ${rec.slug}] ${key}: ожидался boolean, получен ${typeof val}`);
      break;
    case 'number':
      if (typeof val !== 'number' || Number.isNaN(val)) problems.push(`[${idx} ${rec.slug}] ${key}: ожидался number`);
      break;
    case 'enum':
      if (def.allowedValues && !def.allowedValues.includes(val)) problems.push(`[${idx} ${rec.slug}] ${key}: "${val}" не из allowedValues [${def.allowedValues.join(', ')}]`);
      break;
    case 'string[]':
      if (!Array.isArray(val) || !val.every(v => typeof v === 'string' && v.length > 0)) problems.push(`[${idx} ${rec.slug}] ${key}: ожидался массив непустых строк`);
      break;
  }
  // allowedValues для полей типа string[] со списком значений
  if (def.type === 'string[]' && Array.isArray(val) && def.allowedValues) {
    for (const v of val) if (!def.allowedValues.includes(v)) problems.push(`[${idx} ${rec.slug}] ${key}: значение "${v}" не из allowedValues`);
  }
}

for (const [idx, rec] of batch.entries()) {
  // 1. все поля схемы на месте (проверка лишних/недостающих ключей)
  for (const f of schema.fields) {
    if (!(f.key in rec)) problems.push(`[${idx} ${rec.slug}] отсутствует поле ${f.key}${f.required ? ' (REQUIRED)' : ''}`);
    else checkField(rec, idx, f.key, rec[f.key]);
  }
  for (const k of Object.keys(rec)) if (!byKey[k]) problems.push(`[${idx} ${rec.slug}] поле "${k}" отсутствует в схеме`);

  // 2. slug формат
  if (rec.slug && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(rec.slug)) problems.push(`[${idx}] slug "${rec.slug}" не соответствует ^[a-z0-9-]+$ (сегментами)`);

  // 3. features ⊆ список схемы
  if (Array.isArray(rec.features)) for (const f of rec.features) if (!featureKeys.has(f)) problems.push(`[${idx} ${rec.slug}] feature "${f}" отсутствует в разделе features схемы`);

  // 4. согласованность openSource / license / sourceUrl
  if (rec.openSource === true && !rec.license) problems.push(`[${idx} ${rec.slug}] openSource=true без license`);
  if (rec.openSource === true && !rec.sourceUrl) problems.push(`[${idx} ${rec.slug}] openSource=true без sourceUrl`);
  if (rec.openSource === false) {
    if (rec.license) problems.push(`[${idx} ${rec.slug}] openSource=false, но license заполнена`);
    if (rec.sourceUrl) problems.push(`[${idx} ${rec.slug}] openSource=false, но sourceUrl заполнен (по схеме — только при openSource=true)`);
  }

  // 5. sanity: рейтинги 0-5, годы в разумных пределах, статус vs год последнего релиза
  for (const k of ['appStoreRating', 'googlePlayRating']) {
    if (typeof rec[k] === 'number' && (rec[k] < 0 || rec[k] > 5)) problems.push(`[${idx} ${rec.slug}] ${k}=${rec[k]} вне шкалы 1-5`);
  }
  for (const k of ['yearCreated', 'yearLatestRelease']) {
    if (typeof rec[k] === 'number' && (rec[k] < 1990 || rec[k] > 2026)) problems.push(`[${idx} ${rec.slug}] ${k}=${rec[k]} подозрителен`);
  }
  if (rec.yearLatestRelease !== null && rec.yearCreated !== null && rec.yearLatestRelease < rec.yearCreated) {
    problems.push(`[${idx} ${rec.slug}] yearLatestRelease < yearCreated`);
  }
  const currentYear = 2026;
  if (rec.status === 'active' && typeof rec.yearLatestRelease === 'number' && currentYear - rec.yearLatestRelease >= 2) {
    problems.push(`[${idx} ${rec.slug}] status=active при последнем релизе ${rec.yearLatestRelease} (>=2 года назад) — противоречие`);
  }
  // пустые platforms
  if (Array.isArray(rec.platforms) && rec.platforms.length === 0) problems.push(`[${idx} ${rec.slug}] platforms пустой массив`);
  // цены без валюты
  if (typeof rec.priceDetails === 'string' && rec.priceDetails.length > 0) {
    if (!/[$€₽£¥]|USD|EUR|RUB|USDT|руб|долл|евро|Бесплатно|бесплатно|Free|contact|нет/i.test(rec.priceDetails)) {
      problems.push(`[${idx} ${rec.slug}] priceDetails без валюты/цены: "${rec.priceDetails}"`);
    }
  }
}

// 6. уникальность slug по всему каталогу
const slugMap = new Map();
for (const f of readdirSync(join(ROOT, 'data/apps')).filter(f => f.endsWith('.json'))) {
  let arr; try { arr = JSON.parse(readFileSync(join(ROOT, 'data/apps', f), 'utf8')); } catch { continue; }
  if (!Array.isArray(arr)) continue;
  for (const r of arr) if (r && typeof r.slug === 'string') {
    if (!slugMap.has(r.slug)) slugMap.set(r.slug, []);
    slugMap.get(r.slug).push(f);
  }
}
for (const rec of batch) {
  const hits = slugMap.get(rec.slug) || [];
  const dups = hits.filter(f => f !== 'batch-b005.json');
  if (dups.length) problems.push(`slug "${rec.slug}" также встречается в: ${dups.join(', ')}`);
}

console.log(problems.length ? problems.join('\n') : 'OK — нарушений схемы не найдено');
console.log(`\nЗаписей в батче: ${batch.length}`);
