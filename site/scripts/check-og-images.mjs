// Пост-сборочная проверка: каждый og:image, на который ссылается HTML в dist,
// должен указывать на существующий файл в dist. Закрывает регресс, при котором
// страница топа ссылается на /og/<slug>.png, а PNG не сгенерирован
// (generate-og.mjs не запускался после добавления топа) — соцсети и мессенджеры
// тогда показывают шеру без картинки. Запускается из postbuild (npm run build).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const siteDir = path.resolve(here, '..');
const root = path.resolve(siteDir, '..');
const distDir = path.join(siteDir, process.argv[2] ?? 'dist');

if (!fs.existsSync(distDir)) {
  console.error('[check-og-images] Каталог dist не найден — сначала соберите сайт.');
  process.exit(1);
}

const OG_RE = /<meta\s+property="og:image"\s+content="([^"]+)"/g;
const missing = [];
let referenced = 0;

function scan(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      scan(full);
      continue;
    }
    if (!/\.html?$/i.test(entry.name)) continue;
    const html = fs.readFileSync(full, 'utf8');
    for (const m of html.matchAll(OG_RE)) {
      referenced += 1;
      let pathname;
      try {
        pathname = decodeURIComponent(new URL(m[1], 'http://placeholder.local').pathname);
      } catch {
        missing.push(`${path.relative(distDir, full)}: некорректный og:image URL — ${m[1]}`);
        continue;
      }
      const file = path.join(distDir, pathname.replace(/^\/+/, ''));
      if (!fs.existsSync(file) || !fs.statSync(file).isFile()) {
        missing.push(`${path.relative(distDir, full)}: og:image не найден в dist — ${pathname}`);
      }
    }
  }
}

scan(distDir);

if (missing.length > 0) {
  console.error(
    `[check-og-images] og:image не разрешается в файл dist — ссылок: ${missing.length}. Примеры:\n` +
      missing.slice(0, 10).map((x) => `  - ${x}`).join('\n') +
      `\nПересоберите полным пайплайном (npm run build: sync → generate-og → astro build).`,
  );
  process.exit(1);
}

console.log(`[check-og-images] OK: ${referenced} ссылок og:image в dist разрешаются в существующие файлы.`);
