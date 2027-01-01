// Derived from the original /img/tops/ and /img/articles/ illustrations.
export const cardWidths = [216, 390, 720];

export function cardImageUrl(src, width) {
  return src.replace('/img/', '/img/cards/' + width + '/');
}

export function comparisonImage(pair) {
  return '/img/compare/' + pair + '.webp';
}

export function alternativeImage(slug) {
  return '/img/alternatives/' + slug + '.webp';
}
