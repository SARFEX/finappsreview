// Extracts prose-looking strings from a JS module file. Usage: node extract-prose.js <file> [minlen] [maxlen]
const fs = require('fs');
const file = process.argv[2];
const minlen = parseInt(process.argv[3] || '25', 10);
const maxlen = parseInt(process.argv[4] || '4000', 10);
const s = fs.readFileSync(file, 'utf8');
const re = new RegExp('`([^`]{'+minlen+','+maxlen+'})`|"((?:[^"\\\\]|\\\\.){'+minlen+','+maxlen+'})"|\'((?:[^\'\\\\]|\\\\.){'+minlen+','+maxlen+'})\'', 'g');
let m;
const seen = new Set();
while ((m = re.exec(s)) !== null) {
  let t = m[1] || m[2] || m[3];
  t = t.replace(/\\n/g, '\n').replace(/\\'/g, "'").replace(/\\"/g, '"').replace(/\\`/g, '`').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
  if (t.length < minlen || t.length > maxlen) continue;
  if (!/[A-Za-z]{3,}/.test(t)) continue;
  if (!t.includes(' ')) continue;
  if (seen.has(t)) continue;
  seen.add(t);
  console.log('---');
  console.log(t);
}
