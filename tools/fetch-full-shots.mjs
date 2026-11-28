#!/usr/bin/env node
/**
 * fetch-full-shots.mjs — докачивает полные комплекты скриншотов из сторов.
 *
 * Цели: все приложения базы с appStoreUrl или googlePlayUrl. Порядок: сначала
 * приложения с уже существующими appScreenshots, потом остальные.
 *
 * App Store — основной путь: страница appStoreUrl (браузерный UA) → блок
 * <script type="application/json"> → shelfMapping["product_media_phone_"]
 * (новый формат; полку product_media_pad_ не берём). Резервный разбор старого
 * shoebox-media-api-cache. Запасной путь: itunes.apple.com/lookup?id= →
 * results[0].screenshotUrls — у Lookup жёсткий rate limit (~20 запросов/мин на
 * IP), поэтому такие запросы идут строго по очереди с паузой ≥3 с.
 *
 * Google Play — страница googlePlayUrl → блоки AF_initDataCallback (ds:5),
 * карусель скриншотов приложения. Отбрасываются иконка (og:image), квадратные
 * иконки рейтингов, фич-график (мета-размер 500x1024) и прочие одиночные
 * группы; телефонные портретные определяются по фактическим размерам скачанного
 * файла (мета-размеры в ds:5 «повёрнуты» — это бокс показа, не картинка).
 *
 * Файлы: site/public/shots/<slug>-<n>.jpg, нумерация с 1 по порядку в
 * источнике (после фильтров); существующие файлы не перекачиваются и не
 * удаляются никогда; проверка магических байт (JPEG/PNG/WebP) и размер ≥3 КБ.
 * Конкурентность ~10 (очередь Lookup — 1), таймауты 12 с, без ретраев.
 *
 * Чекпоинт data-site/shots-progress.json после каждого приложения; перезапуск
 * продолжает с места обрыва. В конце appScreenshots каждого целевого
 * приложения пересобирается из файлов на диске, database/apps.json
 * перезаписывается атомарно (tmp + rename) в формате JSON.stringify(apps, null, 1).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const appsPath = path.join(root, "database", "apps.json");
const shotsDir = path.join(root, "site", "public", "shots");
const progressPath = path.join(root, "data-site", "shots-progress.json");

const UA_BROWSER =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36";
const TIMEOUT_MS = 12000;
const POOL = 10;
const LOOKUP_PAUSE_MS = 3100; // ≥3 c между запросами к itunes.apple.com/lookup
const MIN_BYTES = 3072; // ≥3 КБ
const MAX_SHOTS = 15; // разумный предел комплектов сторов
const AS_WIDTH = 646; // mzstatic-шаблон: 646x0w → ~646x1400 (ретина при высоте 460px в галерее)
const GP_WIDTH = 646; // play-lh: суффикс =w646

const onlyIdx = process.argv.indexOf("--only");
const onlySlugs = onlyIdx >= 0 ? process.argv[onlyIdx + 1].split(",").filter(Boolean) : null;
const skipDb = process.argv.includes("--skip-db");

// ---------- утилиты ----------
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function fetchBuf(url, headers = {}) {
  try {
    const r = await fetch(url, {
      headers: { "User-Agent": UA_BROWSER, ...headers },
      redirect: "follow",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (!r.ok) return null;
    return Buffer.from(await r.arrayBuffer());
  } catch {
    return null;
  }
}

function writeAtomic(file, data) {
  const tmp = file + ".tmp";
  fs.writeFileSync(tmp, data);
  fs.renameSync(tmp, file);
}

// магические байты: JPEG / PNG / WebP
function imageFormat(buf) {
  if (buf.length >= 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff) return "jpeg";
  if (buf.length >= 8 && buf.subarray(0, 8).toString("hex") === "89504e470d0a1a0a") return "png";
  if (buf.length >= 12 && buf.subarray(0, 4).toString() === "RIFF" && buf.subarray(8, 12).toString() === "WEBP") return "webp";
  return null;
}

// фактические размеры изображения "WxH" или null
function imageDims(buf) {
  try {
    if (imageFormat(buf) === "jpeg") {
      let i = 2;
      while (i + 9 < buf.length) {
        if (buf[i] !== 0xff) { i++; continue; }
        const marker = buf[i + 1];
        if (marker === 0xff) { i++; continue; }
        if ((marker >= 0xd0 && marker <= 0xd9) || marker === 0x01) { i += 2; continue; }
        if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
          return { w: buf.readUInt16BE(i + 7), h: buf.readUInt16BE(i + 5) };
        }
        i += 2 + buf.readUInt16BE(i + 2);
      }
    } else if (imageFormat(buf) === "png") {
      return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
    } else if (imageFormat(buf) === "webp") {
      const t = buf.subarray(12, 16).toString();
      if (t === "VP8X") return { w: 1 + buf.readUIntLE(24, 3), h: 1 + buf.readUIntLE(27, 3) };
      if (t === "VP8 ") return { w: buf.readUIntLE(26, 2) & 0x3fff, h: buf.readUIntLE(28, 2) & 0x3fff };
      if (t === "VP8L" && buf[20] === 0x2f) {
        const val = buf.readUIntLE(21, 3);
        return { w: 1 + (val & 0x3fff), h: 1 + ((val >>> 14) & 0x3fff) };
      }
    }
  } catch { /* битый заголовок — не картинка */ }
  return null;
}

// ---------- чекпоинт ----------
let progress = { startedAt: new Date().toISOString(), updatedAt: null, processed: [], downloaded: 0, perApp: {} };
if (fs.existsSync(progressPath)) {
  try {
    const saved = JSON.parse(fs.readFileSync(progressPath, "utf8"));
    progress = { ...progress, ...saved, processed: Array.isArray(saved.processed) ? saved.processed : [] };
  } catch (e) {
    console.error("чекпоинт не читается, начинаем заново:", e.message);
  }
}
function saveProgress() {
  progress.updatedAt = new Date().toISOString();
  writeAtomic(progressPath, JSON.stringify(progress, null, 1));
}

// ---------- разбор страницы App Store (новый формат) ----------
function parseAppStorePage(html) {
  const block = /<script type="application\/json"[^>]*>([\s\S]*?)<\/script>/.exec(html);
  if (!block) return [];
  let data;
  try { data = JSON.parse(block[1]); } catch { return []; }
  const artworks = [];
  (function walk(node) {
    if (!node || typeof node !== "object") return;
    if (Array.isArray(node)) { for (const n of node) walk(n); return; }
    const sm = node.shelfMapping;
    if (sm && typeof sm === "object") {
      for (const [key, shelf] of Object.entries(sm)) {
        // только телефонная полка; iPad (product_media_pad_) не берём
        if (!/^product_media_phone/.test(key) || !shelf || !Array.isArray(shelf.items)) continue;
        for (const item of shelf.items) {
          const art = item && item.screenshot;
          if (art && typeof art.template === "string" && typeof art.width === "number" && typeof art.height === "number") {
            artworks.push(art);
          }
        }
      }
    }
    for (const v of Object.values(node)) walk(v);
  })(data);

  const seen = new Set();
  const shots = [];
  for (const art of artworks) {
    if (art.width >= art.height) continue; // ландшафтные не берём (мета = нативные размеры)
    const fmt = (art.variants && art.variants[0] && art.variants[0].format) === "png" ? "png" : "jpg";
    const url = art.template.replace("{w}", String(AS_WIDTH)).replace("{h}", "0").replace("{c}", "w").replace("{f}", fmt);
    if (seen.has(url)) continue;
    seen.add(url);
    shots.push({ url });
    if (shots.length >= MAX_SHOTS) break;
  }
  return shots;
}

// разбор старого shoebox-формата (запасной для страниц, где нет application/json-блока)
function parseAppStoreShoebox(html) {
  const block = /<script type="fastboot\/shoebox" id="shoebox-media-api-cache">([\s\S]*?)<\/script>/.exec(html);
  if (!block) return [];
  let outer;
  try { outer = JSON.parse(block[1]); } catch { return []; }
  const seen = new Set();
  const shots = [];
  for (const val of Object.values(outer)) {
    let v;
    try { v = JSON.parse(val); } catch { continue; }
    const list = v && Array.isArray(v.d) ? v.d : [];
    for (const s of list) {
      let obj;
      try { obj = JSON.parse(s); } catch { continue; }
      const sections = obj && obj.data && Array.isArray(obj.data.sectionData) ? obj.data.sectionData : [];
      for (const sec of sections) {
        for (const it of sec.items || []) {
          if (it.type && it.type !== "screenshot") continue;
          const fams = Array.isArray(it.deviceFamilies) ? it.deviceFamilies : null;
          if (fams && !fams.some((f) => /^iphone/i.test(String(f)))) continue; // iPad не берём
          const url = it.pictureUrl || it.url;
          if (typeof url !== "string" || !/mzstatic\.com/.test(url)) continue;
          const dim = /\/(\d+)x(\d+)(?:bb|w)?\.\w+$/.exec(url);
          if (dim && Number(dim[1]) >= Number(dim[2])) continue; // ландшафт по размеру в URL
          if (seen.has(url)) continue;
          seen.add(url);
          shots.push({ url });
        }
      }
    }
  }
  return shots.slice(0, MAX_SHOTS);
}

// ---------- разбор страницы Google Play ----------
const stripGpSuffix = (u) => u.split("=")[0];

function extractAFData(block) {
  const di = block.indexOf("data:");
  if (di < 0) return null;
  let i = di + 5;
  while (i < block.length && /\s/.test(block[i])) i++;
  if (block[i] !== "{" && block[i] !== "[") return null;
  const start = i;
  let depth = 0, inStr = false, esc = false;
  for (; i < block.length; i++) {
    const c = block[i];
    if (inStr) {
      if (esc) esc = false;
      else if (c === "\\") esc = true;
      else if (c === '"') inStr = false;
      continue;
    }
    if (c === '"') inStr = true;
    else if (c === "{" || c === "[") depth++;
    else if (c === "}" || c === "]") {
      depth--;
      if (depth === 0) return JSON.parse(block.slice(start, i + 1));
    }
  }
  return null;
}

function parseGooglePlayPage(html) {
  const ogMeta = /<meta property="og:image" content="([^"]+)"/.exec(html);
  const ogBase = ogMeta ? stripGpSuffix(ogMeta[1]) : null;
  const re = /AF_initDataCallback\((\{[\s\S]*?\})\);/g;
  let m;
  let best = [];
  while ((m = re.exec(html))) {
    if (!/key:\s*'ds:5'/.test(m[1])) continue; // карусель скриншотов приложения — в ds:5
    let data;
    try { data = extractAFData(m[1]); } catch { continue; }
    if (!data) continue;
    const groups = new Map();
    (function walk(node, path) {
      if (Array.isArray(node)) {
        // artwork-запись: [null, 2, [w, h], [null, null, url], ...]
        if (
          node.length >= 4 &&
          Array.isArray(node[2]) && typeof node[2][0] === "number" && typeof node[2][1] === "number" &&
          Array.isArray(node[3]) && typeof node[3]?.[2] === "string" && node[3][2].includes("play-lh.googleusercontent.com")
        ) {
          const [w, h] = node[2];
          const url = stripGpSuffix(node[3][2]);
          const bad =
            (ogBase && url === ogBase) || // иконка приложения (og:image)
            w === h || // квадратные иконки (приложение, рейтинги)
            (w === 500 && h === 1024) || (w === 1024 && h === 500); // фич-график
          if (!bad) {
            const g = path.replace(/\[\d+\]$/, "");
            if (!groups.has(g)) groups.set(g, []);
            groups.get(g).push({ url });
          }
        }
        node.forEach((x, i) => walk(x, path + "[" + i + "]"));
      } else if (node && typeof node === "object") {
        for (const v of Object.values(node)) walk(v, path);
      }
    })(data, "");
    for (const list of groups.values()) if (list.length > best.length) best = list; // крупнейшая группа = карусель
  }
  return best.slice(0, MAX_SHOTS);
}

// ---------- iTunes Lookup: очередь 1, пауза ≥3 c ----------
let lookupChain = Promise.resolve();
function lookupScreenshotUrls(id, country) {
  const task = lookupChain.then(async () => {
    await sleep(LOOKUP_PAUSE_MS);
    const cc = country || "us";
    const buf = await fetchBuf(`https://itunes.apple.com/lookup?id=${encodeURIComponent(id)}&country=${cc}&entity=software`);
    if (!buf) return [];
    let json;
    try { json = JSON.parse(buf.toString("utf8")); } catch { return []; }
    const res = json && Array.isArray(json.results) ? json.results[0] : null;
    const urls = res && Array.isArray(res.screenshotUrls) ? res.screenshotUrls : [];
    const seen = new Set();
    const shots = [];
    for (const url of urls) {
      if (typeof url !== "string") continue;
      const dim = /\/(\d+)x(\d+)(?:bb|w)\.(\w+)$/.exec(url);
      if (dim && Number(dim[1]) >= Number(dim[2])) continue; // ландшафт по URL не берём
      // подъём качества: 320x480bb → 646x0w (тот же файл, mzstatic-шаблон)
      const big = dim ? url.replace(/\/\d+x\d+(?:bb|w)\.\w+$/, `/${AS_WIDTH}x0w.${dim[3]}`) : url;
      if (seen.has(big)) continue;
      seen.add(big);
      shots.push({ url: big });
    }
    return shots.slice(0, MAX_SHOTS);
  });
  lookupChain = task.catch(() => []);
  return task;
}

// ---------- скачивание комплекта с пропуском существующих ----------
// Скачивает последовательно (вызывается внутри задачи пула, вложенный пул
// запрещён — иначе дедлок). Номер = позиция в источнике после фильтров
// источников; отбракованные по магическим байтам/размерам пропускаются.
async function downloadShots(slug, sourceShots) {
  let downloaded = 0;
  const numbers = [];
  let n = 0;
  for (const shot of sourceShots) {
    if (numbers.length >= MAX_SHOTS) break;
    n += 1; // номер по порядку в источнике
    const file = path.join(shotsDir, `${slug}-${n}.jpg`);
    if (fs.existsSync(file)) { numbers.push(n); continue; }
    const buf = await fetchBuf(shot.url, { Accept: "image/*" });
    if (!buf || buf.length < MIN_BYTES) continue;
    if (!imageFormat(buf)) continue;
    const d = imageDims(buf);
    if (!d || d.w >= d.h) continue; // берём только телефонные портретные
    fs.writeFileSync(file, buf);
    downloaded += 1;
    numbers.push(n);
  }
  return { downloaded, kept: numbers.length, numbers };
}

// ---------- пул конкурентности ----------
function makePool(limit) {
  let active = 0;
  const queue = [];
  const next = () => {
    if (active >= limit || queue.length === 0) return;
    active += 1;
    const { fn, resolve, reject } = queue.shift();
    fn().then(resolve, reject).finally(() => {
      active -= 1;
      next();
    });
  };
  return (fn) => new Promise((resolve, reject) => { queue.push({ fn, resolve, reject }); next(); });
}

// ---------- основная логика ----------
fs.mkdirSync(shotsDir, { recursive: true });

const raw = fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, "");
const apps = JSON.parse(raw);

const withExisting = [];
const withoutExisting = [];
for (const app of apps) {
  const hasStore = typeof app.appStoreUrl === "string" && /^https:\/\/apps\.apple\.com\//.test(app.appStoreUrl);
  const hasGp = typeof app.googlePlayUrl === "string" && /^https:\/\/play\.google\.com\//.test(app.googlePlayUrl);
  if (!hasStore && !hasGp) continue;
  (Array.isArray(app.appScreenshots) && app.appScreenshots.length > 0 ? withExisting : withoutExisting).push(app);
}
let targets = [...withExisting, ...withoutExisting];
if (onlySlugs) targets = targets.filter((a) => onlySlugs.includes(a.slug));

console.log(`целей: ${targets.length} (с существующими скриншотами: ${withExisting.length}, прочих: ${withoutExisting.length})`);
if (skipDb) console.log("режим теста: --only/--skip-db (чекпоинт и база не пишутся)");

const pool = makePool(POOL);
const processedSet = onlySlugs ? null : new Set(progress.processed);
const pending = targets.filter((a) => !processedSet || !processedSet.has(a.slug));
let done = 0;

async function processApp(app) {
  const info = { source: null, found: 0, kept: 0, downloaded: 0 };
  try {
    // 1) App Store: страница → shoebox → lookup (строго по очереди)
    let asShots = [];
    if (app.appStoreUrl) {
      const page = await fetchBuf(app.appStoreUrl, { Accept: "text/html" });
      if (page) {
        const html = page.toString("utf8");
        asShots = parseAppStorePage(html);
        if (asShots.length === 0) asShots = parseAppStoreShoebox(html);
        if (asShots.length > 0) info.source = "appstore-page";
      }
    }
    if (asShots.length === 0 && app.appStoreUrl) {
      const id = /\/id(\d+)/.exec(app.appStoreUrl)?.[1];
      if (id) {
        const country = /apps\.apple\.com\/([a-z]{2})\//.exec(app.appStoreUrl)?.[1] ?? "us";
        asShots = await lookupScreenshotUrls(id, country);
        if (asShots.length > 0) info.source = "appstore-lookup";
      }
    }

    // 2) Google Play: страница ds:5 (только если App Store не дал комплект)
    let gpShots = [];
    if (asShots.length === 0 && app.googlePlayUrl) {
      const page = await fetchBuf(app.googlePlayUrl, { Accept: "text/html" });
      if (page) {
        gpShots = parseGooglePlayPage(page.toString("utf8"));
        if (gpShots.length > 0) info.source = "googleplay-page";
      }
    }

    const shots = asShots.length > 0 ? asShots : gpShots;
    info.found = shots.length;
    if (shots.length > 0) {
      const res = await downloadShots(app.slug, shots);
      info.kept = res.kept;
      info.downloaded = res.downloaded;
    }
  } catch (e) {
    info.error = String(e && e.message ? e.message : e);
  }

  if (info.downloaded > 0) progress.downloaded += info.downloaded;
  progress.perApp[app.slug] = info;
  done += 1;
  if (processedSet) {
    processedSet.add(app.slug);
    progress.processed.push(app.slug);
    saveProgress(); // чекпоинт после каждого приложения
  }
  if (done % 25 === 0 || done === pending.length) {
    console.log(`обработано ${done}/${pending.length}; скачано файлов: ${progress.downloaded}`);
  }
}

await Promise.all(pending.map((app) => pool(() => processApp(app))));

// ---------- пересборка appScreenshots из файлов на диске ----------
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
let rebuilt = 0;
let appsNoShots = [];
for (const app of targets) {
  const re = new RegExp(`^${esc(app.slug)}-(\\d+)\\.jpg$`);
  const nums = fs
    .readdirSync(shotsDir)
    .map((f) => (re.test(f) ? Number(re.exec(f)[1]) : null))
    .filter((n) => n !== null)
    .sort((a, b) => a - b);
  const list = nums.map((n) => `/shots/${app.slug}-${n}.jpg`);
  if (list.length > 0) {
    app.appScreenshots = list;
    rebuilt += 1;
  } else {
    delete app.appScreenshots; // пересборка из диска: файлов нет — поля нет
    appsNoShots.push(app.slug);
  }
}

// ---------- атомарная запись базы ----------
if (!skipDb) {
  const tmpPath = appsPath + ".tmp";
  fs.writeFileSync(tmpPath, JSON.stringify(apps, null, 1), "utf8");
  fs.renameSync(tmpPath, appsPath);
  saveProgress();
}

const fullSet = targets.filter((a) => Array.isArray(a.appScreenshots) && a.appScreenshots.length >= 3).length;
const summary = {
  targets: targets.length,
  processed: done,
  rebuilt: rebuilt,
  appsFullSet: fullSet,
  appsNoShots: appsNoShots,
  downloaded: progress.downloaded,
  bySource: targets.reduce((m, a) => {
    const s = progress.perApp[a.slug]?.source;
    if (s) m[s] = (m[s] || 0) + 1;
    return m;
  }, {}),
  dbWritten: !skipDb,
};
console.log("ИТОГ: " + JSON.stringify(summary));
if (skipDb) saveProgress();
