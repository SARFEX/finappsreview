import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PATH = r"D:\Projects\finance-apps-directory\data\apps\batch-b118.json"
with open(PATH, encoding="utf-8") as f:
    text = f.read()

pairs = [
    # ---------- Contabilium: описание ----------
    (
        "Продукт закрытый, доступен как SaaS через браузер; развивается с 2015 года. Ограничения: функциональность и цены ориентированы на аргентинское законодательство (электронные счета ARCA), за пределами региона применимость ограничена; подробные данные о мобильных приложениях и экспорте данных публично не подтверждены.",
        "Продукт закрытый, доступен как SaaS через браузер; развивается с 2015 года (основатель — Леандро Хальфон), есть вспомогательные Android-приложения в Google Play (ERP Punto de Venta и POS Offline). Ограничения: функциональность и цены ориентированы на аргентинское законодательство (электронные счета ARCA), за пределами региона применимость ограничена; данные об экспорте данных публично не подтверждены.",
    ),
    # ---------- Contabilium: цены ----------
    (
        "Планы по подписке; план Standard около $122.000 ARS + IVA/мес (фактурация, склад, до 2 пользователей); более старшие планы (Full и др.) добавляют e-commerce и расширенные функции; есть калькулятор стоимости внедрения на сайте.",
        "Планы по подписке: Standard $122.000 ARS + IVA/мес (фактурация, склад, до 2 пользователей), Pro $179.000, Full $245.000 ARS + IVA/мес (по сравнительному обзору La Pyme); на главной сайта есть баннер «от $1999/мес при годовой оплате», противоречащий этим тарифам (вероятно, устаревший); есть калькулятор стоимости внедрения на сайте.",
    ),
    # ---------- Contabilium: platforms ----------
    (
        '    "audience": ["малый бизнес", "средний бизнес", "фрилансеры", "бухгалтеры"],\n    "platforms": ["web"],',
        '    "audience": ["малый бизнес", "средний бизнес", "фрилансеры", "бухгалтеры"],\n    "platforms": ["web", "android"],',
    ),
    # ---------- Contabilium: integrations ----------
    (
        '"integrations": ["Mercado Libre"],',
        '"integrations": ["Mercado Libre", "MercadoPago", "TiendaNube", "WooCommerce", "Magento", "PrestaShop", "PayU"],',
    ),
    # ---------- Contabilium: api + regions (один блок, уникален по regions) ----------
    (
        '    "api": "unknown",\n    "languages": ["испанский"],\n    "regions": ["Аргентина", "Латинская Америка"],',
        '    "api": "yes",\n    "languages": ["испанский"],\n    "regions": ["Аргентина", "Чили", "Уругвай", "Парагвай"],',
    ),
    # ---------- Asaas: dataMonetization + certifications (до правки supportChannels у Contabilium!) ----------
    (
        '    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["chat", "email"],',
        '    "dataMonetization": "no",\n    "dataStorage": "cloud",\n    "certifications": ["PCI DSS"],\n    "supportChannels": ["chat", "email"],',
    ),
    # ---------- Contabilium: supportChannels + pricingUrl (теперь уникален: следующая запись Colppy) ----------
    (
        '    "certifications": null,\n    "supportChannels": null,\n    "importFormats": null,\n    "pricingUrl": null,\n    "minRequirements": null\n  },\n  {\n    "name": "Colppy",',
        '    "certifications": null,\n    "supportChannels": ["chat", "email"],\n    "importFormats": null,\n    "pricingUrl": "https://www.contabilium.com/planes/",\n    "minRequirements": null\n  },\n  {\n    "name": "Colppy",',
    ),
    # ---------- Colppy: валюта ----------
    (
        "до планов вроде Commerce и Full за $128.500 + IVA/мес",
        "до планов вроде Commerce и Full за $128.500 ARS + IVA/мес",
    ),
    (
        "от ~$33.500 ARS до $128.500 + IVA/мес (план Full, Commerce и др.)",
        "от ~$33.500 ARS до $128.500 ARS + IVA/мес (план Full, Commerce и др.)",
    ),
    # ---------- Asaas: integrations ----------
    (
        '"integrations": ["Pix", "Mercado Pago"],\n    "dataExport": "unknown",\n    "api": "yes",',
        '"integrations": ["Pluga", "WooCommerce", "Magento"],\n    "dataExport": "unknown",\n    "api": "yes",',
    ),
    # ---------- Asaas: bankSync ----------
    (
        '    "multiUser": "teams",\n    "bankSync": "yes",\n    "integrations": ["Pluga", "WooCommerce", "Magento"],',
        '    "multiUser": "teams",\n    "bankSync": "unknown",\n    "integrations": ["Pluga", "WooCommerce", "Magento"],',
    ),
    # ---------- EarnIn: лимиты в descriptionShort ----------
    (
        "позволяет работникам получать уже заработанные деньги до дня зарплаты — до $200 в день и до $1000 за период.",
        "позволяет работникам получать уже заработанные деньги до дня зарплаты — до $100 в день и до $750 за зарплатный период.",
    ),
    # ---------- EarnIn: descriptionLong ----------
    (
        "после чего позволяет «Cash Out» до $200 в день (до $1000 за зарплатный период — лимиты индивидуальны). Возврат списывается автоматически с приходом зарплаты. Стандартный перевод бесплатен (1–3 рабочих дня), ускоренный — за небольшую плату; есть функция накоплений Tip Yourself (с мая 2020) и баланс-оповещения. По данным компании, ежемесячно через EarnIn получают зарплату около 2 млн человек, на Google Play — 29 млн+ загрузок.",
        "после чего позволяет «Cash Out» до $100 в день (до $750 за зарплатный период — перевод на привязанный счёт, лимиты зависят от доступа). Возврат списывается автоматически с приходом зарплаты. Стандартный перевод бесплатен (1–3 рабочих дня), ускоренный — за небольшую плату; есть Early Pay (зарплата до 2 дней раньше), баланс-оповещения Balance Shield, накопления Tip Yourself и бесплатный мониторинг кредитного рейтинга (VantageScore 3.0 от Experian). По данным официального сайта — 19 млн+ загрузок; по заявлению компании, ежемесячно через EarnIn получают зарплату около 2 млн человек (независимо не подтверждено).",
    ),
    # ---------- EarnIn: features ----------
    (
        '"features": ["incomeTracking", "goals"],\n    "cashflowForecast": "no",\n    "e2eEncryption": "unknown",\n    "deviceSync": "yes",\n    "multiUser": "no",\n    "bankSync": "yes",',
        '"features": ["incomeTracking", "goals", "creditScore"],\n    "cashflowForecast": "no",\n    "e2eEncryption": "unknown",\n    "deviceSync": "yes",\n    "multiUser": "no",\n    "bankSync": "yes",',
    ),
    # ---------- EarnIn: рейтинги + dataMonetization ----------
    (
        '    "appStoreRating": 4.8,\n    "googlePlayRating": 4.7,\n    "ratingsCount": 290000,\n    "dataMonetization": "unknown",',
        '    "appStoreRating": 4.7,\n    "googlePlayRating": 4.7,\n    "ratingsCount": 505000,\n    "dataMonetization": "no",',
    ),
    # ---------- Buk: описание ----------
    (
        "Buk — чилийская облачная платформа управления персоналом, охватывающая расчёт зарплат (nómina), кадры, финансовый учёт и развитие сотрудников. Работает по подписке для компаний в Чили, Колумбии, Перу и Мексике. Одна из ведущих HR-tech-платформ Латинской Америки с оценкой выше $400 млн.",
        "Buk — чилийская облачная платформа управления персоналом, охватывающая расчёт зарплат (nómina), кадры, финансовый учёт и развитие сотрудников. Работает по подписке для компаний в Чили, Колумбии, Перу и Мексике; в 2021 году привлекала инвестиции при оценке выше $400 млн.",
    ),
    # ---------- Toast: описание ----------
    (
        "Toast — американская облачная POS-платформа и финансовый стек для ресторанов: кассы и терминалы, приём платежей, онлайн-заказы, лояльность, персонал и отчётность. Доминирующий игрок рынка POS США с более чем 120 тысячами ресторанов-клиентов.",
        "Toast — американская облачная POS-платформа и финансовый стек для ресторанов: кассы и терминалы, приём платежей, онлайн-заказы, лояльность, персонал и отчётность. Обслуживает более 120 тысяч ресторанов, преимущественно в США.",
    ),
    # ================= verificationNotes =================
    # Contabilium (уникален: supportChannels ["chat","email"] + dataMonetization "unknown"; у Asaas уже "no")
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["chat", "email"],',
        '    "verificationNotes": "Контроль 02.11.2026: проверены официальный сайт (contabilium.com — название, позиционирование, интеграции в разделе «Se integra», поддержка «por chat y mail», раздел «API Desarrolladores», страница Planes), пресса о компании (iProfesional: основание в 2015, >7000 компаний, работа в AR/CL/UY/PY) и страница разработчика в Google Play (ERP Punto de Venta, POS Offline → добавлен android). Цены Standard $122.000 ARS+IVA совпадают в блоге сайта и обзоре La Pyme (добавлены Pro/Full); баннер «от $1999/мес» на главной противоречит тарифам — оставлен в примечании как вероятный устаревший элемент (копирайт сайта старый, © 2019, но продукт активен по свежим упоминаниям 2025/2026). Сомнения: заявка windows-версии (Microsoft Store) найдена только в поисковой выдаче без прямой ссылки — не записана; экспорт данных и iOS-клиент не подтверждены; openSource=false — упоминаний репозитория нет.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["chat", "email"],',
    ),
    # Colppy (уникален: supportChannels null — у остальных уже заполнен)
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": null,',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме (поля, типы, допустимые значения) без глубокой веб-перепроверки в этом проходе. Исправлено: валюта ARS дописана к цене $128.500 (для Аргентины «$» двусмысленен). Сомнение: актуальность тарифов — при инфляции ARS цены быстро устаревают.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": null,',
    ),
    # Asaas (уникален: dataMonetization "no" + appStoreRating null)
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "no",',
        '    "verificationNotes": "Контроль 02.11.2026: проверен официальный сайт asaas.com — подтверждены позиционирование (счёт PJ без месячной платы, тарификация по транзакциям), REST API, мобильные приложения iOS/Android (мета-тег apple-itunes-app, раздел «Use o Asaas no seu celular»), PCI DSS (логотип и текст на главной), заявление в FAQ «não iremos vender… nem vender seus dados» → dataMonetization=no. integrations исправлены: Pix убран (платёжная схема, а не сервис-партнёр), Mercado Pago не подтверждён; добавлены Pluga, WooCommerce, Magento (сайт). bankSync понижен до unknown: Asaas сам платёжный институт (Banco Central, код 461), загрузка выписок из банков пользователя не подтверждена. Сомнения: год основания спорный (2010 по Wikipedia против 2011/2013 в других источниках) — оставлен 2010; точные тарифы R$ на precos-e-taxas не перепроверены (страница отдаёт 403); multiUser=teams не проверен.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "no",',
    ),
    # EarnIn (уникален: appStoreRating 4.7)
    (
        '    "verificationNotes": null,\n    "appStoreRating": 4.7,',
        '    "verificationNotes": "Контроль 02.11.2026: проверен официальный сайт earnin.com. Исправлены лимиты: $100/день и $750/период (было $200/$1000), загрузки 19 млн+ (было 29 млн на Google Play); рейтинги по снапшоту сайта «as of 8.1.24»: App Store 4.7 (263k+ отзывов, было 4.8), Google Play 4.7 (242k+), ratingsCount 505000 (сумма двух магазинов). Добавлен feature creditScore (Credit Monitoring, VantageScore 3.0 Experian). dataMonetization=no по заявлению «we never sell your personal information — period»; полная проверка политики конфиденциальности не проводилась. Разработчик Activehours, Inc. подтверждён в футере (NMLS #2535570). Не проверено: текущие рейтинги в сторах и год последнего релиза (Google Play из среды контроля недоступен); openSource=false — упоминаний открытого кода нет.",\n    "appStoreRating": 4.7,',
    ),
    # Buk (уникален: certifications ["B Corp"])
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": ["B Corp"],',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме; по вебу в этом проходе не перепроверялась. Формулировка «одна из ведущих HR-tech-платформ Латинской Америки» заменена нейтральной (без рекламных превосходных степеней); факт оценки US$417 млн сохранён в descriptionLong. Сомнения: категория business-accounting условна — это HR/пейнролл-платформа, более подходящей категории в таксономии нет; бесплатный тариф Buk Starter и сертификация B Corp не перепроверены.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": ["B Corp"],',
    ),
    # Toast (уникален: supportChannels ["chat","phone","help-center"])
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["chat", "phone", "help-center"],',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме; по вебу в этом проходе не перепроверялась. Формулировка «доминирующий игрок рынка POS США» заменена нейтральной. Сомнения: категория payments условна (POS-платформа для ресторанов с процессингом платежей); диапазон затрат $150–500/мес и состав модулей приведены по независимым обзорам, не перепроверены.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["chat", "phone", "help-center"],',
    ),
    # Factura.com (уникален: supportChannels ["chat","email","phone"])
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["chat", "email", "phone"],',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме (поля, типы, допустимые значения) без веб-перепроверки в этом проходе. Сомнения: yearCreated не установлен (в описании — «примерно 2009–2010»); importFormats [«CFDI»] назван по инструменту Migrador CFDI, отдельной проверки не было; цены в MXN не перепроверены.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["chat", "email", "phone"],',
    ),
    # DailyPay (уникален: supportChannels ["help-center"] + следующая запись TurboTenant)
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center"],\n    "importFormats": null,\n    "pricingUrl": null,\n    "minRequirements": null\n  },\n  {\n    "name": "TurboTenant",',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме; по вебу в этом проходе не перепроверялась. Сомнения: userScale опирается на заявления компании (5,2 млн работников в 2024, 6 млн+ на сайте); api=unknown не уточнён; тарифы для сотрудников (~$1,25–$2,99) не перепроверены.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center"],\n    "importFormats": null,\n    "pricingUrl": null,\n    "minRequirements": null\n  },\n  {\n    "name": "TurboTenant",',
    ),
    # TurboTenant (уникален: supportChannels ["email","help-center"])
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["email", "help-center"],',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме; по вебу в этом проходе не перепроверялась. Сомнения: категория payments условна — платформа управления арендой с финансовым ядром (сбор аренды), более подходящей категории в таксономии нет; bankSync=yes (ACH-сбор аренды) и multiUser=shared детально не проверены; поглощения (TenantCloud, REI Hub, Azibo) не перепроверены.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["email", "help-center"],',
    ),
    # Avail (уникален: supportChannels ["help-center"] + следующая запись Toast)
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center"],\n    "importFormats": null,\n    "pricingUrl": null,\n    "minRequirements": null\n  },\n  {\n    "name": "Toast",',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме; по вебу в этом проходе не перепроверялась. Сомнения: категория payments условна (управление арендой с онлайн-сбором аренды); Realtor.com в integrations — владелец и канал синдикации объявлений, а не интеграция данных в обычном смысле; мобильные приложения и экспорт данных публично не подтверждены.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center"],\n    "importFormats": null,\n    "pricingUrl": null,\n    "minRequirements": null\n  },\n  {\n    "name": "Toast",',
    ),
    # ServiceTitan (уникален: supportChannels ["help-center","chat"])
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center", "chat"],',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме; по вебу в этом проходе не перепроверялась. Сомнения: категория payments условна (управление сервисными выездами с биллингом и оплатами); ориентир цен «от нескольких сотен долларов на техника» и детали IPO (Nasdaq TTAN, декабрь 2024) не перепроверены; userScale=unknown.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center", "chat"],',
    ),
    # Procore (уникален: supportChannels ["help-center","phone","chat"])
    (
        '    "verificationNotes": null,\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center", "phone", "chat"],',
        '    "verificationNotes": "Контроль 02.11.2026: запись проверена по схеме; по вебу в этом проходе не перепроверялась. Сомнения: категория expense-management условна (управление строительными проектами с финансовым модулем); minRequirements (iOS 17.1+, Android 11+) и ориентиры цен ($375–3000/мес, $15k–200k+/год) не перепроверены; bankSync=no на грани — интеграции с бухгалтериями есть, но автозагрузка банковских транзакций требует проверки.",\n    "appStoreRating": null,\n    "googlePlayRating": null,\n    "ratingsCount": null,\n    "dataMonetization": "unknown",\n    "dataStorage": "cloud",\n    "certifications": null,\n    "supportChannels": ["help-center", "phone", "chat"],',
    ),
]

for i, (old, new) in enumerate(pairs):
    n = text.count(old)
    if n != 1:
        print(f"FAIL pair#{i}: count={n} for: {old[:80]!r}")
        sys.exit(1)
    text = text.replace(old, new)

with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(text)

print(f"All {len(pairs)} replacements applied, each matched exactly once.")
