import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkCopilotPage, checkFacts, editorialCheck, pageCopy } from './editorial-rules.mjs';

const root = fileURLToPath(new URL('../../', import.meta.url));
const read = file => JSON.parse(fs.readFileSync(path.join(root, file), 'utf8'));
const apps = read('database/apps.json');
const problems = new Set(checkFacts(apps));
const check = editorialCheck(apps);
const pricePages = new Set(['app/copilot-money/index.html']);

function inspect(text, file, slug) {
  const error = check(text, slug);
  if (error) problems.add(`${file}: ${error} — ${text.trim().slice(0, 100)}`);
}

// Match each entry with its product even when a blurb only says “the app”.
function inspectFields(entry, file, slug) {
  if (typeof entry === 'string') inspect(entry, file, slug);
  else if (entry && typeof entry === 'object') {
    for (const [k, v] of Object.entries(entry)) {
      if (k !== 'opinions') inspectFields(v, file + '.' + k, entry.slug ?? entry.urlKey ?? slug);
    }
  }
}

for (const app of apps) inspectFields(app, 'app/' + app.slug);
for (const group of ['alternatives', 'tops', 'compare-pairs']) {
  for (const row of read('data-site/' + group + '.json')) {
    const key = row.urlKey ?? row.slug ?? row.aSlug + '-vs-' + row.bSlug;
    inspectFields(row, group + '/' + key);
    const product = (row.alternatives ?? row.apps ?? []).find(a => a.slug === 'copilot-money');
    if ([row.aSlug, row.bSlug, row.urlKey].includes('copilot-money') ||
        (product && /\$\d/.test(JSON.stringify(product)))) {
      const prefix = { 'compare-pairs': 'compare', tops: 'top', alternatives: 'alternatives' }[group];
      pricePages.add(prefix + '/' + key + '/index.html');
    }
  }
}
// These are the editable packages from which tools/apply-*.mjs rebuilds the lists.
// Drafts and older research exports do not feed the site.
for (const group of ['opinions', 'alternatives-content', 'tops-content', 'compare-texts']) {
  const dir = 'data-site/' + group;
  for (const name of fs.readdirSync(path.join(root, dir))) {
    if (name.endsWith('.json')) inspectFields(read(dir + '/' + name), dir + '/' + name);
  }
}
for (const file of fs.readdirSync(path.join(root, 'data-site'))) {
  if (/^compare-legacy-texts-\d+\.json$/.test(file)) inspectFields(read('data-site/' + file), file);
}

const dist = path.resolve(root, 'site', process.argv[2] ?? 'dist');
const pages = fs.readdirSync(dist, { recursive: true }).filter(file => file.endsWith('.html'));
if (!pages.includes('index.html')) throw new Error('Сначала соберите сайт');
for (const file of pages) {
  const route = file.split(path.sep).join('/');
  const slug = route.startsWith('app/') ? route.split('/')[1] : '';
  const html = fs.readFileSync(path.join(dist, file), 'utf8');
  try {
    const parts = pageCopy(html);
    for (const text of parts) inspect(text, file, slug);
    if (pricePages.delete(route)) {
      const issue = checkCopilotPage(html, parts);
      if (issue) problems.add(file + ': ' + issue);
    }
  } catch (error) {
    problems.add(file + ': ' + error.message);
  }
}
for (const missing of pricePages) problems.add(missing + ': страница не собрана');
console.log(`[editorial] ${apps.length} apps, ${pages.length} HTML files, ${problems.size} problems`);
for (const error of problems) console.error(error);
if (problems.size) process.exitCode = 1;
