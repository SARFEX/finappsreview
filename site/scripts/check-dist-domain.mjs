// Пост-сборочная проверка: в dist не должно остаться домена-заглушки
// example.com и локальных origin (http://localhost, http://127.0.0.1) — последних
// оставляет проверочная сборка без SITE_URL (см. astro.config.mjs). Закрывает
// обходной путь guard-а scripts/check-site-url.mjs: артефакт, собранный без
// реального домена, нельзя задеплоить, не заметив этого (canonical, og:url,
// JSON-LD, robots.txt и sitemap уводятся на чужой/локальный домен).
//
// Локальный origin ищем только в собственных адресах сайта (canonical, og:url,
// <loc> в sitemap, строка Sitemap: в robots.txt): слово «localhost» в текстах
// карточек — легитимный контент (например, fava: интерфейс доступен на
// http://localhost:5000), а example.com в контенте не встречается, поэтому он
// сканируется по всему файлу.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const distDir = path.resolve(here, '..', process.argv[2] ?? 'dist');

if (!fs.existsSync(distDir)) {
  console.error(`[check-dist-domain] Каталог не найден: ${distDir}`);
  process.exit(1);
}

const STUB = /example\.com/i;
// Собственный origin сайта в собираемых артефактах.
const LOCAL_HTML = /(?:rel="canonical" href|property="og:url" content)="https?:\/\/(?:localhost|127\.0\.0\.1)/i;
const LOCAL_XML = /<loc>https?:\/\/(?:localhost|127\.0\.0\.1)/i;
const LOCAL_TXT = /Sitemap:\s*https?:\/\/(?:localhost|127\.0\.0\.1)/i;

const offenders = [];

function isLocalArtifact(name, content) {
  if (/\.html?$/i.test(name)) return LOCAL_HTML.test(content);
  if (/\.xml$/i.test(name)) return LOCAL_XML.test(content);
  if (/\.txt$/i.test(name)) return LOCAL_TXT.test(content);
  return false;
}

function scan(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      scan(full);
      continue;
    }
    // latin1: побайтовый поиск без исключений на бинарных файлах (картинки и пр.).
    const content = fs.readFileSync(full, 'latin1');
    if (STUB.test(content) || isLocalArtifact(entry.name, content)) {
      offenders.push(path.relative(distDir, full));
    }
  }
}

scan(distDir);

if (offenders.length > 0) {
  console.error(
    `[check-dist-domain] В dist найден домен-заглушка example.com или localhost-адреса сайта (canonical/og:url/sitemap) — файлов: ${offenders.length}. Примеры:\n` +
      offenders
        .slice(0, 10)
        .map((f) => `  - ${f}`)
        .join('\n') +
      `\nПересоберите с реальным доменом: SITE_URL=https://<домен> npm run build`,
  );
  process.exit(1);
}

console.log('[check-dist-domain] OK: домена-заглушки и localhost-адресов сайта в dist нет.');
