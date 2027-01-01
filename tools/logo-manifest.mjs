import { existsSync, readFileSync, writeFileSync } from 'node:fs';

// Keep the original assets on disk. Remove an entry after replacing the file
// with verified product artwork. Site icons can belong to a host or a buyer.
const excluded = new Set([
  'expense-manager', 'google-pay', 'expenseowl', 'opentaxsolver', 'rebills', // host icons
  'fathom', 'fileyourtaxes-com', 'flow', // old generated initials
  'accointing', 'houm-bank', 'fluence-technologies', 'causal', 'gohenry', // successor brands
  'cibil', 'replicon', 'jobboss2', 'macola-10', 'phc', 'traverse', 'jeeves-erp',
  'abas-erp', 'twinfield', 'nmbrs', 'yuki', 'encompass', 'esignal', 'hisa', 'chaka',
  'zarmoney', 'subtrack', 'subwise', 'zand', 'billy', 'zervant', 'payspace', // unclear or illegible
]);

export function syncLogos() {
  const apps = JSON.parse(readFileSync(new URL('../database/apps.json', import.meta.url), 'utf8'));
  const directory = new URL('../site/public/logos/', import.meta.url);
  const slugs = apps.map(app => app.slug).filter(slug =>
    !excluded.has(slug) && existsSync(new URL(slug + '.png', directory))
  ).sort();
  const has = Object.fromEntries(slugs.map(slug => [slug, 1]));
  writeFileSync(new URL('../site/src/data/logos.json', import.meta.url), JSON.stringify({ has }));
  return slugs;
}
