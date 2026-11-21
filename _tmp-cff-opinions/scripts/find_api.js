const fs = require('fs');
const raw = fs.readFileSync(process.argv[2], 'utf8');
const re = /["'`]([^"'`]{0,120}(?:review|Review)[^"'`]{0,120})["'`]/g;
let m, seen = new Set();
while ((m = re.exec(raw)) !== null) {
  const s = m[1];
  if ((s.includes('api') || s.includes('review') && s.includes('/')) && s.length < 130 && !seen.has(s)) {
    seen.add(s); console.log(JSON.stringify(s));
  }
}
