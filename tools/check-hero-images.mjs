#!/usr/bin/env node
// check-hero-images.mjs — детерминированная приёмка hero-иллюстраций
// (data-site/hero-images.json → site/public/img/…), без участия модели.
//
//   node tools/check-hero-images.mjs [--kind top|article|home] [--slug a,b] [--dist site/dist]
//
// По каждой записи манифеста и каждой теме (светлая — file, тёмная — fileDark):
//  1) файл site/public/<file> существует, это WebP с размером style.size;
//  2) вес в разумных пределах (8 КБ — 400 КБ);
//  3) фон совпадает с фоном страницы этой темы по всем четырём кромкам кадра —
//     иначе на странице виден прямоугольник картинки (в тёмной теме — светлая
//     плашка или светлый «пол»);
//  4) картинка соответствует теме: тёмная в целом тёмная и без больших светлых
//     пятен, светлая — светлая;
//  5) палитра: доля насыщенных цветов вне style.palette.allowedHue («чужих»
//     оттенков) не выше maxStrayShare, доля лаймового акцента в пределах
//     minAccentShare…maxAccentShare — это то, что держит серию в цветах сайта;
//  6) с --dist: на каждой странице ровно две hero-картинки — file и fileDark —
//     с теми же width, height и alt, что в манифесте, оба файла есть в dist, и
//     ни одна страница в dist не ссылается на отсутствующий /img/. Страницы, у
//     которых какого-то из вариантов ещё нет, перечисляются в dist.withoutImage.
//
// stdout — одна строка JSON со сводкой; exit 1, если есть провалы.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const sharp = createRequire(path.join(root, 'site', 'package.json'))('sharp');

const SAMPLE_W = 384;
const SAMPLE_H = 256;
// Ниже этой разницы каналов цвет считаем ахроматическим: серые тона сайта и шум сжатия.
const NEUTRAL_CHROMA = 16;
// Тёплые серые (беж, шампань) до этой насыщенности — тоже нейтральные тона серии;
// настоящая «чужая» краска (коричневый, синий, красный) заметно насыщеннее.
const WARM_NEUTRAL_CHROMA = 45;
// Разница каналов фона, до которой прямоугольник картинки на странице не виден.
const BG_TOLERANCE = 6;
// Для нижней и боковых кромок допуск строже: светлый «пол» тёмной сцена на +7…+14
// уровней уже читается светлым прямоугольником на тёмной странице.
const BG_EDGE_TOLERANCE = 4;
const SIDE_LABEL = { bottom: 'нижняя', left: 'левая', right: 'правая' };
// Светлость (0–255): светлый пиксель от 200, тёмный до 50.
const L_BRIGHT = 200;
const L_DARK = 50;
const THEMES = ['light', 'dark'];
// Виды записей манифеста: без --kind проверяются все.
const KINDS = { top: ['top'], article: ['article'], home: ['home'] };

const flags = {};
for (let i = 2; i < process.argv.length; i += 1) {
  const arg = process.argv[i];
  if (arg.startsWith('--')) {
    const next = process.argv[i + 1];
    if (next === undefined || next.startsWith('--')) flags[arg.slice(2)] = true;
    else {
      flags[arg.slice(2)] = next;
      i += 1;
    }
  }
}

const readJson = (file) => JSON.parse(fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
const rel = (file) => path.relative(root, file).replace(/\\/g, '/');
const list = (value) => (typeof value === 'string' ? value.split(',').map((s) => s.trim()).filter(Boolean) : []);
const luma = (r, g, b) => 0.2126 * r + 0.7152 * g + 0.0722 * b;

function hexRgb(hex) {
  const value = String(hex ?? '').replace('#', '');
  if (!/^[0-9a-f]{6}$/i.test(value)) return null;
  return [0, 2, 4].map((at) => parseInt(value.slice(at, at + 2), 16));
}

function hue(r, g, b) {
  const max = Math.max(r, g, b);
  const delta = max - Math.min(r, g, b);
  if (delta === 0) return 0;
  let h;
  if (max === r) h = (60 * (g - b)) / delta;
  else if (max === g) h = 60 * (2 + (b - r) / delta);
  else h = 60 * (4 + (r - g) / delta);
  return h < 0 ? h + 360 : h;
}

async function measure(file, allowedHue) {
  const { data, info } = await sharp(file)
    .flatten({ background: '#ffffff' })
    .resize(SAMPLE_W, SAMPLE_H, { fit: 'fill' })
    .removeAlpha()
    .raw()
    .toBuffer({ resolveWithObject: true });
  const pixels = info.width * info.height;
  let accent = 0;
  let stray = 0;
  let lumaSum = 0;
  let bright = 0;
  const [hMin, hMax] = allowedHue;
  for (let p = 0; p < pixels; p += 1) {
    const i = p * info.channels;
    const r = data[i];
    const g = data[i + 1];
    const b = data[i + 2];
    const chroma = Math.max(r, g, b) - Math.min(r, g, b);
    let accentPixel = false;
    if (chroma >= NEUTRAL_CHROMA) {
      const h = hue(r, g, b);
      if (h >= hMin && h <= hMax) accentPixel = true;
      else if (!(h >= 15 && h < hMin && chroma <= WARM_NEUTRAL_CHROMA)) stray += 1;
    }
    if (accentPixel) accent += 1;
    const l = luma(r, g, b);
    lumaSum += l;
    // Светлым пятном считаем только не-лаймовый пиксель: сам акцент в тёмной теме яркий.
    if (l >= L_BRIGHT && !accentPixel) bright += 1;
  }
  // Фон сцены — верхняя полоса кадра (те же пиксели, что правит генератор), а
  // ещё низ и бока: светлый «пол» тёмной сцены виден на странице прямоугольником
  // именно по нижней и боковой кромкам.
  const stripMedian = (pick) => {
    const pixels = [];
    for (let y = 0; y < info.height; y += 1) {
      for (let x = 0; x < info.width; x += 1) {
        if (!pick(x, y)) continue;
        const i = (y * info.width + x) * info.channels;
        pixels.push([data[i], data[i + 1], data[i + 2]]);
      }
    }
    return [0, 1, 2].map((c) => {
      const values = pixels.map((rgb) => rgb[c]).sort((a, b) => a - b);
      return values[Math.floor(values.length / 2)];
    });
  };
  const innerX = (x, from, to) => x >= info.width * from && x < info.width * to;
  const innerY = (y, from, to) => y >= info.height * from && y < info.height * to;
  const edges = {
    top: stripMedian((x, y) => y < 4 && innerX(x, 0.1, 0.9)),
    bottom: stripMedian((x, y) => y >= info.height - 4 && innerX(x, 0.1, 0.9)),
    left: stripMedian((x, y) => x < 4 && innerY(y, 0.1, 0.9)),
    right: stripMedian((x, y) => x >= info.width - 4 && innerY(y, 0.1, 0.9)),
  };
  const bg = edges.top;
  let offBg = 0;
  for (let p = 0; p < pixels; p += 1) {
    const i = p * info.channels;
    if (Math.abs(data[i] - bg[0]) + Math.abs(data[i + 1] - bg[1]) + Math.abs(data[i + 2] - bg[2]) > 48) offBg += 1;
  }
  return {
    accentShare: accent / pixels,
    strayShare: stray / pixels,
    brightShare: bright / pixels,
    meanLuma: lumaSum / pixels,
    coverage: offBg / pixels,
    background: `#${bg.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('')}`,
    edges: Object.fromEntries(Object.entries(edges).map(([side, rgb]) => [side, rgb.map((v) => Math.round(v))])),
  };
}

function decodeAlt(value) {
  return value
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&');
}

function walk(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, out);
    else out.push(full);
  }
  return out;
}

// Атрибуты одного тега <img …>.
function imgAttrs(tag) {
  return Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]*)"/g)].map((m) => [m[1], m[2]]));
}

async function main() {
  const manifestPath = path.resolve(root, flags.manifest ?? path.join('data-site', 'hero-images.json'));
  const manifest = readJson(manifestPath);
  const style = manifest.style ?? {};
  const palette = style.palette ?? {};
  const allowedHue = Array.isArray(palette.allowedHue) ? palette.allowedHue.map(Number) : [62, 100];
  const maxStrayShare = Number(palette.maxStrayShare ?? 0.03);
  const minAccentShare = Number(palette.minAccentShare ?? 0.01);
  const maxAccentShare = Number(palette.maxAccentShare ?? 0.35);
  const size = style.size ?? { width: 1536, height: 1024 };
  const background = style.background ?? {};
  const expectedBg = {
    light: hexRgb(background.light) ?? [247, 247, 248],
    dark: hexRgb(background.dark) ?? [15, 15, 18],
  };

  const kinds = Object.hasOwn(KINDS, flags.kind) ? KINDS[flags.kind] : ['top', 'article', 'home'];
  const only = new Set(list(flags.slug));
  const entries = manifest.images.filter((item) => kinds.includes(item.kind) && (only.size === 0 || only.has(item.slug)));

  const metrics = {};
  const failed = [];
  const warnings = [];

  await Promise.all(
    entries.flatMap((entry) =>
      THEMES.map(async (theme) => {
        const id = `${entry.kind}/${entry.slug} (${theme})`;
        const problems = [];
        const file = theme === 'dark' ? entry.fileDark : entry.file;
        if (!file) {
          failed.push({ id, problems: [`в записи нет пути картинки для темы ${theme}`] });
          return;
        }
        const full = path.join(root, 'site', 'public', file);
        if (!fs.existsSync(full)) {
          failed.push({ id, problems: [`нет файла site/public/${file}`] });
          return;
        }
        try {
          const meta = await sharp(full).metadata();
          const bytes = fs.statSync(full).size;
          const m = await measure(full, allowedHue);
          metrics[id] = {
            bytes,
            width: meta.width,
            height: meta.height,
            ...Object.fromEntries(
              Object.entries(m)
                .filter(([k]) => k !== 'background' && k !== 'edges')
                .map(([k, v]) => [k, Math.round(v * 100) / 100]),
            ),
            background: m.background,
          };
          if (meta.format !== 'webp') problems.push(`формат ${meta.format}, ожидался webp`);
          if (meta.width !== size.width || meta.height !== size.height) {
            problems.push(`размер ${meta.width}×${meta.height}, ожидался ${size.width}×${size.height}`);
          }
          if (bytes < 8 * 1024) problems.push(`слишком лёгкий файл: ${bytes} Б (пустая или битая картинка)`);
          if (bytes > 400 * 1024) problems.push(`слишком тяжёлый файл: ${Math.round(bytes / 1024)} КБ`);
          const bgDelta = Math.max(...m.background.match(/[0-9a-f]{2}/gi).map((v, i) => Math.abs(parseInt(v, 16) - expectedBg[theme][i])));
          if (bgDelta > BG_TOLERANCE) {
            problems.push(`фон ${m.background} отличается от фона страницы (${background[theme] ?? expectedBg[theme]}) на ${bgDelta}: на странице будет виден прямоугольник картинки`);
          }
          for (const side of ['bottom', 'left', 'right']) {
            const delta = Math.max(...m.edges[side].map((v, i) => Math.abs(v - expectedBg[theme][i])));
            if (delta > BG_EDGE_TOLERANCE) {
              problems.push(`${SIDE_LABEL[side]} кромка фона (${m.edges[side].join(',')}) отходит от фона страницы (${expectedBg[theme].join(',')}) на ${delta}: на странице виден край картинки`);
            }
          }
          if (theme === 'dark' && (m.meanLuma > 80 || m.brightShare > 0.03)) {
            problems.push(`«тёмная» картинка светлая: средняя светлость ${Math.round(m.meanLuma)}, светлые пиксели ${(m.brightShare * 100).toFixed(1)}% — на тёмной странице выйдет светлая плашка`);
          }
          if (theme === 'light' && m.meanLuma < 150) {
            problems.push(`«светлая» картинка тёмная: средняя светлость ${Math.round(m.meanLuma)}`);
          }
          if (m.strayShare > maxStrayShare) {
            problems.push(`чужой оттенок: ${(m.strayShare * 100).toFixed(1)}% пикселей вне палитры (лимит ${(maxStrayShare * 100).toFixed(1)}%)`);
          }
          if (m.accentShare < minAccentShare) {
            problems.push(`нет акцента: ${(m.accentShare * 100).toFixed(2)}% пикселей цвета lime (нужно от ${(minAccentShare * 100).toFixed(1)}%)`);
          }
          if (m.accentShare > maxAccentShare) {
            problems.push(`слишком много акцента: ${(m.accentShare * 100).toFixed(0)}% пикселей lime (лимит ${(maxAccentShare * 100).toFixed(0)}%)`);
          }
          if (m.coverage < 0.08) warnings.push({ id, text: `рисунок занимает всего ${(m.coverage * 100).toFixed(0)}% кадра` });
          if (m.coverage > 0.7) warnings.push({ id, text: `рисунок занимает ${(m.coverage * 100).toFixed(0)}% кадра — мало воздуха` });
        } catch (error) {
          problems.push(`не читается: ${error.message}`);
        }
        if (problems.length > 0) failed.push({ id, problems });
      }),
    ),
  );

  const dist = { checked: false };
  if (flags.dist) {
    const distDir = path.resolve(root, flags.dist);
    dist.checked = true;
    dist.pages = 0;
    dist.problems = [];
    // Страницы без готовой картинки отмечаются отдельно: собранная страница без
    // иллюстрации — не дефект вёрстки, отсутствующие файлы уже перечислены выше.
    dist.withoutImage = [];
    for (const entry of entries) {
      const publicFiles = [entry.file, entry.fileDark].map((file) => path.join(root, 'site', 'public', file ?? ''));
      if (publicFiles.some((file) => !fs.existsSync(file))) {
        dist.withoutImage.push(`${entry.kind}/${entry.slug}`);
        continue;
      }
      // Топ собран в top/<slug>/, статья — в articles/<slug>/, главная — в корне dist.
      const pageDir = entry.kind === 'home' ? [] : [entry.kind === 'top' ? 'top' : 'articles', entry.slug];
      const page = path.join(distDir, ...pageDir, 'index.html');
      if (!fs.existsSync(page)) {
        dist.problems.push(`${rel(page)} не собрана`);
        continue;
      }
      dist.pages += 1;
      const html = fs.readFileSync(page, 'utf8');
      const tags = [...html.matchAll(/<img\b[^>]*>/g)].map((m) => m[0]);
      for (const [theme, file] of [['light', entry.file], ['dark', entry.fileDark]]) {
        if (!file) {
          dist.problems.push(`${rel(page)}: в записи нет пути картинки для темы ${theme}`);
          continue;
        }
        const mine = tags.filter((tag) => imgAttrs(tag).src === `/${file}`);
        if (mine.length !== 1) {
          dist.problems.push(`${rel(page)}: hero-картинок ${file} ${mine.length}, ожидалась 1`);
          continue;
        }
        const attrs = imgAttrs(mine[0]);
        if (attrs.width !== String(size.width) || attrs.height !== String(size.height)) {
          dist.problems.push(`${rel(page)}: ${file} — width/height="${attrs.width}"/${attrs.height}"`);
        }
        if (decodeAlt(attrs.alt ?? '') !== entry.alt) dist.problems.push(`${rel(page)}: ${file} — alt отличается от манифеста`);
        if (!fs.existsSync(path.join(distDir, file))) dist.problems.push(`${rel(page)}: в dist нет файла ${file}`);
      }
    }
    // Ни одна собранная страница не должна ссылаться на отсутствующий /img/.
    if (fs.existsSync(distDir)) {
      for (const file of walk(distDir).filter((f) => /\.html?$/i.test(f))) {
        for (const m of fs.readFileSync(file, 'utf8').matchAll(/src="(\/img\/[^"]+)"/g)) {
          if (!fs.existsSync(path.join(distDir, m[1].slice(1)))) {
            dist.problems.push(`${rel(file)}: ссылка на отсутствующий ${m[1]}`);
          }
        }
      }
    }
    for (const problem of dist.problems) failed.push({ id: 'dist', problems: [problem] });
  }

  const ok = failed.length === 0;
  process.stdout.write(
    `${JSON.stringify({ ok, checked: entries.length, failed, warnings, metrics, dist })}\n`,
  );
  process.exitCode = ok ? 0 : 1;
}

main().catch((error) => {
  process.stdout.write(`${JSON.stringify({ ok: false, error: error.message })}\n`);
  process.exitCode = 1;
});
