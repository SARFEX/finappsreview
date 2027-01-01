// Some store downloads use the opposite format to their fixed public extension.
// Cloudflare infers Content-Type from that extension. Only touch the built copies.
import { readFile, readdir, writeFile } from 'node:fs/promises';
import sharp from 'sharp';

const dist = new URL('../dist/', import.meta.url);

// Some favicons are 16px marks centered on a 128px transparent canvas.
// Crop transparent padding only, with no upscaling or changes to the originals.
async function smallMark(image, { width, height }) {
  const alpha = await image.clone().extractChannel('alpha').raw().toBuffer();
  let left = width, top = height, right = -1, bottom = -1;
  for (let i = 0; i < alpha.length; i++) {
    if (!alpha[i]) continue;
    const x = i % width, y = Math.floor(i / width);
    left = Math.min(left, x);
    top = Math.min(top, y);
    right = Math.max(right, x);
    bottom = Math.max(bottom, y);
  }
  if (right < 0) throw new Error('Empty logo');
  if (right - left + 1 > width / 2 || bottom - top + 1 > height / 2) return;
  return { left, top, width: right - left + 1, height: bottom - top + 1 };
}

async function normalize(directory, extension, format) {
  const dir = new URL(directory + '/', dist);
  const files = (await readdir(dir)).filter((name) => name.endsWith(extension));
  let converted = 0;
  let saved = 0;

  async function processFile(name) {
    const file = new URL(name, dir);
    const original = await readFile(file);
    const image = sharp(original);
    const info = await image.metadata();
    if (info.format === format) {
      if (directory !== 'logos' || !info.hasAlpha) return;
      const bounds = await smallMark(image, info);
      if (!bounds) return;
      image.extract(bounds);
    }
    if (!['png', 'jpeg'].includes(info.format)) throw new Error(`Unexpected ${info.format} file: ${file}`);

    // The catalog displays logos at 22–44px. Keep the 128px size used by existing PNGs.
    const result = format === 'png'
      ? await image.resize({ width: 128, withoutEnlargement: true }).png().toBuffer()
      : await image.flatten({ background: '#fff' }).jpeg({ quality: 92, chromaSubsampling: '4:4:4' }).toBuffer();
    await writeFile(file, result);
    converted++;
    saved += original.length - result.length;
  }

  for (let i = 0; i < files.length; i += 4) {
    await Promise.all(files.slice(i, i + 4).map(processFile));
  }
  console.log(`[normalize-images] ${directory}: ${converted}/${files.length} converted, ${(saved / 1048576).toFixed(1)} MiB saved`);
}

await normalize('logos', '.png', 'png');
await normalize('shots', '.jpg', 'jpeg');
