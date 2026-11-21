#!/usr/bin/env node
/**
 * apply-store-links.mjs — мержит результаты веб-ресёрча сторов в базу:
 *   data-site/store-links-*-result.json: [{slug, appStore, googlePlay, screenshots, logoUrl}]
 * Поля: app.appStoreUrl, app.googlePlayUrl (только валидные https-URL);
 * logoUrl скачивается в site/public/logos/<slug>.png, если логотипа нет.
 * Отчёт: data-site/store-links-report.json
 */
import fs from "node:fs";
import https from "node:https";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dry = process.argv.includes("--dry");

const appsPath = path.join(root, "database", "apps.json");
const apps = JSON.parse(fs.readFileSync(appsPath, "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));

const dataSite = path.join(root, "data-site");
fs.mkdirSync(path.join(root, "site", "public", "shots"), { recursive: true });
const files = fs.readdirSync(dataSite).filter((f) => /^store-links-.*-result\.json$/.test(f));
const report = { files: files.length, linked: 0, skipped: 0, logosDownloaded: 0, badSlugs: [], notFound: [] };

function get(url, redirects = 0) {
  return new Promise((res) => {
    if (redirects > 4) return res(null);
    const req = https.get(url, { headers: { "User-Agent": "Mozilla/5.0", Accept: "image/*" }, timeout: 12000 }, (r) => {
      if (r.statusCode >= 300 && r.statusCode < 400 && r.headers.location) { r.resume(); return res(get(r.headers.location, redirects + 1)); }
      if (r.statusCode !== 200) { r.resume(); return res(null); }
      const chunks = []; r.on("data", (c) => chunks.push(c)); r.on("end", () => res(Buffer.concat(chunks))); r.on("error", () => res(null));
    });
    req.on("error", () => res(null)); req.on("timeout", () => { req.destroy(); res(null); });
  });
}

const validUrl = (u) => typeof u === "string" && /^https:\/\/(apps\.apple\.com|play\.google\.com)\//.test(u);

for (const f of files) {
  let arr;
  try { arr = JSON.parse(fs.readFileSync(path.join(dataSite, f), "utf8")); }
  catch (e) { report.badSlugs.push(`${f}: не JSON (${e.message})`); continue; }
  for (const r of arr) {
    const app = bySlug.get(r.slug);
    if (!app) { report.badSlugs.push(`${r.slug}: нет в базе`); continue; }
    let touched = false;
    if (validUrl(r.appStore)) { app.appStoreUrl = r.appStore; touched = true; }
    if (validUrl(r.googlePlay)) { app.googlePlayUrl = r.googlePlay; touched = true; }
    if (!r.appStore && !r.googlePlay) report.notFound.push(r.slug);
    if (Array.isArray(r.screenshots) && r.screenshots.length > 0) {
      const shots = [];
      for (const src of r.screenshots.filter((s) => /^https:\/\/is\d-ssl\.mzstatic\.com\//.test(s)).slice(0, 3)) {
        const local = path.join(root, "site", "public", "shots", r.slug + "-" + (shots.length + 1) + ".jpg");
        if (!fs.existsSync(local)) {
          const buf = await get(src);
          if (buf && buf.length > 1000) fs.writeFileSync(local, buf);
        }
        if (fs.existsSync(local)) shots.push("/shots/" + r.slug + "-" + (shots.length + 1) + ".jpg");
      }
      if (shots.length > 0) { app.appScreenshots = shots; touched = true; }
    }
    if (touched) report.linked += 1; else report.skipped += 1;
    // логотип из logoUrl, если ещё нет файла
    if (typeof r.logoUrl === "string" && /^https:\/\//.test(r.logoUrl)) {
      const out = path.join(root, "site", "public", "logos", r.slug + ".png");
      if (!fs.existsSync(out) && !dry) {
        const buf = await get(r.logoUrl);
        if (buf && buf.length > 300) { fs.writeFileSync(out, buf); report.logosDownloaded += 1; }
      }
    }
  }
}

// манифест логотипов обновить
const dir = path.join(root, "site", "public", "logos");
const logos = fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith(".png")).map((f) => f.replace(/\.png$/, "")) : [];
fs.writeFileSync(path.join(root, "site", "src", "data", "logos.json"), JSON.stringify({ has: Object.fromEntries(logos.map((s) => [s, 1])) }, null, 0), "utf8");

if (!dry) fs.writeFileSync(appsPath, JSON.stringify(apps, null, 1), "utf8");
report.total = apps.length;
fs.writeFileSync(path.join(root, "data-site", "store-links-report.json"), JSON.stringify(report, null, 2), "utf8");
console.log(JSON.stringify({ files: report.files, linked: report.linked, skipped: report.skipped, logosDownloaded: report.logosDownloaded, notFound: report.notFound.length, badSlugs: report.badSlugs.length, logos: logos.length }));
