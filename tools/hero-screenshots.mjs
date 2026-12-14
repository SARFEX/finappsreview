#!/usr/bin/env node
// hero-screenshots.mjs — скриншоты собранного сайта (site/dist) в светлой и тёмной
// теме, для визуальной приёмки hero-иллюстраций на странице. Браузер — headless
// Chrome/Edge, без новых зависимостей; dist раздаёт встроенный статический сервер.
//
//   node tools/hero-screenshots.mjs --pages "/,top/<slug>,articles/<slug>"
//        [--dist site/dist] [--out _tmp/hero-shots] [--themes light,dark]
//        [--widths 1280,390] [--heights 800,844] [--per-sheet 3] [--browser <path>]
//
// Главная страница задаётся как «/»; прочие страницы — путь без краевых слэшей.
//
// Тема: страница ставит data-theme из localStorage/prefers-color-scheme; для
// headless-снимка сервер при запросе с ?theme=light|dark добавляет в <head> строку,
// задающую тему до первой отрисовки.
// Итог — по контактному листу на каждую ширину (страница — строка, света|тьма),
// собираются tools/hero-sheet.mjs. stdout — одна строка JSON.
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { buildSheet } from './hero-sheet.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const sharp = createRequire(path.join(root, 'site', 'package.json'))('sharp');

const BROWSER_CANDIDATES = [
  process.env.CHROME_PATH,
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
].filter(Boolean);

const list = (value) => String(value ?? '').split(',').map((s) => s.trim()).filter(Boolean);

function parseArgs(argv) {
  const flags = {};
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (!arg.startsWith('--')) continue;
    const next = argv[i + 1];
    if (next === undefined || next.startsWith('--')) flags[arg.slice(2)] = true;
    else {
      flags[arg.slice(2)] = next;
      i += 1;
    }
  }
  return flags;
}

const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.woff2': 'font/woff2' };
// Окно Chrome не бывает уже 500 px (молча расширяется, а снимок обрезается), поэтому
// мобильную ширину эмулируем iframe: /__frame?src=/top/<slug>/&theme=light&w=390&h=844.
const MIN_WINDOW_WIDTH = 600;
// Путь страницы на сайте и её имя в имени файла и на листе; «/» — главная.
const pagePath = (page) => (page === '/' ? '' : `/${page}`);
const pageName = (page) => (page === '/' ? 'home' : page.replace(/\//g, '--'));

function serveDist(distDir) {
  const server = http.createServer((req, res) => {
    try {
      const url = new URL(req.url, 'http://localhost');
      if (url.pathname === '/__frame') {
        const src = String(url.searchParams.get('src') ?? '').replace(/[^a-zA-Z0-9/_-]/g, '');
        const theme = url.searchParams.get('theme') === 'dark' ? 'dark' : 'light';
        const w = Math.min(2000, Math.max(200, Number(url.searchParams.get('w')) || 390));
        const h = Math.min(4000, Math.max(200, Number(url.searchParams.get('h')) || 844));
        res.writeHead(200, { 'Content-Type': MIME['.html'] });
        res.end(
          `<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#808080}iframe{display:block;border:0;width:${w}px;height:${h}px}</style></head><body><iframe src="${src}?theme=${theme}"></iframe></body></html>`,
        );
        return;
      }
      let file = path.join(distDir, decodeURIComponent(url.pathname));
      if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
      if (!file.startsWith(distDir) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
        res.writeHead(404);
        res.end('not found');
        return;
      }
      const theme = url.searchParams.get('theme');
      // Тему задаём явно для обоих значений: headless-браузер берёт системную
      // (на машине с тёмной темой «светлый» снимок вышел бы тёмным).
      if ((theme === 'dark' || theme === 'light') && file.endsWith('.html')) {
        const html = fs.readFileSync(file, 'utf8').replace(
          '</head>',
          `<script>document.documentElement.dataset.theme="${theme}";</script></head>`,
        );
        res.writeHead(200, { 'Content-Type': MIME['.html'] });
        res.end(html);
        return;
      }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] ?? 'application/octet-stream' });
      fs.createReadStream(file).pipe(res);
    } catch {
      res.writeHead(500);
      res.end('error');
    }
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server)));
}

function shot(browser, url, width, height, out) {
  return new Promise((resolve, reject) => {
    const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'hero-chrome-'));
    const args = [
      '--headless=new',
      '--disable-gpu',
      '--hide-scrollbars',
      '--force-device-scale-factor=1',
      '--no-first-run',
      '--no-default-browser-check',
      '--run-all-compositor-stages-before-draw',
      '--virtual-time-budget=8000',
      `--window-size=${width},${height}`,
      `--user-data-dir=${profile}`,
      `--screenshot=${out}`,
      url,
    ];
    let settled = false;
    const done = (error) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      child.kill();
      fs.rmSync(profile, { recursive: true, force: true });
      if (error) reject(error);
      else resolve();
    };
    const child = spawn(browser, args, { stdio: 'ignore' });
    // На случай, если браузер не закроится сам (зависшая вкладка): снимок считается готовым по файлу.
    const timer = setTimeout(() => done(new Error(`таймаут снимка ${url}`)), 90_000);
    child.on('error', done);
    child.on('exit', (code) => {
      if (fs.existsSync(out) && fs.statSync(out).size > 0) done();
      else done(new Error(`браузер завершился с кодом ${code}, снимок не создан: ${path.basename(out)}`));
    });
  });
}

async function main() {
  const flags = parseArgs(process.argv.slice(2));
  const pages = list(flags.pages);
  if (pages.length === 0) throw new Error('нужен --pages "/,top/<slug>,articles/<slug>"');
  const distDir = path.resolve(root, flags.dist ?? path.join('site', 'dist'));
  if (!fs.existsSync(distDir)) throw new Error(`нет каталога ${flags.dist ?? 'site/dist'} — сначала соберите сайт`);
  const outDir = path.resolve(root, flags.out ?? path.join('_tmp', 'hero-shots'));
  fs.mkdirSync(outDir, { recursive: true });
  const themes = list(flags.themes ?? 'light,dark');
  const widths = list(flags.widths ?? '1280,390').map(Number);
  const heights = list(flags.heights ?? '800,844').map(Number);
  const perSheet = Number(flags['per-sheet'] ?? 3);
  const browser = flags.browser && flags.browser !== true
    ? path.resolve(root, flags.browser)
    : BROWSER_CANDIDATES.find((candidate) => fs.existsSync(candidate));
  if (!browser) throw new Error('не найден Chrome/Edge; задайте --browser <path>');

  const server = await serveDist(distDir);
  const { port } = server.address();
  const shots = [];
  try {
    for (let w = 0; w < widths.length; w += 1) {
      const width = widths[w];
      const height = heights[Math.min(w, heights.length - 1)];
      for (const page of pages) {
        for (const theme of themes) {
          const name = `${pageName(page)}--${theme}--${width}.png`;
          const out = path.join(outDir, name);
          fs.rmSync(out, { force: true });
          const framed = width < MIN_WINDOW_WIDTH;
          const url = framed
            ? `http://127.0.0.1:${port}/__frame?src=${pagePath(page)}/&theme=${theme}&w=${width}&h=${height}`
            : `http://127.0.0.1:${port}${pagePath(page)}/?theme=${theme}`;
          if (framed) {
            const raw = path.join(outDir, `.raw-${name}`);
            await shot(browser, url, MIN_WINDOW_WIDTH, height, raw);
            await sharp(raw).extract({ left: 0, top: 0, width, height }).png().toFile(out);
            fs.rmSync(raw, { force: true });
          } else {
            await shot(browser, url, width, height, out);
          }
          shots.push({ page, theme, width, file: out });
        }
      }
    }
  } finally {
    server.close();
  }

  const sheets = [];
  for (const width of widths) {
    for (let i = 0; i < pages.length; i += perSheet) {
      const slice = pages.slice(i, i + perSheet);
      const items = slice.flatMap((page) =>
        themes.map((theme) => ({
          file: shots.find((s) => s.page === page && s.theme === theme && s.width === width).file,
          label: `${page === '/' ? 'home' : page} · ${theme}`,
        })),
      );
      const out = path.join(outDir, `pages-${width}-${Math.floor(i / perSheet) + 1}.png`);
      sheets.push(
        await buildSheet({
          items,
          out,
          cols: themes.length,
          width: width >= 1000 ? 620 : width,
          background: '#d4d4d8',
        }),
      );
    }
  }
  process.stdout.write(
    `${JSON.stringify({
      ok: true,
      shots: shots.length,
      browser: path.basename(browser),
      sheets: sheets.map((s) => ({ file: path.relative(root, s.out).replace(/\\/g, '/'), width: s.width, height: s.height })),
    })}\n`,
  );
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  main().catch((error) => {
    process.stdout.write(`${JSON.stringify({ ok: false, error: error.message })}\n`);
    process.exitCode = 1;
  });
}
export { main };
