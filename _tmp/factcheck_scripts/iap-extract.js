// Extract IAP items and platform info from an App Store page HTML. Usage: node iap-extract.js <file>
const fs = require('fs');
const h = fs.readFileSync(process.argv[2], 'utf8');
console.log('macOS mention count:', (h.match(/macOS/g) || []).length, '| M1/Catalyst:', (h.match(/Apple M1|Mac with/g) || []).length);

// escaped JSON form
let re = /\{\\"name\\":\\"([^\\"]{2,60})\\",\\"price\\":\\"([^\\"]{1,20})\\"\}/g;
let m;
while ((m = re.exec(h)) !== null) console.log('IAPitem(escaped):', m[1], '=', m[2]);
// plain JSON form
re = /\{"name":"([^"]{2,60})","price":"([^"]{1,20})"\}/g;
while ((m = re.exec(h)) !== null) console.log('IAPitem(plain):', m[1], '=', m[2]);
// In-App Purchases section markup
re = /(In\u2011App Purchases|In-App Purchases)[\s\S]{0,900}/g;
let n = 0;
while ((m = re.exec(h)) !== null && n < 3) {
  n++;
  const t = m[0].replace(/<[^>]+>/g, '|').replace(/\s+/g, ' ').trim();
  console.log('---SECTION---');
  console.log(t.slice(0, 600));
}
