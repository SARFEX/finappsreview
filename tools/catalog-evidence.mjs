// Reproduce both privacy articles with the published data snapshot:
// git show e7244d6:database/apps.json | node tools/catalog-evidence.mjs
import { readFileSync } from 'node:fs';

const apps = JSON.parse(readFileSync(0, 'utf8'));

function counts(rows, field) {
  const result = {};
  for (const app of rows) {
    const key = app[field] ?? 'missing';
    result[key] = (result[key] ?? 0) + 1;
  }
  return result;
}

const manual = apps.filter((app) => app.status === 'active'
  && ['budgeting', 'personal-finance'].includes(app.category)
  && app.features?.includes('manualTransactions'));
const unlinked = manual.filter((app) => app.bankSync === 'no');
const offline = unlinked.filter((app) => app.features.includes('offlineMode'));

console.log(JSON.stringify({
  catalog: { total: apps.length, e2eEncryption: counts(apps, 'e2eEncryption') },
  manualEntry: { total: manual.length, bankSync: counts(manual, 'bankSync') },
  noBankSync: { total: unlinked.length, storage: counts(unlinked, 'dataStorage') },
  offlineMode: { total: offline.length, storage: counts(offline, 'dataStorage') },
}, null, 2));
