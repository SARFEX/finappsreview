"""Rewrite opinions JSON with only verified survivors (records unchanged)."""
import json

SRC = r'D:\Projects\finance-apps-directory\data-site\opinions-raw\workday-financial-management.json'
DROP = {
    ('appstore', 'Kashan4122', 'https://itunes.apple.com/us/rss/customerreviews/id=316800034/sortby=mostrecent/json'),
    ('appstore', 'Brett-2287', 'https://itunes.apple.com/us/rss/customerreviews/id=316800034/sortby=mostrecent/json'),
}

with open(SRC, encoding='utf-8') as f:
    records = json.load(f)

kept = [r for r in records if (r.get('platform'), r.get('author'), r.get('url')) not in DROP]
dropped = [r for r in records if (r.get('platform'), r.get('author'), r.get('url')) in DROP]

print('original:', len(records), '| kept:', len(kept), '| dropped:', len(dropped))
for r in dropped:
    print('  dropped:', r['platform'], r['author'], r['url'])

with open(SRC, 'w', encoding='utf-8') as f:
    json.dump(kept, f, indent=2, ensure_ascii=False)
    f.write('\n')

# re-load to validate
with open(SRC, encoding='utf-8') as f:
    check = json.load(f)
print('re-loaded file holds', len(check), 'records; platforms:', sorted({r['platform'] for r in check}))
