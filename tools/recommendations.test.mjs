// Run with Node 22+ from the project root:
// node --experimental-strip-types --test tools/recommendations.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { getSimilarApps } from '../site/src/data/related.ts';
import { isListed, linksComparison } from '../site/src/data/top-membership.mjs';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const apps = read('database/apps.json');
const bySlug = new Map(apps.map(app => [app.slug, app]));
const tops = read('data-site/tops.json');
const groups = read('data-site/compare-groups.json');
const pairs = read('data-site/compare-pairs.json');

test('an editorial ranking can cross categories but cannot waive status, platform or required features', () => {
  const top = { order: ['a'], criteria: { platforms: ['ios', 'android'], category: 'budgeting', features: ['goals'] } };
  const app = { slug: 'a', platforms: ['ios'], features: ['goals'], category: 'personal-finance' };
  assert.ok(isListed(app, top));
  assert.ok(!isListed({ ...app, status: 'discontinued' }, top));
  assert.ok(!isListed({ ...app, platforms: ['web'] }, top));
  assert.ok(!isListed({ ...app, features: [] }, top));
  assert.ok(!isListed({ ...app, slug: 'b' }, top));
  assert.ok(isListed({ ...app, slug: 'b', category: 'budgeting', platforms: ['android'] }, top));
});

test('every ranked entry qualifies and device-specific lists require a matching client', () => {
  const platforms = {
    'top-best-mobile-finance-apps': ['android', 'ios'],
    'top-best-mobile-cashflow-apps-solopreneurs': ['android', 'ios'],
    'top-best-windows-finance-apps': ['windows'],
    'top-best-macos-finance-apps': ['macos'],
  };
  for (const top of tops) {
    assert.equal(new Set(top.order).size, top.order.length);
    for (const slug of top.order) assert.ok(isListed(bySlug.get(slug), top), top.slug + ' / ' + slug);
    for (const app of apps.filter(a => isListed(a, top))) {
      assert.notEqual(app.status, 'discontinued');
      assert.ok(top.criteria.features?.every(f => app.features.includes(f)) ?? true);
      const allowed = platforms[top.slug];
      if (allowed) assert.ok(allowed.some(p => app.platforms.includes(p)), top.slug + ' / ' + app.slug);
    }
  }
});

test('comparison links match published lists in both directions, regardless of pair order', () => {
  for (const top of tops) {
    const group = groups.find(g => g.top === top.slug);
    for (const { aSlug, bSlug } of pairs) {
      const a = bySlug.get(aSlug);
      const b = bySlug.get(bSlug);
      assert.ok(a && b);
      const linked = linksComparison(top, a, b, group);
      assert.equal(linked, linksComparison(top, b, a, group));
      if (top.order.includes(aSlug) && top.order.includes(bSlug)) assert.ok(linked);
      if (linked) assert.ok(isListed(a, top) && isListed(b, top));
    }
  }
  const corporate = tops.find(t => t.slug === 'top-corporate-spend-management');
  const stale = { pairs: [{ a: 'bakuraku', b: 'onbalance' }] };
  assert.ok(!linksComparison(corporate, bySlug.get('bakuraku'), bySlug.get('onbalance'), stale));
});

test('related apps share documented features and avoid closed or unrelated local products', () => {
  const recommendations = app => getSimilarApps(app, apps, 4);
  assert.deepEqual(recommendations({ slug: 'empty', category: 'payments', features: [] }), []);
  const japan = recommendations(bySlug.get('sony-bank'));
  assert.equal(japan[0].slug, 'rakuten-bank');
  assert.equal(japan[0].region, 'Japan');
  for (const app of apps) {
    const related = recommendations(app);
    assert.ok(related.length <= 4);
    assert.equal(new Set(related.map(r => r.slug)).size, related.length);
    for (const { slug, shared, region } of related) {
      const other = bySlug.get(slug);
      assert.notEqual(other.slug, app.slug);
      assert.equal(other.category, app.category);
      assert.notEqual(other.status, 'discontinued');
      assert.ok(shared.length && shared.every(f => app.features.includes(f) && other.features.includes(f)));
      if (region) assert.ok(app.regions?.includes(region) && other.regions?.includes(region));
      if (['payments', 'taxes'].includes(app.category) && app.regions?.some(r => r !== 'globally')) {
        assert.ok(region || other.regions?.includes('globally'));
      }
    }
  }
});
