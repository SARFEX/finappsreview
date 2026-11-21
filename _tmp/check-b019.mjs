import { readFileSync } from 'node:fs';

const criteria = JSON.parse(readFileSync('D:/Projects/finance-apps-directory/schema/criteria.json', 'utf8'));
const batch = JSON.parse(readFileSync('D:/Projects/finance-apps-directory/data/apps/batch-b019.json', 'utf8'));

const problems = [];
const add = (i, id, msg) => problems.push(`[${i}] ${id}: ${msg}`);

const featureKeys = new Set(criteria.features.map(f => f.key));
const fieldByKey = Object.fromEntries(criteria.fields.map(f => [f.key, f]));
const enums = Object.fromEntries(criteria.fields.filter(f => f.type === 'enum').map(f => [f.key, new Set(f.allowedValues)]));
const required = criteria.fields.filter(f => f.required).map(f => f.key);
const typeOf = v => Array.isArray(v) ? 'array' : v === null ? 'null' : typeof v;

batch.forEach((rec, i) => {
  const id = rec.slug || rec.name || `#${i}`;

  // missing required fields
  for (const k of required) {
    const v = rec[k];
    if (v === undefined) add(i, id, `нет обязательного поля ${k}`);
    else if (v === null || v === '') add(i, id, `обязательное поле ${k} пустое (${JSON.stringify(v)})`);
  }

  // unknown fields not in schema
  for (const k of Object.keys(rec)) {
    if (!fieldByKey[k]) add(i, id, `поле ${k} отсутствует в схеме`);
  }

  for (const [k, v] of Object.entries(rec)) {
    const f = fieldByKey[k];
    if (!f) continue;
    const t = (f.type === 'text' || f.type === 'enum') ? 'string' : f.type === 'string[]' ? 'array' : f.type;
    if (v !== null && typeOf(v) !== t) add(i, id, `${k}: тип ${typeOf(v)}, ожидается ${t}`);
    if (enums[k] && v !== null && !enums[k].has(v)) add(i, id, `${k}: значение "${v}" вне allowedValues`);
  }

  // arrays of strings: element type
  for (const k of ['audience', 'platforms', 'features', 'integrations', 'languages', 'regions', 'certifications', 'supportChannels', 'importFormats']) {
    if (Array.isArray(rec[k])) {
      rec[k].forEach((el, j) => {
        if (typeof el !== 'string') add(i, id, `${k}[${j}]: не строка (${JSON.stringify(el)})`);
      });
      const s = new Set(rec[k]);
      if (s.size !== rec[k].length) add(i, id, `${k}: дубликаты`);
    }
  }

  // platforms allowedValues
  if (Array.isArray(rec.platforms)) {
    const allowed = fieldByKey.platforms.allowedValues;
    rec.platforms.forEach(p => { if (!allowed.includes(p)) add(i, id, `platforms: "${p}" вне allowedValues`); });
  }
  // supportChannels allowedValues
  if (Array.isArray(rec.supportChannels)) {
    const allowed = fieldByKey.supportChannels.allowedValues;
    rec.supportChannels.forEach(p => { if (!allowed.includes(p)) add(i, id, `supportChannels: "${p}" вне allowedValues`); });
  }
  // features from features section
  if (Array.isArray(rec.features)) {
    rec.features.forEach(p => { if (!featureKeys.has(p)) add(i, id, `features: "${p}" нет в разделе features схемы`); });
  }

  // slug format + uniqueness
  if (typeof rec.slug === 'string' && !/^[a-z0-9-]+$/.test(rec.slug)) add(i, id, `slug "${rec.slug}" не соответствует ^[a-z0-9-]+$`);

  // openSource consistency
  if (rec.openSource === true) {
    if (!rec.license) add(i, id, 'openSource=true, но license пуста');
    if (!rec.sourceUrl) add(i, id, 'openSource=true, но sourceUrl пуст');
  }
  if (rec.openSource === false && (rec.license != null || rec.sourceUrl != null)) add(i, id, 'openSource=false, но license/sourceUrl заполнены');

  // ratings sanity
  for (const k of ['appStoreRating', 'googlePlayRating']) {
    if (typeof rec[k] === 'number' && (rec[k] < 1 || rec[k] > 5)) add(i, id, `${k}=${rec[k]} вне шкалы 1-5`);
  }
  if (rec.yearLatestRelease != null && rec.yearLatestRelease > new Date().getFullYear()) add(i, id, `yearLatestRelease=${rec.yearLatestRelease} в будущем`);
  if (rec.yearCreated != null && rec.yearLatestRelease != null && rec.yearCreated > rec.yearLatestRelease) add(i, id, 'yearCreated > yearLatestRelease');

  // empty arrays in required-typed collection fields
  for (const k of ['audience', 'platforms', 'features', 'integrations', 'languages', 'regions', 'certifications', 'supportChannels', 'importFormats']) {
    if (Array.isArray(rec[k]) && rec[k].length === 0 && k !== 'features' && k !== 'integrations' && k !== 'importFormats') {
      add(i, id, `${k}: пустой массив`);
    }
  }
});

// slug uniqueness across batch
const seen = new Map();
batch.forEach(r => seen.set(r.slug, (seen.get(r.slug) || 0) + 1));
seen.forEach((n, s) => { if (n > 1) problems.push(`slug "${s}" встречается ${n} раз`); });

console.log(`Записей: ${batch.length}`);
console.log(problems.length ? problems.join('\n') : 'Проблем автоматической проверки не найдено');
