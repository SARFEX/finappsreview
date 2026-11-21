import fs from 'fs';
const T = 'C:/Users/79517/AppData/Local/Temp/';
const rd = JSON.parse(fs.readFileSync('D:/Projects/finance-apps-directory/data-site/opinions-raw/vento.json','utf8'));
const corpus = (T+'as1.json '+T+'cfull.json');
let buf = '';
for (const f of [T+'as1.json', T+'cfull.json']) {
  for (const c of JSON.parse(fs.readFileSync(f,'utf8')).data||[]) buf += '\n\x00'+c.body;
}
let ok=0, bad=[];
for (const r of rd) {
  if (r.platform !== 'reddit') continue;
  const parts = r.quote.split(/\s*\.\.\.\s*/).map(s=>s.replace(/\n+/g,'\n'));
  let good = parts.every(p => buf.includes(p));
  if (good) ok++; else bad.push(r.author+' '+r.date);
}
console.log('reddit verbatim ok:', ok, 'failed:', JSON.stringify(bad));
