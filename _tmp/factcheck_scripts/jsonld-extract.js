// Prints all JSON-LD blocks from a page, pretty-printed. Usage: node jsonld-extract.js <file>
const fs = require('fs');
const h = fs.readFileSync(process.argv[2], 'utf8');
const re = /<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/gi;
let m;
while ((m = re.exec(h)) !== null) {
  try {
    const j = JSON.parse(m[1]);
    console.log('=== JSON-LD ===');
    console.log(JSON.stringify(j, null, 1).slice(0, 4000));
  } catch (e) {
    console.log('=== JSON-LD (raw, parse failed) ===');
    console.log(m[1].slice(0, 1500));
  }
}
