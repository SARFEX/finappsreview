#!/usr/bin/env node
/**
 * fetch-top-logos.mjs — докачивает логотипы приложениям, попавшим в топы
 * (data-site/tops.json → order), у которых нет файла site/public/logos/<slug>.png.
 *
 * Источники (по убыванию приоритета; домен — из app.website, бренд гарантированно
 * верный, в отличие от поиска по имени в сторах):
 *   0. F-Droid: website — страница пакета на f-droid.org → иконка из репозитория
 *      (доменные источники здесь нельзя: отдают логотип самого F-Droid);
 *   1. https://<domain>/apple-touch-icon.png (+ www-вариант, + precomposed);
 *   2. iTunes Lookup по bundleId из проверенного вручную соответствия
 *      (автопоиск по имени не используется — высокий риск чужой иконки);
 *   3. https://www.google.com/s2/favicons?domain=<domain>&sz=128 (PNG, надёжен);
 *   4. https://icons.duckduckgo.com/ip3/<domain>.ico;
 *   5. https://<domain>/favicon.ico (ICO, конвертируется sharp'ом);
 *   6. Буквенная заглушка (fallback): 128×128, accent-soft фон, первая буква имени —
 *      чтобы каждое приложение в топе имело картинку.
 *
 * Все результаты нормализуются sharp'ом: вписаны в 128×128 без апскейла,
 * прозрачный фон, PNG. Манифест site/src/data/logos.json перегенерируется
 * из каталога (как в apply-store-links.mjs).
 *
 * Запуск: node tools/fetch-top-logos.mjs [--dry] [--force] [--refetch=slug1,slug2]
 */
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import https from "node:https";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");
const force = process.argv.includes("--force");
const refetchArg = (process.argv.find((a) => a.startsWith("--refetch=")) ?? "").slice("--refetch=".length);
const refetch = new Set(refetchArg ? refetchArg.split(",").filter(Boolean) : []);

const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));

const logosDir = path.join(root, "site", "public", "logos");
fs.mkdirSync(logosDir, { recursive: true });

// sharp установлен в site/node_modules; из tools/ bare-specifier не резолвится,
// поэтому создаём require с контекстом site/package.json
const requireFromSite = createRequire(path.join(root, "site", "package.json"));
const sharp = requireFromSite("sharp");

// iTunes Lookup по bundleId — пары подтверждены вручную по продавцу/домену
// (см. доклад в задаче; автопоиск по имени запрещён — чужие иконки):
//   s-moresup: S'moresUp - Best Chores App · Rotation 5, LLC
//   foreceipt: Foreceipt Receipt Tracker App · Relayin Corporation
//   futureworth: Finance Planner FutureWorth · Grzegorz Koziol (точное имя)
//   e-file-com: E-file Tax Filing App · IRSExtension.com LLC (bundle = домен)
//   gimi: Gimi - Veckopeng i mobilen · Gimi AB (getgimi.com)
//   olt-com: MyTaxOffice · ON-LINE TAXES INC. (olt.com = OnLine Taxes)
//   itinvest: D8 · IC ITinvest CJSC (единственное приложение продавца)
const BUNDLE_IDS = {
  "s-moresup": "com.rotation5.smoresup",
  foreceipt: "com.relayin.foreceipt",
  futureworth: "com.mycompany.futureworth",
  "e-file-com": "com.efile.ios.app",
  gimi: "se.veckopengen.app",
  "olt-com": "com.mytaxoffice.MyTaxOffice",
  itinvest: "ru.d8.ie",
};

// slug'и всех приложений в редакционных списках топов
const orderSlugs = new Set();
for (const t of tops) for (const s of t.order ?? []) orderSlugs.add(s);
const targets = [...orderSlugs].filter((s) => {
  if (!bySlug.has(s)) return false;
  const p = path.join(logosDir, s + ".png");
  return force || refetch.has(s) || !fs.existsSync(p);
});

console.log(`Приложений в order топов: ${orderSlugs.size}; без логотипа: ${targets.length}`);

function get(url, redirects = 0, timeoutMs = 12000) {
  return new Promise((res) => {
    if (redirects > 4) return res(null);
    const lib = url.startsWith("http:") ? http : https;
    const req = lib.get(
      url,
      { headers: { "User-Agent": "Mozilla/5.0 (compatible; FinAppReview-catalog)", Accept: "image/*,*/*" }, timeout: timeoutMs },
      (r) => {
        if (r.statusCode >= 300 && r.statusCode < 400 && r.headers.location) {
          r.resume();
          const next = new URL(r.headers.location, url).href;
          return res(get(next, redirects + 1, timeoutMs));
        }
        if (r.statusCode !== 200) { r.resume(); return res(null); }
        const chunks = [];
        r.on("data", (c) => chunks.push(c));
        r.on("end", () => res(Buffer.concat(chunks)));
        r.on("error", () => res(null));
      },
    );
    req.on("error", () => res(null));
    req.on("timeout", () => { req.destroy(); res(null); });
  });
}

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

async function saveNormalized(buf, out) {
  const img = sharp(buf, { animated: false });
  const meta = await img.metadata();
  if (!meta.width || meta.width < 16) return false; // совсем мелкие пропускаем
  await img
    .resize(128, 128, { fit: "contain", withoutEnlargement: true, background: { r: 0, g: 0, b: 0, alpha: 0 } })
    .png()
    .toFile(out);
  return true;
}

// буквенная заглушка: accent-soft фон + первая буква имени акцентом
function letterAvatar(name, out) {
  const letter = (name ?? "?").trim().charAt(0).toUpperCase();
  const svg = `<svg width="128" height="128" xmlns="http://www.w3.org/2000/svg">
  <rect width="128" height="128" rx="20" fill="rgba(77,124,15,0.10)" stroke="rgba(77,124,15,0.40)" stroke-width="3"/>
  <text x="64" y="88" font-family="Arial, 'DejaVu Sans', sans-serif" font-size="68" font-weight="700" fill="#4d7c0f" text-anchor="middle">${letter}</text>
</svg>`;
  return sharp(Buffer.from(svg)).png().toFile(out);
}

async function fdroidIcon(pkg, out) {
  // страница пакета содержит <img class="package-icon" src="https://f-droid.org/repo/<pkg>/.../icon_*.png">
  const page = await get(`https://f-droid.org/en/packages/${pkg}/`, 0, 15000);
  if (!page) return false;
  const m = /<img class="package-icon" src="([^"]+\.png)"/i.exec(page.toString("utf8"));
  if (!m) return false;
  const iconUrl = m[1].startsWith("http") ? m[1] : `https://f-droid.org${m[1]}`;
  const buf = await get(iconUrl);
  if (!isImage(buf)) return false;
  return saveNormalized(buf, out);
}

async function itunesIcon(bundleId, out) {
  const json = await get(`https://itunes.apple.com/lookup?bundleId=${encodeURIComponent(bundleId)}&country=us`, 0, 15000);
  if (!json) return false;
  try {
    const data = JSON.parse(json.toString("utf8"));
    const art = data.results?.[0]?.artworkUrl512;
    if (!art) return false;
    const buf = await get(art.replace(/512x512bb/, "256x256bb"));
    if (!isImage(buf)) return false;
    return saveNormalized(buf, out);
  } catch {
    return false;
  }
}

const CONCURRENCY = 6;
const report = { ok: [], failed: [], sources: {} };

async function fetchOne(slug) {
  const app = bySlug.get(slug);
  const out = path.join(logosDir, slug + ".png");
  if (!app) { report.failed.push(`${slug}: нет в базе`); return; }
  if (fs.existsSync(out) && !force && !refetch.has(slug)) { report.ok.push(`${slug}: уже есть`); return; }

  const domain = domainOf(app.website ?? "");
  const fdroidPkg = fdroidPackageOf(app.website ?? "");
  const accept = async (src, buf) => {
    if (!isImage(buf)) return false;
    if (dry) { report.ok.push(`${slug}: ${src} (dry)`); return true; }
    try {
      if (!(await saveNormalized(buf, out))) return false;
      report.ok.push(`${slug}: ${src}`);
      report.sources[src] = (report.sources[src] ?? 0) + 1;
      return true;
    } catch {
      return false;
    }
  };

  // 0. F-Droid: доменные источники отдают логотип F-Droid — сразу иконка пакета
  if (fdroidPkg) {
    if (await fdroidIcon(fdroidPkg, out)) { report.ok.push(`${slug}: fdroid`); report.sources.fdroid = (report.sources.fdroid ?? 0) + 1; return; }
    report.failed.push(`${slug}: иконка F-Droid не найдена (${fdroidPkg})`);
    return;
  }

  if (!domain) { report.failed.push(`${slug}: нет корректного website`); return; }

  // 1. apple-touch-icon с домена и www-варианта
  const hostVariants = [domain, /^www\./.test(domain) ? domain : `www.${domain}`];
  for (const host of hostVariants) {
    for (const file of ["apple-touch-icon.png", "apple-touch-icon-precomposed.png"]) {
      if (await accept(`touchicon:${host}/${file}`, await get(`https://${host}/${file}`))) return;
    }
  }

  // 2. iTunes Lookup по подтверждённому bundleId
  const bundle = BUNDLE_IDS[slug];
  if (bundle) {
    try {
      if (await itunesIcon(bundle, out)) { report.ok.push(`${slug}: itunes:${bundle}`); report.sources.itunes = (report.sources.itunes ?? 0) + 1; return; }
    } catch { /* следующий источник */ }
  }

  // 3. Google s2
  if (await accept("google-s2", await get(`https://www.google.com/s2/favicons?domain=${domain}&sz=128`))) return;

  // 4. DuckDuckGo icons
  if (await accept("ddg-ico", await get(`https://icons.duckduckgo.com/ip3/${domain}.ico`))) return;

  // 5. favicon.ico с домена и www-варианта
  for (const host of hostVariants) {
    if (await accept(`favicon.ico:${host}`, await get(`https://${host}/favicon.ico`))) return;
  }

  // 6. буквенная заглушка — каждое приложение в топе должно иметь картинку
  if (!dry) {
    try {
      await letterAvatar(app.name, out);
      report.ok.push(`${slug}: letter-avatar`);
      report.sources["letter-avatar"] = (report.sources["letter-avatar"] ?? 0) + 1;
      return;
    } catch (e) {
      report.failed.push(`${slug}: letter-avatar не удался (${e.message})`);
      return;
    }
  }
  report.failed.push(`${slug}: источников нет (dry)`);
}

for (let i = 0; i < targets.length; i += CONCURRENCY) {
  await Promise.all(targets.slice(i, i + CONCURRENCY).map(fetchOne));
}

// перегенерация манифеста — как в apply-store-links.mjs
const logos = fs.existsSync(logosDir)
  ? fs.readdirSync(logosDir).filter((f) => f.endsWith(".png")).map((f) => f.replace(/\.png$/, ""))
  : [];
fs.writeFileSync(
  path.join(root, "site", "src", "data", "logos.json"),
  JSON.stringify({ has: Object.fromEntries(logos.map((s) => [s, 1])) }, null, 0),
  "utf8",
);

console.log(`Скачано: ${report.ok.length}; не удалось: ${report.failed.length}`);
console.log("Источники:", JSON.stringify(report.sources));
const real = report.ok.filter((x) => !x.includes("letter-avatar") && !x.includes("уже есть"));
console.log(`Реальных иконок: ${real.length}; заглушек: ${report.sources["letter-avatar"] ?? 0}`);
if (report.failed.length) {
  console.log("Не удалось:");
  for (const f of report.failed) console.log("  -", f);
}
