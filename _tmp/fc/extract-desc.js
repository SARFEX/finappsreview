const fs = require('fs');
const html = fs.readFileSync('D:/Projects/finance-apps-directory/_tmp/fc/onbalance-appstore.html', 'utf8');
const md = [];
const re = /"description":"((?:[^"\\]|\\.)*)"/g;
let m;
while ((m = re.exec(html)) !== null) {
  md.push(m[1].replace(/\\n/g, '\n').replace(/\\"/g, '"'));
}
md.sort((a, b) => b.length - a.length);
const longest = md[0] || '';
console.log(longest.slice(0, 4000));
