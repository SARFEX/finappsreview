// Run with Node 22+ from the project root:
// node --experimental-strip-types --test tools/recommendations.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { getSimilarApps } from '../site/src/data/related.ts';
import { isListed, areRankedTogether } from '../site/src/data/ranking-criteria.mjs';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const apps = read('database/apps.json');
const bySlug = new Map(apps.map(app => [app.slug, app]));
const tops = read('data-site/tops.json');
const pairs = read('data-site/compare-pairs.json');

test('an editorial ranking can cross categories but cannot waive status, platform or required features', () => {
  const top = { order: ['a'], criteria: { anyPlatform: ['ios', 'android'], category: 'budgeting', features: ['goals'] } };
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

test('comparison links require two ranked apps in either direction', () => {
  for (const top of tops) {
    const ranked = new Set(top.order);
    for (const { aSlug, bSlug } of pairs) {
      const expected = ranked.has(aSlug) && ranked.has(bSlug);
      assert.equal(areRankedTogether(top, aSlug, bSlug), expected);
      assert.equal(areRankedTogether(top, bSlug, aSlug), expected);
      if (expected) assert.ok(isListed(bySlug.get(aSlug), top) && isListed(bySlug.get(bSlug), top));
    }
  }
  const sample = { order: ['a'], criteria: { features: ['goals'] } };
  assert.ok(isListed({ slug: 'b', features: ['goals'] }, sample));
  assert.equal(areRankedTogether(sample, 'a', 'b'), false);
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
