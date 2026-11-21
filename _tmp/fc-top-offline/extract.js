// Extract visible text from downloaded HTML: strip script/style/svg blocks, then tags.
const fs = require('fs');
const file = process.argv[2];
let html = fs.readFileSync(file, 'utf8');
html = html.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, ' ');
html = html.replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, ' ');
html = html.replace(/<noscript\b[^>]*>/gi, ' ').replace(/<\/noscript>/gi, ' ');
html = html.replace(/<svg\b[^>]*>[\s\S]*?<\/svg>/gi, ' ');
html = html.replace(/<!--[\s\S]*?-->/g, ' ');
const parts = [];
let i = 0;
while (i < html.length) {
  const lt = html.indexOf('<', i);
  if (lt === -1) { parts.push(html.slice(i)); break; }
  parts.push(html.slice(i, lt));
  const gt = html.indexOf('>', lt);
  if (gt === -1) break;
  i = gt + 1;
}
let text = parts.join('\n')
  .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'").replace(/&mdash;/g, '—').replace(/&laquo;/g, '«')
  .replace(/&raquo;/g, '»').replace(/&rarr;/g, '→').replace(/&larr;/g, '←')
  .replace(/&euro;/g, '€').replace(/&ge;/g, '>=').replace(/&le;/g, '<=')
  .replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>')
  .replace(/[ \t]+/g, ' ')
  .replace(/\n\s*\n+/g, '\n')
  .trim();
console.log(text);
