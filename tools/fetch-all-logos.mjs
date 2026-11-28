#!/usr/bin/env node
/**
 * fetch-all-logos.mjs — докачивает иконки всем приложениям каталога, у которых
 * нет файла site/public/logos/<slug>.png, начиная с самых популярных.
 *
 * Порядок: ratingsCount по убыванию (без числа — в конец), при равенстве —
 * ранг userScale (>10M, 1M-10M, 100k-1M, 10k-100k, <10k, unknown), затем slug —
 * при обрыве самые популярные уже обработаны.
 *
 * Лестница источников (первая удача — берём и останавливаемся).
 * АВТОПОИСК ИКОНКИ ПО ИМЕНИ В СТОРАХ ЗАПРЕЩЁН (правило владельца, см.
 * tools/fetch-top-logos.mjs): соответствие проверенное — id/пакет берутся
 * из нашей базы (appStoreUrl / googlePlayUrl / website):
 *   0. website на f-droid.org → иконка пакета со страницы F-Droid;
 *   1. appStoreUrl → страница App Store (браузерный UA) → meta og:image или
 *      image из JSON-LD; запасной путь — iTunes Lookup API по числовому id
 *      из нашей базы (очередь с паузой ≥3 с, rate limit ~20/мин);
 *   2. googlePlayUrl → страница Google Play → meta og:image (иконка приложения,
 *      не путать со скриншотами);
 *   3. https://<domain из website>/apple-touch-icon.png (+ www-вариант, + -precomposed);
 *   4. https://www.google.com/s2/favicons?domain=<domain>&sz=128;
 *   5. https://icons.duckduckgo.com/ip3/<domain>.ico;
 *   6. https://<domain>/favicon.ico.
 *
 * Нормализация: sharp из site/node_modules через createRequire(site/package.json)
 * (как в fetch-top-logos.mjs) — вписать в 128×128 без апскейла, прозрачный фон,
 * PNG. Входной буфер проверяется по магическим байтам (PNG/JPEG/ICO/WebP/GIF)
 * и размеру ≥ 300 байт.
 *
 * Конкурентность ~12 (очередь iTunes Lookup — 1 с паузой ≥3 с между запросами),
 * таймауты 12 с. Чекпоинт data-site/logos-progress.json (обработанные slug)
 * после каждых 50 приложений; перезапуск продолжает с места обрыва.
 * В конце манифест site/src/data/logos.json перегенерируется из каталога logos
 * (как в apply-store-links.mjs).
 *
 * Запуск: node tools/fetch-all-logos.mjs [--limit=N] [--only=slug1,slug2]
 */
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import https from "node:https";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");

const limitArg = (process.argv.find((a) => a.startsWith("--limit=")) ?? "").slice("--limit=".length);
const limit = Number.parseInt(limitArg, 10) || Infinity;
const onlyArg = (process.argv.find((a) => a.startsWith("--only=")) ?? "").slice("--only=".length);
const only = new Set(onlyArg ? onlyArg.split(",").filter(Boolean) : []);

const CONCURRENCY = 12;
const TIMEOUT_MS = 12000;
const MAX_BYTES = 8 * 1024 * 1024; // защита памяти на больших HTML-страницах
const ITUNES_PAUSE_MS = 3100; // rate limit iTunes ~20/мин → ≥3 с между запросами

const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));

const logosDir = path.join(root, "site", "public", "logos");
fs.mkdirSync(logosDir, { recursive: true });

// sharp установлен в site/node_modules; из tools/ bare-specifier не резолвится,
// поэтому создаём require с контекстом site/package.json (как в fetch-top-logos.mjs)
const requireFromSite = createRequire(path.join(root, "site", "package.json"));
const sharp = requireFromSite("sharp");

// ---------- чекпоинт: обработанные slug (source | false) ----------
const progressPath = path.join(root, "data-site", "logos-progress.json");
let results = {}; // slug -> строка-источник | false (не удалось)
try {
  const saved = JSON.parse(fs.readFileSync(progressPath, "utf8"));
  if (saved && typeof saved.results === "object") results = saved.results;
} catch {
  /* первый запуск */
}

function saveProgress() {
  fs.writeFileSync(
    progressPath,
    JSON.stringify({ updatedAt: new Date().toISOString(), processed: Object.keys(results).length, results }, null, 1),
    "utf8",
  );
}

// ---------- цели и порядок ----------
const SCALE_RANK = { ">10M": 0, "1M-10M": 1, "100k-1M": 2, "10k-100k": 3, "<10k": 4, unknown: 5 };

function cmp(a, b) {
  const ra = Number(a.ratingsCount);
  const rb = Number(b.ratingsCount);
  const ha = Number.isFinite(ra);
  const hb = Number.isFinite(rb);
  if (ha !== hb) return ha ? -1 : 1; // без ratingsCount — в конец
  if (ha && ra !== rb) return rb - ra; // по убыванию ratingsCount
  const sa = SCALE_RANK[a.userScale] ?? 5;
  const sb = SCALE_RANK[b.userScale] ?? 5;
  if (sa !== sb) return sa - sb;
  return a.slug < b.slug ? -1 : a.slug > b.slug ? 1 : 0;
}

let targets = apps.filter((a) => !fs.existsSync(path.join(logosDir, a.slug + ".png")) && !(a.slug in results));
if (only.size) targets = targets.filter((a) => only.has(a.slug));
targets.sort(cmp);
if (Number.isFinite(limit)) targets = targets.slice(0, limit);

console.log(
  `Всего приложений: ${apps.length}; без логотипа на старте: ${
    apps.filter((a) => !fs.existsSync(path.join(logosDir, a.slug + ".png"))).length
  }; к обработке сейчас: ${targets.length}`,
);

// ---------- HTTP ----------
const BROWSER_UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36";

function get(url, redirects = 0, timeoutMs = TIMEOUT_MS) {
  return new Promise((res) => {
    if (redirects > 4) return res(null);
    let settled = false;
    const done = (v) => {
      if (!settled) {
        settled = true;
        res(v);
      }
    };
    let req;
    // жёсткий стоп-таймер (страховка от зависания DNS/сокета сверх req-таймаута)
    const hardTimer = setTimeout(() => {
      try {
        req?.destroy();
      } catch {}
      done(null);
    }, timeoutMs + 3000);
    const lib = url.startsWith("http:") ? http : https;
    req = lib.get(
      url,
      {
        headers: { "User-Agent": BROWSER_UA, Accept: "*/*", "Accept-Language": "en-US,en;q=0.9" },
        timeout: timeoutMs,
      },
      (r) => {
        if (r.statusCode >= 300 && r.statusCode < 400 && r.headers.location) {
          r.resume();
          clearTimeout(hardTimer);
          const next = new URL(r.headers.location, url).href;
          return get(next, redirects + 1, timeoutMs).then(done);
        }
        if (r.statusCode !== 200) {
          r.resume();
          clearTimeout(hardTimer);
          return done(null);
        }
        const chunks = [];
        let total = 0;
        r.on("data", (c) => {
          total += c.length;
          if (total > MAX_BYTES) {
            try {
              req.destroy();
            } catch {}
            clearTimeout(hardTimer);
            return done(Buffer.concat(chunks));
          }
          chunks.push(c);
        });
        r.on("end", () => {
          clearTimeout(hardTimer);
          done(Buffer.concat(chunks));
        });
        r.on("error", () => {
          clearTimeout(hardTimer);
          done(null);
        });
      },
    );
    req.on("error", () => {
      clearTimeout(hardTimer);
      done(null);
    });
    req.on("timeout", () => {
      try {
        req.destroy();
      } catch {}
      clearTimeout(hardTimer);
      done(null);
    });
  });
}

// очередь iTunes Lookup: 1 запрос за раз, пауза ≥3 с между запросами
let lastItunesAt = 0;
let itunesChain = Promise.resolve();
function itunesLookup(url) {
  const run = async () => {
    const wait = Math.max(0, ITUNES_PAUSE_MS - (Date.now() - lastItunesAt));
    if (wait > 0) await new Promise((r) => setTimeout(r, wait));
    lastItunesAt = Date.now();
    return get(url);
  };
  const p = itunesChain.then(run, run);
  itunesChain = p.catch(() => null);
  return p;
}

// ---------- проверки и нормализация ----------
const isImage = (buf) => {
  if (!buf || buf.length < 300) return false;
  const b = buf;
  const png = b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47;
  const jpeg = b[0] === 0xff && b[1] === 0xd8;
  const ico = b[0] === 0x00 && b[1] === 0x00 && b[2] === 0x01 && b[3] === 0x00;
  const webp = b[8] === 0x57 && b[9] === 0x45 && b[10] === 0x42 && b[11] === 0x50;
  const gif = b[0] === 0x47 && b[1] === 0x49 && b[2] === 0x46;
  return png || jpeg || ico || webp || gif;
};

async function saveNormalized(buf, out) {
  if (!isImage(buf)) return false;
  const tmp = out + ".tmp";
  try {
    const img = sharp(buf, { animated: false });
    const meta = await img.metadata();
    if (!meta.width || meta.width < 16) return false; // совсем мелкие пропускаем
    await img
      .resize(128, 128, { fit: "contain", withoutEnlargement: true, background: { r: 0, g: 0, b: 0, alpha: 0 } })
      .png()
      .toFile(tmp);
    fs.renameSync(tmp, out);
    return true;
  } catch {
    try {
      fs.rmSync(tmp, { force: true });
    } catch {}
    return false;
  }
}

// ---------- извлечение иконок из HTML ----------
function decodeEntities(s) {
  return s
    .replace(/&quot;/g, '"')
    .replace(/&#0*39;|&apos;/g, "'")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&");
}

function extractOgImage(html) {
  const patterns = [
    /<meta[^>]+property=["']og:image["'][^>]*content=["']([^"']+)["']/i,
    /<meta[^>]+content=["']([^"']+)["'][^>]*property=["']og:image["']/i,
  ];
  for (const re of patterns) {
    const m = re.exec(html);
    if (m) {
      const u = decodeEntities(m[1]);
      if (/^https?:\/\//i.test(u)) return u;
    }
  }
  return null;
}

function extractJsonLdImage(html) {
  const re = /<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi;
  let m;
  while ((m = re.exec(html))) {
    try {
      const data = JSON.parse(m[1]);
      for (const node of Array.isArray(data) ? data : [data]) {
        const img = node?.image;
        const pick = (v) => {
          if (typeof v === "string" && /^https?:\/\//i.test(v)) return decodeEntities(v);
          if (v && typeof v === "object" && typeof v.url === "string") return decodeEntities(v.url);
          return null;
        };
        const u = Array.isArray(img) ? pick(img[0]) : pick(img);
        if (u) return u;
      }
    } catch {
      /* следующий script-блок */
    }
  }
  return null;
}

// ---------- разбор URL из базы ----------
const appIdOf = (appStoreUrl) => {
  const m = /id(\d+)/.exec(appStoreUrl ?? "");
  return m ? m[1] : null;
};

const gpPackageOf = (googlePlayUrl) => {
  const m = /[?&]id=([a-zA-Z0-9._]+)/.exec(googlePlayUrl ?? "");
  return m ? m[1] : null;
};

const domainOf = (website) => {
  try {
    return new URL(website).hostname.replace(/^www\./, "");
  } catch {
    return null;
  }
};

const fdroidPackageOf = (website) => {
  const m = /^https?:\/\/(?:www\.)?f-droid\.org\/[a-z-]*\/?packages\/([a-z0-9._]+)\/?/.exec(website ?? "");
  return m ? m[1] : null;
};

// ---------- лестница источников ----------
async function fdroidIcon(pkg, out) {
  // страница пакета содержит <img class="package-icon" src="https://f-droid.org/repo/<pkg>/.../icon_*.png">
  const page = await get(`https://f-droid.org/en/packages/${pkg}/`, 0, TIMEOUT_MS);
  if (!page) return false;
  const m = /<img class="package-icon" src="([^"]+\.png)"/i.exec(page.toString("utf8"));
  if (!m) return false;
  const iconUrl = m[1].startsWith("http") ? m[1] : `https://f-droid.org${m[1]}`;
  return saveNormalized(await get(iconUrl), out);
}

async function appStoreIcon(app, out) {
  const id = appIdOf(app.appStoreUrl);
  if (!id) return false;
  // страница App Store (браузерный UA) → og:image или image из JSON-LD
  const page = await get(app.appStoreUrl, 0, TIMEOUT_MS);
  if (page) {
    const html = page.toString("utf8");
    const iconUrl = extractOgImage(html) ?? extractJsonLdImage(html);
    if (iconUrl && (await saveNormalized(await get(iconUrl), out))) return true;
  }
  // запасной путь: iTunes Lookup API по числовому id из нашей базы
  const json = await itunesLookup(`https://itunes.apple.com/lookup?id=${id}&country=us`);
  if (json) {
    try {
      const art = JSON.parse(json.toString("utf8")).results?.[0]?.artworkUrl512;
      if (art) {
        const buf = await get(art.replace(/512x512bb/, "256x256bb"));
        if (await saveNormalized(buf, out)) return true;
      }
    } catch {
      /* следующий источник */
    }
  }
  return false;
}

async function googlePlayIcon(app, out) {
  const pkg = gpPackageOf(app.googlePlayUrl);
  if (!pkg) return false;
  const page = await get(`https://play.google.com/store/apps/details?id=${pkg}&hl=en&gl=us`, 0, TIMEOUT_MS);
  if (!page) return false;
  const iconUrl = extractOgImage(page.toString("utf8"));
  if (!iconUrl) return false;
  return saveNormalized(await get(iconUrl), out);
}

async function fetchOne(app) {
  const out = path.join(logosDir, app.slug + ".png");

  // 0. F-Droid: доменные источники отдают логотип самого F-Droid — сразу иконка пакета
  const fdroidPkg = fdroidPackageOf(app.website ?? "");
  if (fdroidPkg && (await fdroidIcon(fdroidPkg, out))) return "fdroid";

  // 1. App Store
  if (app.appStoreUrl && (await appStoreIcon(app, out))) return "appstore-ogimage";

  // 2. Google Play
  if (app.googlePlayUrl && (await googlePlayIcon(app, out))) return "googleplay-ogimage";

  const domain = domainOf(app.website ?? "");
  if (!domain) return false;
  const hostVariants = [domain, /^www\./.test(domain) ? domain : `www.${domain}`];

  // 3. apple-touch-icon (+ www-вариант, + -precomposed)
  for (const host of hostVariants) {
    for (const file of ["apple-touch-icon.png", "apple-touch-icon-precomposed.png"]) {
      if (await saveNormalized(await get(`https://${host}/${file}`), out)) return "touchicon";
    }
  }

  // 4. Google s2 favicons
  if (await saveNormalized(await get(`https://www.google.com/s2/favicons?domain=${domain}&sz=128`), out))
    return "google-s2";

  // 5. DuckDuckGo icons
  if (await saveNormalized(await get(`https://icons.duckduckgo.com/ip3/${domain}.ico`), out)) return "ddg-ico";

  // 6. favicon.ico с домена и www-варианта
  for (const host of hostVariants) {
    if (await saveNormalized(await get(`https://${host}/favicon.ico`), out)) return "favicon.ico";
  }

  return false;
}

// ---------- пул воркеров ----------
let cursor = 0;
let processed = 0;
let downloaded = 0;
const failed = [];
const perSource = {};

async function worker() {
  while (cursor < targets.length) {
    const app = targets[cursor++];
    let src = false;
    try {
      src = (await fetchOne(app)) || false;
    } catch {
      src = false;
    }
    results[app.slug] = src;
    processed++;
    if (src) {
      downloaded++;
      perSource[src] = (perSource[src] ?? 0) + 1;
    } else {
      failed.push(app.slug);
    }
    if (processed % 25 === 0)
      console.log(
        `[${new Date().toISOString().slice(11, 19)}] ${processed}/${targets.length} скачано: ${downloaded}, неудач: ${failed.length}`,
      );
    if (processed % 50 === 0) saveProgress();
  }
}

await Promise.all(Array.from({ length: Math.min(CONCURRENCY, targets.length) }, worker));
saveProgress();

// ---------- итоги ----------
// агрегация по всем результатам (включая восстановленные из чекпоинта)
const allPerSource = {};
const allFailed = [];
for (const [slug, src] of Object.entries(results)) {
  if (src) allPerSource[src] = (allPerSource[src] ?? 0) + 1;
  else allFailed.push(slug);
}

// перегенерация манифеста — как в apply-store-links.mjs / fetch-top-logos.mjs
const logos = fs.existsSync(logosDir)
  ? fs.readdirSync(logosDir).filter((f) => f.endsWith(".png")).map((f) => f.replace(/\.png$/, ""))
  : [];
fs.writeFileSync(
  path.join(root, "site", "src", "data", "logos.json"),
  JSON.stringify({ has: Object.fromEntries(logos.map((s) => [s, 1])) }, null, 0),
  "utf8",
);

const logosRemaining = apps.filter((a) => !fs.existsSync(path.join(logosDir, a.slug + ".png"))).length;

// сводка по всей задаче: обработанные (чекпоинт + текущий прогон) + ещё не тронутые
const everProcessed = Object.keys(results).length;
const neverProcessed = apps.filter(
  (a) => !fs.existsSync(path.join(logosDir, a.slug + ".png")) && !(a.slug in results),
).length;
const allDownloaded = Object.values(results).filter(Boolean).length;

console.log(`Обработано в этом прогоне: ${processed}; скачано: ${downloaded}; неудач: ${failed.length}`);
console.log("Источники (всего, с учётом чекпоинта):", JSON.stringify(allPerSource));
console.log(`Файлов в site/public/logos: ${logos.length}; манифест перегенерирован; осталось без иконки: ${logosRemaining}`);
const summary = {
  targets: everProcessed + neverProcessed,
  logosDownloaded: allDownloaded,
  perSource: allPerSource,
  logosRemaining,
  failedSlugs: allFailed.slice(0, 40),
};
console.log("RESULT_JSON " + JSON.stringify(summary));
