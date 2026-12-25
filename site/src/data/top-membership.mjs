// Shared by the Astro pages and the Node editorial tools. A web listing alone
// never implies an installed app. Mobile lists accept either phone platform.
export function matchesPlatform(app, criteria) {
  return !criteria.platforms?.length ||
    criteria.platforms.some(platform => app.platforms?.includes(platform));
}

export function meetsRequirements(app, criteria) {
  return matchesPlatform(app, criteria) &&
    (criteria.features ?? []).every(feature => app.features?.includes(feature));
}

export function matchesCriteria(app, criteria) {
  return meetsRequirements(app, criteria) &&
    (!criteria.pricingModel || app.pricingModel === criteria.pricingModel) &&
    (!criteria.category || app.category === criteria.category);
}

// Category and price frame the automatic selection. Editors can include
// cross-category products, but required features and platforms still apply.
export function isListed(app, top) {
  if (!app || app.status === 'discontinued') return false;
  return top.order?.includes(app.slug)
    ? meetsRequirements(app, top.criteria)
    : matchesCriteria(app, top.criteria);
}

// Include existing head-to-head pages for all ranked pairs. For unranked
// entries, keep only the relevant pairs selected for this particular list.
export function linksComparison(top, a, b, group) {
  if (!isListed(a, top) || !isListed(b, top)) return false;
  if (top.order?.includes(a.slug) && top.order.includes(b.slug)) return true;
  return group?.pairs.some(pair =>
    (pair.a === a.slug && pair.b === b.slug) ||
    (pair.a === b.slug && pair.b === a.slug)
  ) ?? false;
}
