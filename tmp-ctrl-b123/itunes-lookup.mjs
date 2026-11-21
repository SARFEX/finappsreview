const apps = [
  { label: 'Flip', id: 1439301290, countries: ['id', 'sg', 'us'] },
  { label: 'YouTrip', id: 1228562274, countries: ['sg', 'us', 'my'] },
  { label: 'StashAway', id: 1229966330, countries: ['sg', 'my'] },
];
for (const app of apps) {
  for (const cc of app.countries) {
    const r = await fetch(`https://itunes.apple.com/lookup?id=${app.id}&country=${cc}`);
    const j = await r.json();
    const a = j.results?.[0];
    if (!a) { console.log(`${app.label} ${cc}: NOT FOUND`); continue; }
    console.log(`${app.label} ${cc}: rating=${a.averageUserRating} count=${a.userRatingCount} version=${a.version} released=${a.currentVersionReleaseDate} minOs=${a.minimumOsVersion} seller=${a.sellerName} langs=${JSON.stringify(a.languageCodesISO2A)}`);
  }
}
