import gplay from 'google-play-scraper';
const appId = 'money.vento.expense.tracker';
const meta = await gplay.app({ appId, lang: 'en', country: 'us' });
console.log('META', JSON.stringify({ title: meta.title, score: meta.score, ratings: meta.ratings, reviews: meta.reviews, updated: meta.updated, version: meta.version }));
for (const sort of [gplay.sort.NEWEST, gplay.sort.RATING, gplay.sort.HELPFULNESS]) {
  const revs = await gplay.reviews({ appId, sort, lang: 'en', country: 'us', num: 150 });
  console.log('SORT', sort, 'COUNT', revs.data.length);
  for (const r of revs.data) console.log(JSON.stringify({ id: r.id, user: r.userName, date: r.date, score: r.score, text: r.text }));
}
