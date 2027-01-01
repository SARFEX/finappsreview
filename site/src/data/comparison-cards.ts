import summaries from '../../../data-site/compare-card-summaries.json';
import apps from './apps.json';
import logos from './logos.json';
import { getComparePairs } from './curated';

const shortCopy = new Map(Object.entries(summaries));
const bySlug = new Map(apps.map(app => [app.slug, app.name]));

function nameWithLogo(slug: string) {
  const name = bySlug.get(slug);
  if (!name || !Object.hasOwn(logos.has, slug)) {
    throw new Error('Missing comparison app or logo: ' + slug);
  }
  return name;
}

// Preserve the order in the comparison table, including when linked from app B.
export const comparisonCards = getComparePairs().map(pair => {
  const { aSlug, bSlug } = pair;
  const a = nameWithLogo(aSlug);
  const b = nameWithLogo(bSlug);
  const slug = aSlug + '-vs-' + bSlug;
  const title = a + ' vs ' + b;
  const copy = pair.description ?? pair.why;
  const summary = copy.startsWith(title + ': ') || copy.startsWith(title + '. ')
    ? copy.slice(title.length + 2).replace(/^[a-z]/, ch => ch.toUpperCase())
    : copy;
  return { aSlug, bSlug, slug, title, description: shortCopy.get(slug) ?? summary };
});
