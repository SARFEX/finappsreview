// Схемная валидация батча b176 по schema/criteria.json (только чтение, без изменений)
const fs = require('fs');

const schema = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const data = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b176.json', 'utf8'));

const fieldByKey = Object.fromEntries(schema.fields.map(f => [f.key, f]));
const featureKeys = new Set(schema.features.map(f => f.key));
const supportAllowed = new Set(['email', 'chat', 'phone', 'help-center', 'community', 'social-media']);
const slugRe = /^[a-z0-9]+(-[a-z0-9]+)*$/;

const issues = [];
const seenSlugs = new Set();

for (const r of data) {
  const id = r.slug || r.name || '(no slug)';
  // 1. отсутствие полей схемы / лишние ключи
  for (const f of schema.fields) {
    if (f.required && !(f.key in r)) issues.push(`${id}: ОТСУТСТВУЕТ обязательное поле ${f.key}`);
  }
  for (const k of Object.keys(r)) {
    if (!(k in fieldByKey)) issues.push(`${id}: лишний ключ ${k}, не описан в схеме`);
  }
  // 2. типы и allowedValues
  for (const f of schema.fields) {
    if (!(f.key in r) || r[f.key] === null) continue;
    const v = r[f.key];
    switch (f.type) {
      case 'string':
      case 'text':
        if (typeof v !== 'string') issues.push(`${id}: ${f.key} должен быть string, получен ${typeof v}`);
        break;
      case 'number':
        if (typeof v !== 'number' || Number.isNaN(v)) issues.push(`${id}: ${f.key} должен быть number`);
        break;
      case 'boolean':
        if (typeof v !== 'boolean') issues.push(`${id}: ${f.key} должен быть boolean`);
        break;
      case 'enum':
        if (typeof v !== 'string' || !(f.allowedValues || []).includes(v)) issues.push(`${id}: ${f.key}='${v}' вне allowedValues`);
        break;
      case 'string[]':
        if (!Array.isArray(v) || !v.every(x => typeof x === 'string')) issues.push(`${id}: ${f.key} должен быть string[]`);
        break;
    }
  }
  // 3. slug: формат и уникальность
  if (typeof r.slug === 'string') {
    if (!slugRe.test(r.slug)) issues.push(`${id}: slug '${r.slug}' не соответствует ^[a-z0-9-]+$`);
    if (seenSlugs.has(r.slug)) issues.push(`${id}: slug '${r.slug}' не уникален`);
    seenSlugs.add(r.slug);
  }
  // 4. противоречия openSource
  if (r.openSource === true) {
    if (!r.license) issues.push(`${id}: openSource=true без license`);
    if (!r.sourceUrl) issues.push(`${id}: openSource=true без sourceUrl`);
  }
  if (r.openSource === false && (r.license != null || r.sourceUrl != null)) {
    issues.push(`${id}: openSource=false, но license/sourceUrl заполнены`);
  }
  // 5. пустые platforms
  if (Array.isArray(r.platforms) && r.platforms.length === 0) issues.push(`${id}: platforms пустой`);
  // 6. features вне списка
  if (Array.isArray(r.features)) {
    for (const f of r.features) if (!featureKeys.has(f)) issues.push(`${id}: feature '${f}' отсутствует в списке схемы`);
  }
  // 7. supportChannels вне списка
  if (Array.isArray(r.supportChannels)) {
    for (const c of r.supportChannels) if (!supportAllowed.has(c)) issues.push(`${id}: supportChannel '${c}' вне allowedValues`);
  }
  // 8. цены без валюты (эвристика: цифры без символа валюты в priceDetails)
  if (typeof r.priceDetails === 'string') {
    const numbers = r.priceDetails.match(/\d+([.,]\d+)?/g) || [];
    const hasCurrency = /[$€₽£₣¥]|USD|EUR|RUB|руб|EUR|CHF|GBP|\$|€|₽/.test(r.priceDetails);
    if (numbers.length > 0 && !hasCurrency) issues.push(`${id}: priceDetails содержит числа без валюты: '${r.priceDetails}'`);
  }
  // 9. status=active при давно закрытом продукте (эвристика: последний релиз старше 2 лет от 2026)
  if (r.status === 'active' && typeof r.yearLatestRelease === 'number' && r.yearLatestRelease <= 2024) {
    issues.push(`${id}: status='active', но yearLatestRelease=${r.yearLatestRelease} (давно не обновлялся)`);
  }
  // 10. rating в диапазоне 1-5
  for (const k of ['appStoreRating', 'googlePlayRating']) {
    if (typeof r[k] === 'number' && (r[k] < 1 || r[k] > 5)) issues.push(`${id}: ${k}=${r[k]} вне диапазона 1-5`);
  }
}

console.log(`Записей: ${data.length}`);
if (issues.length === 0) {
  console.log('OK: схемных нарушений не найдено');
} else {
  console.log(`НАЙДЕНО ${issues.length} проблем:`);
  for (const i of issues) console.log(' - ' + i);
}
