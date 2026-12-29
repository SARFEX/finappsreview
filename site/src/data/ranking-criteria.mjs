// Required features and platform support apply to every ranked entry.
// Category and pricing are pool filters. They are not hard limits on ranked apps.
export function isEligible(app, criteria) {
  return app.status !== 'discontinued'
    && (criteria.features ?? []).every((feature) => app.features?.includes(feature))
    && (!criteria.anyPlatform?.length || criteria.anyPlatform.some((p) => app.platforms?.includes(p)));
}

export function matchesCriteria(app, criteria) {
  return isEligible(app, criteria)
    && (!criteria.pricingModel || app.pricingModel === criteria.pricingModel)
    && (!criteria.category || app.category === criteria.category);
}

// On an app page, include both its ranked positions and its unranked catalog matches.
export function isListed(app, top) {
  if (!app) return false;
  return top.order?.includes(app.slug)
    ? isEligible(app, top.criteria)
    : matchesCriteria(app, top.criteria);
}

// Links labelled "ranked" refer exclusively to the numbered list, in both directions.
export function areRankedTogether(top, aSlug, bSlug) {
  return Boolean(top.order?.includes(aSlug) && top.order.includes(bSlug));
}
