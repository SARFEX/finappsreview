import fs from 'fs';
const T = 'C:/Users/79517/AppData/Local/Temp/';
const norm = s => s.replace(/\r/g,'').replace(/\n+/g,'\n').replace(/\s+/g,' ');
const rd = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/data-site/opinions-raw/vento.json','utf8'));
let buf = '';
for (const f of [T+'as1.json', T+'cfull.json']) {
  for (const c of JSON.parse(fs.readFileSync(f,'utf8')).data||[]) buf += '\n\x00'+norm(c.body);
}
let ok=0, bad=[];
for (const r of rd) {
  if (r.platform !== 'reddit') continue;
  const parts = r.quote.split(/\s*\.\.\.\s*/).map(norm);
  if (parts.every(p => buf.includes(p))) ok++; else {
    bad.push(r.author+' '+r.date);
    for (const p of parts) if (!buf.includes(p)) console.log('  MISSING PART:', JSON.stringify(p.slice(0,120)));
  }
}
console.log('reddit verbatim ok:', ok, 'failed:', JSON.stringify(bad));
