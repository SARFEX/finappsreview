import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { parse } from 'parse5';
import sharp from 'sharp';
import { cardImageUrl, cardWidths } from '../src/data/guide-images.mjs';
import { isListed } from '../src/data/ranking-criteria.mjs';
import { filterApps, normalizeName } from '../src/client/category-filters.ts';

const read = file => readFileSync(new URL(file, import.meta.url), 'utf8');
const data = file => JSON.parse(read('../../data-site/' + file + '.json'));
const tops = data('tops');
const apps = JSON.parse(read('../../database/apps.json'));
const names = new Map(apps.map(app => [app.slug, app.name]));
const pairs = data('compare-pairs').map(({ aSlug, bSlug }) => {
  const slug = aSlug + '-vs-' + bSlug;
  return {
    aSlug, bSlug,
    title: names.get(aSlug) + ' vs ' + names.get(bSlug),
    href: '/compare/' + slug + '/',
    image: '/img/compare/' + slug + '.webp',
  };
});
const previews = data('alternative-cards');
const alternatives = data('alternatives').map(({ urlKey, targetSlug, targetName, alternatives: options }) => ({
  urlKey, targetSlug, options,
  title: targetName + ' alternatives',
  href: '/alternatives/' + urlKey + '/',
  image: '/img/alternatives/' + urlKey + '.webp',
}));
const routes = new Map(data('hero-images').images.map(img =>
  [(img.kind === 'top' ? '/top/' : '/articles/') + img.slug + '/', img]));
const articles = readdirSync(new URL('../src/content/articles/', import.meta.url))
  .filter(name => name.endsWith('.md')).map(name => '/articles/' + name.slice(0, -3) + '/');

const attr = (node, key) => node.attrs?.find(a => a.name === key)?.value;
const hasClass = (node, name) => attr(node, 'class')?.split(/\s+/).includes(name);
const text = node => node.value ?? node.childNodes.map(text).join('').trim();
function find(root, matches) {
  const found = [];
  function visit(node) {
    if (matches(node)) found.push(node);
    node.childNodes?.forEach(visit);
  }
  visit(root);
  return found;
}
function cards(route, doc = parse(read('../dist' + route + 'index.html'))) {
  const links = find(doc, node => node.tagName === 'a' && hasClass(node, 'guide-card'));
  const result = new Map(links.map(link => [attr(link, 'href'), link]));
  assert.equal(result.size, links.length, 'Duplicate card on ' + route);
  assert.ok(!result.has(route), 'Self-link on ' + route);
  return result;
}

const logoIndex = JSON.parse(read('../src/data/logos.json')).has;
function checkAppIcon(node, slug) {
  const images = find(node, n => hasClass(n, 'app-logo'));
  const avatars = find(node, n => hasClass(n, 'app-avatar'));
  assert.equal(images.length + avatars.length, 1, slug);
  if (Object.hasOwn(logoIndex, slug)) {
    assert.equal(images.length, 1, slug);
    assert.equal(attr(images[0], 'src'), '/logos/' + slug + '.png', slug);
    assert.equal(attr(images[0], 'alt'), '', slug);
  } else {
    assert.equal(avatars.length, 1, slug);
    assert.equal(attr(avatars[0], 'aria-hidden'), 'true', slug);
    assert.ok(text(avatars[0]).length, slug);
  }
}

test('listed logos resolve to decodable PNGs and exclude hosts and old placeholders', async () => {
  for (const slug of ['expense-manager', 'expenseowl', 'opentaxsolver', 'fathom', 'fileyourtaxes-com', 'flow']) {
    assert.ok(!Object.hasOwn(logoIndex, slug), slug);
  }
  for (const slug of Object.keys(logoIndex)) {
    assert.ok(names.has(slug), slug);
    const image = sharp(readFileSync(new URL('../dist/logos/' + slug + '.png', import.meta.url)));
    assert.equal((await image.metadata()).format, 'png', slug);
    const alpha = await image.ensureAlpha().extractChannel('alpha').raw().toBuffer();
    assert.ok(alpha.some(value => value > 0), slug);
  }
});

test('filter counts predict switching one choice while retaining the other conditions', () => {
  const rows = [
    { name: 'cafe', feature: ['offline', 'budget'], region: ['Spain'], platform: ['ios'], pricing: ['free'], os: ['1'] },
    { name: 'cafepro', feature: ['budget'], region: ['Spain'], platform: ['ios'], pricing: ['paid'], os: [] },
    { name: 'cafenotes', feature: ['offline'], region: ['Global'], platform: ['ios'], pricing: ['free'], os: ['1'] },
    { name: 'cash', feature: [], region: ['Spain'], platform: ['web'], pricing: ['free'], os: [] },
  ];
  assert.equal(normalizeName('Café-Pro'), 'cafepro');
  for (const state of [{}, { q: 'CAFÉ', region: 'Spain' },
    { feature: 'offline', region: 'Spain', pricing: 'paid' },
    { pricing: 'free', os: '1', platform: 'ios', feature: 'budget' }]) {
    const { countFor, matches } = filterApps(rows, state);
    const evaluate = filters => rows.filter(row => Object.entries(filters).every(([key, value]) =>
      key === 'q' ? row.name.includes(normalizeName(value)) : row[key].includes(value)));
    assert.deepEqual([...matches], evaluate(state));
    for (const key of ['feature', 'platform', 'pricing', 'region', 'os']) {
      for (const value of new Set(rows.flatMap(row => row[key]))) {
        assert.equal(countFor(key, value), evaluate({ ...state, [key]: value }).length, key + ' ' + value);
      }
    }
  }
});

test('category cards, feature shortcuts and filter values agree with the catalog', () => {
  const bySlug = new Map(apps.map(app => [app.slug, app]));
  for (const id of new Set(apps.map(app => app.category || 'unknown'))) {
    const doc = parse(read('../dist/category/' + id + '/index.html'));
    const form = find(doc, n => n.tagName === 'form' && attr(n, 'id') === 'filters')[0];
    assert.ok(form, id);
    // Reserve room from the first paint. The controls become interactive after setup.
    assert.equal(attr(form, 'hidden'), undefined, id);
    assert.notEqual(attr(form, 'inert'), undefined, id);
    for (const option of find(form, n => n.tagName === 'option' && attr(n, 'value'))) {
      assert.ok(attr(option, 'data-label') && text(option).startsWith(attr(option, 'data-label') + ' ('), id);
    }
    assert.deepEqual(find(form, n => n.tagName === 'select').map(n => attr(n, 'name')),
      ['feature', 'region', 'platform', 'pricing'], id);
    const tiles = find(doc, n => hasClass(n, 'app-card'));
    const tasks = find(form, n => attr(n, 'data-task'));
    assert.equal(tasks.length, 3, id);
    for (const task of tasks) {
      const feature = attr(task, 'data-task');
      const matches = tiles.filter(n => attr(n, 'data-features').split(' ').includes(feature));
      assert.ok(matches.length > 0, id + ' ' + feature);
      assert.equal(Number(find(task, n => n.tagName === 'span').map(text).join('')), matches.length, feature);
    }
    for (const tile of tiles) {
      const slug = attr(tile, 'href').split('/')[2];
      const app = bySlug.get(slug);
      checkAppIcon(tile, slug);
      assert.equal(attr(tile, 'hidden'), undefined, slug);
      assert.equal(attr(tile, 'data-pricing'), app.pricingModel, slug);
      assert.equal(attr(tile, 'data-platforms'), app.platforms.join(' '), slug);
      assert.equal(attr(tile, 'data-os'), app.openSource === true ? '1' : '0', slug);
      assert.equal(attr(tile, 'data-features'), (app.features ?? []).join(' '), slug);
      for (const tag of find(tile, n => attr(n, 'data-feature'))) {
        assert.ok(app.features.includes(attr(tag, 'data-feature')), slug);
      }
      if (app.regions?.length === 1 && app.regions[0] === 'globally') {
        assert.equal(attr(tile, 'data-regions'), 'Global', slug);
      }
    }
  }
});

test('home and directory share category links, counts, labels and icons', async () => {
  const groups = new Map();
  for (const app of apps) {
    const id = app.category || 'unknown';
    if (!groups.has(id)) groups.set(id, []);
    groups.get(id).push('/app/' + app.slug + '/');
  }

  const expected = [];
  for (const [id, profiles] of groups) {
    const href = '/category/' + id + '/';
    const doc = parse(read('../dist' + href + 'index.html'));
    const label = find(doc, n => n.tagName === 'h1').map(text).join('');
    assert.ok(label, href);
    if (id === 'unknown') assert.equal(label, 'Other finance apps');
    const visible = find(doc, n => n.tagName === 'a' && hasClass(n, 'app-card'));
    assert.deepEqual(visible.map(a => attr(a, 'href')).sort(), profiles.sort(), href);

    const image = '/img/categories/' + id + '.webp';
    const meta = await sharp(readFileSync(new URL('../dist' + image, import.meta.url))).metadata();
    assert.equal(meta.format, 'webp', image);
    assert.ok(meta.width === meta.height && meta.width >= 108, image);
    expected.push({ href, label, count: profiles.length, image });
  }
  expected.sort((a, b) => b.count - a.count);
  for (const route of ['/', '/category/']) {
    const doc = parse(read('../dist' + route + 'index.html'));
    const links = find(doc, n => n.tagName === 'a' && hasClass(n, 'cat-card'));
    assert.deepEqual(links.map(a => attr(a, 'href')), expected.map(c => c.href), route);
    for (const [i, link] of links.entries()) {
      const { href, label, count, image } = expected[i];
      assert.equal(find(link, n => hasClass(n, 'name')).map(text).join(''), label, href);
      assert.equal(find(link, n => hasClass(n, 'count')).map(text).join(''), count + (count === 1 ? ' app' : ' apps'), href);
      assert.deepEqual(find(link, n => n.tagName === 'img').map(img => attr(img, 'src')), [image], href);
    }
  }
});

test('directories show every guide once with its own summary and both responsive covers', () => {
  for (const [section, urls] of [
    ['/top/', tops.map(t => '/top/' + t.slug + '/')],
    ['/articles/', articles],
  ]) {
    const links = cards(section);
    assert.deepEqual(new Set(links.keys()), new Set(urls));
    const descriptions = new Set();
    for (const [url, link] of links) {
      const summary = find(link, n => hasClass(n, 'summary')).map(text).join('');
      const target = parse(read('../dist' + url + 'index.html'));
      const [meta] = find(target, n => n.tagName === 'meta' && attr(n, 'name') === 'description');
      assert.ok(summary && summary === attr(meta, 'content'), 'Stale summary for ' + url);
      assert.doesNotMatch(text(link), /ranked entries|ranked by total/i);
      descriptions.add(summary);
      const hero = routes.get(url);
      assert.ok(hero, 'No cover in manifest for ' + url);
      for (const [theme, file] of [['light', hero.file], ['dark', hero.fileDark]]) {
        const [img] = find(link, n => n.tagName === 'img' && hasClass(n, theme));
        assert.ok(img && attr(img, 'src') === '/' + file, theme + ' cover for ' + url);
        const variants = cardWidths.map(width => {
          const path = cardImageUrl('/' + file, width);
          assert.ok(statSync(new URL('../dist' + path, import.meta.url)).size > 0, path);
          return path + ' ' + width + 'w';
        });
        assert.equal(attr(img, 'srcset'), variants.join(', '), url);
      }
    }
    assert.equal(descriptions.size, links.size, 'Repeated summaries on ' + section);
  }
});

test('dated product checks link to the right summaries and never replace the scoring date', () => {
  const titles = new Set();
  for (const top of tops) {
    const pkg = data('tops-content/' + top.slug);
    for (const key of ['title', 'intro', 'order', 'top3', 'apps', 'faq', 'lastUpdated']) {
      assert.deepEqual(top[key], pkg[key], top.slug + ' ' + key);
    }
    assert.ok(!titles.has(top.title), top.slug);
    titles.add(top.title);
    const doc = parse(read('../dist/top/' + top.slug + '/index.html'));
    assert.equal(find(doc, n => n.tagName === 'h1').map(text).join(''), top.title);
    const byline = find(doc, n => hasClass(n, 'byline'))[0];
    const times = find(byline, n => n.tagName === 'time').map(n => attr(n, 'datetime'));
    const checks = top.apps.filter(app => app.sourceCheck);
    const latest = checks.map(app => app.sourceCheck.date).sort().at(-1);
    assert.deepEqual(times, latest ? [top.lastUpdated, latest] : [top.lastUpdated], top.slug);
    const page = find(doc, n => n.tagName === 'script' && attr(n, 'type') === 'application/ld+json')
      .map(node => JSON.parse(text(node))).find(data => data['@type'] === 'WebPage');
    assert.equal(page.dateModified, [top.lastUpdated, latest].filter(Boolean).sort().at(-1), top.slug);
    const summaries = find(doc, n => hasClass(n, 'top-item'));
    assert.deepEqual(summaries.map(n => attr(n, 'id')), top.order.map(slug => 'review-' + slug), top.slug);
    const jumps = find(byline, n => attr(n, 'href')?.startsWith('#review-'));
    assert.deepEqual(jumps.map(n => attr(n, 'href')),
      checks.filter(app => app.sourceCheck.date === latest).map(app => '#review-' + app.slug), top.slug);
    for (const app of checks) {
      const { date, sources } = app.sourceCheck;
      const matched = summaries.find(n => attr(n, 'id') === 'review-' + app.slug);
      const note = find(matched, n => hasClass(n, 'source-check'))[0];
      assert.equal(attr(find(note, n => n.tagName === 'time')[0], 'datetime'), date);
      assert.equal(new Date(date).toISOString().slice(0, 10), date);
      assert.ok(sources.length && sources.every(s => s.label && new URL(s.url).protocol === 'https:'), app.slug);
      assert.deepEqual(find(note, n => n.tagName === 'a').map(n => [text(n), attr(n, 'href')]),
        sources.map(s => [s.label, s.url]), app.slug);
      const preview = top.top3.find(pick => pick.slug === app.slug);
      if (preview) assert.deepEqual(preview, app, app.slug);
    }
  }
});

test('ranking directory structured data follows the visible cards in order', () => {
  const doc = parse(read('../dist/top/index.html'));
  const list = find(doc, n => n.tagName === 'script' && attr(n, 'type') === 'application/ld+json')
    .map(node => JSON.parse(text(node))).find(data => data['@type'] === 'ItemList');
  const links = cards('/top/');
  assert.equal(list.numberOfItems, links.size);
  assert.deepEqual(list.itemListElement.map(item => [new URL(item.url).pathname, item.name]),
    [...links].map(([href, link]) => [href, find(link, n => n.tagName === 'h3').map(text).join('')]));
});

test('profiles show matching guides and distinguish ranked places from unranked apps', () => {
  for (const app of apps) {
    const expected = new Map(tops.filter(top => isListed(app, top)).map(top => {
      const position = top.order.indexOf(app.slug) + 1;
      return ['/top/' + top.slug + '/', position ? '#' + position : 'Unranked'];
    }));
    const actual = new Map();
    const route = '/app/' + app.slug + '/';
    const doc = parse(read('../dist' + route + 'index.html'));
    checkAppIcon(find(doc, n => hasClass(n, 'app-head-left'))[0], app.slug);
    const links = cards(route, doc);
    checkPairs(links, pairs.filter(p => p.aSlug === app.slug || p.bSlug === app.slug), app.slug);
    checkLogoCards(links, alternatives.filter(a => a.targetSlug === app.slug), '/alternatives/', app.slug);
    for (const [url, link] of links) {
      if (url.startsWith('/top/')) actual.set(url, find(link, n => hasClass(n, 'place')).map(text).join(''));
    }
    assert.deepEqual(actual, expected, app.slug);
  }
});

function checkPairs(links, expected, route) {
  checkLogoCards(links, expected, '/compare/', route);
}

function checkLogoCards(links, expected, prefix, route = prefix) {
  const actual = [...links.keys()].filter(href => href.startsWith(prefix));
  assert.deepEqual(new Set(actual), new Set(expected.map(p => p.href)), route);
  for (const { href, title, image } of expected) {
    const link = links.get(href);
    assert.deepEqual(find(link, n => n.tagName === 'img').map(img => attr(img, 'src')), [image], route);
    assert.equal(find(link, n => hasClass(n, 'guide-title')).map(text).join(''), title, route);
  }
}

test('comparison directory, profiles and ranking cards use the table order for both logos', () => {
  checkPairs(cards('/compare/'), pairs, '/compare/');
  const home = cards('/');
  const featured = pairs.filter(p => home.has(p.href));
  assert.ok(featured.length);
  checkPairs(home, featured, '/');
  for (const top of tops) {
    const expected = pairs.filter(p => top.order.includes(p.aSlug) && top.order.includes(p.bSlug));
    checkPairs(cards('/top/' + top.slug + '/'), expected, top.slug);
  }
  for (const { href, aSlug, bSlug, image } of pairs) {
    const doc = parse(read('../dist' + href + 'index.html'));
    checkLogoCards(cards(href, doc), alternatives.filter(a => [aSlug, bSlug].includes(a.targetSlug)), '/alternatives/', href);
    const logos = find(doc, n => hasClass(n, 'compare-logo')).map(n => attr(n, 'src'));
    assert.deepEqual(logos, ['/logos/' + aSlug + '.png', '/logos/' + bSlug + '.png'], href);
    assert.ok(find(doc, n => n.tagName === 'img' && attr(n, 'src') === image).length, href);
  }
});

test('each comparison has its own WebP with two nonempty, distinct logo panels', async () => {
  const seen = new Set();
  for (const { image } of pairs) {
    const file = readFileSync(new URL('../dist' + image, import.meta.url));
    assert.ok(!seen.has(image), image);
    seen.add(image);
    const meta = await sharp(file).metadata();
    assert.deepEqual([meta.format, meta.width, meta.height], ['webp', 480, 224], image);
    const panels = await Promise.all([38, 298].map(left =>
      sharp(file).extract({ left, top: 36, width: 144, height: 144 })
        .resize(16, 16).removeAlpha().raw().toBuffer()));
    for (const panel of panels) assert.ok(Math.max(...panel) - Math.min(...panel) > 24, image);
    assert.ok(!panels[0].equals(panels[1]), image);
  }
});

test('alternatives on the home page and in the directory lead to complete, unranked lists', () => {
  const links = cards('/alternatives/');
  checkLogoCards(links, alternatives, '/alternatives/');
  const featured = ['ynab', 'mint', 'quickbooks', 'monarch-money'];
  checkLogoCards(cards('/'), alternatives.filter(a => featured.includes(a.urlKey)), '/alternatives/', '/');
  const summaries = new Set();
  for (const { href, title, image, targetSlug, urlKey, options } of alternatives) {
    const link = links.get(href);
    const summary = find(link, n => hasClass(n, 'summary')).map(text).join('');
    assert.equal(summary, previews[urlKey].description, href);
    assert.ok(summary && !summaries.has(summary), href);
    summaries.add(summary);

    const doc = parse(read('../dist' + href + 'index.html'));
    assert.equal(find(doc, n => n.tagName === 'h1').map(text).join(''), title, href);
    assert.equal(find(doc, n => n.tagName === 'img' && attr(n, 'src') === image).length, 1, href);
    const profile = '/app/' + (targetSlug ?? urlKey) + '/';
    assert.equal(find(doc, n => attr(n, 'href') === profile).length > 0, Boolean(targetSlug), href);

    const visible = find(doc, n => n.tagName === 'a' && hasClass(n, 'option'));
    const expected = options.map(({ slug }) => ['/app/' + slug + '/', names.get(slug)]);
    assert.deepEqual(visible.map(a => [attr(a, 'href'), find(a, n => n.tagName === 'h3').map(text).join('')]), expected, href);
    for (const [i, a] of visible.entries()) {
      const copy = find(a, n => n.tagName === 'p').map(text);
      assert.deepEqual(copy, [options[i].bestFor, options[i].blurb].filter(Boolean), href);
    }
    const list = find(doc, n => n.tagName === 'script' && attr(n, 'type') === 'application/ld+json')
      .map(node => JSON.parse(text(node))).find(data => data['@type'] === 'ItemList');
    assert.equal(new URL(list.image).pathname, image, href);
    assert.equal(list.numberOfItems, visible.length, href);
    assert.deepEqual(list.itemListElement.map(item => [new URL(item.url).pathname, item.name]), expected, href);
  }
});

test('each alternatives cover shows the source and three apps from that specific guide', async () => {
  // Compare small RGB samples after compositing over white to allow for WebP compression.
  const sample = image => image.resize(16, 16)
    .flatten({ background: 'white' }).raw().toBuffer();
  const tiles = [[28, 36, 144], [267, 15, 82], [267, 123, 82], [377, 69, 82]];
  for (const { urlKey, targetSlug, image, options } of alternatives) {
    const examples = previews[urlKey].examples;
    const slugs = [targetSlug ?? urlKey, ...examples];
    assert.equal(new Set(slugs).size, tiles.length, image);
    assert.ok(examples.every(s => options.some(o => o.slug === s)), image);
    const file = readFileSync(new URL('../dist' + image, import.meta.url));
    const meta = await sharp(file).metadata();
    assert.deepEqual([meta.format, meta.width, meta.height], ['webp', 480, 224], image);
    for (const [i, [left, top, size]] of tiles.entries()) {
      const src = readFileSync(new URL('../dist/logos/' + slugs[i] + '.png', import.meta.url));
      // Fit to the real tile first. At 16px, rounding a non-square logo's
      // margins directly can move the artwork by a whole sample pixel.
      const fitted = await sharp(src).resize(size, size, { fit: 'contain', background: 'white' }).png().toBuffer();
      const expected = await sample(sharp(fitted));
      const actual = await sample(sharp(file).extract({ left, top, width: size, height: size }));
      const error = actual.reduce((sum, v, j) => sum + Math.abs(v - expected[j]), 0) / actual.length;
      assert.ok(error < 15, image + ' logo mismatch: ' + slugs[i] + ' (' + error + ')');
    }
  }
});

test('home, ranking and article cards lead to other published guides', () => {
  const pages = [...articles, ...tops.map(t => '/top/' + t.slug + '/')];
  const targets = new Set([...pages, ...pairs.map(p => p.href), ...alternatives.map(a => a.href)]);
  for (const route of ['/', ...pages]) {
    const links = cards(route);
    assert.ok(links.size > 0, route);
    for (const url of links.keys()) assert.ok(targets.has(url), route + ' → ' + url);
  }
});
