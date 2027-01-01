import test from 'node:test';
import assert from 'node:assert/strict';
import { checkCopilotPage, checkFacts, editorialCheck, pageCopy } from './editorial-rules.mjs';
import pricing from '../../data-site/verified-pricing.json' with { type: 'json' };
import apps from '../../database/apps.json' with { type: 'json' };

const check = editorialCheck(['Moneydance', 'Moneyspire', 'Banktivity'].map(name => ({ name })), '2026-12-30');

test('distinguishes monthly billing from a rounded annual equivalent', () => {
  for (const copy of [
    '$9/month or $109/year',
    'Copilot costs $9/month, or $109/year.',
    'Copilot Money is $9/month (a limited web offer) or $109/year.',
    'Copilot Money costs $9 per month on the web.',
    '$9/month or $109 billed yearly',
    'Copilot costs $18/month or $129/year.',
    'The web offer is $18/month billed monthly or $139/year.',
    'Copilot is $12/month or $109/year.',
  ]) assert.match(check(copy, 'copilot-money'), /Copilot/, copy);
  assert.match(check('$9/month or $109/year'), /Copilot/);
  assert.equal(check('Copilot costs $18/month or $109/year (about $9.08 per month).'), undefined);
  assert.equal(check('Copilot shows $9/month billed annually.'), undefined);
  assert.equal(check('Monarch costs $14.99/month or $99.99/year. Copilot costs $18/month or $109/year.'), undefined);
  assert.equal(check('Standalone business plan at $9/month.', 'another-product'), undefined);
});

test('rejects internal notes and old catalogue sizes', () => {
  for (const text of ['all-index.json', 'verified in this session', 'checked in this run',
    'in this research', 'automated fetches', 'highest pre-score']) {
    assert.match(check(text), /служебный/);
  }
  assert.match(check('Our catalog (2,169 records)'), /размер/);
  assert.equal(check('Our catalog (3 records)'), undefined);
  assert.equal(check('Export 2,169 records as JSON.'), undefined);
});

test('checks claims of absence against the current app names', () => {
  assert.match(check('Moneydance, Moneyspire and Banktivity are not in the database.'), /moneydance/);
  assert.match(check("Moneyspire or Banktivity are not in our catalog's database."), /moneyspire/);
  assert.match(check('Banktivity is missing from the catalog.'), /banktivity/);
  assert.equal(check('Moneydance is in the catalog. Unknown is not in the database.'), undefined);
  assert.equal(check('Moneydance is not in this shortlist.'), undefined);
});

test('an offer is valid through the specified day', () => {
  assert.match(check('Offer recorded as valid through November 29, 2026.'), /истёкшее/);
  assert.equal(check('Offer valid through December 30, 2026.'), undefined);
  assert.equal(check('Offer through January 4, 2027.'), undefined);
  assert.equal(check('Released November 29, 2026.'), undefined);
});

test('checks shared access and separates export claims from historical feedback', () => {
  assert.match(check('Household sharing is announced as coming soon.', 'copilot-money'), /Households/);
  assert.match(check('No shared access.', 'onbalance'), /совместном/);
  assert.match(check('onbalance supports CSV export.'), /CSV/);
  assert.match(check('Offline CSV export for tax season.', 'onbalance'), /CSV/);
  assert.equal(check('No data sharing with advertisers.', 'onbalance'), undefined);
  assert.equal(check('A review requested CSV export. The developer confirmed text export.', 'onbalance'), undefined);
  assert.equal(check('Offline CSV export.', 'another-product'), undefined);
});

test('catches count-based Invoice Home limits', () => {
  assert.match(check('Free up to 10 invoices/month.', 'invoice-home'), /Invoice Home/);
  assert.match(check('Invoice Home offers 10 accounts per month.'), /Invoice Home/);
  assert.equal(check('Invoice Home covers $100 in invoices per month.'), undefined);
});

test('checks inline HTML, metadata and structured FAQ answers separately', () => {
  const copy = pageCopy(`
    <meta property="og:description" content="in this session">
    <script type="application/ld+json">{"acceptedAnswer":{"text":"Copilot costs $9/month or $109/year."}}</script>
    <p><a href="/app/moneydance/">Moneydance</a> is <strong>not</strong> in the catalog.</p>
    <p>Copilot costs <strong>&#36;9</strong>&nbsp;per month.</p>
    <blockquote>Offline CSV export</blockquote><script>const s = 'in this run'</script>
  `);
  assert.equal(copy.length, 4);
  assert.equal(copy.filter(text => check(text)).length, 4);
  assert.throws(() => pageCopy('<script type="application/ld+json">{bad}</script>'), SyntaxError);
});

test('does not associate a price with the adjacent product card', () => {
  const copy = pageCopy('<div><a class="app-card">Copilot Money</a><a class="card">Other app $9/month</a></div>');
  assert.equal(copy.length, 2);
  assert.ok(copy.every(text => !check(text)));
});

test('the verified facts must agree with the catalog, links and feature flags', () => {
  const fixture = structuredClone(apps.filter(app => app.slug in pricing || app.slug === 'onbalance'));
  assert.deepEqual(checkFacts(fixture), []);
  const get = slug => fixture.find(app => app.slug === slug);
  get('copilot-money').priceDetails = '$9/month or $109/year';
  get('onbalance').multiUser = null;
  get('invoice-home').priceDetails = '$1000 in invoices per month';
  get('quicken-simplifi').pricingUrl = null;
  get('portfolio-visualizer').priceDetails = 'Pro costs $30/month';
  get('cointracking').priceDetails = 'Free tax reports for 200 transactions';
  get('rocket-money').priceDetails = 'Bill negotiation for a commission';
  for (const app of fixture) assert.ok(checkFacts(fixture).some(issue => issue.startsWith(app.slug)));
});

test('FAQ questions and answers must match visible copy even with inline links', () => {
  const visible = '<div class="card faq-item"><h3>Which app?</h3><p>Try <a href="/app/moneydance/">Moneydance</a>.</p></div>';
  const faq = { '@type': 'FAQPage', mainEntity: [{
    name: 'Which app?', acceptedAnswer: { text: 'Try <a href="https://finapps.review/app/moneydance/">Moneydance</a>.' },
  }] };
  const schema = '<script type="application/ld+json">' + JSON.stringify(faq) + '</script>';
  assert.doesNotThrow(() => pageCopy(visible + schema));
  assert.throws(() => pageCopy(visible + schema.replace('Moneydance', 'Banktivity')), /FAQPage/);
  assert.throws(() => pageCopy(schema), /FAQPage/);
  assert.throws(() => pageCopy(visible), /FAQPage/);
});

test('requires a linked source and both prices on Copilot pricing pages', () => {
  const link = '<a href="' + pricing['copilot-money'].source + '">Pricing</a>';
  const terms = ['$18/month billed monthly or a promotional $109/year'];
  assert.equal(checkCopilotPage(link, terms), undefined);
  assert.match(checkCopilotPage('', terms), /ссылки/);
  assert.match(checkCopilotPage(link, ['$180/month or $109/year']), /цены/);
  assert.match(checkCopilotPage(link, ['$18/month']), /цены/);
});
