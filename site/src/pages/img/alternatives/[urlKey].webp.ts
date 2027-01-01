import type { APIRoute } from 'astro';
import { alternativeCards } from '../../../data/alternative-cards';
import { logoCover } from '../../../lib/guide-art';

export function getStaticPaths() {
  return alternativeCards.map(({ slug, sourceLogo, examples }) => ({
    params: { urlKey: slug },
    props: { sourceLogo, examples },
  }));
}

const arrow =
  '<circle cx="223" cy="109" r="31" fill="#18181b" stroke="#e4e4e7" stroke-width="3"/>' +
  '<path d="M209 109h28m-11-11 11 11-11 11" fill="none" stroke="#b9ed76" stroke-linecap="round" stroke-linejoin="round" stroke-width="5"/>';

export const GET: APIRoute = ({ props }) => logoCover([
  { slug: props.sourceLogo, x: 12, y: 20, size: 176 },
  { slug: props.examples[0], x: 258, y: 6, size: 100 },
  { slug: props.examples[1], x: 258, y: 114, size: 100 },
  { slug: props.examples[2], x: 368, y: 60, size: 100 },
], arrow);
