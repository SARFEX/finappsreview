import previews from '../../../data-site/alternative-cards.json';
import logos from './logos.json';
import { getAlternatives } from './curated';

const byKey = new Map(Object.entries(previews));

export const alternativeCards = getAlternatives().map(({ urlKey, targetSlug, targetName, alternatives }) => {
  const preview = byKey.get(urlKey);
  if (!preview) throw new Error('Missing alternatives card for ' + urlKey);
  const { examples, description } = preview;
  const listed = new Set(alternatives.map(app => app.slug));
  if (examples.length !== 3 || new Set(examples).size !== 3 ||
      examples.some(slug => !listed.has(slug) || slug === targetSlug || !Object.hasOwn(logos.has, slug))) {
    throw new Error('Choose three distinct alternatives with logos from ' + urlKey);
  }

  // Mint has artwork but no live catalog profile. Only targetSlug can link to an app.
  // https://mint.intuit.com/mint-static-hp-resources/favicon-mint-144.png
  const sourceLogo = targetSlug ?? urlKey;
  if (targetSlug && !Object.hasOwn(logos.has, targetSlug)) {
    throw new Error('Missing source logo for ' + urlKey);
  }
  const title = targetName + ' alternatives';
  return { slug: urlKey, title, description, targetSlug, sourceLogo, examples };
});

export function alternativesFor(...slugs: string[]) {
  return slugs.flatMap(slug => alternativeCards.filter(card => card.targetSlug === slug));
}
