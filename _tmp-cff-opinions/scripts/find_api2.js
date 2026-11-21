const fs = require('fs');
const raw = fs.readFileSync(process.argv[2], 'utf8');
const re = /["'`](\/?(?:api|mp|graphql|services)[^"'`]{2,120})["'`]/g;
let m, seen = new Set();
while ((m = re.exec(raw)) !== null) {
  const s = m[1];
  if (!seen.has(s) && !s.includes('.css') && !s.includes('.svg')) { seen.add(s); console.log(s); }
}
