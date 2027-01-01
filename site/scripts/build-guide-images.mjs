import { mkdir, readdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import { cardImageUrl, cardWidths } from '../src/data/guide-images.mjs';

// Only generate the thumbnails in dist. Dev serves the original files from public.
export async function buildGuideImages(dir) {
  for (const section of ['articles', 'tops']) {
    const source = new URL('img/' + section + '/', dir);
    for (const width of cardWidths) {
      await mkdir(new URL('img/cards/' + width + '/' + section + '/', dir), { recursive: true });
    }
    const files = (await readdir(source)).filter(f => f.endsWith('.webp'));
    for (const file of files) {
      const image = sharp(fileURLToPath(new URL(file, source)));
      await Promise.all(cardWidths.map(width => {
        const path = cardImageUrl('/img/' + section + '/' + file, width);
        return image.clone().resize({ width }).webp({ quality: 82 })
          .toFile(fileURLToPath(new URL(path.slice(1), dir)));
      }));
    }
  }
}
