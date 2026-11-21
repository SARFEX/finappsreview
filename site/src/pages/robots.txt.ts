import type { APIRoute } from 'astro';

// robots.txt генерируется из того же site, что и sitemap/canonical (astro.config.mjs),
// чтобы домен в sitemap-строке не разъезжался с реальным доменом сборки.
//
// Превью-деплои (*.pages.dev) закрыты от поисковиков целиком (Disallow: /),
// продакшн-домен — полностью открыт: Allow + Sitemap.
export const GET: APIRoute = ({ site }) => {
  const isPreview = !!site && site.hostname.endsWith('.pages.dev');
  const sitemapUrl = new URL('sitemap-index.xml', site).href;
  const body = isPreview
    ? `User-agent: *\nDisallow: /\n`
    : `User-agent: *\nAllow: /\n\nSitemap: ${sitemapUrl}\n`;
  return new Response(body, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
