// Читает манифест hero-иллюстраций страниц топов, статей и главной из data-site/
// (каталог лежит вне корня site/, поэтому файл читается через node:fs, а не
// импортируется как модуль — тот же приём, что в curated.ts).
//
// Манифест ведёт tools/hero-images.mjs: style.size — размер серии, images — по
// записи на страницу (kind, slug, file, fileDark, alt). У каждой страницы два
// варианта одного сюжета: file — для светлой темы, fileDark — для тёмной; оба
// лежат в site/public и появляются там по мере генерации: страница, у которой
// какого-то из файлов ещё нет, строится без иллюстрации (getHeroImage возвращает null).
import { existsSync, readFileSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export type HeroImageKind = 'top' | 'article' | 'home';

// Запись манифеста, готовая к разметке.
export interface HeroImageRecord {
  kind: HeroImageKind;
  slug: string;
  // URL картинок на сайте: site/public раздаётся от корня. srcDark — та же сцена
  // для тёмной темы.
  src: string;
  srcDark: string;
  alt: string;
  // Размеры серии: по ним браузер резервирует место до загрузки.
  width: number;
  height: number;
}

interface HeroImageEntry {
  kind?: unknown;
  slug?: unknown;
  file?: unknown;
  fileDark?: unknown;
  alt?: unknown;
}

interface HeroImagesManifest {
  style?: { size?: { width?: unknown; height?: unknown } };
  // Форма файла не гарантируется (JSON читается как есть), доступ проверяется.
  images?: unknown;
}

const MANIFEST = 'data-site/hero-images.json';
// Путь в манифесте — от site/public, вида img/tops/<slug>.webp,
// img/articles/<slug>.dark.webp или img/home/home.webp. Строгая маска защищает
// и URL картинки, и путь на диске: путь с «..» или абсолютный не пройдёт.
const FILE_PATTERN = /^img\/[a-z0-9_-]+\/[a-z0-9_-]+(\.dark)?\.webp$/;

// Ищет путь, поднимаясь от текущего модуля к корню проекта (до 6 уровней — так же,
// как dataSiteUrl в curated.ts: при сборке модуль лежит в site/dist, в dev — в site/src).
function findUp(relative: string, check: (candidate: string) => boolean): string | null {
  let dir = new URL('.', import.meta.url);
  for (let depth = 0; depth < 6; depth++) {
    const candidate = fileURLToPath(new URL(relative, dir));
    if (check(candidate)) return candidate;
    dir = new URL('..', dir);
  }
  return null;
}

const statOf = (target: string) => {
  try {
    return statSync(target);
  } catch {
    return null;
  }
};
const isDirectory = (target: string) => statOf(target)?.isDirectory() === true;
const isFile = (target: string) => statOf(target)?.isFile() === true;

const isPositiveInt = (value: unknown): value is number =>
  typeof value === 'number' && Number.isInteger(value) && value > 0;

// Манифест читается на каждый вызов: файл небольшой, а сборка не должна падать,
// если он отсутствует, бит или перечитывается в момент перезаписи.
function readManifest(): HeroImagesManifest | null {
  const manifestPath = findUp(MANIFEST, existsSync);
  if (!manifestPath) return null;
  try {
    const data: unknown = JSON.parse(readFileSync(manifestPath, 'utf-8').replace(/^\uFEFF/, ''));
    return data !== null && typeof data === 'object' ? (data as HeroImagesManifest) : null;
  } catch {
    return null;
  }
}

// Картинка страницы топа (kind="top"), статьи (kind="article") или главной
// (kind="home").
// null — записи нет в манифесте, запись некорректна либо какого-то из двух
// вариантов ещё нет в site/public: страница строится без иллюстрации.
export function getHeroImage(kind: HeroImageKind, slug: string): HeroImageRecord | null {
  const manifest = readManifest();
  const images: unknown = manifest?.images;
  const entry = Array.isArray(images)
    ? (images as (HeroImageEntry | null | undefined)[]).find(
        (item) => item?.kind === kind && item?.slug === slug,
      )
    : undefined;
  if (!entry || typeof entry.file !== 'string' || !FILE_PATTERN.test(entry.file)) return null;
  if (typeof entry.fileDark !== 'string' || !FILE_PATTERN.test(entry.fileDark)) return null;

  // Без текста alt иллюстрация не выводится: картинка в шапке содержательная.
  const alt = typeof entry.alt === 'string' ? entry.alt.trim() : '';
  if (!alt) return null;

  // Размер серии: генератор приводит к нему обе картинки.
  const size = manifest?.style?.size;
  if (!size || !isPositiveInt(size.width) || !isPositiveInt(size.height)) return null;

  // Ближайший к модулю каталог public/ — это site/public.
  const publicDir = findUp('public/', isDirectory);
  if (!publicDir || !isFile(path.join(publicDir, entry.file)) || !isFile(path.join(publicDir, entry.fileDark))) {
    return null;
  }

  return {
    kind,
    slug,
    src: `/${entry.file}`,
    srcDark: `/${entry.fileDark}`,
    alt,
    width: size.width,
    height: size.height,
  };
}
