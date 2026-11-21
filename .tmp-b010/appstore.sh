#!/bin/bash
# Usage: appstore.sh <appstore-url>
URL="$1"
H=$(mktemp /d/Projects/finance-apps-directory/.tmp-b010/as_XXXX.html)
curl -sL --max-time 40 -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36" "$URL" -o "$H"
echo "== title =="; grep -o '<title>[^<]*</title>' "$H" | head -1
echo "== jsonld =="; grep -o '<script type="application/ld+json"[^>]*>[^<]*</script>' "$H" | sed 's/<[^>]*>//g' | head -c 1500
echo; echo "== releaseDate =="; grep -o '"releaseDate":"[^"]*"' "$H" | head -2
echo "== releaseLabel =="; grep -o '"releaseLabel":"[^"]*"' "$H" | head -2
echo "== versionDisplay =="; grep -o '"versionDisplay":"[^"]*"' "$H" | head -2
echo "== versionHistory (first) =="; grep -o '"versionHistory":\[{"versionDisplay":"[^"]*","releaseDate":"[^"]*"' "$H" | head -1
echo==" rating =="; grep -o '"ratingValue":[^,]*' "$H" | head -2; grep -o '"reviewCount":[^,}]*' "$H" | head -2
echo "== price =="; grep -o '"price":[0-9.]*' "$H" | head -3
echo "== minOs =="; grep -o '"minimumOsVersion":"[^"]*"' "$H" | head -2
echo "== copyright =="; grep -o '"copyright":"[^"]*"' "$H" | head -2
echo "== author =="; grep -o '"author":{"@type":"[^"]*","name":"[^"]*"' "$H" | head -1
echo "== languages =="; grep -o 'ENGLISH_TEXTS_LANGUAGES[^<]*' "$H" | head -1
grep -o '"languages":{"ENGLISH_ONE_OR_MORE":"[^"]*"' "$H" | head -1
echo "== whatnew version =="; grep -o '"whatsNew":{"versionDisplay":"[^"]*"' "$H" | head -1
rm -f "$H"
