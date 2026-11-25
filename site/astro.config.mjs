import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// Реальный домен задаётся переменной окружения SITE_URL и попадает в sitemap,
// canonical и robots.txt (генерируется в src/pages/robots.txt.ts из того же значения).
//
// Прод-сборка идёт только через `npm run build`: scripts/check-site-url.mjs не
// запустит astro build без SITE_URL или с доменом-заглушкой, а postbuild-скрипт
// scripts/check-dist-domain.mjs не даст задеплоить артефакт с заглушкой или
// localhost-каноникалами.
//
// Прямой `astro build`/`astro dev` без SITE_URL (проверочные сборки, локальная
// разработка) получает заведомо неживой fallback http://localhost:4321 вместо
// домена-заглушки: каноникалы очевидно нерабочие, а не «чужой домен», и такой
// артефакт перехватывается check-dist-domain.mjs.
const siteUrl = process.env.SITE_URL ?? 'https://finapps.review';

// 301-редиректы со старых (транслитерированных) слагов статей на английские.
// В статической сборке Astro генерирует для каждого старого URL HTML-страницу
// с meta-refresh; на хостинге с серверной конфигурацией эти же пары
// «путь → путь» стоит продублировать настоящими 301-правилами.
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

export default defineConfig({
  site: siteUrl,
  trailingSlash: 'always',
  // Стили инлайнятся в HTML: внешний CSS-бандл имеет стабильный URL, и
  // Cloudflare отдавал устаревший файл после деплоя (hover-фикс не доходил
  // до посетителей). Inline CSS обновляется вместе с HTML.
  build: { format: 'directory', inlineStylesheets: 'always' },
  integrations: [sitemap()],
  redirects: Object.fromEntries(
    Object.entries(legacyArticleSlugs).map(([from, to]) => [
      `/articles/${from}`,
      `/articles/${to}`,
    ]),
  ),
});
