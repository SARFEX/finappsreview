// Fetch App Store screenshots for wave3 batch B2 via Apple iTunes Lookup API.
// Reads the (cross-validated) ask list, writes data-site/store-links-wave3-b2-result.json
const fs = require('fs');
const LIST = 'D:/Projects/finance-apps-directory/_tmp-wave3b2/ask-list-b2.json';
const OUT = 'D:/Projects/finance-apps-directory/data-site/store-links-wave3-b2-result.json';

const apps = JSON.parse(fs.readFileSync(LIST, 'utf8'));

function parseUrl(url) {
  const m = url.match(/^https:\/\/apps\.apple\.com\/([a-z]{2})\/app\/[^/]*\/id(\d+)$/);
  if (!m) return null;
  return { cc: m[1], id: m[2] };
}

async function lookup(cc, id, attempt = 1) {
  const url = `https://itunes.apple.com/lookup?id=${id}&country=${cc}&limit=1`;
  try {
    const res = await fetch(url, { signal: AbortSignal.timeout(20000), headers: { 'User-Agent': 'Mozilla/5.0 (research script)' } });
    if (res.status === 403 || res.status === 429 || res.status >= 500) throw new Error('HTTP ' + res.status);
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const data = await res.json();
    return data;
  } catch (e) {
    if (attempt < 4) {
      await new Promise(r => setTimeout(r, 4000 * attempt));
      return lookup(cc, id, attempt + 1);
    }
    throw e;
  }
}

async function main() {
  const out = [];
  const log = [];
  let i = 0;
  for (const a of apps) {
    i++;
    const p = parseUrl(a.appStore);
    if (!p) {
      log.push(`${i}/${apps.length} ${a.slug}: URL-PARSE-FAIL ${a.appStore}`);
      out.push({ slug: a.slug, appStore: a.appStore, googlePlay: null, screenshots: [], logoUrl: null });
      continue;
    }
    let data = null, err = null, usedCc = p.cc;
    try { data = await lookup(p.cc, p.id); } catch (e) { err = e.message; }
    if ((!data || data.resultCount === 0) && p.cc !== 'us') {
      // fallback: try US storefront for the same id
      try {
        const d2 = await lookup('us', p.id);
        if (d2 && d2.resultCount > 0) { data = d2; usedCc = 'us(fallback)'; err = null; }
      } catch (e2) { err = err ? err + '; us-fallback: ' + e2.message : 'us-fallback: ' + e2.message; }
    }
    let shots = [];
    if (data && data.resultCount > 0 && data.results[0].screenshotUrls) {
      shots = data.results[0].screenshotUrls.slice(0, 3);
    }
    log.push(`${i}/${apps.length} ${a.slug}: cc=${usedCc} id=${p.id} resultCount=${data ? data.resultCount : 'ERR'} shots=${shots.length} ${err ? 'ERR=' + err : ''}`);
    out.push({ slug: a.slug, appStore: a.appStore, googlePlay: null, screenshots: shots, logoUrl: null });
    await new Promise(r => setTimeout(r, 250));
  }
  fs.writeFileSync(OUT, JSON.stringify(out, null, 2) + '\n', 'utf8');
  console.log(log.join('\n'));
  const linked = out.filter(o => o.screenshots.length > 0).length;
  console.log(`\nDONE: total=${out.length} linked=${linked} empty=${out.length - linked}`);
  console.log('written to ' + OUT);
}
main().catch(e => { console.error('FATAL', e); process.exit(1); });
