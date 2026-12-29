#!/usr/bin/env node
/**
 * apply-compare-pairs.mjs (v3) — валидирует тексты пар и вливает их в
 * data-site/compare-pairs.json с ЗАМЕНОЙ существующих записей (режим
 * редакторской переработки).
 *
 * Входы:
 *  - data-site/compare-groups.json — группы попарных сравнений топов;
 *  - data-site/compare-texts/<top>.json — пакеты групп (полное покрытие группы).
 *    Группа без пакета допустима только при полном покрытии проверенными
 *    текстами существующих пар из compare-legacy-texts-*.json;
 *  - data-site/compare-legacy-texts-*.json — переработанные наследие-пары
 *    (замена только существующих записей, добавление запрещено).
 *
 * Пакет: { top, texts: [{ a, b, why, verdict, keyDifferences, pickAIf, pickBIf, description?, faq? }] }
 * faq?: 3–5 вопросов ({q, a}) — блок FAQ страницы сравнения + FAQPage JSON-LD в head
 * (замечание панели: сравнения выпадали из AEO-выборки «X vs Y: is X free»).
 * Проверки: покрытие групп, длины (why ≥140, verdict ≥80, keyDifferences 2–4×≥25,
 * pickAIf/pickBIf ≥30), description (если задан) 150–160 без «…», faq (если задан)
 * 3–5 вопросов с q ≥15 и a ≥40, слаги живой базы, legacy-пара обязана существовать
 * в базе. Отчёт: compare-apply-report.json.
 * Exit 1 при проблемах. Уникальность — отдельный гейт check-uniqueness.mjs.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const groups = JSON.parse(fs.readFileSync(path.join(root, "data-site", "compare-groups.json"), "utf8"));
const pairsPath = path.join(root, "data-site", "compare-pairs.json");
const pairs = JSON.parse(fs.readFileSync(pairsPath, "utf8").replace(/^\uFEFF/, ""));
const apps = JSON.parse(fs.readFileSync(path.join(root, "database", "apps.json"), "utf8").replace(/^\uFEFF/, ""));
const bySlug = new Map(apps.map((a) => [a.slug, a]));
const textsDir = path.join(root, "data-site", "compare-texts");

const problems = [];
const report = { tops: groups.length, processedTops: 0, replaced: 0, added: 0, extras: [], problems };
const keyOf = (a, b) => [a, b].sort().join("|");

const finalByKey = new Map();
for (const p of pairs) finalByKey.set(keyOf(p.aSlug, p.bSlug), p);

const validText = (k, t, tag) => {
  let ok = true;
  if (!t.why || String(t.why).trim().length < 140) { problems.push(`${tag}: why короче 140 для ${k}`); ok = false; }
  if (!t.verdict || String(t.verdict).trim().length < 80) { problems.push(`${tag}: verdict короче 80 для ${k}`); ok = false; }
  if (!Array.isArray(t.keyDifferences) || t.keyDifferences.length < 2 || t.keyDifferences.length > 4 ||
      t.keyDifferences.some((x) => !x || String(x).trim().length < 25)) {
    problems.push(`${tag}: keyDifferences должны быть 2–4 пунктами по ≥25 символов для ${k}`); ok = false;
  }
  if (!t.pickAIf || String(t.pickAIf).trim().length < 30) { problems.push(`${tag}: pickAIf короче 30 для ${k}`); ok = false; }
  if (!t.pickBIf || String(t.pickBIf).trim().length < 30) { problems.push(`${tag}: pickBIf короче 30 для ${k}`); ok = false; }
  if (t.description !== undefined) {
    const d = String(t.description || "").trim();
    if (d.length < 150 || d.length > 160 || d.includes("…")) { problems.push(`${tag}: description должен быть 150–160 символов без «…» для ${k} (сейчас ${d.length})`); ok = false; }
  }
  if (t.faq !== undefined) {
    if (!Array.isArray(t.faq) || t.faq.length < 3 || t.faq.length > 5) {
      problems.push(`${tag}: faq должен быть 3–5 вопросами для ${k} (сейчас ${Array.isArray(t.faq) ? t.faq.length : "нет"})`); ok = false;
    } else {
      for (const item of t.faq) {
        if (!item || !item.q || String(item.q).trim().length < 15) { problems.push(`${tag}: вопрос faq короче 15 для ${k}`); ok = false; }
        if (!item || !item.a || String(item.a).trim().length < 40) { problems.push(`${tag}: ответ faq короче 40 для ${k}`); ok = false; }
      }
    }
  }
  return ok;
};

const faqOf = (t) =>
  Array.isArray(t.faq)
    ? { faq: t.faq.map((item) => ({ q: String(item.q).trim(), a: String(item.a).trim() })) }
    : {};

// Некоторые группы целиком состоят из пар из старых пакетов. Проверяем
// такое покрытие после валидации самих текстов, а не по наличию страниц.
const groupsWithoutPackage = [];
const validatedLegacy = new Set();
// --- пакеты групп ---
for (const g of groups) {
  const file = path.join(textsDir, `${g.top}.json`);
  if (!fs.existsSync(file)) { groupsWithoutPackage.push(g); continue; }
  let pkg;
  try { pkg = JSON.parse(fs.readFileSync(file, "utf8")); } catch (e) { problems.push(`${g.top}: пакет не JSON (${e.message})`); continue; }
  if (pkg.top !== g.top) problems.push(`${g.top}: в пакете top=${pkg.top}`);
  const expected = new Set(g.pairs.map((p) => keyOf(p.a, p.b)));
  const got = new Map();
  for (const t of pkg.texts || []) {
    const k = keyOf(t.a, t.b);
    if (got.has(k)) problems.push(`${g.top}: дубль текста для ${k}`);
    got.set(k, t);
  }
  for (const k of expected) if (!got.has(k)) problems.push(`${g.top}: нет текста для пары ${k}`);
  const extras = [...got.keys()].filter((k) => !expected.has(k));
  if (extras.length > 0) report.extras.push({ top: g.top, ignored: extras.length });
  for (const [k, t] of got) {
    if (!expected.has(k)) continue;
    if (!bySlug.has(t.a) || !bySlug.has(t.b)) { problems.push(`${g.top}: слаг вне базы в паре ${k}`); continue; }
    if (bySlug.get(t.a).status === "discontinued" || bySlug.get(t.b).status === "discontinued") { problems.push(`${g.top}: discontinued в паре ${k}`); continue; }
    if (!validText(k, t, g.top)) continue;
    const isNew = !finalByKey.has(k);
    if (isNew) report.added += 1; else report.replaced += 1;
    finalByKey.set(k, {
      aSlug: t.a, bSlug: t.b,
      why: String(t.why).trim(), verdict: String(t.verdict).trim(),
      keyDifferences: (t.keyDifferences || []).map((x) => String(x).trim()),
      pickAIf: String(t.pickAIf).trim(), pickBIf: String(t.pickBIf).trim(),
      ...(t.description !== undefined ? { description: String(t.description).trim() } : {}),
      ...faqOf(t),
      category: bySlug.get(t.a).category || "unknown",
    });
  }
  report.processedTops += 1;
}

// --- наследие-пары (только замена) ---
const dataSiteDir = path.join(root, "data-site");
const legacyFiles = fs.existsSync(dataSiteDir)
  ? fs.readdirSync(dataSiteDir).filter((f) => /^compare-legacy-texts.*\.json$/.test(f)).map((f) => path.join(dataSiteDir, f))
  : [];
for (const lf of legacyFiles) {
  let pkg;
  try { pkg = JSON.parse(fs.readFileSync(lf, "utf8")); } catch (e) { problems.push(`${path.basename(lf)}: не JSON (${e.message})`); continue; }
  for (const t of pkg.texts || []) {
    const k = keyOf(t.a, t.b);
    if (!finalByKey.has(k)) { problems.push(`legacy: пары ${k} нет в базе сравнений — добавление запрещено`); continue; }
    if (!bySlug.has(t.a) || !bySlug.has(t.b)) { problems.push(`legacy: слаг вне базы в паре ${k}`); continue; }
    if (!validText(k, t, "legacy")) continue;
    const prev = finalByKey.get(k);
    if (prev.aSlug !== t.a || prev.bSlug !== t.b) {
      problems.push(`legacy: перепутаны стороны сравнения ${k}`);
      continue;
    }
    validatedLegacy.add(k);
    report.replaced += 1;
    finalByKey.set(k, { ...prev,
      why: String(t.why).trim(), verdict: String(t.verdict).trim(),
      keyDifferences: (t.keyDifferences || []).map((x) => String(x).trim()),
      pickAIf: String(t.pickAIf).trim(), pickBIf: String(t.pickBIf).trim(),
      ...(t.description !== undefined ? { description: String(t.description).trim() } : {}),
      ...(Array.isArray(t.faq) ? faqOf(t) : {}),
    });
  }
}

for (const g of groupsWithoutPackage) {
  const missing = g.pairs.map(({ a, b }) => keyOf(a, b)).filter((k) => !validatedLegacy.has(k));
  if (!g.pairs.length || missing.length) {
    problems.push(`${g.top}: нет пакета ${g.top}.json, не покрыты пары: ${missing.join(", ")}`);
  } else {
    report.processedTops += 1;
  }
}

if (problems.length === 0) {
  fs.writeFileSync(pairsPath, JSON.stringify([...finalByKey.values()], null, 1) + "\n", "utf8");
}

report.totalPairs = finalByKey.size;
report.problems = problems;
fs.writeFileSync(path.join(root, "data-site", "compare-apply-report.json"), JSON.stringify(report, null, 2), "utf8");
console.log(JSON.stringify({ tops: groups.length, processedTops: report.processedTops, replaced: report.replaced, added: report.added, totalPairs: report.totalPairs, problems: problems.length }));
for (const p of problems) console.error("PROBLEM: " + p);
if (problems.length > 0) process.exitCode = 1;
