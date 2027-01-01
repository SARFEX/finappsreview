import type { APIRoute } from 'astro';
import sharp from 'sharp';
import { comparisonCards } from '../../../data/comparison-cards';

export function getStaticPaths() {
  return comparisonCards.map(({ slug, aSlug, bSlug }) => ({
    params: { pair: slug },
    props: { aSlug, bSlug },
  }));
}

// One transparent image per pair works in both themes. Draw the lettering as
// paths so production and local builds do not need the same system fonts.
const frame = Buffer.from(
  '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="224" viewBox="0 0 480 224">' +
  '<defs><linearGradient id="edge" x2="0" y2="1"><stop stop-color="#fafafa"/><stop offset="1" stop-color="#dedee2"/></linearGradient></defs>' +
  '<path d="M180 110h120" stroke="#a1a1aa" stroke-width="3"/>' +
  [22, 282].map(x =>
    '<rect x="' + x + '" y="26" width="176" height="176" rx="43" fill="#18181b" opacity=".08"/>' +
    '<rect x="' + x + '" y="20" width="176" height="176" rx="43" fill="white" stroke="url(#edge)" stroke-width="3"/>'
  ).join('') +
  '<circle cx="240" cy="109" r="33" fill="#18181b" stroke="#e4e4e7" stroke-width="3"/>' +
  '<path d="M220 99l7.5 20h3l7.5-20 M258 101c-4-3-15-3-15 3s15 3 15 10-12 6-16 3" fill="none" stroke="#b9ed76" stroke-linecap="round" stroke-linejoin="round" stroke-width="4.3"/>' +
  '</svg>',
);

const side = 144;
const transparent = { r: 0, g: 0, b: 0, alpha: 0 };
const mask = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="144" height="144"><rect width="144" height="144" rx="30" fill="white"/></svg>');
const icons = new Map<string, Promise<Buffer>>();

async function prepareIcon(slug: string) {
  const logo = sharp('public/logos/' + slug + '.png');
  const { width, height } = await logo.metadata();
  // Some icons are small marks centered on a much larger blank canvas.
  // Leave normal app backgrounds intact and add padding back to small marks.
  const cropped = await logo.clone().trim({ threshold: 15 }).png().toBuffer({ resolveWithObject: true });
  const small = cropped.info.width < width / 2 && cropped.info.height < height / 2;
  const inset = small ? 14 : 0;
  const size = side - 2 * inset;
  const icon = small ? sharp(cropped.data) : logo;
  return icon.resize(size, size, { fit: 'contain', background: transparent })
    .extend({ top: inset, bottom: inset, left: inset, right: inset, background: transparent })
    .composite([{ input: mask, blend: 'dest-in' }])
    .png().toBuffer();
}

function icon(slug: string) {
  let pending = icons.get(slug);
  if (!pending) {
    pending = prepareIcon(slug);
    icons.set(slug, pending);
  }
  return pending;
}

export const GET: APIRoute = async ({ props }) => {
  const [left, right] = await Promise.all([icon(props.aSlug), icon(props.bSlug)]);
  const image = await sharp(frame)
    .composite([
      { input: left, left: 38, top: 36 },
      { input: right, left: 298, top: 36 },
    ])
    .webp({ quality: 90, alphaQuality: 95 })
    .toBuffer();
  return new Response(new Uint8Array(image), { headers: { 'Content-Type': 'image/webp' } });
};
