# -*- coding: utf-8 -*-
import json, io

def norm(s):
    return (s.replace('\u2019', "'").replace('\u2018', "'")
             .replace('\u201c', '"').replace('\u201d', '"')
             .replace('\u2013', '-').replace('\u2014', '-')
             .replace('\u00a0', ' '))

def load_comment(pid):
    d = json.load(open('threads/c_%s.json' % pid, encoding='utf-8'))['data']
    out = {}
    for c in d:
        out.setdefault(c['author'], c['body'])  # keep FIRST comment per author
    return out

c_10y = load_comment('10y48qj')
c_11i = load_comment('11imsb4')
posts = {}
for f in ['as_t_selfhosted.json', 'as_t_Accounting.json']:
    for s in json.load(open(f, encoding='utf-8'))['data'] or []:
        posts[s['id']] = s.get('selftext', '')

tp = {}
for rid in ['6ac5e8dff15eec9569272b84', '67f3f121416d29ea13d1fd1e',
            '67d91c97bc7ad5922fe5bc9b', '6581dc09fe0a665957b45813',
            '64901bd1506d840d94ed9945', '6475b44f2507d12aea331812',
            '625adc6f2b3c3c43cfd48613']:
    tp[rid] = norm(open('tp_r_%s.txt' % rid, encoding='utf-8', errors='replace').read())

forum_posts = norm(open('forum_posts.txt', encoding='utf-8').read())
forum_mc = norm(open('forum_mc_posts.txt', encoding='utf-8').read())

E = []
def add(platform, url, author, date, quote, sentiment, topic, src):
    E.append(dict(platform=platform, url=url, author=author, date=date,
                  quote=quote, sentiment=sentiment, topic=topic, src=src))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/10y48qj/akaunting_self_hosted_accounting_solution_no_way/j7w6hm6/',
    'cinemafunk', '2023-02-09',
    "It's scam. I purchased their backup and restore app. They stopped offering it and continued to charge me for for it without a refund. I've reached out multiple times, and they don't respond in the forums.",
    'negative',
    'Купленное приложение backup/restore сняли с продажи, деньги не вернули, поддержка молчит',
    ('arctic_shift_comment', '10y48qj', 'cinemafunk'))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/10y48qj/akaunting_self_hosted_accounting_solution_no_way/k2lworl/',
    'planmoretrips', '2023-09-28',
    "Tried it and it is garbage. Stay away. There is no trial period and they don't give refunds. Can't do basic things like mass editing of imported transactions. I prefer Wave Accounting.",
    'negative',
    'Опыт использования: «мусор», нет пробного периода и возвратов, нет массового редактирования импортированных транзакций',
    ('arctic_shift_comment', '10y48qj', 'planmoretrips'))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/10y48qj/akaunting_self_hosted_accounting_solution_no_way/j7w3b4q/',
    'scoobybejesus', '2023-02-09',
    "Double entry accounting, the most basic and critical of features, is an up charge. The software has no value to me.",
    'negative',
    'Двойная запись — ключевая функция — только за доплату',
    ('arctic_shift_comment', '10y48qj', 'scoobybejesus'))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/10y48qj/akaunting_self_hosted_accounting_solution_no_way/lfzm1oy/',
    'stitchitupstat', '2024-08-01',
    'I got suspicious with their claims of "open source" but at the same time under "plans" on their site indicate the free version, self hosted, is limited to one user and 1000 invoices.  Seems like BS if you\'re advertising it as open source',
    'negative',
    'Сомнения в «open source»: free-версия ограничена 1 пользователем и 1000 счетами',
    ('arctic_shift_comment', '10y48qj', 'stitchitupstat'))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/11imsb4/akaunting_vs_fireflyiii_for_small_business/',
    'odaman8213', '2023-03-05',
    "Update - installed Akaunting - seems like it would be great - but they use every opportunity they can to push you to their cloud, and try to force you into buying propietary modules in their SaaS ecosystem - the opposite of what I want - seems deceptive to advertise their product as FOSS when 90% of it is the same subscription based garbage as Quickbooks",
    'negative',
    'Обманчивый маркетинг FOSS: навязывание облака и платных модулей',
    ('arctic_shift_post', '11imsb4', None))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/11imsb4/akaunting_vs_fireflyiii_for_small_business/jaz6cbn/',
    'lazyzyf', '2023-03-05',
    "seems akaunting is a scam, stay away from it.",
    'negative',
    'Общий вердикт: скам',
    ('arctic_shift_comment', '11imsb4', 'lazyzyf'))

add('reddit',
    'https://www.reddit.com/r/Accounting/comments/1kknpfo/looking_for_freeopen_source_alternatives_to/',
    'DebougerSam', '2025-05-12',
    "I'm using the self-hosted open-source version of Akaunting and really like the interface and core features. However, I noticed that many useful modules like Payroll, Double-Entry, POS, and banking integrations are only available in the paid app store.",
    'mixed',
    'Нравится интерфейс и базовые функции, но нужные модули только платные',
    ('arctic_shift_post', '1kknpfo', None))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/11imsb4/akaunting_vs_fireflyiii_for_small_business/jazko80/',
    'prudishIrish', '2023-03-05',
    "I found that Akaunting is more business finance oriented, while Firefly is more personal finance oriented.\n\nBoth will work, I suppose.\n\nThey have quite good dockers available. If I were you, I would just try them both out for 1 to 2 months and decide which one you like best yourself.",
    'positive',
    'Сравнение с Firefly III: Akaunting больше про бизнес-финансы, хорошие docker-образы',
    ('arctic_shift_comment', '11imsb4', 'prudishIrish'))

add('reddit',
    'https://www.reddit.com/r/selfhosted/comments/11yjce4/new_wms_and_accouting_akaunting_maybe/',
    'OptionUsual', '2023-03-22',
    "Akaunting - has a free self-hosted version where you can buy extra features.. and with all we need we could be paying under 400 USD a year for 7 apps more or less. Which is 1/10 of what we are paying now.. It has everything, full accounting, full integration with Woocommerce, Inventory etc.. Everything we need basically. BUT the more I google Akaunting the more bad reviews I find.. Now, I know lots of these are from people expecting to get everything for free, and that's not how it works with them.. fair enough.. We don't mind paying when it's this price!",
    'mixed',
    'Взвешивает переход: цена в 10 раз ниже, но «чем больше гуглю — тем больше плохих отзывов»',
    ('arctic_shift_post', '11yjce4', None))

add('trustpilot',
    'https://www.trustpilot.com/reviews/6ac5e8dff15eec9569272b84',
    'David Kiley', '2026-10-07',
    "I should have read the reviews before purchasing addons from this awful company. I spent nearly 1k with them yet they had the attitude that it wasn't enough, and I owed them more. And i'm pretty sure they locked me out of my account because we had a disagreement on a billing issue (I can no longer login and they have ignored my emails).",
    'negative',
    'Потратил ~$1000 на аддоны, заблокировали аккаунт, игнорируют письма',
    ('trustpilot', '6ac5e8dff15eec9569272b84', None))

add('trustpilot',
    'https://www.trustpilot.com/reviews/67d91c97bc7ad5922fe5bc9b',
    "Andre' Perestrelo", '2025-03-18',
    "This software is riddled with bugs and has no support, it doesn't matter if you've paid for apps or not. The straw that broke the camels back for me is the software is emailing clients that their invoices are overdue, but the invoices are paid for. CRAZY!",
    'negative',
    'Программа кишит багами, поддержки нет; шлёт клиентам ложные напоминания о просрочке',
    ('trustpilot', '67d91c97bc7ad5922fe5bc9b', None))

add('trustpilot',
    'https://www.trustpilot.com/reviews/67f3f121416d29ea13d1fd1e',
    'Mehmet Ali', '2025-04-07',
    "We purchased the Payroll module for the on-premise version of Akaunting, expecting it to function as advertised. However, after installation, we encountered a major bug and usability issues that made the module unfit for our needs.",
    'negative',
    'Платный модуль Payroll не соответствует рекламе, в возврате отказано',
    ('trustpilot', '67f3f121416d29ea13d1fd1e', None))

add('trustpilot',
    'https://www.trustpilot.com/reviews/6581dc09fe0a665957b45813',
    'ian yates', '2023-12-19',
    'after using this software happily for a couple of years they changed their License to BSL meaning to keep using i would have to pay $684 per year even though my usage is within the limits of the free license that allows "unlimited customers" [...] after being pleased with this software for nearly 3 years its turned out to be nothing more than a bait and switch scam',
    'negative',
    'Смена лицензии GPL на BSL после лет использования = bait and switch',
    ('trustpilot', '6581dc09fe0a665957b45813', None))

add('trustpilot',
    'https://www.trustpilot.com/reviews/64901bd1506d840d94ed9945',
    'Sascha Zorn', '2023-06-19',
    "The UI is very nice and tidy and leaves nothing to be desired. Furthermore, I like the ease of use, which is the basic idea behind the software.\n\nI firstly used the Cloud version and then switched to the On-Premise version. My experience with Akaunting so far has been very satisfactory.",
    'positive',
    'Аккуратный UI и простота использования; опыт очень удовлетворительный',
    ('trustpilot', '64901bd1506d840d94ed9945', None))

add('trustpilot',
    'https://www.trustpilot.com/reviews/6475b44f2507d12aea331812',
    'Emily Hendon', '2023-05-30',
    "Later I realized that this accounting software is very easy to use. You can start for free and upgrade from there which makes it the perfect solution for small businesses. The software gives you a view of everything you do through a simple dashboard.",
    'positive',
    'Перешла с Wave/QuickBooks: очень проста в использовании, идеальна для малого бизнеса',
    ('trustpilot', '6475b44f2507d12aea331812', None))

add('trustpilot',
    'https://www.trustpilot.com/reviews/625adc6f2b3c3c43cfd48613',
    'DK', '2022-04-16',
    "So the webapp itself isn't too bad. It's not as capable as quickbooks but for our use (a small non-profit) it's sufficient with the double entry and custom modules ($110/year).",
    'mixed',
    'Единственный self-hosted вариант бизнес-учёта; для небольшого некоммерческого фонда достаточно',
    ('trustpilot', '625adc6f2b3c3c43cfd48613', None))

add('forum',
    'https://akaunting.com/forum/discussion/general/alot-of-bugs-using-multi-currency',
    'Bobbb Bjering', '2021 (примерно; на странице «5 years ago»)',
    "I found alot of bugs in this software using multi currency, from purchase, to mark purchase paid, to edit invoice that has been saved in other currency.",
    'negative',
    'Много багов в мультивалютности: покупки, оплата, редактирование счетов в другой валюте',
    ('forum_file', 'forum_mc_posts.txt', 'Bobbb Bjering'))

add('forum',
    'https://akaunting.com/forum/discussion/general/too-good-to-be-true',
    'Serge Jonnaert', '2021 (примерно; на странице «5 years ago»)',
    "QuickBooks Pro Desktop > Akaunting - Is there an import or migration option to go from QuickBooks Pro Desktop > Akaunting. I really like the program but would like to migrate all my old data over.",
    'positive',
    'Нравится программа, хочет перенести данные из QuickBooks Pro Desktop',
    ('forum_file', 'forum_posts.txt', 'Serge Jonnaert'))

# ---------- verbatim verification ----------
import re as _re
def ws(s):  # collapse whitespace for markdown-rendered sources
    return _re.sub(r'\s+', ' ', s)

fails = []
for i, e in enumerate(E):
    kind, key, who = e['src']
    q = norm(e['quote'])
    parts = [p for p in q.split(' [...] ') if p]
    if kind == 'arctic_shift_comment':
        src = ws(norm(c_10y.get(who, ''))) if key == '10y48qj' else ws(norm(c_11i.get(who, '')))
        ok = all(ws(p) in src for p in parts)
    elif kind == 'arctic_shift_post':
        src = ws(norm(posts.get(key, '')))
        ok = all(ws(p) in src for p in parts)
    elif kind == 'trustpilot':
        src = ws(tp[key])
        ok = all(ws(p) in src for p in parts)
    elif kind == 'forum_file':
        src = ws(forum_mc if 'mc' in key else forum_posts)
        ok = ws(q) in src
    if not ok:
        fails.append((i, e['author'], kind))

print('entries:', len(E))
print('verbatim check failures:', len(fails))
for f in fails:
    print(' FAIL:', f)

sent_count = {}
for e in E:
    sent_count[e['sentiment']] = sent_count.get(e['sentiment'], 0) + 1
plat_count = {}
for e in E:
    plat_count[e['platform']] = plat_count.get(e['platform'], 0) + 1
print('sentiments:', sent_count)
print('platforms:', plat_count)

if fails:
    print('NOT WRITING - fix failures first')
else:
    out = [{k: e[k] for k in ['platform', 'url', 'author', 'date', 'quote', 'sentiment', 'topic']} for e in E]
    path = 'D:/Projects/finance-apps-directory/data-site/opinions-raw/akaunting.json'
    with io.open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print('WROTE', path, 'entries:', len(out))
