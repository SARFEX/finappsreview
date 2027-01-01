import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { parse } from 'parse5';
import { cardImageUrl, cardWidths } from '../src/data/guide-images.mjs';
import { isListed } from '../src/data/ranking-criteria.mjs';

const read = file => readFileSync(new URL(file, import.meta.url), 'utf8');
const data = file => JSON.parse(read('../../data-site/' + file + '.json'));
const tops = data('tops');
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
function cards(route) {
  const doc = parse(read('../dist' + route + 'index.html'));
  const links = find(doc, node => node.tagName === 'a' && hasClass(node, 'guide-card'));
  const result = new Map(links.map(link => [attr(link, 'href'), link]));
  assert.equal(result.size, links.length, 'Duplicate card on ' + route);
  assert.ok(!result.has(route), 'Self-link on ' + route);
  return result;
}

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

test('ranking directory structured data follows the visible cards in order', () => {
  const doc = parse(read('../dist/top/index.html'));
  const list = find(doc, n => n.tagName === 'script' && attr(n, 'type') === 'application/ld+json')
    .map(node => JSON.parse(text(node))).find(data => data['@type'] === 'ItemList');
  const links = cards('/top/');
  assert.equal(list.numberOfItems, links.size);
  assert.deepEqual(list.itemListElement.map(item => [new URL(item.url).pathname, item.name]),
    [...links].map(([href, link]) => [href, find(link, n => n.tagName === 'h3').map(text).join('')]));
});

test('app cards distinguish ranked places from unranked catalog matches', () => {
  const apps = JSON.parse(read('../../database/apps.json'));
  for (const app of apps) {
    const expected = new Map(tops.filter(top => isListed(app, top)).map(top => {
      const position = top.order.indexOf(app.slug) + 1;
      return ['/top/' + top.slug + '/', position ? '#' + position : 'Unranked'];
    }));
    const actual = new Map();
    for (const [url, link] of cards('/app/' + app.slug + '/')) {
      if (url.startsWith('/top/')) actual.set(url, find(link, n => hasClass(n, 'place')).map(text).join(''));
    }
    assert.deepEqual(actual, expected, app.slug);
  }
});

test('home, ranking and article cards lead to other published guides', () => {
  const pages = [...articles, ...tops.map(t => '/top/' + t.slug + '/')];
  for (const route of ['/', ...pages]) {
    const links = cards(route);
    assert.ok(links.size > 0, route);
    for (const url of links.keys()) assert.ok(pages.includes(url), route + ' → ' + url);
  }
});
