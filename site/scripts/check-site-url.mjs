// Guard домена: сборка без SITE_URL или с доменом-заглушкой example.com запрещена.
// Иначе в прод уедут sitemap и canonical на чужой домен (см. astro.config.mjs).
const raw = process.env.SITE_URL;

if (!raw) {
  console.error(
    '[check-site-url] SITE_URL не задан. Укажите реальный домен, например: SITE_URL=https://example.org npm run build',
  );
  process.exit(1);
}

if (/example\.com/i.test(raw)) {
  console.error(
    `[check-site-url] SITE_URL содержит домен-заглушку example.com (${raw}). Укажите реальный домен.`,
  );
  process.exit(1);
}

let parsed;
try {
  parsed = new URL(raw);
} catch {
  console.error(`[check-site-url] SITE_URL — не корректный URL: ${raw}`);
  process.exit(1);
}

if (parsed.protocol !== 'https:') {
  console.error(`[check-site-url] SITE_URL должен использовать https:// (${raw})`);
  process.exit(1);
}

console.log(`[check-site-url] OK: ${parsed.origin}`);
