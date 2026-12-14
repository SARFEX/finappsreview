#!/usr/bin/env node
// hero-images.mjs — hero-иллюстрации страниц топов, статей и главной (та же схема,
// что у generate-og.mjs: данные в data-site/, результат в site/public/).
//
// Источник правды — манифест data-site/hero-images.json:
//   style  — выбранное направление стиля (direction → directions[…]: мастер-промпт
//            для светлой и тёмной темы, байт-в-байт одинаковый для всей серии —
//            меняться может только subject), фон страницы по темам, размер и
//            параметры модели;
//   images — по записи на страницу (kind, slug, file, fileDark, subject, alt, hint).
//
// У каждой страницы две картинки одного сюжета: file — для светлой темы, fileDark —
// для тёмной. На странице показывается одна, по html[data-theme]. Фон обеих
// приводится к фону страницы своей темы, поэтому на странице не видно прямоугольника
// картинки и в тёмной теме не появляется светлая плашка.
//
//   node tools/hero-images.mjs generate --kind top --slug <slug>[,<slug>] [--theme light,dark] [--force] [--concurrency 3]
//        Рисует картинки выбранных страниц и пишет site/public/<file> и <fileDark>
//        (WebP, размер из style.size). Промпт = мастер-промпт темы + subject + hint.
//        Существующий файл не перерисовывается без --force. Запись в манифесте
//        обновляется (attempts, generated) под файловой блокировкой, поэтому
//        разные картинки можно генерировать параллельно.
//   node tools/hero-images.mjs generate --kind top|article|home [--force] [--concurrency 3]
//        Всю серию топов (или статей: --kind article; главной: --kind home; без --kind — всё).
//   node tools/hero-images.mjs record --patch '<json>'
//        Вливает правки в записи манифеста: элементы images сливаются по kind+slug,
//        прочие ключи верхнего уровня заменяются. Так пишутся уточнённый subject/hint
//        после рецензии и итоговый статус картинки.
//
// Ключ API — файл --key-file (по умолчанию _tmp/hero-images.key, вне git; внутри
// одна строка с ключом) либо переменная окружения IMAGE_API_KEY.
// stdout — одна строка JSON с результатом, дневник — в stderr.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const siteRequire = createRequire(path.join(root, 'site', 'package.json'));
// sharp — транзитивная зависимость Astro, берём из site/node_modules.
const sharp = siteRequire('sharp');

const ENDPOINT = 'https://proxy.sarfex.dev/v1/images/generations';
const MODEL = 'cx/gpt-image-2.6-sunburst';
const THEMES = ['light', 'dark'];
const DEFAULT_SIZE = { width: 1536, height: 1024 };
// Формат ответа — SSE, картинка приходит в событии done (data[0].b64_json).
// prompt_extend включён: модель дописывает промпт, и картинка получается
// выразительнее. Водяного знака нет: в углу кадра он был бы чужим элементом.
const DEFAULT_PARAMS = {
  n: 1,
  size: '1536x1024',
  quality: 'high',
  background: 'opaque',
  image_detail: 'high',
  output_format: 'png',
  watermark: false,
  prompt_extend: true,
};
const REQUEST_TIMEOUT_MS = 150_000;
const MAX_ATTEMPTS = 4;
const WEBP_QUALITY = 92;
// Подгонка фона: пиксели не дальше NEAR от фона картинки сдвигаются целиком, дальше
// FAR — не трогаются; между ними сдвиг угасает, так что объекты не меняются.
const BG_NEAR = 8;
const BG_FAR = 36;

const log = (...args) => console.error(`[hero-images] ${args.join(' ')}`);
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const oneLine = (value) => String(value ?? '').replace(/\s+/g, ' ').trim();

function parseArgs(argv) {
  const flags = {};
  const positional = [];
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg.startsWith('--')) {
      const key = arg.slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith('--')) flags[key] = true;
      else {
        flags[key] = next;
        i += 1;
      }
    } else {
      positional.push(arg);
    }
  }
  return { flags, positional };
}

function emit(result) {
  process.stdout.write(`${JSON.stringify(result)}\n`);
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
}

function writeJsonAtomic(file, data) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const tmp = `${file}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, `${JSON.stringify(data, null, 2)}\n`);
  fs.renameSync(tmp, file);
}

// Файловая блокировка «создать-исключительно»: параллельные генераторы пишут
// каждую свою запись манифеста через «прочитал-изменил-записал». Блокировку старше
// 60 с (упавший процесс) считаем битой и убираем.
async function withLock(file, fn) {
  const lock = `${file}.lock`;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  for (let i = 0; ; i += 1) {
    try {
      fs.closeSync(fs.openSync(lock, 'wx'));
      break;
    } catch (error) {
      if (error.code !== 'EEXIST') throw error;
      try {
        if (Date.now() - fs.statSync(lock).mtimeMs > 60_000) {
          fs.unlinkSync(lock);
          continue;
        }
      } catch {
        // блокировку уже сняли — пробуем снова
      }
      if (i > 1200) throw new Error(`не дождался блокировки ${lock}`);
      await sleep(50);
    }
  }
  try {
    return fn();
  } finally {
    try {
      fs.unlinkSync(lock);
    } catch {
      // уже снята
    }
  }
}

function readKey(flags) {
  const fromEnv = process.env.IMAGE_API_KEY;
  if (fromEnv) return fromEnv.trim();
  const file = flags['key-file']
    ? path.resolve(root, flags['key-file'])
    : path.join(root, '_tmp', 'hero-images.key');
  if (!fs.existsSync(file)) {
    throw new Error(
      `нет ключа API: создайте ${path.relative(root, file)} (одна строка с ключом, каталог вне git) или задайте IMAGE_API_KEY`,
    );
  }
  return fs.readFileSync(file, 'utf8').trim();
}

// SSE: интересует только событие done; progress-события опускаем.
function parseDone(text) {
  let current = '';
  let fallback = null;
  for (const line of text.split(/\r?\n/)) {
    if (line.startsWith('event:')) {
      current = line.slice(6).trim();
      continue;
    }
    if (!line.startsWith('data:')) continue;
    let json;
    try {
      json = JSON.parse(line.slice(5).trim());
    } catch {
      continue;
    }
    if (Array.isArray(json.data)) fallback = json;
    if (current === 'done') return json;
  }
  return fallback;
}

async function requestImage(key, params) {
  let lastError;
  for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt += 1) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
    try {
      const response = await fetch(ENDPOINT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${key}`,
          Accept: 'text/event-stream',
        },
        body: JSON.stringify({ model: MODEL, ...params }),
        signal: controller.signal,
      });
      const text = await response.text();
      if (!response.ok) {
        const error = new Error(`HTTP ${response.status}: ${text.slice(0, 300)}`);
        error.status = response.status;
        error.retryAfter = Number(response.headers.get('retry-after'));
        throw error;
      }
      const done = parseDone(text);
      const item = done?.data?.[0];
      if (!item?.b64_json) throw new Error(`в ответе нет картинки: ${text.slice(0, 300)}`);
      return {
        png: Buffer.from(item.b64_json, 'base64'),
        generationId: item.generation_id ?? null,
      };
    } catch (error) {
      lastError = error;
      if (attempt === MAX_ATTEMPTS) break;
      // Лимит запросов ждём дольше и уважаем Retry-After; остальное — линейный backoff.
      const waitMs = error.status === 429
        ? Math.max((error.retryAfter || 0) * 1000, 15_000 * attempt)
        : 5_000 * attempt;
      log(`попытка ${attempt} не удалась (${error.message}); повтор через ${Math.round(waitMs / 1000)} с`);
      await sleep(waitMs);
    } finally {
      clearTimeout(timer);
    }
  }
  throw lastError;
}

function parseRgb(hex) {
  const value = String(hex ?? '').replace('#', '');
  if (!/^[0-9a-f]{6}$/i.test(value)) throw new Error(`цвет фона должен быть #rrggbb, получил «${hex}»`);
  return [0, 2, 4].map((at) => parseInt(value.slice(at, at + 2), 16));
}

function findEntry(manifest, kind, slug) {
  const entry = manifest.images.find((item) => item.kind === kind && item.slug === slug);
  if (!entry) throw new Error(`в манифесте нет записи ${kind}/${slug}`);
  return entry;
}

function themeFile(entry, theme) {
  return theme === 'dark' ? entry.fileDark : entry.file;
}

// Мастер-промпт выбранного направления для темы: style.direction → directions.
function masterPrompt(style, theme) {
  const key = oneLine(style.direction);
  const master = style.directions?.[key]?.masterPrompt?.[theme];
  if (!oneLine(master)) throw new Error(`в манифесте нет мастер-промпта style.directions.${key || '<пусто>'}.masterPrompt.${theme}`);
  return oneLine(master);
}

function buildPrompt(style, entry, theme, hint) {
  return [
    masterPrompt(style, theme),
    `SUBJECT OF THIS ILLUSTRATION: ${oneLine(entry.subject)}`,
    hint ? `DIRECTION FOR THIS VARIANT: ${oneLine(hint)}` : '',
  ]
    .filter(Boolean)
    .join('\n\n');
}

// Подгоняет фон картинки под фон страницы: модель рисует фон «почти» того же цвета,
// и на странице виден прямоугольник. Пиксели, близкие к фону картинки, сдвигаем на
// разницу фонов; чем дальше пиксель от фона, тем меньше сдвиг — объекты не трогаем.
async function normalizeBg(png, target) {
  const { data, info } = await sharp(png).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const { width, height, channels } = info;
  // Фон сцены — верхняя полоса кадра: туда объекты обычно не заходят.
  const sample = [];
  for (let y = 0; y < 16; y += 1) {
    for (let x = Math.round(width * 0.1); x < Math.round(width * 0.9); x += 8) {
      sample.push(y * width * channels + x * channels);
    }
  }
  const bg = [0, 1, 2].map((c) => {
    const values = sample.map((offset) => data[offset + c]).sort((a, b) => a - b);
    return values[Math.floor(values.length / 2)];
  });
  const shift = target.map((value, c) => value - bg[c]);
  for (let i = 0; i < data.length; i += channels) {
    let distance = 0;
    for (let c = 0; c < 3; c += 1) distance = Math.max(distance, Math.abs(data[i + c] - bg[c]));
    if (distance >= BG_FAR) continue;
    const weight = distance <= BG_NEAR ? 1 : (BG_FAR - distance) / (BG_FAR - BG_NEAR);
    for (let c = 0; c < 3; c += 1) data[i + c] = Math.max(0, Math.min(255, data[i + c] + shift[c] * weight));
  }
  return sharp(data, { raw: { width, height, channels } }).png().toBuffer();
}

// API не всегда выдерживает запрошенный размер (бывает 16:9 и даже квадрат).
// Широкое кадрируем по бокам до пропорции серии — объекты в центре; узкое
// дополняем фоном страницы с боков. Затем приводим к размеру серии.
async function fitFrame(png, target, size) {
  const meta = await sharp(png).metadata();
  const ratio = size.width / size.height;
  if (meta.width / meta.height > ratio) {
    const cropWidth = Math.round(meta.height * ratio);
    return sharp(png)
      .extract({ left: Math.round((meta.width - cropWidth) / 2), top: 0, width: cropWidth, height: meta.height })
      .png()
      .toBuffer();
  }
  if (meta.width / meta.height < ratio) {
    const canvasWidth = Math.round(meta.height * ratio);
    const input = await sharp(png).removeAlpha().png().toBuffer();
    return sharp({
      create: {
        width: canvasWidth,
        height: meta.height,
        channels: 3,
        background: { r: target[0], g: target[1], b: target[2] },
      },
    })
      .composite([{ input, left: Math.round((canvasWidth - meta.width) / 2), top: 0 }])
      .png()
      .toBuffer();
  }
  return png;
}

async function generateOne(flags, manifestPath, kind, slug, theme) {
  const manifest = readJson(manifestPath);
  const style = manifest.style ?? {};
  const entry = findEntry(manifest, kind, slug);
  const file = themeFile(entry, theme);
  if (!file) throw new Error(`у ${kind}/${slug} нет пути картинки для темы ${theme}`);
  const out = path.join(root, 'site', 'public', file);
  const size = style.size ?? DEFAULT_SIZE;
  if (!flags.force && fs.existsSync(out)) {
    const meta = await sharp(out).metadata();
    return { ok: true, skipped: true, kind, slug, theme, file, width: meta.width, height: meta.height, bytes: fs.statSync(out).size };
  }
  if (!oneLine(entry.subject ?? flags.subject)) throw new Error(`у ${kind}/${slug} пуст subject`);
  const target = parseRgb(style.background?.[theme] ?? '#f7f7f8');
  const subject = oneLine(flags.subject ?? entry.subject);
  const hint = oneLine(flags.hint ?? entry.hint);

  const params = { ...DEFAULT_PARAMS, ...(style.params ?? {}), prompt: buildPrompt(style, entry, theme, hint) };
  const started = Date.now();
  log(`${kind}/${slug} (${theme}): генерирую${hint ? ' (с уточнением)' : ''}…`);
  const result = await requestImage(readKey(flags), params);
  const source = await sharp(result.png).metadata();
  const normalized = await normalizeBg(result.png, target);
  const fitted = await fitFrame(normalized, target, size);
  const webp = await sharp(fitted).resize(size.width, size.height, { fit: 'fill' }).webp({ quality: WEBP_QUALITY, effort: 6 }).toBuffer();
  const meta = await sharp(webp).metadata();

  fs.mkdirSync(path.dirname(out), { recursive: true });
  const tmp = `${out}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, webp);
  fs.renameSync(tmp, out);

  await withLock(manifestPath, () => {
    const current = readJson(manifestPath);
    const targetEntry = findEntry(current, kind, slug);
    targetEntry.subject = subject;
    if (hint) targetEntry.hint = hint;
    targetEntry.attempts = (targetEntry.attempts ?? 0) + 1;
    // Перерисованная картинка ещё не принята: статус и alt-правки прошлой версии не переносим.
    delete targetEntry.status;
    delete targetEntry.review;
    targetEntry.generated = {
      ...(targetEntry.generated ?? {}),
      [theme]: {
        at: new Date().toISOString().slice(0, 19),
        generationId: result.generationId,
        source: `${source.width}x${source.height}`,
        bytes: webp.length,
      },
    };
    writeJsonAtomic(manifestPath, current);
  });
  log(`${kind}/${slug} (${theme}): готово, ${meta.width}×${meta.height}, ${Math.round(webp.length / 1024)} КБ за ${Math.round((Date.now() - started) / 1000)} с`);
  return {
    ok: true,
    skipped: false,
    kind,
    slug,
    theme,
    file,
    width: meta.width,
    height: meta.height,
    bytes: webp.length,
    seconds: Math.round((Date.now() - started) / 100) / 10,
  };
}

async function cmdGenerate(flags) {
  const manifestPath = path.resolve(root, flags.manifest ?? path.join('data-site', 'hero-images.json'));
  const manifest = readJson(manifestPath);
  const kind = flags.kind;
  const only = typeof flags.slug === 'string' ? new Set(flags.slug.split(',').map((s) => s.trim()).filter(Boolean)) : null;
  const themes = THEMES.filter((theme) => !flags.theme || String(flags.theme).split(',').includes(theme));
  const selected = manifest.images.filter(
    (item) => (!kind || item.kind === kind) && (!only || only.has(item.slug)),
  );
  if (selected.length === 0) throw new Error('по этому фильтру в манифесте нет ни одной записи');
  if (only && selected.length !== only.size) throw new Error('часть слагов из --slug не найдена в манифесте');
  if (themes.length === 0) throw new Error('--theme: жду light, dark или light,dark');

  // Задача — одна страница в одной теме; пул ограниченной ширины не обрушивает API.
  const queue = selected.flatMap((item) => themes.map((theme) => ({ kind: item.kind, slug: item.slug, theme })));
  const results = [];
  const workers = Array.from({ length: Math.max(1, Math.min(queue.length, Number(flags.concurrency ?? 3))) }, async () => {
    for (let job; (job = queue.shift()); ) {
      try {
        results.push(await generateOne(flags, manifestPath, job.kind, job.slug, job.theme));
      } catch (error) {
        log(`${job.kind}/${job.slug} (${job.theme}): ОШИБКА ${error.message}`);
        results.push({ ok: false, ...job, error: error.message });
      }
    }
  });
  await Promise.all(workers);
  const failed = results.filter((r) => !r.ok);
  emit({ ok: failed.length === 0, results });
  return failed.length === 0 ? 0 : 1;
}

function applyPatch(manifest, patch) {
  for (const [key, value] of Object.entries(patch)) {
    if (key === 'images' && Array.isArray(value)) {
      for (const item of value) {
        if (!item?.kind || !item?.slug) throw new Error('record: у элемента images должны быть kind и slug');
        const target = findEntry(manifest, item.kind, item.slug);
        Object.assign(target, item);
      }
    } else if (key === 'style' && value && typeof value === 'object') {
      manifest.style = { ...(manifest.style ?? {}), ...value };
    } else {
      manifest[key] = value;
    }
  }
}

async function cmdRecord(flags, positional) {
  const manifestPath = path.resolve(root, flags.manifest ?? path.join('data-site', 'hero-images.json'));
  const raw = typeof flags.patch === 'string' ? flags.patch : positional.join(' ');
  if (!raw) throw new Error('record: нужен --patch <json>');
  let patch;
  try {
    patch = JSON.parse(raw);
  } catch (error) {
    throw new Error(`record: --patch не JSON (${error.message})`);
  }
  const summary = await withLock(manifestPath, () => {
    const manifest = readJson(manifestPath);
    applyPatch(manifest, patch);
    writeJsonAtomic(manifestPath, manifest);
    return {
      images: manifest.images.length,
      updated: Array.isArray(patch.images) ? patch.images.length : 0,
    };
  });
  emit({ ok: true, manifest: path.relative(root, manifestPath).replace(/\\/g, '/'), ...summary });
  return 0;
}

async function main() {
  const [command, ...rest] = process.argv.slice(2);
  const { flags, positional } = parseArgs(rest);
  if (command === 'generate') return cmdGenerate(flags);
  if (command === 'record') return cmdRecord(flags, positional);
  console.error('использование: hero-images.mjs <generate|record> […]');
  return 2;
}

main()
  .then((code) => {
    process.exitCode = code;
  })
  .catch((error) => {
    emit({ ok: false, error: error.message });
    process.exitCode = 1;
  });
