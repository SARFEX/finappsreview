// For each hasInAppPurchases occurrence, print the nearest preceding "title":"..." and the flag value.
// Usage: node who-has-iap.js <file>
const fs = require('fs');
const h = fs.readFileSync(process.argv[2], 'utf8');
const re = /"title":"([^"]{2,80})"[\s\S]{0,2500}?"hasInAppPurchases":(true|false)/g;
let m;
while ((m = re.exec(h)) !== null) {
  console.log((m[2] === 'true' ? '[IAP=true ]' : '[IAP=false]') + ' ' + m[1]);
}
