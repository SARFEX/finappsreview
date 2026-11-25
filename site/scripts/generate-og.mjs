// generate-og.mjs — собирает og-картинки 1200×630 для каждого топа из данных
// data-site/tops.json (те же данные, что рендерит страница топа). Результат —
// site/public/og/<slug>.png; шаблон топа ссылается на них через og:image,
// twitter:image и twitter:card summary_large_image (см. BaseLayout.astro).
//
// Запускается автоматически перед сборкой (npm run build). sharp — транзитивная
// зависимость astro (libvips с librsvg/pango), текст рендерится без сторонних
// шрифтов: используется системный fallback DejaVu Sans.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..', '..');
const topsPath = path.join(root, 'data-site', 'tops.json');
const outDir = path.join(root, 'site', 'public', 'og');

const tops = JSON.parse(fs.readFileSync(topsPath, 'utf8').replace(/^\uFEFF/, ''));
fs.mkdirSync(outDir, { recursive: true });
// Убираем картинки снятых с выпуска топов, чтобы в public не оставалось мусора.
for (const f of fs.readdirSync(outDir)) {
  if (f.endsWith('.png') && !tops.some((t) => t.slug === f.slice(0, -4))) {
    fs.unlinkSync(path.join(outDir, f));
  }
}

const W = 1200;
const H = 630;
const MARGIN = 96;
const FONT = "'DejaVu Sans', Arial, sans-serif";

const escapeXml = (s) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// Приблизительная ширина глифа DejaVu Sans ≈ 0.55em; берём 0.6 с запасом и
// переносим по словам. Подбираем кегль так, чтобы уложиться в 3 строки.
function wrapTitle(title) {
  const usable = W - 2 * MARGIN;
  for (const size of [68, 60, 52, 44]) {
    const maxChars = Math.floor(usable / (size * 0.6));
    const words = title.split(/\s+/);
    const lines = [];
    let line = '';
    for (const w of words) {
      const next = line ? `${line} ${w}` : w;
      if (next.length > maxChars && line) {
        lines.push(line);
        line = w;
      } else {
        line = next;
      }
    }
    if (line) lines.push(line);
    if (lines.length <= 3) return { size, lines };
  }
  return { size: 44, lines: [title] };
}

function svgFor(top) {
  const { size, lines } = wrapTitle(top.title);
  const lineHeight = Math.round(size * 1.22);
  const titleBlockH = lines.length * lineHeight;
  const titleY = 250; // базовая линия первой строки заголовка
  const lineTsps = lines
    .map((l, i) => `<tspan x="${MARGIN}" dy="${i === 0 ? 0 : lineHeight}">${escapeXml(l)}</tspan>`)
    .join('');
  const updated = top.lastUpdated ? `Reviewed ${top.lastUpdated}` : 'Independent finance app catalog';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <rect width="${W}" height="${H}" fill="#0F172A"/>
  <rect x="0" y="0" width="${W}" height="10" fill="#38BDF8"/>
  <text x="${MARGIN}" y="120" font-family="${FONT}" font-size="40" font-weight="700" fill="#38BDF8">FinAppsReview</text>
  <text x="${MARGIN}" y="172" font-family="${FONT}" font-size="26" fill="#94A3B8">Top · offline and online finance apps</text>
  <text x="${MARGIN}" y="${titleY}" font-family="${FONT}" font-size="${size}" font-weight="700" fill="#F8FAFC">${lineTsps}</text>
  <rect x="${MARGIN}" y="${titleY + titleBlockH + 18}" width="120" height="6" fill="#38BDF8"/>
  <text x="${MARGIN}" y="${H - 72}" font-family="${FONT}" font-size="26" fill="#94A3B8">${escapeXml(updated)} · manual-entry, privacy-first picks</text>
</svg>`;
}

let written = 0;
for (const top of tops) {
  const out = path.join(outDir, `${top.slug}.png`);
  await sharp(Buffer.from(svgFor(top))).png({ compressionLevel: 9 }).toFile(out);
  written += 1;
}
console.log(`[generate-og] OK: ${written} og-картинок 1200×630 в site/public/og/`);
