#!/usr/bin/env node
/**
 * check-quality.mjs — детерминированная проверка качества данных каталога.
 * Проверяет database/apps.json и data-site/*.json:
 *   1. Карточки-дубли одного продукта (по нормализованному имени).
 *   2. Подозрительные статусы: discontinued при релизе >= 2024 (противоречие).
 *   3. Топы: приложения с status='discontinued' в подборке (проблема),
 *      повтор slug'а внутри одного топа (проблема), проверка обязательных
 *      функций и платформ для всех записей order.
 *   4. Пары сравнений: aSlug === bSlug (проблема), пара и её реверс
 *      одновременно (проблема), slug вне базы (проблема).
 *
 * Отчёт: data-quality-report.json. Код возврата: 0 — нет проблем; 1 — есть.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { matchesCriteria, isListed } from "../site/src/data/top-membership.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));

const problems = [];
const warnings = [];

const norm = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]/g, "");

// --- 1. одноимённые карточки ---
const byName = new Map();
for (const a of apps) {
  const n = norm(a.name);
  if (!n) continue;
  if (!byName.has(n)) byName.set(n, []);
  byName.get(n).push(a.slug);
}
const nameDups = [...byName.entries()].filter(([, v]) => v.length > 1);
for (const [n, slugs] of nameDups) {
  warnings.push(`одноимённые карточки [${n}]: ${slugs.join(", ")} — разные продукты (оставить) или дубль (слить)?`);
}

// --- 2. противоречивые статусы ---
const CYR = /[\u0400-\u04FF]/;
for (const a of apps) {
  if (CYR.test(a.name || "")) problems.push(`${a.slug}: name содержит кириллицу (нужно латинское написание бренда)`);
  if (a.status === "discontinued" && (a.yearLatestRelease || 0) >= 2024 && !a.verificationNotes) {
    warnings.push(`${a.slug}: status=discontinued, но yearLatestRelease=${a.yearLatestRelease} — требует проверки`);
  }
}

// --- 3. топы ---
const tops = JSON.parse(fs.readFileSync(path.join(root, "data-site", "tops.json"), "utf8"));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
for (const top of tops) {
  const matched = apps.filter((a) => a.status !== "discontinued" && matchesCriteria(a, top.criteria));
  const slugs = matched.map((a) => a.slug);
  const dup = slugs.filter((s, i) => slugs.indexOf(s) !== i);
  if (dup.length > 0) problems.push(`топ ${top.slug}: повтор slug в подборке: ${[...new Set(dup)].join(", ")}`);
  const disc = apps.filter((a) => a.status === "discontinued" && matchesCriteria(a, top.criteria)).map((a) => a.slug);
  if (disc.length > 0) {
    warnings.push(`топ ${top.slug}: discontinued-карточки исключены фильтром топов: ${disc.join(", ")}`);
  }
  if (Array.isArray(top.order)) {
    const orderDup = top.order.filter((s, i) => top.order.indexOf(s) !== i);
    if (orderDup.length > 0) problems.push(`топ ${top.slug}: повтор slug в order: ${[...new Set(orderDup)].join(", ")}`);
    for (const s of top.order) {
      if (!isListed(bySlug.get(s), top)) problems.push(`топ ${top.slug}: приложение ${s} отсутствует, закрыто или не соответствует обязательным критериям`);
    }
  }
}

// --- 4. пары сравнений ---
const pairs = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-pairs.json"), "utf8"));
const seenPairs = new Set();
for (const p of pairs) {
  const key = `${p.aSlug}|${p.bSlug}`;
  const rev = `${p.bSlug}|${p.aSlug}`;
  if (p.aSlug === p.bSlug) problems.push(`пара сравнивает приложение с самим собой: ${p.aSlug}`);
  if (seenPairs.has(key)) problems.push(`дубликат пары: ${key}`);
  if (seenPairs.has(rev)) problems.push(`пара и её реверс обе существуют: ${key}`);
  seenPairs.add(key);
  if (!bySlug.has(p.aSlug)) problems.push(`пара ${key}: aSlug не в базе`);
  if (!bySlug.has(p.bSlug)) problems.push(`пара ${key}: bSlug не в базе`);
}

const summary = {
  apps: apps.length,
  nameDupGroups: nameDups.length,
  problems,
  warnings,
};
fs.writeFileSync(path.join(root, "data-quality-report.json"), JSON.stringify(summary, null, 2), "utf8");
console.log(JSON.stringify({ problems: problems.length, warnings: warnings.length, apps: apps.length }));
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
