#!/usr/bin/env node
/**
 * l10n.mjs — сплит и мердж локализации описаний приложений.
 *
 * Использование:
 *   node tools/l10n.mjs split  [appsPath] [outDir] [batchSize]
 *     — отбирает приложения с русскими описаниями, режет на батчи
 *       data-l10n/batch-lXXX.json [{slug, name, descriptionShort, descriptionLong}],
 *       пишет индекс data-l10n/batches.json.
 *   node tools/l10n.mjs merge [appsPath] [outDir] [--clear-notes]
 *     — применяет data-l10n/out-batch-*.json [{slug, descriptionShort, descriptionLong}]
 *       к database/apps.json (бэкап русской версии: database/apps-ru-backup.json),
 *       чистит verificationNotes (по флагу), проверяет отсутствие кириллицы.
 *
 * Код возврата merge: 1, если остались непереведённые/проблемные записи.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const cmd = process.argv[2] || "split";
const CYR = /[\u0400-\u04FF]/;

function readJson(p) {
  return JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
}

if (cmd === "split") {
  const appsPath = process.argv[3] || path.join(root, "database", "apps.json");
  const outDir = process.argv[4] || path.join(root, "data-l10n");
  const size = Number(process.argv[5] || 30);

  const apps = readJson(appsPath);
  fs.mkdirSync(outDir, { recursive: true });
  for (const f of fs.readdirSync(outDir)) {
    if (/^batch-.+\.json$/.test(f) || f === "batches.json") fs.rmSync(path.join(outDir, f));
  }

  // только те, у кого описание ещё на кириллице (идемпотентность для возобновлений)
  const todo = apps.filter(
    (a) => CYR.test(a.descriptionShort || "") || CYR.test(a.descriptionLong || ""),
  );

  const index = [];
  const outRel = path.relative(root, outDir).split(path.sep).join("/");
  for (let i = 0; i < todo.length; i += size) {
    const id = `l${String(Math.floor(i / size) + 1).padStart(3, "0")}`;
    const chunk = todo.slice(i, i + size).map((a) => ({
      slug: a.slug,
      name: a.name,
      category: a.category || "unknown",
      descriptionShort: a.descriptionShort || "",
      descriptionLong: a.descriptionLong || "",
    }));
    const rel = `${outRel}/batch-${id}.json`;
    fs.writeFileSync(path.join(outDir, `batch-${id}.json`), JSON.stringify(chunk, null, 1), "utf8");
    index.push({ id, path: rel, count: chunk.length });
  }
  fs.writeFileSync(path.join(outDir, "batches.json"), JSON.stringify(index, null, 2), "utf8");
  console.log(JSON.stringify({ total: apps.length, needTranslation: todo.length, batches: index.length }));
  process.exit(0);
}

if (cmd === "merge") {
  const rawArgs = process.argv.slice(3);
  const clearNotes = rawArgs.includes("--clear-notes");
  const positional = rawArgs.filter((a) => !a.startsWith("--"));
  const appsPath = positional[0] || path.join(root, "database", "apps.json");
  const outDir = positional[1] || path.join(root, "data-l10n");

  const apps = readJson(appsPath);
  const backup = path.join(root, "database", "apps-ru-backup.json");
  if (!fs.existsSync(backup)) fs.copyFileSync(appsPath, backup);

  const bySlug = new Map(apps.map((a) => [a.slug, a]));
  const outFiles = fs.existsSync(outDir)
    ? fs.readdirSync(outDir).filter((f) => f.startsWith("out-batch-")).sort()
    : [];

  let applied = 0;
  const missing = [];
  const badLang = [];

  for (const f of outFiles) {
    let arr;
    try {
      arr = readJson(path.join(outDir, f));
    } catch (e) {
      badLang.push(`${f}: не JSON (${e.message})`);
      continue;
    }
    for (const t of arr) {
      const app = bySlug.get(t.slug);
      if (!app) {
        missing.push(`${t.slug} (нет в базе)`);
        continue;
      }
      if (CYR.test(t.descriptionShort || "") || CYR.test(t.descriptionLong || "")) {
        badLang.push(t.slug);
        continue;
      }
      if (!t.descriptionShort || t.descriptionShort.trim().length < 20 || !t.descriptionLong || t.descriptionLong.trim().length < 40) {
        missing.push(`${t.slug} (пустое/короткое описание)`);
        continue;
      }
      app.descriptionShort = String(t.descriptionShort).trim();
      app.descriptionLong = String(t.descriptionLong).trim();
      if (clearNotes) app.verificationNotes = null;
      applied += 1;
    }
  }

  const remaining = apps.filter((a) => CYR.test(a.descriptionShort || "")).map((a) => a.slug);  fs.writeFileSync(appsPath, JSON.stringify(apps, null, 1), "utf8");

  const summary = {
    applied,
    missingCount: missing.length,
    missing: missing.slice(0, 80),
    badLangCount: badLang.length,
    badLang: badLang.slice(0, 80),
    remainingCount: remaining.length,
    remaining: remaining.slice(0, 80),
  };
  fs.writeFileSync(path.join(outDir, "merge-report.json"), JSON.stringify(summary, null, 2), "utf8");
  console.log(JSON.stringify({ applied, missing: missing.length, badLang: badLang.length, remaining: remaining.length }));
  if (remaining.length > 0 || missing.length > 0 || badLang.length > 0) process.exitCode = 1;
}

console.error("неизвестная команда: используйте split или merge");
process.exit(1);
