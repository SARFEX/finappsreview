// Patch the 3 URL-PARSE-FAIL entries (jusan, mybank, moppy) whose URL form is /app/id<digits>.
const fs = require('fs');
const OUT = 'D:/Projects/finance-apps-directory/data-site/store-links-wave3-b2-result.json';

const targets = [
  { slug: 'jusan',  cc: 'ma', id: '1441936010', extraCc: ['kz', 'us'] },
  { slug: 'mybank', cc: 'cn', id: '1012867463', extraCc: ['us'] },
  { slug: 'moppy',  cc: 'jp', id: '1501495023', extraCc: ['us'] },
];

async function lookup(cc, id, attempt = 1) {
  const url = `https://itunes.apple.com/lookup?id=${id}&country=${cc}&limit=1`;
  try {
    const res = await fetch(url, { signal: AbortSignal.timeout(20000), headers: { 'User-Agent': 'Mozilla/5.0 (research script)' } });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    return await res.json();
  } catch (e) {
    if (attempt < 3) { await new Promise(r => setTimeout(r, 4000 * attempt)); return lookup(cc, id, attempt + 1); }
    throw e;
  }
}

async function main() {
  const out = JSON.parse(fs.readFileSync(OUT, 'utf8'));
  for (const t of targets) {
    const rec = out.find(r => r.slug === t.slug);
    if (!rec) { console.log(`${t.slug}: NOT FOUND in result file`); continue; }
    let ok = false;
    for (const cc of [t.cc, ...t.extraCc]) {
      try {
        const data = await lookup(cc, t.id);
        if (data && data.resultCount > 0) {
          const r0 = data.results[0];
          rec.screenshots = (r0.screenshotUrls || []).slice(0, 3);
          console.log(`${t.slug}: cc=${cc} id=${t.id} trackName="${r0.trackName}" bundleId=${r0.bundleId} shots=${rec.screenshots.length}`);
          ok = true;
          break;
        } else {
          console.log(`${t.slug}: cc=${cc} id=${t.id} resultCount=0`);
        }
        await new Promise(r => setTimeout(r, 250));
      } catch (e) {
        console.log(`${t.slug}: cc=${cc} ERR ${e.message}`);
      }
    }
    if (!ok) console.log(`${t.slug}: screenshots left empty []`);
    await new Promise(r => setTimeout(r, 250));
  }
  fs.writeFileSync(OUT, JSON.stringify(out, null, 2) + '\n', 'utf8');
  const linked = out.filter(o => o.screenshots.length > 0).length;
  console.log(`DONE: total=${out.length} linked=${linked} empty=${out.length - linked}`);
}
main().catch(e => { console.error('FATAL', e); process.exit(1); });
