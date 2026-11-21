// Apply QA fixes to batch-b007.json via per-record raw-text surgery.
// Each replacement must match exactly once inside its record's slice; otherwise abort.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const path = join(root, 'data', 'apps', 'batch-b007.json');
let raw = readFileSync(path, 'utf8');

const N = (s) => '    "' + s + '"'; // 4-space indented field prefix helper

// per-slug ordered list of [needle, replacement]
const fixes = {
  'status-wallet': [
    ['    "license": null,', '    "license": "MPL-2.0",'],
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: лицензия MPL-2.0 — GitHub API (status-im/status-app); релиз 2.39.2 от 2026-10-26 (GitHub releases); платформы iOS/Android + десктоп Windows/macOS/Linux — сайт status.app и поиск. Сомнения: yearCreated=2017, страна «Швейцария» и userScale в этот заход не перепроверены; рейтинги в сторах не найдены (null).",'],
  ],
  'zerion': [
    ['    "license": null,', '    "license": "GPL-3.0",'],
    ['    "sourceUrl": null,', '    "sourceUrl": "https://github.com/zeriontech/zerion-wallet-extension",'],
    ['    "yearLatestRelease": null,', '    "yearLatestRelease": 2026,'],
    ['    "latestVersion": null,', '    "latestVersion": "5.4.0",'],
    ['    "appStoreRating": null,', '    "appStoreRating": 4.76,'],
    ['    "minRequirements": null', '    "minRequirements": "iOS 15+"'],
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: Premium $99/год — zerion.io/premium; App Store (iTunes lookup): продавец Zerion LLC, первый релиз приложения 2019-08-27 (yearCreated=2019 относится к приложению; компания основана в 2016), версия 5.4.0 от 2026-10-21, рейтинг 4.76, iOS 15+; расширение open source GPL-3.0 (zeriontech/zerion-wallet-extension). Сомнения: юрлицо — Zerion, Inc. по сайту vs Zerion LLC в App Store; latestVersion — по iOS; api=yes (DeFi API подтверждён поиском, страница developers не открывалась).",'],
  ],
  'subwallet': [
    ['    "license": null,', '    "license": "Apache-2.0",'],
    ['    "yearLatestRelease": 2025,', '    "yearLatestRelease": 2026,'],
    ['    "latestVersion": "1.2.34-514",', '    "latestVersion": "1.2.45 (iOS); 1.3.90 (расширение)",'],
    ['    "appStoreRating": null,', '    "appStoreRating": 3.93,'],
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: лицензия Apache-2.0 — GitHub API (Koniverse/SubWallet-Mobile); год последнего релиза исправлен на 2026: iOS 1.2.45 от 2026-10-09 (iTunes), расширение v1.3.90 от 2026-09-17 (GitHub); App Store рейтинг 3.93; разработчик Koniverse (Вьетнам) — поиск; юрлицо в App Store — CDM Software Development Company Limited. Сомнения: googlePlayRating 3.77 и ratingsCount 3050 не перепроверены.",'],
  ],
  'nova-wallet': [
    ['    "license": null,', '    "license": "Apache-2.0",'],
    ['    "sourceUrl": "https://github.com/novasamatech",', '    "sourceUrl": "https://github.com/novasamatech/nova-wallet-android",'],
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: лицензия Apache-2.0 — GitHub API (nova-wallet-android и nova-wallet-ios); sourceUrl уточнён с страницы организации до репозитория nova-wallet-android. Сомнения: рейтинги 4.3/4.0, ratingsCount 2050, latestVersion 10.9.2 и интеграция Mercuryo по вебу не перепроверены.",'],
  ],
  'temple-wallet': [
    ['    "license": null,', '    "license": "MIT",'],
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: лицензия MIT — GitHub API (madfish-solutions/templewallet-extension); репозиторий активен (push 2026-10-30), статус active подтверждён. Сомнения: год и номер последнего релиза неизвестны (null); мобильные приложения и платформы не перепроверены.",'],
  ],
  'kukai': [
    ['    "license": null,', '    "license": "Apache-2.0",'],
    ['    "sourceUrl": "https://github.com/kukai-wallet",', '    "sourceUrl": "https://github.com/kukai-wallet/kukai",'],
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: лицензия Apache-2.0 — по главному репозиторию kukai-wallet/kukai (GitHub API); в организации часть репозиториев без лицензии (например kukai-mobile-android), лицензия указана по основному; sourceUrl уточнён с организации до репозитория. Сомнения: userScale 1M-10M опирается на «более миллиона кошельков» — это число кошельков, не пользователей, возможно завышение.",'],
  ],
  'unstoppable-wallet': [
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: структурная проверка по схеме (scripts/qa_b007_check.mjs); лицензия MIT и активность репозитория (push 2026-10-31) — GitHub API. Сомнения: googlePlayRating 4.6, ratingsCount 1900 и userScale 100k-1M по вебу не перепроверены.",'],
  ],
  'polkadot-js': [
    ['    "verificationNotes": null,', '    "verificationNotes": "Проверено контролёром: лицензия Apache-2.0 — GitHub API (polkadot-js/extension); репозиторий активен (push 2026-09-23). Сомнения: заявление «последний релиз — ноябрь 2025» (Firefox Add-ons) не перепроверено; latestVersion null.",'],
  ],
  '1inch-wallet': [
    ['    "verificationNotes": null,', '    "verificationNotes": "Контроль: только структурная проверка по схеме (scripts/qa_b007_check.mjs); веб-перепроверка в этом заходе не проводилась. Сомнения: appStoreRating 4.6, googlePlayRating 4.3, ratingsCount 5120, userScale 100k-1M — не верифицированы.",'],
  ],
  'family': [
    ['    "verificationNotes": null,', '    "verificationNotes": "Контроль: только структурная проверка по схеме (scripts/qa_b007_check.mjs); веб-перепроверка в этом заходе не проводилась. Сомнения: platforms=[ios], год последнего релиза 2025, страна разработчика (null) — не верифицированы.",'],
  ],
  'ready': [
    ['    "verificationNotes": null,', '    "verificationNotes": "Контроль: только структурная проверка по схеме (scripts/qa_b007_check.mjs); веб-перепроверка в этом заходе не проводилась. Сомнения: userScale 1M-10M опирается на >2 млн установок расширения Ready X (из описания, без независимого источника); актуальность ребрендинга 2025 не перепроверена.",'],
  ],
  'talisman': [
    ['    "verificationNotes": null,', '    "verificationNotes": "Контроль: только структурная проверка по схеме (scripts/qa_b007_check.mjs); веб-перепроверка в этом заходе не проводилась. Сомнения: openSource=false согласуется с оговоркой «source-available, not open source» в описании; latestVersion 3.11.0 и релиз 2026 не верифицированы.",'],
  ],
};

const slugs = Object.keys(fixes);
// locate record slices by slug
const slices = [];
for (const slug of slugs) {
  const idx = raw.indexOf('"slug": "' + slug + '"');
  if (idx === -1) throw new Error('slug not found: ' + slug);
  const start = raw.lastIndexOf('  {', idx);
  let end = raw.indexOf('\n  },', idx);
  if (end === -1) end = raw.indexOf('\n  }\n]', idx);
  if (end === -1) throw new Error('record end not found for ' + slug);
  end += '\n  },'.length;
  slices.push([slug, start, end]);
}
slices.sort((a, b) => a[1] - b[1]);
// sanity: slices must not overlap
for (let i = 1; i < slices.length; i++) if (slices[i][1] < slices[i-1][2]) throw new Error('overlapping slices');

let applied = 0;
// apply from the end so indices stay valid
for (let i = slices.length - 1; i >= 0; i--) {
  const [slug, start, end] = slices[i];
  let chunk = raw.slice(start, end);
  for (const [needle, replacement] of fixes[slug]) {
    const first = chunk.indexOf(needle);
    if (first === -1) throw new Error(`[${slug}] needle not found: ${needle}`);
    if (chunk.indexOf(needle, first + 1) !== -1) throw new Error(`[${slug}] needle not unique: ${needle}`);
    chunk = chunk.slice(0, first) + replacement + chunk.slice(first + needle.length);
    applied++;
  }
  raw = raw.slice(0, start) + chunk + raw.slice(end);
}

// validate JSON before writing
JSON.parse(raw);
writeFileSync(path, raw, 'utf8');
console.log(`OK: applied ${applied} replacements across ${slugs.length} records; JSON re-parsed successfully`);
