# -*- coding: utf-8 -*-
import json
from datetime import datetime, timezone

BASE = 'D:/Projects/finance-apps-directory/.tmp-plab'
OUT = 'D:/Projects/finance-apps-directory/data-site/opinions-raw/projectionlab.json'

# (source json, comment id, author, start_marker or None, end_marker or None, sentiment, topic)
# start/end markers are plain-ASCII substrings; quote = body[idx(start) : idx(end)+len(end)]
REC = [
    ("data2/c_1o2jsi1.json", "nioifvg", "TheGoodBanana",
     "Lots of people here are going to say no", "on the market.",
     "positive", "Общая ценность: считает лучшим инструментом планирования для непрофессионалов, хвалит разработчика и частые обновления"),
    ("1lkc4ne.json", "mzspcvq", "pasquamish",
     "So can", "make suggestions, etc.",
     "positive", "Гибкость: «можно построить почти любой сценарий», активный Discord, доволен lifetime-покупкой"),
    ("data2/c_1qdz0m3.json", "nztprd8", "Ph4ntorn",
     "I", "ever get out of a spreadsheet.",
     "positive", "Назначение: моделирование будущего и сценариев, а не трекер транзакций"),
    ("data2/c_1owbyb6.json", "nor3cak", "Scotslad007",
     "The advantage of something like Projection Labs", "explore and experiment on your own.",
     "positive", "Прозрачность: можно менять входные данные и «заглядывать под капот» результатов, в отличие от софта советника"),
    ("data2/c_1xnwftz.json", "19s5cswzwzyg5", "Sawdust-in-the-wind",
     "I totally understand that PL is a small team", "working with a couple financial planners.",
     "positive", "Ценность для сложного случая (недвижимость): «ничего даже близкого не нашёл», включая работ с советниками"),
    ("data2/c_1lbefgx.json", "mxrya2o", "Old-Statistician321",
     None, None,
     "negative", "Пейволл: после настройки аккаунта данные недоступны без подписки, автор отказался от продукта"),
    ("data2/c_1tg4t1p.json", "ome3pib", "kayakxtwo",
     None, None,
     "negative", "Сложность: интерфейс «становится всё запутаннее», если не разобраться — инструмент бесполезен"),
    ("data2/c_1tg4t1p.json", "ome53tw", "ibitmylip",
     "I stopped using it", "It feels opaque.",
     "negative", "Недоверие к расчётам: почти одинаковые сценарии дали радикально разные результаты, забросил инструмент"),
    ("data2/c_1o2jsi1.json", "nobusit", "Heavy_C22",
     None, None,
     "negative", "Цены: подняли lifetime на $400, автор уходит, скачав данные"),
    ("data2/c_1samqpm.json", "oelxoq9", "ComfortablyNumb8357",
     None, None,
     "negative", "Навигация: «не там, где я бы искал», перешёл на Boldin"),
    ("data2/c_1o2jsi1.json", "nir6t4h", "rarewalkerant",
     None, None,
     "mixed", "Двойственное: пользуется и любит, обновления постоянные, но $1200 за lifetime — «совершенно безумно»"),
    ("data2/c_1samqpm.json", "odxtygz", "lnewton_me",
     "ProjectionLab is genuinely impressive", "interface takes some getting used to.",
     "mixed", "Для новичков: впечатляет, но крутая кривая обучения и интерфейс «поначалу ошеломляет»"),
]

def load(path):
    with open(BASE + '/' + path, encoding='utf-8') as f:
        return json.load(f)

cache = {}
def get_comment(path, cid):
    if path not in cache:
        cache[path] = load(path)['data']
    for c in cache[path]:
        if c.get('id') == cid:
            return c
    raise KeyError(cid)

records = []
for src, cid, author, s_m, e_m, sent, topic in REC:
    c = get_comment(src, cid)
    assert c.get('author') == author, (cid, c.get('author'), author)
    body = c.get('body', '')
    if s_m is None:
        quote = body.strip()
    else:
        i = body.find(s_m)
        assert i >= 0, ('start marker not found', cid, s_m)
        j = body.find(e_m, i)
        assert j >= 0, ('end marker not found', cid, e_m)
        quote = body[i:j + len(e_m)]
    assert quote in body or s_m is None, cid
    assert len(quote) >= 40, (cid, len(quote))
    dt = datetime.fromtimestamp(c['created_utc'], tz=timezone.utc).strftime('%Y-%m-%d')
    per = c.get('permalink') or ''
    assert per, cid
    url = 'https://www.reddit.com' + per
    records.append({
        'platform': 'reddit',
        'url': url,
        'author': author,
        'date': dt,
        'quote': quote,
        'sentiment': sent,
        'topic': topic,
    })
    print('OK', cid, author, dt, sent, len(quote))

from collections import Counter
print('sentiments:', Counter(r['sentiment'] for r in records))
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(records, f, ensure_ascii=False, indent=2)
print('written to', OUT, len(records), 'records')
