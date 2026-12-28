// Подбор «Похожих приложений» для карточек: та же категория, максимум общих
// признаков. Порядок детерминирован (сборка воспроизводима), без ручных
// предпочтений: score → имя → slug.
export interface AppCardLite {
  slug: string;
  name: string;
  category?: string;
  status?: string;
  features?: string[];
  platforms?: string[];
}

// Группировка кандидатов по категории кэшируется по ссылке массива кандидатов:
// на страницу передаётся один и тот же импортированный apps.json, поэтому
// группировка делается один раз за сборку, а не полный проход по всем
// приложениям на каждую из 2216 карточек.
const categoryGroupsCache = new WeakMap<AppCardLite[], Map<string, AppCardLite[]>>();

function categoryGroups(candidates: AppCardLite[]): Map<string, AppCardLite[]> {
  let groups = categoryGroupsCache.get(candidates);
  if (!groups) {
    groups = new Map();
    for (const a of candidates) {
      const key = a.category || 'unknown';
      const list = groups.get(key);
      if (list) list.push(a);
      else groups.set(key, [a]);
    }
    categoryGroupsCache.set(candidates, groups);
  }
  return groups;
}

// Похожие = та же категория, не сам appId и не закрытые проекты.
// Ранжирование: общие функции (вес 2) и общие платформы (вес 1) по убыванию,
// затем алфавит по имени (ru), затем slug — стабильный tie-break.
export function getSimilarApps(
  current: AppCardLite,
  candidates: AppCardLite[],
  limit: number,
): AppCardLite[] {
  const currentFeatures = new Set(Array.isArray(current.features) ? current.features : []);
  const currentPlatforms = new Set(Array.isArray(current.platforms) ? current.platforms : []);

  return (categoryGroups(candidates).get(current.category || 'unknown') ?? [])
    .filter((a) => a.slug !== current.slug && a.status !== 'discontinued')
    .map((a) => {
      const features = Array.isArray(a.features) ? a.features : [];
      const platforms = Array.isArray(a.platforms) ? a.platforms : [];
      let sharedFeatures = 0;
      for (const f of features) if (currentFeatures.has(f)) sharedFeatures++;
      let sharedPlatforms = 0;
      for (const p of platforms) if (currentPlatforms.has(p)) sharedPlatforms++;
      return { app: a, sharedFeatures, score: sharedFeatures * 2 + sharedPlatforms };
    })
    .filter(({ sharedFeatures }) => sharedFeatures > 0)
    .sort(
      (x, y) =>
        y.score - x.score ||
        x.app.name.localeCompare(y.app.name, 'ru') ||
        x.app.slug.localeCompare(y.app.slug),
    )
    .slice(0, limit)
    .map((s) => s.app);
}
