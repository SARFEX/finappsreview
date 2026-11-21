import json

for pg in (1, 2):
    p = f'D:/Projects/finance-apps-directory/.tmp-hrb/fetch/itunes_p{pg}.json'
    d = json.load(open(p, encoding='utf-8'))
    entries = d.get('feed', {}).get('entry', [])
    if isinstance(entries, dict):
        entries = [entries]
    print(f'--- page {pg}: {len(entries)} entries')
    for e in entries:
        try:
            author = e['author']['name']['label']
            rating = e['im:rating']['label']
            title = e['title']['label']
            content = e['content']['label'].replace('\n', ' ').strip()
            ver = e.get('im:version', {}).get('label')
            date = e.get('updated', {}).get('label', '')[:10]
            print('=' * 90)
            print(f'AUTHOR: {author!r} | RATING: {rating} | DATE: {date} | VER: {ver}')
            print(f'TITLE: {title}')
            print('TEXT:', content[:600])
        except Exception as ex:
            print('ERR', ex)
