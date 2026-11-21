# -*- coding: utf-8 -*-
"""Entries for data/discovery-extra/web.json — web services & PFM dashboards (verified this session)."""
import json
import os

APPS = [
    dict(name='Kubera', website='https://kubera.com', category='aggregators',
         note='Веб-дашборд чистого капитала для любых активов, валют и крипто с платным доступом без рекламы — повторяет идею конфиденциального многовалютного учёта OnBalance.'),
    dict(name='Empower Personal Dashboard', website='https://empower.com', category='aggregators',
         note='Бесплатный веб-дашборд личных финансов, бюджетов и чистого капитала — популярный веб-аналог для отслеживания балансов, но целиком построен на привязке банков.'),
    dict(name='Wealthica', website='https://wealthica.com', category='aggregators',
         note='Канадский веб-дашборд, собирающий счета, инвестиции и крипто в единый капитал с открытым API — перекликается с консолидацией нескольких бизнесов и валют в OnBalance.'),
    dict(name='Exirio', website='https://www.exirio.com', category='aggregators',
         note='Веб-сервис учёта всех активов и долгов в 40+ валютах с ручным вводом и без обязательных банковских подключений — почти прямое попадание в ручной многовалютный учёт OnBalance.'),
    dict(name='Origin', website='https://useorigin.com', category='aggregators',
         note='Веб-платформа личных финансов с бюджетом, тратами, планированием и советниками CFP — конкурент по комплексному дашборду, хотя завязана на связывание счетов.'),
    dict(name='Vyzer', website='https://vyzer.co', category='aggregators',
         note='Веб-платформа управления капиталом с прогнозами денежного потока по сложным портфелям — близка к визуализации будущих балансов OnBalance.'),
    dict(name='Utluna', website='https://utluna.com', category='aggregators',
         note='Веб-сервис анализа портфеля и денежных потоков с полностью анонимной регистрацией без личных данных — редкий для категории акцент на приватности, как у OnBalance.'),
    dict(name='MyFinanceTools', website='https://myfinancetools.io', category='aggregators',
         note='Веб-трекер чистого капитала в 30 валютах с ручным вводом и без банковских логинов — совпадает с приватным ручным учётом без подключений, как в OnBalance.'),
    dict(name='Emma', website='https://emma-app.com', category='aggregators',
         note='Веб-дашборд и приложение для счетов, бюджетов и подписок — схоже с OnBalance единой картиной финансов, но требует банковские интеграции.'),
    dict(name='Finary', website='https://finary.com', category='aggregators',
         note='Французский веб-дашборд управления капиталом (акции, крипто, недвижимость) — похож на мультивалютный дашборд OnBalance, но с фокусом на богатство, а не планирование потока.'),
    dict(name='Linxo', website='https://linxo.com', category='aggregators',
         note='Ведущий французский агрегатор счетов с прогнозом баланса на 30 дней — перекликается с визуализацией будущих балансов OnBalance, но опирается на банковские подключения.'),
    dict(name='Zaim', website='https://zaim.net', category='aggregators',
         note='Японский облачный учёт домашних финансов с поддержкой 151 валюты и распознаванием чеков — конкурент по многовалютности и ручной фиксации операций.'),
    dict(name='Money Forward ME', website='https://moneyforward.com/me', category='aggregators',
         note='Крупнейший японский веб-сервис учёта домашних финансов и активов — аналог по полноте финансовой картины, но построен на автоматической агрегации банков.'),
    dict(name='Rocket Money', website='https://rocketmoney.com', category='subscriptions-receipts',
         note='Веб-сервис и приложение для контроля подписок, счетов и чистого капитала — пересекается с OnBalance в части контроля регулярных списаний и общих балансов.'),
    dict(name='Lunch Money', website='https://lunchmoney.app', category='personal-finance',
         note='Минималистичный веб-бюджет с ручным вводом, импортом CSV, API и мультивалютностью — близкий по духу инструмент для личных денег, как OnBalance.'),
    dict(name='ProjectionLab', website='https://projectionlab.com', category='personal-finance',
         note='Веб-планировщик финансовых сценариев с визуализацией будущих балансов и приватным локальным хранением плана без аккаунта — самое близкое совпадение с прогнозной частью OnBalance.'),
    dict(name='EveryDollar', website='https://everydollar.com', category='personal-finance',
         note='Веб-бюджетирование с нулевой базой от Ramsey Solutions — конкурент по активному планированию денег, хотя без крипто и прогнозов будущих балансов.'),
    dict(name='Boldin', website='https://www.boldin.com', category='personal-finance',
         note='Веб-планировщик пенсии и финансовых сценариев с проекциями денежных потоков на десятилетия — похож на многолетнее прогнозирование балансов OnBalance.'),
    dict(name='CountAbout', website='https://countabout.com', category='personal-finance',
         note='Веб-сервис личного учёта с импортом из Quicken, без рекламы и продажи данных — схож с OnBalance приватностью, но зависит от банковского автобанка.'),
    dict(name='BudgetPulse', website='https://budgetpulse.com', category='personal-finance',
         note='Бесплатный веб-сервис бюджетирования с ручным вводом и прогнозами — повторяет простоту ручного планирования OnBalance без привязки банков.'),
    dict(name='MoneyPatrol', website='https://moneypatrol.com', category='personal-finance',
         note='Веб-сервис мониторинга счетов, бюджетов и тревог по денежному потоку — конкурент по оповещениям о будущих тратах, но требует подключение банков.'),
    dict(name='Ghostfolio', website='https://ghostfol.io', category='investing',
         note='Опенсорсный self-hosted веб-дашборд капитала (акции, ETF, крипто) без трекеров и рекламы — идейно близок к конфиденциальному мультивалютному учёту OnBalance.'),
    dict(name='Kresus', website='https://kresus.org', category='personal-finance',
         note='Self-hosted веб-менеджер личных финансов с бюджетами и прогнозами — делит с OnBalance ценности приватности и контроля над собственными данными.'),
    dict(name='Fava', website='https://beancount.github.io/fava/', category='personal-finance',
         note='Веб-интерфейс к текстовой двойной бухгалтерии Beancount — вариант для тех, кому нужен офлайн-first учёт с полным контролем файлов, как в философии OnBalance.'),
    dict(name='hledger', website='https://hledger.org', category='personal-finance',
         note='Инструмент plain-text учёта с веб-интерфейсом hledger-web — привлекает ту же аудиторию, что и OnBalance: ручной ввод, локальные данные, приватность.'),
    dict(name='Sure', website='https://sure.am', category='personal-finance',
         note='Живой опенсорсный форк Maybe: self-hosted веб-платформа счетов, бюджетов и капитала — конкурент по комплексному веб-учёту с возможностью работы без банков.'),
    dict(name='MyFin Budget', website='https://myfinbudget.com', category='personal-finance',
         note='Self-hosted веб-платформа бюджетирования с REST API и прогнозами — совпадает с OnBalance в планировании и независимости от внешних сервисов.'),
    dict(name='WYGIWYH', website='https://github.com/eitchtee/WYGIWYH', category='expense-trackers',
         note='Self-hosted трекер доходов и расходов с упором на простоту — конкурент по ручному мультивалютному учёту без банковских подключений.'),
    dict(name='OpenBudgeteer', website='https://github.com/TheAxelander/OpenBudgeteer', category='personal-finance',
         note='Self-hosted веб-приложение bucket-бюджетирования — конкурент по ручному планированию бюджета на собственном сервере.'),
    dict(name='Expensave', website='https://github.com/algirdasc/expensave', category='expense-trackers',
         note='Self-hosted трекер расходов с общим календарём и импортом банковских выписок — похож на ручной учёт операций в духе OnBalance.'),
    dict(name='Okimia', website='https://www.okimia.com', category='corporate-fpa',
         note='Бывший Fygr: французский веб-сервис прогноза и управления денежным потоком для микробизнеса — прямой конкурент по планированию потока для солопренёров.'),
]


def main():
    cats = {g['id'] for g in json.load(
        open('schema/categories.json', encoding='utf-8'))['groups']}
    for a in APPS:
        assert set(a) == {'name', 'website', 'category', 'note'}, a
        assert a['category'] in cats, ('bad category', a['category'])
        assert a['website'].startswith('https://'), a['website']
        assert a['note'] and '.' in a['note']
    names = [a['name'].lower() for a in APPS]
    assert len(names) == len(set(names)), 'duplicate names'
    out = os.path.join('data', 'discovery-extra', 'web.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(APPS, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('written', len(APPS), 'apps ->', out)


if __name__ == '__main__':
    main()
