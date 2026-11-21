import fs from 'node:fs';
const pkg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const paras = pkg.intro.split('\n\n');
const sents = paras.flatMap(p => p.split(/(?<=[.!?])\s+/));
const wc = s => (s.match(/[A-Za-z0-9'$+.-]+/g) || []).filter(w => /[A-Za-z0-9]/.test(w)).length;
const lens = sents.map(wc);
console.log('paragraphs:', paras.length, '| sentences:', sents.length,
  '| avg words/sent:', (lens.reduce((a,b)=>a+b,0)/lens.length).toFixed(1),
  '| max:', Math.max(...lens));
console.log('sent lengths:', lens.join(','));
const order = pkg.order;
const posWords = ['second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth','last'];
order.forEach((slug, i) => {
  const a = pkg.apps.find(x => x.slug === slug);
  const t = a.whyHere.toLowerCase();
  const positionNamed = (i >= 1 && t.includes('position ' + ['one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve'][i])) || t.includes('closes the list') || t.includes('takes position') || t.includes('holds position') || posWords.some(w => t.includes(' ' + w + ' '));
  const comparative = /ranks below|sits below|below the podium|ranks last/.test(t) && t.includes('because');
  console.log(`#${i+1} ${slug}: position-named=${positionNamed} comparative-because=${comparative}`);
});
