#!/usr/bin/env node
// hero-sheet.mjs — контактный лист: несколько картинок в одной PNG с подписями.
// Нужен, чтобы оценивать серию целиком (единый стиль видно только рядом) и чтобы
// показывать готовые серии владельцу сайта.
//
//   node tools/hero-sheet.mjs --files a.png,b.png --labels "1 · slug;2 · slug" --out sheet.png
//        [--cols 4] [--width 460] [--background '#d4d4d8']
//   node tools/hero-sheet.mjs --manifest data-site/hero-images.json --kind top
//        [--slug a,b] --out-dir _tmp/hero-sheets [--name tops] [--per-sheet 6] [--cols 6] [--width 380]
//        Серия из манифеста: каждая страница двумя строками — светлая картинка на
//        фоне светлой темы, под ней тёмная на фоне тёмной.
//
// stdout — одна строка JSON: { ok, sheets: [пути] }.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const sharp = createRequire(path.join(root, 'site', 'package.json'))('sharp');

const escapeXml = (s) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// items: [{ file, label, background?, color? }]. Все картинки приводятся к ширине
// width, раскладываются в сетку cols × N; подпись — строка над каждой картинкой,
// на фоне background (по умолчанию — фон листа) цветом color (по умолчанию тёмным).
export async function buildSheet({ items, out, cols = 4, width = 460, background = '#d4d4d8', labelHeight = 28 }) {
  const thumbs = await Promise.all(
    items.map(async (item, index) => {
      const meta = await sharp(item.file).metadata();
      const height = Math.max(1, Math.round((meta.height * width) / meta.width));
      const input = await sharp(item.file)
        .resize({ width, height, fit: 'fill' })
        .flatten({ background: item.background ?? background })
        .removeAlpha()
        .png()
        .toBuffer();
      const label = Buffer.from(
        `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${labelHeight}"><rect width="100%" height="100%" fill="${item.background ?? background}"/><text x="8" y="19" font-family="DejaVu Sans, Arial, sans-serif" font-size="14" fill="${item.color ?? '#18181b'}">${escapeXml(item.label ?? String(index + 1))}</text></svg>`,
      );
      return { input, label, height };
    }),
  );
  const cellHeight = Math.max(...thumbs.map((t) => t.height)) + labelHeight;
  const rows = Math.ceil(items.length / cols);
  const canvas = sharp({
    create: { width: cols * width, height: rows * cellHeight, channels: 3, background },
  });
  fs.mkdirSync(path.dirname(out), { recursive: true });
  await canvas
    .composite(
      thumbs.flatMap((thumb, index) => {
        const left = (index % cols) * width;
        const top = Math.floor(index / cols) * cellHeight;
        return [
          { input: thumb.label, left, top },
          { input: thumb.input, left, top: top + labelHeight },
        ];
      }),
    )
    .png({ compressionLevel: 9 })
    .toFile(out);
  return { out, width: cols * width, height: rows * cellHeight, items: items.length };
}

function parseArgs(argv) {
  const flags = {};
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (!arg.startsWith('--')) continue;
    const next = argv[i + 1];
    if (next === undefined || next.startsWith('--')) flags[arg.slice(2)] = true;
    else {
      flags[arg.slice(2)] = next;
      i += 1;
    }
  }
  return flags;
}

async function main() {
  const flags = parseArgs(process.argv.slice(2));
  const width = Number(flags.width ?? 460);
  const sheets = [];
  let items;
  if (flags.manifest) {
    const manifest = JSON.parse(fs.readFileSync(path.resolve(root, flags.manifest), 'utf8').replace(/^\uFEFF/, ''));
    const only = new Set(String(flags.slug ?? '').split(',').map((s) => s.trim()).filter(Boolean));
    const index = manifest.images.filter(
      (item) => (!flags.kind || item.kind === flags.kind) && (only.size === 0 || only.has(item.slug)),
    );
    if (index.length === 0) throw new Error('по этому фильтру в манифесте нет ни одной записи');
    const background = manifest.style?.background ?? {};
    const themes = [
      { key: 'light', file: (item) => item.file, bg: background.light ?? '#f7f7f8', color: '#18181b', label: 'светлая' },
      { key: 'dark', file: (item) => item.fileDark, bg: background.dark ?? '#0f0f12', color: '#f4f4f5', label: 'тёмная' },
    ];
    const outDir = path.resolve(root, flags['out-dir'] ?? path.join('_tmp', 'hero-sheets'));
    const prefix = flags.name ?? (flags.kind ?? 'all');
    const perSheet = Number(flags['per-sheet'] ?? 6);
    const cols = Number(flags.cols ?? perSheet);
    const exists = (file) => Boolean(file) && fs.existsSync(path.join(root, 'site', 'public', file));
    // Лист строится только из готовых картинок: недостающие перечисляем, а не рисуем пустые клетки.
    const missing = index.flatMap((item) =>
      themes.filter((theme) => !exists(theme.file(item))).map((theme) => `${item.slug} (${theme.label}: нет файла ${theme.file(item) ?? '—'})`),
    );
    if (missing.length > 0) throw new Error(missing.join('; '));
    for (let i = 0; i < index.length; i += perSheet) {
      const group = index.slice(i, i + perSheet);
      const sheetItems = themes.flatMap((theme) =>
        group.map((item, at) => ({
          file: path.join(root, 'site', 'public', theme.file(item)),
          label: `${i + at + 1} · ${item.slug} · ${theme.label}`,
          background: theme.bg,
          color: theme.color,
        })),
      );
      const out = path.join(outDir, `${prefix}-sheet-${Math.floor(i / perSheet) + 1}.png`);
      sheets.push(await buildSheet({ items: sheetItems, out, cols, width, background: '#808080' }));
    }
  } else {
    const files = String(flags.files ?? '').split(',').map((f) => f.trim()).filter(Boolean);
    const labels = String(flags.labels ?? '').split(';').map((l) => l.trim());
    items = files.map((file, i) => ({ file: path.resolve(root, file), label: labels[i] }));
    const out = path.resolve(root, flags.out ?? path.join('_tmp', 'hero-sheets', 'sheet-1.png'));
    const sheet = await buildSheet({ items, out, cols: Number(flags.cols ?? 4), width, background: flags.background ?? '#d4d4d8' });
    sheets.push(sheet);
  }
  process.stdout.write(
    `${JSON.stringify({ ok: true, sheets: sheets.map((s) => ({ file: path.relative(root, s.out).replace(/\\/g, '/'), width: s.width, height: s.height, items: s.items })) })}\n`,
  );
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  main().catch((error) => {
    process.stdout.write(`${JSON.stringify({ ok: false, error: error.message })}\n`);
    process.exitCode = 1;
  });
}
