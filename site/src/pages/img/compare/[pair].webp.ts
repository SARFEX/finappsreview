import type { APIRoute } from 'astro';
import { logoCover } from '../../../lib/guide-art';
import { comparisonCards } from '../../../data/comparison-cards';

export function getStaticPaths() {
  return comparisonCards.map(({ slug, aSlug, bSlug }) => ({
    params: { pair: slug },
    props: { aSlug, bSlug },
  }));
}

const versus =
  '<path d="M180 110h120" stroke="#a1a1aa" stroke-width="3"/>' +
  '<circle cx="240" cy="109" r="33" fill="#18181b" stroke="#e4e4e7" stroke-width="3"/>' +
  '<path d="M220 99l7.5 20h3l7.5-20 M258 101c-4-3-15-3-15 3s15 3 15 10-12 6-16 3" fill="none" stroke="#b9ed76" stroke-linecap="round" stroke-linejoin="round" stroke-width="4.3"/>';

export const GET: APIRoute = ({ props }) => logoCover([
  { slug: props.aSlug, x: 22, y: 20, size: 176 },
  { slug: props.bSlug, x: 282, y: 20, size: 176 },
], versus);
