import json, io

CAT = "subscriptions-receipts"
apps = [
# --- Известные сервисы и приложения ---
("Rocket Money", "https://www.rocketmoney.com/", "Трекер подписок и счетов с автопоиском списаний по банковским операциям, отменой подписок и переговорами за тарифы (бывший Truebill)."),
("Bobby", "https://bobbyapp.co/", "Минималистичный трекер подписок для iOS и Android с виджетами и напоминаниями о ближайших списаниях."),
("TrackMySubs", "https://trackmysubs.com/", "Веб-сервис учёта любых повторяющихся подписок — от стриминга до хостинга — с напоминаниями и командными планами."),
("Hiatus", "https://www.hiatusapp.com/", "Американское приложение, которое через банковскую синхронизацию находит подписки, следит за счетами и предупреждает о повышении тарифов."),
("doxo", "https://www.doxo.com/", "Американский сервис «всё-в-одном» для оплаты и учёта регулярных счетов от более чем 100 000 биллеров."),
("DoNotPay", "https://donotpay.com/", "Приложение-«AI-юрист», которое для потребителей США и Великобритании автоматизирует отмену подписок и пробных периодов."),
("Billshark", "https://www.billshark.com/", "Сервис переговоров по регулярным счетам (интернет, ТВ, телефон) и отмены ненужных подписок за процент от экономии."),
("BillCutterz", "https://www.billcutterz.com/", "Американский сервис снижения регулярных счетов: эксперты сами торгуются с провайдерами за процент от сэкономленного."),
("BillSmart", "https://billsmart.com/", "Сервис переговоров по счетам с аналитикой подписок и оплатой только за фактическую экономию."),
("Finanzguru", "https://finanzguru.de/", "Немецкое приложение для управления договорами и подписками: распознавание документов, банковская синхронизация и отмены."),
("Subaio", "https://www.subaio.com/", "Датская white-label платформа, позволяющая банкам показывать и отменять подписки клиентов прямо в их приложениях."),
("SimpleBills", "https://www.simplebills.com/", "Сервис учёта и совместной оплаты коммунальных счетов для арендаторов студенческого жилья в США."),
("TimelyBills", "https://www.timelybills.app/", "Менеджер регулярных счетов и подписок с напоминаниями об оплате, бюджетами и отчётами для Android и iOS."),
("Chronicle", "https://chronicleapp.com/", "Долгоживущий органайзер регулярных счетов для macOS и iOS с напоминаниями и историей платежей от LittleFin."),
# --- Android ---
("Subby", "https://play.google.com/store/apps/details?id=com.justgoodapps.subby", "Приватный Android-трекер подписок Clevr Apps: напоминания о продлениях и итоги за месяц/год без банковского входа."),
("Tilla", "https://play.google.com/store/apps/details?id=com.pavelrekun.tilla", "Android-трекер подписок без рекламы с календарём, виджетом и напоминаниями о платежах."),
("ReSubs", "https://resubs.app/", "Трекер подписок для Android и iOS, который сканирует почту, находит забытые списания и ведёт гиды по отмене 40+ сервисов."),
("Subscriby", "https://play.google.com/store/apps/details?id=com.muhamadmagdy.subscriby", "Android-менеджер подписок с анализом регулярных расходов по месяцам и годам."),
("Recurring Expense Tracker", "https://github.com/DennisBauer/RecurringExpenseTracker", "Открытый трекер регулярных расходов и подписок на Kotlin Multiplatform в стиле Material You."),
# --- Веб-сервисы ---
("SubRemind", "https://subremind.me/", "Бесплатный веб-трекер подписок без банковского входа: мультивалютный дашборд и прогноз трат на 12 месяцев."),
("Suprascribe", "https://www.suprascribe.com/", "Веб-сервис, который находит подписки сканированием почтового ящика (Gmail, Outlook, IMAP) и напоминает о продлениях."),
# --- Self-hosted и open source ---
("Wallos", "https://wallosapp.com/", "Самый популярный self-hosted трекер подписок (open source, Docker): мультивалютность, напоминания и статистика трат."),
("Wapy.dev", "https://www.wapy.dev/", "Self-hosted трекер подписок и регулярных платежей с напоминаниями об оплате."),
("Subs", "https://subs.ajnart.dev/", "Лёгкий self-hosted трекер подписок с простым интерфейсом и уведомлениями."),
("Subtrackr", "https://subtrackr.xyz/", "Self-hosted трекер подписок со статистикой, категориями и API."),
("Renewlet", "https://renewlet.cc/", "Self-hosted трекер продлений подписок с напоминаниями через десять каналов и учётом часовых поясов."),
("Subflow", "https://subflow.ing/", "Open-source self-hosted трекер подписок и регулярных платежей с бюджетами."),
("zublo", "https://github.com/danielalves96/zublo", "Open-source Docker-трекер подписок с AI-помощником для контроля регулярных трат."),
# --- Корпоративные подписки (SaaS management) ---
("Substly", "https://www.substly.com/", "Шведский сервис учёта корпоративных подписок, лицензий и продлений для малого и среднего бизнеса."),
("Costloop", "https://costloop.app/", "Учёт SaaS-подписок, лицензий и дат продлений для фрилансеров и небольших команд."),
("Zylo", "https://www.zylo.com/", "Enterprise-платформа SaaS management: инвентаризация приложений, календарь продлений и оптимизация лицензий."),
("Torii", "https://www.toriihq.com/", "Платформа управления SaaS-подписками компании: автообнаружение приложений, контроль продлений и расходов."),
("Productiv", "https://productiv.com/", "SaaS-intelligence платформа для ИТ-команд: использование, владельцы и продления корпоративных подписок."),
("Cledara", "https://www.cledara.com/", "Управление SaaS-подписками компании через виртуальные карты: контроль трат, продлений и дублей."),
# --- Инди-приложения для iOS/macOS ---
("Subtle", "https://subtle.northstud.io/", "Трекер подписок для iOS с виджетами, напоминаниями и аналитикой фиксированных расходов."),
("Submind", "https://indiegoodies.com/submind", "Простой офлайн-трекер подписок для iOS без обязательной регистрации."),
("Orbit", "https://flooben.com/", "Менеджер подписок Orbit для iOS с календарём списаний и напоминаниями."),
("Subo", "https://www.getsubo.app/", "Трекер подписок Subo для iOS с напоминаниями, статистикой и учётом пробных периодов."),
("Recur", "https://getrecurapp.com/", "Мобильный трекер повторяющихся платежей с календарём и уведомлениями о продлениях."),
("Outflow", "https://outflowapp.org/", "Приложение с бюджетами по категориям, включая подписки, для контроля фиксированных трат."),
("Rebills", "https://kojya.co/apps/rebills", "Трекер подписок Rebills для iOS с календарём списаний и историей платежей."),
("Subtracker", "https://ablochko.com/products/Subtracker", "Кроссплатформенный трекер подписок для iOS, macOS и Apple Watch с облачной синхронизацией."),
("SubLess", "https://subless.me/", "Компактный менеджер подписок для iOS с акцентом на итоговую месячную и годовую стоимость."),
("SubWatch", "https://subwatch-app.com/", "Трекер подписок SubWatch для iOS с напоминаниями о продлениях и аналитикой трат."),
("SubManager", "https://submanager.ardasen.com/", "Менеджер подписок для iOS с локальным хранением данных и офлайн-режимом."),
("ReScribe", "https://rescribe.io/", "Менеджер подписок с напоминаниями, несколькими способами оплаты и аналитикой."),
("ManageSubs", "https://managesubs.app/", "Приложение для учёта подписок с настраиваемыми интервалами списаний."),
("Subsee", "https://subsee.app/", "Трекер подписок Subsee для iOS с виджетами и прогнозом расходов."),
("Subtrack", "https://subtrack.app/", "Приложение для учёта подписок и счетов с напоминаниями о продлениях."),
("Outlayr", "https://tryoutlayr.com/", "Трекер подписок Outlayr с бюджетом на подписки и уведомлениями о списаниях."),
("Subsmind", "https://subsmind.app/", "Менеджер подписок Subsmind для iOS с напоминаниями и статистикой."),
("Winnowed", "https://winnowed.app/", "Трекер подписок Winnowed для iOS с аналитикой и группировкой по категориям."),
("Subwise", "https://getsubwise.app/", "Трекер подписок Subwise с напоминаниями и обзором месячных расходов."),
("Postpone", "https://postpwn.com/", "Приложение Postpone для отслеживания подписок и напоминаний о продлениях."),
("SubFind", "https://subfind.ai/", "AI-помощник SubFind, который находит подписки в выписках и помогает их отменить."),
("Gravity", "https://cancelsubscriptionsapp.com/", "Приложение Gravity для отслеживания и отмены ненужных подписок."),
("Feenko", "https://feenko.com/", "Сервис Feenko, который отменяет подписки и добивается возвратов средств за пользователя."),
("Suberry", "https://suberry.app/", "Приложение Suberry для учёта подписок и отмены нежелательных сервисов."),
("Bills io", "https://billsio.com/", "Трекер регулярных счетов и подписок Bills io с календарём платежей."),
("Reoccur", "https://themrhinos.com/reoccur/", "Приложение Reoccur для учёта подписок и регулярных счетов с планированием бюджета."),
("Bill Calendar", "https://bill-calendar.com/", "Календарь регулярных счетов с напоминаниями о платежах и прогнозом баланса."),
("DueZen", "https://getduezen.com/", "Приложение DueZen для учёта счетов и подписок с напоминаниями и виджетами."),
("Billiant", "https://billiant.app/", "AI-трекер счетов Billiant, который разбирает счета и напоминает о платежах."),
("RemindPay", "https://remindpay.app/", "Приложение для напоминаний об оплате счетов и отслеживании гарантийных сроков."),
("PayClear", "https://www.pay-clear.com/", "Трекер подписок PayClear с акцентом на приватность и офлайн-хранение данных."),
("Renewa", "https://leoyk.com/renewa/", "Лёгкий трекер подписок Renewa с напоминаниями о продлениях."),
("Loop", "https://loop.williamkurniawan.com/", "Менеджер регулярных счетов Loop с минималистичным интерфейсом."),
# --- Приложения только в App Store (сайт отсутствует) ---
("Bills Organizer & Reminder", "https://apps.apple.com/us/app/bills-organizer-reminder/id1352782733", "Давний органайзер счетов для iOS с напоминаниями и отметками об оплате."),
("Subscriptions: Manage Subs", "https://apps.apple.com/us/app/subscriptions-manage-subs/id1551697409", "Локальный менеджер подписок для iOS без аккаунтов и банковских подключений."),
("Subscription Tracker", "https://apps.apple.com/us/app/subscription-tracker/id1502336248", "Простой трекер подписок для iOS с напоминаниями о списаниях."),
("Frequent", "https://apps.apple.com/us/app/frequent-track-subscriptions/id1566165416", "Минималистичный трекер повторяющихся списаний Frequent для iOS."),
("Upcoming", "https://apps.apple.com/us/app/upcoming-track-subscriptions/id6477845909", "Трекер подписок Upcoming с фокусом на ближайших продлениях."),
("Stack", "https://apps.apple.com/us/app/stack-track-subscriptions/id1518396437", "Приложение Stack для учёта подписок с календарём и уведомлениями."),
("Subscription Day. Calendar", "https://apps.apple.com/us/app/subscription-day-calendar/id6743316600", "Календарь регулярных платежей с визуализацией списаний и синхронизацией между устройствами."),
("Recurred", "https://gozman.space/apps/recurred", "Трекер подписок Recurred с историей цен, виджетами и советами по экономии."),
("DueCat", "https://apps.apple.com/us/app/duecat-track-subscriptions/id6805345818", "Трекер подписок DueCat для iOS с напоминаниями о списаниях."),
("SnipBills", "https://www.snipbills.com/", "Приложение SnipBills для учёта регулярных счетов и бюджетов на подписки."),
]

data = [{"name": n, "website": w, "category": CAT, "note": note} for n, w, note in apps]
out = r"D:\Projects\finance-apps-directory\data\discovery\subscriptions.json"
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("written", len(data))
