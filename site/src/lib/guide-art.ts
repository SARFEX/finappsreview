import sharp from 'sharp';

const sizes = {
  176: { padding: 16, radius: 43, shadow: 6 },
  100: { padding: 9, radius: 24, shadow: 3 },
};
type Tile = { slug: string; x: number; y: number; size: keyof typeof sizes };
const transparent = { r: 0, g: 0, b: 0, alpha: 0 };
const icons = new Map<string, Promise<Buffer>>();

async function prepareIcon(slug: string, side: number) {
  const logo = sharp('public/logos/' + slug + '.png');
  const { width, height } = await logo.metadata();
  // Some icons are small marks centered on a much larger blank canvas.
  // Leave normal app backgrounds intact and add padding back to small marks.
  const cropped = await logo.clone().trim({ threshold: 15 }).png().toBuffer({ resolveWithObject: true });
  const small = cropped.info.width < width / 2 && cropped.info.height < height / 2;
  const inset = small ? Math.round(side / 10) : 0;
  const size = side - 2 * inset;
  const icon = small ? sharp(cropped.data) : logo;
  const mask = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${side}" height="${side}">
    <rect width="${side}" height="${side}" rx="${Math.round(side / 4.8)}" fill="white"/></svg>`);
  return icon.resize(size, size, { fit: 'contain', background: transparent })
    .extend({ top: inset, bottom: inset, left: inset, right: inset, background: transparent })
    .composite([{ input: mask, blend: 'dest-in' }])
    .png().toBuffer();
}

async function icon({ slug, x, y, size }: Tile) {
  const pad = sizes[size].padding;
  const side = size - 2 * pad;
  const key = slug + '/' + side;
  let pending = icons.get(key);
  if (!pending) {
    pending = prepareIcon(slug, side);
    icons.set(key, pending);
  }
  return { input: await pending, left: x + pad, top: y + pad };
}

function plate({ x, y, size }: Tile) {
  const { radius, shadow } = sizes[size];
  const rect = `x="${x}" width="${size}" height="${size}" rx="${radius}"`;
  return `<rect ${rect} y="${y + shadow}" fill="#18181b" opacity=".08"/>
    <rect ${rect} y="${y}" fill="white" stroke="url(#edge)" stroke-width="3"/>`;
}

// Transparent background for both themes. Draw symbols as paths so the
// production build does not depend on the machine's installed fonts.
export async function logoCover(tiles: Tile[], symbol: string) {
  const frame = Buffer.from(
    '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="224" viewBox="0 0 480 224">' +
    '<defs><linearGradient id="edge" x2="0" y2="1"><stop stop-color="#fafafa"/><stop offset="1" stop-color="#dedee2"/></linearGradient></defs>' +
    symbol + tiles.map(plate).join('') + '</svg>',
  );
  const image = await sharp(frame)
    .composite(await Promise.all(tiles.map(icon)))
    .webp({ quality: 90, alphaQuality: 95 })
    .toBuffer();
  return new Response(new Uint8Array(image), { headers: { 'Content-Type': 'image/webp' } });
}
