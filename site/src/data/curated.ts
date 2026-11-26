// Читает курируемые списки редакции из data-site/ (каталог лежит вне корня site/,
// поэтому файлы читаются через node:fs, а не импортируются как модули).
import { existsSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export interface ComparePair {
  aSlug: string;
  bSlug: string;
  category?: string;
  // Короткое редакционное meta description (150–160 знаков): первый тезис лида +
  // один цифровой факт + CTA. Пишется в data-site/compare-texts и вливается
  // tools/apply-compare-pairs.mjs. Не задан — meta собирается из лида (и режется
  // BaseLayout на 300 символах с «…»).
  description?: string;
  why: string;
  // Уникальный редакционный вывод «кому подходит каждый участник и что выбрать».
  // Не копирует descriptionShort приложений; без поля блок «Кому подходит» не показывается.
  verdict?: string;
  // Блок «Key differences» после лида: маркированный список ключевых отличий.
  // Пустой или незаданный — блок не рендерится.
  keyDifferences?: string[];
  // Подсказки выбора в блоке «Who it fits» после verdict:
  // «Pick <appA> if: …» и «Pick <appB> if: …». Каждая строка — только если поле задано.
  pickAIf?: string;
  pickBIf?: string;
  // Блок FAQ внизу страницы сравнения + FAQPage JSON-LD в head (3–5 вопросов:
  // цена/лицензия, оффлайн-режим, платформы, «кому подходит X vs Y»). Пишется в
  // пакеты data-site/compare-texts и compare-legacy-texts, вливается
  // tools/apply-compare-pairs.mjs. Не задан — блок не рендерится.
  faq?: { q: string; a: string }[];
}

export interface TopCriteria {
  features?: string[];
  depthFeatures?: string[];
  pricingModel?: string;
  category?: string;
}

export interface TopEntry {
  slug: string;
  title: string;
  description: string;
  category?: string;
  criteria: TopCriteria;
  why: string;
  // Редакционный порядок приложений (slug'и). Задан — первые позиции нумеруются,
  // подошедшие, но не перечисленные, идут в конец без номера («также подходит»).
  order?: string[];
  // Лид страницы топа. Если не задан, в лид идёт description; description при этом
  // всегда остаётся в meta description и ItemList JSON-LD.
  intro?: string;
  // Развёрнутые карточки «Top 3 picks»: whyHere — зачем приложение в топе,
  // strengths — сильные стороны, lacked — чего не хватает.
  top3?: { slug: string; whyHere: string; strengths: string[]; lacked: string }[];
  // Блок FAQ внизу страницы + JSON-LD FAQPage в head.
  faq?: { q: string; a: string }[];
  // Развёрнутые карточки для приложений из order вне Top 3 (позиции 4+) и для
  // помеченных «вне формальных критериев». Тот же формат, что у top3.
  apps?: { slug: string; whyHere: string; strengths: string[]; lacked: string }[];
  // Соседние топы для блока «Related tops» (внутренняя перелинковка кластера /top/).
  relatedTops?: { slug: string; note?: string }[];
  // Свежесть (YMYL): дата последней сверки фактов и первая публикация, ISO YYYY-MM-DD.
  // lastUpdated выводится под H1 («Last updated: …») и уходит в dateModified JSON-LD.
  lastUpdated?: string;
  datePublished?: string;
}

// Минимальный набор полей приложения каталога, нужный для фильтрации по критериям.
export interface AppLike {
  slug: string;
  name: string;
  category?: string;
  pricingModel?: string;
  features?: string[];
}

// Ищет файл в data-site/, поднимаясь от текущего модуля к корню проекта.
function dataSiteUrl(file: string): URL {
  let dir = new URL('.', import.meta.url);
  for (let depth = 0; depth < 6; depth++) {
    const candidate = new URL(`data-site/${file}`, dir);
    if (existsSync(fileURLToPath(candidate))) return candidate;
    dir = new URL('..', dir);
  }
  throw new Error(`Не найден data-site/${file} вверх по дереву от ${import.meta.url}`);
}

function readDataSiteJson<T>(file: string): T {
  return JSON.parse(readFileSync(dataSiteUrl(file), 'utf-8'));
}

export function getComparePairs(): ComparePair[] {
  return readDataSiteJson<ComparePair[]>('compare-pairs.json');
}

// Группы попарных сравнений внутри топов (tools/build-compare-groups.mjs):
// список приложений группы с карточками фактов и все пары группы. Используется
// для перелинковки кластера топ↔пары: блок пар на странице топа и строка
// «оба приложения в топе» на странице пары.
export interface CompareGroup {
  top: string;
  groupSize: number;
  cards: { slug: string; name: string; [key: string]: unknown }[];
  pairs: { a: string; b: string }[];
}

export function getCompareGroups(): CompareGroup[] {
  return readDataSiteJson<CompareGroup[]>('compare-groups.json');
}

export function getTops(): TopEntry[] {
  return readDataSiteJson<TopEntry[]>('tops.json');
}

// UX-скоры v3-аудита по slug приложения. Файла может не быть у старых топов —
// тогда вызывающий код откатывается к базовому UX по рейтингам.
export function getTopUxScores(slug: string): Record<string, number> {
  try {
    const data = readDataSiteJson<{ apps?: { slug: string; uxScore?: number }[] }>(
      `tops-v3-ux/${slug}.json`,
    );
    const scores: Record<string, number> = {};
    for (const app of data.apps ?? []) {
      if (typeof app.uxScore === 'number') scores[app.slug] = app.uxScore;
    }
    return scores;
  } catch {
    return {};
  }
}

// Источники топа (официальные страницы, по которым сверялись цены и факты).
// Пишутся tools/apply-tops-content.mjs в data-site/tops-sources/<slug>.json.
export function getTopSources(slug: string): string[] {
  try {
    const data = readDataSiteJson<{ slug: string; sources: string[] }>(`tops-sources/${slug}.json`);
    return Array.isArray(data.sources) ? data.sources : [];
  } catch {
    return [];
  }
}

// Страницы «X alternatives»: редакционные списки альтернатив для конкретного
// продукта (в том числе снятого с выпуска — у него нет слага в каталоге).
// Файла data-site/alternatives.json нет, он пуст или некорректен — возвращается
// пустой массив: индекс /alternatives/ показывает заглушку «coming soon», а
// детальные страницы не генерируются (сборка не падает).
export interface AlternativePage {
  urlKey: string;
  // Слаг цели в каталоге; null — цели нет в каталоге (снята с выпуска и т.п.).
  targetSlug: string | null;
  targetName: string;
  title: string;
  description: string;
  intro: string;
  alternatives: { slug: string; blurb: string; bestFor: string }[];
  faq: { q: string; a: string }[];
}

export function getAlternatives(): AlternativePage[] {
  try {
    const data = readDataSiteJson<AlternativePage[]>('alternatives.json');
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

const escapeHtml = (s: string): string =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// Минимальная разметка ссылок в редакционных текстах: [label](/internal/path) → <a>.
// Принимаются только внутренние пути (начинаются с «/»); HTML экранируется заранее,
// поэтому в текстах из data-site невозможен посторонний HTML.
export function renderRich(text: string): string {
  return escapeHtml(text).replace(
    /\[([^\]]+)\]\((\/[^)\s]*)\)/g,
    (_m, label: string, href: string) => `<a href="${href}">${label}</a>`,
  );
}

// Критерии топа: все перечисленные features присутствуют у приложения,
// pricingModel и category (если заданы) совпадают.
export function matchesCriteria(app: AppLike, criteria: TopCriteria): boolean {
  if (Array.isArray(criteria.features) && criteria.features.length > 0) {
    const features = Array.isArray(app.features) ? app.features : [];
    for (const f of criteria.features) {
      if (!features.includes(f)) return false;
    }
  }
  if (criteria.pricingModel && app.pricingModel !== criteria.pricingModel) return false;
  if (criteria.category && app.category !== criteria.category) return false;
  return true;
}
