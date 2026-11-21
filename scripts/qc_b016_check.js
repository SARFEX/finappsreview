// QC-скрипт для батча b016: проверка соответствия schema/criteria.json
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const schema = JSON.parse(fs.readFileSync(path.join(root, 'schema', 'criteria.json'), 'utf8'));
const batch = JSON.parse(fs.readFileSync(path.join(root, 'data', 'apps', 'batch-b016.json'), 'utf8'));

const fields = schema.fields;
const featureKeys = new Set(schema.features.map(f => f.key));
const fieldByKey = new Map(fields.map(f => [f.key, f]));

const problems = [];

function checkType(val, type, where) {
  if (val === null || val === undefined) return;
  switch (type) {
    case 'string':
      if (typeof val !== 'string') problems.push(`${where}: ожидался string, получен ${typeof val} (${JSON.stringify(val)})`);
      break;
    case 'text':
      if (typeof val !== 'string') problems.push(`${where}: ожидался text(string), получен ${typeof val}`);
      break;
    case 'number':
      if (typeof val !== 'number') problems.push(`${where}: ожидался number, получен ${typeof val} (${JSON.stringify(val)})`);
      break;
    case 'boolean':
      if (typeof val !== 'boolean') problems.push(`${where}: ожидался boolean, получен ${typeof val}`);
      break;
    case 'string[]':
      if (!Array.isArray(val)) problems.push(`${where}: ожидался string[], получен ${typeof val}`);
      else val.forEach((v, i) => { if (typeof v !== 'string') problems.push(`${where}[${i}]: элемент не string: ${JSON.stringify(v)}`); });
      break;
    case 'enum':
      if (typeof val !== 'string') problems.push(`${where}: ожидался enum(string), получен ${typeof val}`);
      break;
  }
}

batch.forEach((rec, idx) => {
  const where = `#${idx} ${rec.slug || rec.name || '?'}`;

  // 1. Обязательные поля
  for (const f of fields) {
    if (f.required && (rec[f.key] === undefined || rec[f.key] === null || rec[f.key] === '')) {
      problems.push(`${where}: обязательное поле ${f.key} пустое/отсутствует`);
    }
  }

  // 2. Неизвестные поля
  for (const k of Object.keys(rec)) {
    if (!fieldByKey.has(k)) problems.push(`${where}: неизвестное схеме поле "${k}"`);
  }

  // 3. Типы и allowedValues
  for (const f of fields) {
    if (!(f.key in rec)) { problems.push(`${where}: отсутствует поле ${f.key} (по схеме описано)`); continue; }
    checkType(rec[f.key], f.type, `${where}.${f.key}`);
    if (f.allowedValues && rec[f.key] !== null && rec[f.key] !== undefined) {
      if (Array.isArray(rec[f.key])) {
        for (const v of rec[f.key]) {
          if (!f.allowedValues.includes(v)) problems.push(`${where}.${f.key}: элемент ${JSON.stringify(v)} вне allowedValues [${f.allowedValues.join(', ')}]`);
        }
      } else if (!f.allowedValues.includes(rec[f.key])) {
        problems.push(`${where}.${f.key} = ${JSON.stringify(rec[f.key])} вне allowedValues [${f.allowedValues.join(', ')}]`);
      }
    }
  }

  // 4. features — только ключи из схемы
  if (Array.isArray(rec.features)) {
    for (const feat of rec.features) {
      if (!featureKeys.has(feat)) problems.push(`${where}.features: "${feat}" нет в списке features схемы`);
    }
  }

  // 5. supportChannels — только значения из описания поля
  if (Array.isArray(rec.supportChannels)) {
    const allowed = ['email', 'chat', 'phone', 'help-center', 'community', 'social-media'];
    for (const ch of rec.supportChannels) {
      if (!allowed.includes(ch)) problems.push(`${where}.supportChannels: "${ch}" вне рекомендуемого набора ${allowed.join('|')}`);
    }
  }

  // 6. Противоречия
  if (rec.openSource === true && !rec.license && !rec.sourceUrl) {
    problems.push(`${where}: openSource=true, но нет ни license, ни sourceUrl`);
  }
  if (rec.openSource !== true && (rec.license || rec.sourceUrl)) {
    problems.push(`${where}: license/sourceUrl заполнены при openSource!=true`);
  }
  if (Array.isArray(rec.platforms) && rec.platforms.length === 0) {
    problems.push(`${where}: пустой массив platforms`);
  }
  // цены: числа-цены без валюты (проценты не считаем ценой)
  if (typeof rec.priceDetails === 'string' && /\d(?!\s*%)(?![\d\s]*%)/.test(rec.priceDetails)) {
    const nonPercentNum = rec.priceDetails.replace(/\d+([.,]\d+)?\s*%/g, '').match(/\d/);
    const cur = /(\$|€|£|₽|₺|USD|EUR|GBP|AED|SAR|RUB|TRY|CHF|CAD|JPY|INR|BRL|NGN|KES|GHS|PHP|IDR|VND|MXN|ARS|COP|CLP|PEN|ZAR|EGP|JOD|BHD|KWD|QAR|OMR|ILS|NZ\$|C\$|R\$|HK\$|S\$|NT\$|¥|₩|₫|₴|₸|₼|₾|₦|дин|лей|крон|злот|форинт|лев|манат|сом|сум|риал|дирхам|динар|фунт|тенге|гривн)/i;
    if (nonPercentNum && !cur.test(rec.priceDetails)) {
      problems.push(`${where}.priceDetails содержит числа, но валюта не распознана: "${rec.priceDetails}"`);
    }
  }
  // status=active при старом последнем релизе
  if (rec.status === 'active' && typeof rec.yearLatestRelease === 'number' && rec.yearLatestRelease <= 2024) {
    problems.push(`${where}: status=active, но yearLatestRelease=${rec.yearLatestRelease} (давно)`);
  }
  if (rec.status === 'active' && rec.yearLatestRelease === null) {
    problems.push(`${where}: status=active, yearLatestRelease=null — не проверено`);
  }
  // slug формат
  if (typeof rec.slug === 'string' && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(rec.slug)) {
    problems.push(`${where}.slug не соответствует формату: "${rec.slug}"`);
  }
  // website URL
  if (typeof rec.website === 'string' && !/^https?:\/\//.test(rec.website)) {
    problems.push(`${where}.website не URL: "${rec.website}"`);
  }
  // уникальность slug
});

// уникальность slug в каталоге батча
const seen = new Map();
batch.forEach(r => { seen.set(r.slug, (seen.get(r.slug) || 0) + 1); });
for (const [s, n] of seen) if (n > 1) problems.push(`slug "${s}" повторяется ${n} раз`);

console.log(`Записей: ${batch.length}`);
if (problems.length === 0) {
  console.log('Проблем не найдено.');
} else {
  console.log(`Найдено проблем: ${problems.length}`);
  problems.forEach(p => console.log(' - ' + p));
}
