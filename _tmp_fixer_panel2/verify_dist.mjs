import fs from 'node:fs';
const read = p => fs.readFileSync(p, 'utf8');
const strip = h => h.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();

// ---- offline page ----
const off = read('D:/Projects/finance-apps-directory/site/dist/top/top-free-offline-finance-trackers/index.html');
const lead = strip(off.match(/<p class="lead"[^>]*>([\s\S]*?)<\/p>/)[1]);
console.log('R1/R3 — rendered intro starts with:', JSON.stringify(lead.slice(0, 120)));
const paras = lead.split(/\s{2,}/); // rendered source keeps \n\n as whitespace; use source instead
const mSrc = JSON.parse(read('D:/Projects/finance-apps-directory/data-site/tops.json').replace(/^\uFEFF/,'')).find(t=>t.slug==='top-free-offline-finance-trackers').intro;
const srcParas = mSrc.split('\n\n');
console.log('R3 — intro paragraphs in package:', srcParas.length);
const sents = lead.split(/(?<=[.!?])\s+(?=[A-Z])/);
const wc = s => (s.match(/[A-Za-z0-9'$+.-]+/g) || []).filter(w=>/[A-Za-z0-9]/.test(w)).length;
const lens = sents.map(wc);
console.log('R3 — rendered intro sentences:', sents.length, '| avg words:', (lens.reduce((a,b)=>a+b,0)/lens.length).toFixed(1), '| max:', Math.max(...lens));
console.log('R1 — winners named in sentence #', sents.findIndex(s=>s.includes('Bluecoins')), '(1-based; purpose sentences come first)');
console.log('R4 — printed criteria:', (off.match(/<li[^>]*>Pricing model:[^<]*<\/li>/)||[])[0]);
console.log('R4 — why-block freemium caveat present:', /Bluecoins and Monefy carry the catalog's freemium pricing model/.test(strip(off)));
console.log('R4 — false claim removed:', !/Every ranked app passes the catalog's formal filter/.test(strip(off)));
// R2: per-rank whyHere in rendered cards
const cardRe = /<span class="rank"[^>]*>(\d+)<\/span>[\s\S]*?<div class="app-detail"[^>]*>\s*<p[^>]*>([\s\S]*?)<\/p>/g;
let m; const posWords=['second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth'];
while ((m = cardRe.exec(off))) {
  const rank = +m[1]; if (rank < 5) continue;
  const t = strip(m[2]).toLowerCase();
  const ordinal = ['one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve'][rank-1];
  const positionNamed = t.includes('position '+ordinal) || t.includes('closes the list in '+posWords[rank-1]+' place') || (rank===12 && t.includes('closes the list in twelfth place')) || (rank===5 && t.includes('takes position five'));
  const comparative = /ranks below|sits below|ranks last/.test(t) && t.includes('because');
  console.log(`R2 — #${rank}: position-named=${positionNamed} comparative-because=${comparative}`);
}
// ---- crypto page ----
const cr = read('D:/Projects/finance-apps-directory/site/dist/top/top-crypto-tax-services/index.html');
const crWhy = strip(cr);
console.log('R5 — crypto why discloses TokenTax subscription:', /TokenTax, the fourth place, carries the catalog's subscription pricing model/.test(crWhy));
console.log('R5 — crypto criteria line:', (cr.match(/<li[^>]*>Pricing model:[^<]*<\/li>/)||[])[0]);
