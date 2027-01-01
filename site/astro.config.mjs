import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { buildGuideImages } from './scripts/build-guide-images.mjs';
import { writeFile } from 'node:fs/promises';

// Реальный домен задаётся переменной окружения SITE_URL и попадает в sitemap,
// canonical и robots.txt (генерируется в src/pages/robots.txt.ts из того же значения).
//
// Прод-сборка идёт только через `npm run build`: scripts/check-site-url.mjs не
// запустит astro build без SITE_URL или с доменом-заглушкой, а postbuild-скрипт
// scripts/check-dist-domain.mjs не даст задеплоить артефакт с заглушкой или
// localhost-каноникалами.
//
// Прямой astro dev без SITE_URL использует основной домен.
const siteUrl = process.env.SITE_URL ?? 'https://finapps.review';

// 301-редиректы со старых (транслитерированных) слагов статей на английские.
// Cloudflare Workers читает _redirects из dist. HTML остаётся запасным
// вариантом для предпросмотра и других статических серверов.
const legacyArticleSlugs = {
  'e2e-shifrovanie-v-finance-prilozheniyah': 'e2e-encryption-in-finance-apps',
  'invoicing-dlya-freelansera-kak-vybrat-servis': 'invoicing-for-freelancers',
  'kak-vesti-byudzhet-metodom-konvertov': 'envelope-budgeting-in-an-app',
  'kak-vesti-uchet-kriptoportfelya': 'crypto-portfolio-tracking',
  'kak-vybrat-buhgalteriyu-dlya-malogo-biznesa': 'accountant-for-small-business',
  'kak-vybrat-treker-rashodov': 'expense-tracker-how-to-choose',
  'lokalnoe-ili-oblachnoe-hranenie-finansov': 'local-vs-cloud-finance-storage',
  'luchshie-prilozheniya-bez-bankovskoy-sinhronizatsii': 'best-apps-without-bank-sync',
  'multivalyutnyy-uchet-dlya-relokantov': 'multi-currency-for-relocants',
  'nalogi-na-kriptovalyutu-kak-rasschitat': 'crypto-taxes-how-to-calculate',
  'razdel-rashodov-s-druzyami-kak-vybrat': 'expense-splitting-with-friends',
  'uchet-finansov-freelansera': 'freelancer-finance-tracking',
};

const redirects = Object.fromEntries(
  Object.entries(legacyArticleSlugs).map(([from, to]) => [
    `/articles/${from}`,
    `/articles/${to}/`,
  ]),
);

const cloudflareRedirects = {
  name: 'legacy-article-redirects',
  hooks: {
    'astro:build:done': async ({ dir }) => {
      const rules = Object.entries(redirects).flatMap(([from, to]) => [
        `${from} ${to} 301`,
        `${from}/ ${to} 301`,
      ]);
      await writeFile(new URL('_redirects', dir), rules.join('\n') + '\n');
    },
  },
};

export default defineConfig({
  site: siteUrl,
  trailingSlash: 'always',
  // Стили инлайнятся в HTML: внешний CSS-бандл имеет стабильный URL, и
  // Cloudflare отдавал устаревший файл после деплоя (hover-фикс не доходил
  // до посетителей). Inline CSS обновляется вместе с HTML.
  build: { format: 'directory', inlineStylesheets: 'always' },
  integrations: [
    sitemap(), cloudflareRedirects,
    { name: 'guide-images', hooks: { 'astro:build:done': ({ dir }) => buildGuideImages(dir) } },
  ],
  redirects,
});
