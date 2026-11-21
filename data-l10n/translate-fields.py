# -*- coding: utf-8 -*-
# Локализация RU-полей apps.json: priceDetails, minRequirements, license,
# latestVersion, developerCountry. Пакетный перевод через Google Translate
# (gtx): до 20 строк за один запрос, разделитель \n, реконструкция по seg[1]
# (исходному предложению). Кэш — data-l10n/fields-translations.json.
import json, re, sys, time, urllib.parse, urllib.request

ROOT = 'D:/Projects/finance-apps-directory'
CACHE_PATH = ROOT + '/data-l10n/fields-translations.json'
FIELDS = ['priceDetails', 'minRequirements', 'license', 'latestVersion', 'developerCountry', 'developer']
# списковые поля: переводим каждое значение отдельно, структуру списка сохраняем
LIST_FIELDS = ['audience', 'regions', 'languages', 'integrations', 'certifications', 'importFormats']

def cyr(s):
    return bool(re.search(r'[а-яА-ЯёЁ]', s or ''))

def gtx(text):
    # Основной эндпоинт: clients5 (dict-chrome-ex). Резерв: translate_a/single.
    urls = [
        'https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=ru&tl=en&q=',
        'https://translate.googleapis.com/translate_a/single?client=gtx&sl=ru&tl=en&dt=t&q=',
    ]
    last = None
    for attempt in range(6):
        url = urls[attempt % 2] + urllib.parse.quote(text)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = json.load(r)
            if isinstance(data, list) and data and isinstance(data[0], str):
                return ''.join(data), None
            return ''.join(seg[0] for seg in data[0] if seg and seg[0]), data[0]
        except Exception as e:
            last = e
            time.sleep(3.0 * (attempt + 1))
    print('  gtx error:', repr(last)[:120], flush=True)
    return None, None

def batch_translate(lines):
    """Переводит список строк одним запросом; возвращает список переводов (или None)."""
    payload = '\n'.join(lines)
    out, segs = gtx(payload)
    if out is None:
        return [None] * len(lines)
    # reconstruct per-line: accumulate translated segs by matching seg[1] (source)
    res = [[] for _ in lines]
    joined = lines[:]
    idx = 0
    # Google отдаёт предложения не построчно; сопоставляем по вхождению исходных кусков
    src_by_line = [l for l in lines]
    cur = 0
    acc = ''
    for seg in segs:
        if not seg or seg[0] is None:
            continue
        acc += seg[0]
        srctext = seg[1] or ''
        if srctext:
            # если исходный кусок целиком содержится в текущей строке — держим накапливая
            pass
        # эвристика: конец строки-источника совпадает с концом какой-то строки списка
        res[cur].append(seg[0])
        if srctext.rstrip().endswith(('.', ';', ')', ']', '€', '$', '%', 'ы', 'о', 'я')) and cur < len(lines) - 1:
            # грубая эвристика ненадёжна — не используем
            pass
    return [None] * len(lines)

def translate_one_by_one(lines, cache, results):
    ok = 0
    for t in lines:
        tr, _ = gtx(t)
        if tr is not None:
            results[t] = tr
            ok += 1
        cache.update(results)
        if ok % 50 == 0:
            json.dump(cache, open(CACHE_PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        time.sleep(0.8)
    return ok

def main():
    apps = json.load(open(ROOT + '/database/apps.json', encoding='utf-8'))
    try:
        cache = json.load(open(CACHE_PATH, encoding='utf-8'))
    except Exception:
        cache = {}

    todo = set()
    for a in apps:
        for f in FIELDS:
            v = a.get(f)
            if v and cyr(v) and str(v) not in cache:
                todo.add(str(v))
        for f in LIST_FIELDS:
            for x in (a.get(f) or []):
                if cyr(str(x)) and str(x) not in cache:
                    todo.add(str(x))
    todo = sorted(todo)
    print('to translate:', len(todo), flush=True)
    results = {}
    if todo:
        n = translate_one_by_one(todo, cache, results)
        cache.update(results)
        json.dump(cache, open(CACHE_PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('translated', n, 'of', len(todo), flush=True)
        if n < len(todo):
            open(ROOT + '/data-l10n/_mt-failed.txt', 'w', encoding='utf-8').write(
                '\n'.join(t for t in todo if t not in results))

    changed = 0
    left = 0
    for a in apps:
        for f in FIELDS:
            v = a.get(f)
            if v and cyr(v):
                if str(v) in cache:
                    a[f] = cache[str(v)]
                    changed += 1
                else:
                    left += 1
        for f in LIST_FIELDS:
            lst = a.get(f)
            if isinstance(lst, list):
                for i, x in enumerate(lst):
                    if cyr(str(x)):
                        if str(x) in cache:
                            lst[i] = cache[str(x)]
                            changed += 1
                        else:
                            left += 1
    json.dump(apps, open(ROOT + '/database/apps.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('fields updated:', changed, 'left untranslated:', left, flush=True)

if __name__ == '__main__':
    main()
