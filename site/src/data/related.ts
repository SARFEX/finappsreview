// Related apps must share a category and at least one recorded feature.
export interface AppCardLite {
  slug: string;
  name: string;
  category?: string;
  status?: string;
  features?: string[];
  platforms?: string[];
  regions?: string[];
  website?: string;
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

// Payment and tax products are market-specific. Prefer an explicit region
// match, allow a global fallback, and never infer eligibility from a name.
export function getSimilarApps(
  current: AppCardLite,
  candidates: AppCardLite[],
  limit: number,
) {
  const features = new Set(current.features ?? []);
  if (!features.size) return [];
  const platforms = new Set(current.platforms ?? []);
  const regional = current.category === 'payments' || current.category === 'taxes';
  // Prefer a country/region explicitly shared by both records. A broad region
  // (e.g. Europe) alone does not establish support in each of its countries.
  const markets = new Set((current.regions ?? []).filter(r => r !== 'globally'));

  return (categoryGroups(candidates).get(current.category || 'unknown') ?? [])
    .flatMap((app) => {
      if (app.slug === current.slug || app.status === 'discontinued') return [];
      if (app.website && app.website === current.website && app.name === current.name) return [];
      const shared = (app.features ?? []).filter(f => features.has(f));
      if (!shared.length) return [];

      const region = regional ? app.regions?.find(r => markets.has(r)) : undefined;
      if (regional && markets.size && !region && !app.regions?.includes('globally')) return [];
      const sharedPlatforms = (app.platforms ?? []).filter(p => platforms.has(p)).length;
      return [{
        slug: app.slug, name: app.name, region, shared,
        score: shared.length * 2 + sharedPlatforms,
      }];
    })
    .sort((x, y) =>
      Number(Boolean(y.region)) - Number(Boolean(x.region)) ||
      y.score - x.score ||
      x.name.localeCompare(y.name, 'en') ||
      x.slug.localeCompare(y.slug),
    )
    .slice(0, limit);
}
