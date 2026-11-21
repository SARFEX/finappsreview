import fs from 'node:fs';

const pkg = JSON.parse(fs.readFileSync('data-site/tops-content/top-best-ai-finance-assistants.json', 'utf8'));
const db = JSON.parse(fs.readFileSync('database/apps.json', 'utf8'));
const apps = Array.isArray(db) ? db : (db.apps || Object.values(db));
const digest = JSON.parse(fs.readFileSync('data-site/digest/personal-finance.json', 'utf8'));
const fail = [];

// 1. schema keys vs sibling tops-content convention
const need = ['slug', 'title', 'description', 'intro', 'order', 'top3', 'faq', 'why', 'criteriaFeatures', 'criteriaCategory', 'datePublished', 'lastUpdated', 'sources'];
for (const k of need) if (!(k in pkg)) fail.push('missing key: ' + k);
if (pkg.slug !== 'top-best-ai-finance-assistants') fail.push('slug mismatch: ' + pkg.slug);
if (!['2026-11-11'].includes(pkg.datePublished) || pkg.lastUpdated !== '2026-11-11') fail.push('bad dates');

// 2. order == top3 slugs; each in db + digest, personal-finance, aiAssistant
const t3 = pkg.top3.map(x => x.slug);
if (JSON.stringify(t3) !== JSON.stringify(pkg.order)) fail.push('order != top3 slugs');
for (const s of pkg.order) {
  const a = apps.find(x => x.slug === s);
  const d = digest.find(x => x.slug === s);
  if (!a) fail.push(s + ': not in database/apps.json');
  else {
    if (!(a.features || []).includes('aiAssistant')) fail.push(s + ': db features lack aiAssistant');
    if (a.category !== 'personal-finance') fail.push(s + ': db category ' + a.category);
  }
  if (!d) fail.push(s + ': not in digest personal-finance.json');
  else if (!(d.features || []).includes('aiAssistant')) fail.push(s + ': digest features lack aiAssistant');
}

// 3. top3 completeness
for (const t of pkg.top3) {
  if (!t.whyHere || !t.lacked) fail.push(t.slug + ': missing whyHere/lacked');
  if (!Array.isArray(t.strengths) || t.strengths.length !== 3) fail.push(t.slug + ': strengths len ' + (t.strengths || []).length);
}

// 4. price tokens traceable to digest priceDetails (per card: whyHere/strengths/lacked combined)
const priceTokens = {
  'copilot-money': ['$9/month', '$109/year', '$119', '$18.00'],
  'origin': ['$1', '$99/year', '$12.99/month', '$119'],
  'finny': ['$3.49', '$24.99'],
};
for (const t of pkg.top3) {
  const txt = [t.whyHere, ...t.strengths, t.lacked].join(' ');
  for (const p of priceTokens[t.slug] || []) {
    if (!txt.includes(p)) fail.push(t.slug + ': card text lacks price token ' + p);
  }
}

// 5. display text: English only, no 'best' claims, no clickbait
const body = ['title', 'description', 'intro', 'why'].map(k => pkg[k]).join(' ') + JSON.stringify(pkg.top3) + JSON.stringify(pkg.faq);
if (/[А-Яа-яЁё]/.test(body)) fail.push('Cyrillic in display text');
const best = body.match(/\bbest\b/gi) || [];
if (best.length) fail.push("'best' appears " + best.length + "x in display text");
const hype = body.match(/\b(ultimate|game-changer|must-have|revolutionary|stunning|shocking|you won't believe)\b/gi) || [];
if (hype.length) fail.push('clickbait tokens: ' + hype.join(','));

// 6. faq shape
if (pkg.faq.length < 5) fail.push('faq too short: ' + pkg.faq.length);
for (const f of pkg.faq) if (!f.q || !f.a) fail.push('faq item missing q/a');

// 7. key facts from digest appear in texts
const factChecks = [
  ['16,000', 'copilot bank count'],
  ['4.8', 'copilot rating'],
  ['31,000', 'copilot ratings count'],
  ['150+', 'finny currencies'],
  ['4.47', 'finny rating'],
  ['36 App Store ratings', 'finny sample size'],
];
for (const [token, label] of factChecks) {
  if (!JSON.stringify(pkg).includes(token)) fail.push('fact token missing: ' + label + ' (' + token + ')');
}

console.log('order:', pkg.order.join(' -> '));
console.log('sources:', pkg.sources.length, 'urls; faq:', pkg.faq.length, 'items; strengths: 3x3');
console.log(fail.length ? 'FAILS:\n- ' + fail.join('\n- ') : 'ALL CHECKS PASSED');
process.exit(fail.length ? 1 : 0);
