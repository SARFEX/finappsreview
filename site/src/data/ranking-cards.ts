import groups from '../../../data-site/ranking-groups.json';
import { getTops } from './curated';

// The directory controls grouping and short link titles. Each preview uses
// the description of its destination, including on the home page.
export const rankings = getTops();
const bySlug = new Map(rankings.map(top => [top.slug, top]));
const seen = new Set<string>();

export const rankingGroups = groups.map(group => ({
  ...group,
  cards: group.cards.map(card => {
    const top = bySlug.get(card.slug);
    if (!top || seen.has(card.slug)) throw new Error('Unknown or repeated ranking: ' + card.slug);
    seen.add(card.slug);
    return { ...card, description: top.description };
  }),
}));

for (const slug of bySlug.keys()) {
  if (!seen.has(slug)) throw new Error('Add the ranking to ranking-groups.json: ' + slug);
}

const cards = new Map(rankingGroups.flatMap(group => group.cards).map(card => [card.slug, card]));

export function rankingCard(slug: string) {
  const card = cards.get(slug);
  if (!card) throw new Error('Missing ranking card: ' + slug);
  return card;
}
