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
