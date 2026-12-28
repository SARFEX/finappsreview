// Some store downloads use the opposite format to their fixed public extension.
// Cloudflare infers Content-Type from that extension. Only touch the built copies.
import { readFile, readdir, writeFile } from 'node:fs/promises';
import sharp from 'sharp';

const dist = new URL('../dist/', import.meta.url);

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
    if (info.format === format) return;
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
