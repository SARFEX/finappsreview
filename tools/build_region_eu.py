# Build data/discovery/region-eu.json — European local financial apps.
# All entries verified via web search during this session (see conversation log).
import json
import glob
import sys

apps = [
    # --- Germany ---
    {"name": "C24", "website": "https://c24.de", "category": "digital-banking",
     "note": "Немецкий цифровой банк группы CHECK24: бесплатный счёт, кэшбэк и открытый банкинг в мобильном приложении."},
    {"name": "meineSCHUFA", "website": "https://www.meineschufa.de", "category": "credit-reports",
     "note": "Приложение немецкого кредитного бюро SCHUFA: проверка своего скоринга и хранящихся данных."},
    {"name": "wundertax", "website": "https://wundertax.de", "category": "taxes",
     "note": "Немецкое приложение подачи налоговой декларации с пошаговыми подсказками и поддержкой фрилансеров (EÜR)."},
    {"name": "JustTRADE", "website": "https://www.justtrade.com", "category": "investing",
     "note": "Немецкий необрокер из Франкфурта: акции, ETF и криптовалюты в приложении с хранением в Sutor Bank."},
    {"name": "Candis", "website": "https://www.candis.io", "category": "spend-management",
     "note": "Немецкая платформа автоматизации входящих счетов с ИИ и мобильным согласованием для МСБ."},
    # --- Austria ---
    {"name": "Bitpanda", "website": "https://www.bitpanda.com", "category": "crypto",
     "note": "Венский мультиактивный брокер: криптовалюты, акции, ETF и драгметаллы от €1 для европейских розничных инвесторов."},
    {"name": "wikifolio", "website": "https://www.wikifolio.com", "category": "investing",
     "note": "Венская платформа социального трейдинга, где трейдеры публикуют стратегии, а инвесторы следуют за ними через торгуемые сертификаты."},
    {"name": "FinanzOnline", "website": "https://finanzonline.bmf.gv.at", "category": "taxes",
     "note": "Официальное приложение министерства финансов Австрии: налоговые сроки, учёт чеков и сервисы FinanzOnline."},
    # --- Switzerland ---
    {"name": "Relai", "website": "https://relai.app", "category": "crypto",
     "note": "Швейцарское bitcoin-only приложение: регулярная покупка BTC с выводом на собственный кошелёк пользователя."},
    {"name": "Pocket Bitcoin", "website": "https://pocketbitcoin.com", "category": "crypto",
     "note": "Швейцарский сервис автопокупки (DCA), конвертирующий банковские переводы в биткоин с отправкой на кошелёк пользователя."},
    {"name": "True Wealth", "website": "https://www.truewealth.ch", "category": "investing",
     "note": "Швейцарский робо-эдвайзер с ETF-портфелями и бесплатным ведением пенсионных счетов 3a."},
    # --- France ---
    {"name": "BoursoBank", "website": "https://www.boursobank.com", "category": "digital-banking",
     "note": "Крупнейший французский онлайн-банк (бывшая Boursorama Banque) группы Société Générale: счёт, карты, бёрса и сбережения."},
    {"name": "Nickel", "website": "https://nickel.eu", "category": "digital-banking",
     "note": "Французский банковский счёт для всех, открытый за 5 минут у табачного киоска, с картой Mastercard и приложением."},
    {"name": "Fortuneo", "website": "https://www.fortuneo.fr", "category": "investing",
     "note": "Французский онлайн-банк группы Crédit Mutuel Arkéa с бесплатным брокерским обслуживанием: PEA, акции и ETF в приложении."},
    {"name": "Bourse Direct", "website": "https://www.boursedirect.fr", "category": "investing",
     "note": "Французский онлайн-брокер с комиссиями от €0,99 и мобильным приложением для акций и PEA."},
    {"name": "Cashbee", "website": "https://www.cashbee.fr", "category": "investing",
     "note": "Французское приложение сбережений: подбирает и открывает депозитные счета и страхование жизни под цели пользователя."},
    {"name": "Blank", "website": "https://www.blank.app", "category": "invoicing-freelance",
     "note": "Французский профессиональный счёт с приложением для фрилансеров: биллинг, учёт расходов и налоговые обязательства."},
    {"name": "Lucca", "website": "https://www.lucca.com", "category": "payroll",
     "note": "Французский HR-редактор: модули зарплаты, отпусков и командировочных расходов с мобильными приложениями."},
    {"name": "Pluxee", "website": "https://www.pluxee.fr", "category": "payroll",
     "note": "Французский лид льгот сотрудников (бывшее Sodexo Benefits & Rewards): титры-ресторан и бонусы в приложении."},
    {"name": "Edenred", "website": "https://www.edenred.fr", "category": "payroll",
     "note": "Французский мировой оператор льгот: приложение MyEdenred для титров-ресторан, подарков и бонусов сотрудников."},
    {"name": "Worklife", "website": "https://worklife.io", "category": "payroll",
     "note": "Французская платформа льгот сотрудников: питание, транспорт, спорт и подарки через единое приложение и карту."},
    {"name": "Coinhouse", "website": "https://www.coinhouse.fr", "category": "crypto",
     "note": "Старейшая французская криптоплатформа (бывшая Maison du Bitcoin), лицензированная AMF, с покупкой 50+ криптоактивов."},
    {"name": "Dougs", "website": "https://www.dougs.fr", "category": "small-business-accounting",
     "note": "Французский онлайн-бухгалтер для малого бизнеса с приложением для учёта, НДС и электронной фактуризации."},
    # --- Spain ---
    {"name": "MyInvestor", "website": "https://myinvestor.es", "category": "investing",
     "note": "Крупный испанский брокер-банк: фонды, акции, ETF и автоматизированные портфели без комиссии за хранение."},
    {"name": "Renta 4", "website": "https://www.r4.com", "category": "investing",
     "note": "Испанский инвестиционный банк-брокер с приложением для торговли акциями, фондами и деривативами."},
    {"name": "Imagin", "website": "https://www.imagin.com", "category": "digital-banking",
     "note": "Мобильная цифровая банка CaixaBank для молодых: бесплатный счёт, Bizum и финансовые подсказки в приложении."},
    {"name": "Contasimple", "website": "https://www.contasimple.com", "category": "invoicing-freelance",
     "note": "Испанское облачное приложение фактуризации и налогов для автономо и микробизнеса."},
    {"name": "Cuentica", "website": "https://cuentica.com", "category": "invoicing-freelance",
     "note": "Испанское приложение управления для фрилансеров и микробизнеса: фактуры, расходы и контроль кассы."},
    {"name": "Bit2Me", "website": "https://bit2me.com", "category": "crypto",
     "note": "Крупнейшая испанская криптоплатформа, зарегистрированная Банком Испании, с покупкой 400+ криптоактивов в приложении."},
    {"name": "InbestMe", "website": "https://www.inbestme.com", "category": "investing",
     "note": "Испанский робо-эдвайзер (регулятор CNMV): персонализированные портфели индексных фондов и ETF в приложении."},
    # --- Italy ---
    {"name": "buddy UniCredit", "website": "https://www.buddy.unicredit.it", "category": "digital-banking",
     "note": "Цифровое подразделение UniCredit (бывший buddybank): счёт, карты и трейдинг с поддержкой 24/7 в приложении."},
    {"name": "Flowe", "website": "https://www.flowe.it", "category": "digital-banking",
     "note": "Итальянская цифровая банка Banca Mediolanum: мобильный счёт, карта и инструменты устойчивых финансов."},
    {"name": "YAP", "website": "https://www.yap-app.it", "category": "family-kids",
     "note": "Итальянское приложение Nexi с бесплатной картой Mastercard для подростков: карманные деньги от родителей и переводы друзьям."},
    {"name": "Conio", "website": "https://www.conio.com", "category": "crypto",
     "note": "Итальянский биткоин-кошелёк с запатентованной технологией мультиподписи (три ключа) и покупкой криптовалют."},
    {"name": "Young Platform", "website": "https://youngplatform.com", "category": "crypto",
     "note": "Итальянская криптобиржа из Турина, лицензированная по MiCA, с простым приложением и учебной версией Step."},
    # --- Portugal ---
    {"name": "ActivoBank", "website": "https://www.activobank.pt", "category": "digital-banking",
     "note": "Португальский банк группы Millennium bcp с приложением для счетов, карт и инвестиций."},
    # --- Netherlands ---
    {"name": "Tellow", "website": "https://www.tellow.nl", "category": "invoicing-freelance",
     "note": "Нидерландское приложение учёта для фрилансеров и ZZP: фактуры, сканирование чеков и НДС."},
    {"name": "Amdax", "website": "https://www.amdax.com", "category": "crypto",
     "note": "Нидерландская регулируемая криптоплатформа с приложением, vault-хранением и алгоритмическими стратегиями."},
    {"name": "Bitvavo", "website": "https://bitvavo.com", "category": "crypto",
     "note": "Крупнейшая нидерландская криптобиржа с 400+ активами и приложением для покупки и стейкинга."},
    {"name": "Aangifte Inkomstenbelasting (Belastingdienst)", "website": "https://www.belastingdienst.nl", "category": "taxes",
     "note": "Официальное приложение нидерландской налоговой службы для подачи подоходной декларации через DigiD."},
    # --- Belgium ---
    {"name": "itsme", "website": "https://www.itsme-id.com", "category": "payments",
     "note": "Бельгийское приложение цифровой идентификации и подтверждения платежей, привязанное к банкам страны."},
    {"name": "Bolero", "website": "https://www.bolero.be", "category": "investing",
     "note": "Крупнейший бельгийский онлайн-брокер KBC: акции, облигации, трекеры и краудфандинг в приложении."},
    {"name": "Keytrade Bank", "website": "https://www.keytradebank.be", "category": "investing",
     "note": "Бельгийский онлайн-банк с объединённым банковско-трейдинговым приложением и кэшбэком за сделки."},
    {"name": "Billit", "website": "https://www.billit.eu", "category": "invoicing-freelance",
     "note": "Бельгийская платформа фактуризации и учёта для предпринимателей и бухгалтеров с мобильным приложением и Peppol."},
    # --- Sweden ---
    {"name": "Avanza", "website": "https://www.avanza.se", "category": "investing",
     "note": "Крупнейшая шведская платформа сбережений: акции, фонды и пенсионные счета в мобильном приложении."},
    {"name": "Nordnet", "website": "https://www.nordnet.se", "category": "investing",
     "note": "Скандинавский онлайн-банк и брокер с бесплатными счетами и приложением для акций, фондов и ETF."},
    {"name": "Lysa", "website": "https://lysa.se", "category": "investing",
     "note": "Шведский «фондовый робот»: автоматические низкозатратные инвестиции в фонды для пассивных сбережений."},
    {"name": "Anyfin", "website": "https://anyfin.com", "category": "loans-debt",
     "note": "Шведское приложение рефинансирования кредитных карт и рассрочек со снижением ставки."},
    {"name": "Klarna", "website": "https://www.klarna.com", "category": "payments",
     "note": "Шведский платёжный гигант: оплата покупок сейчас или позже (BNPL), кэшбэк и шопинг в приложении."},
    # --- Finland ---
    {"name": "ePassi", "website": "https://epassi.com", "category": "payroll",
     "note": "Финский лид мобильных льгот сотрудников: обеды, спорт, культура и транспорт в одном приложении."},
    {"name": "SmartumPay", "website": "https://www.smartum.fi", "category": "payroll",
     "note": "Финское приложение льгот Smartum (с 2024 в составе Epassi): спорт, культура, обеды и поездки на работу."},
    {"name": "Talenom", "website": "https://www.talenom.com", "category": "small-business-accounting",
     "note": "Финская сеть бухгалтерских фирм с облачной платформой и приложением для учёта и зарплаты малого бизнеса."},
    {"name": "Heeros", "website": "https://www.heeros.com", "category": "small-business-accounting",
     "note": "Финское облачное ПО финансового управления для МСП и бухгалтерских контор (в 2025 приобретено Accountor)."},
    {"name": "Coinmotion", "website": "https://coinmotion.com", "category": "crypto",
     "note": "Старейшая финская криптобиржа, регулируемая Fin-FSA, с покупкой и хранением BTC, ETH и других активов."},
    # --- Norway ---
    {"name": "PowerOffice Go", "website": "https://www.poweroffice.net", "category": "small-business-accounting",
     "note": "Норвежское облачное бухгалтерское ПО для малого и среднего бизнеса с 300+ интеграциями."},
    # --- Czechia / Slovakia / Baltics / Romania / Greece / Slovenia / Ukraine ---
    {"name": "Zonky", "website": "https://www.zonky.cz", "category": "loans-debt",
     "note": "Чешская P2P-платформа займов: частные кредиты и инвестирование в них через приложение."},
    {"name": "Twisto", "website": "https://www.twisto.cz", "category": "payments",
     "note": "Чешский BNPL-сервис с виртуальной картой: покупка сейчас, оплата позже или в рассрочку."},
    {"name": "Barion", "website": "https://www.barion.com", "category": "payments",
     "note": "Венгерский лицензированный эмитент электронных денег: кошелёк с переводами по e-mail и оплатой в один клик."},
    {"name": "Coinmate", "website": "https://coinmate.io", "category": "crypto",
     "note": "Крупнейшая чешская криптобиржа с парами CZK и EUR, работающая с 2014 года."},
    {"name": "Bondora", "website": "https://bondora.com", "category": "investing",
     "note": "Эстонская P2P-платформа потребительских займов с продуктом Go & Grow для пассивного инвестирования."},
    {"name": "Mintos", "website": "https://www.mintos.com", "category": "investing",
     "note": "Латвийский маркетплейс инвестиций: займы, облигации, ETF и недвижимость от €50 в приложении."},
    {"name": "Finax", "website": "https://www.finax.eu", "category": "investing",
     "note": "Словацкий робо-эдвайзер с пассивными ETF-портфелями для инвесторов Центральной Европы."},
    {"name": "Salt Bank", "website": "https://salt.bank", "category": "digital-banking",
     "note": "Первая румынская цифровая банка (на платформе Engine by Starling): счета, карты и накопительные цели в приложении."},
    {"name": "Viva.com", "website": "https://www.viva.com", "category": "payments",
     "note": "Греческий технологический банк для бизнеса (бывшая Viva Wallet): приём платежей, счета и карты в приложении."},
    {"name": "Flik", "website": "https://flik.si", "category": "payments",
     "note": "Словенское приложение мгновенных платежей по номеру телефона между банками страны."},
    {"name": "TWINO", "website": "https://twino.eu", "category": "investing",
     "note": "Латвийская P2P-платформа займов (с 2009) с гарантией выкупа и приложением для инвесторов."},
    {"name": "Portu", "website": "https://portu.cz", "category": "investing",
     "note": "Чешское приложение пассивного инвестирования от 1 000 Kč с регулярными покупками и брокерской частью."},
    # --- UK / Ireland ---
    {"name": "Chip", "website": "https://www.getchip.uk", "category": "personal-finance",
     "note": "Британское приложение автосбережений через open banking с ИИ-анализом расходов, плюс счета и инвестиции."},
    {"name": "Finimize", "website": "https://www.finimize.com", "category": "education",
     "note": "Британское приложение финансовой грамотности: короткие дайджесты рынков и учебные материалы (входит в abrdn)."},
    {"name": "Invstr", "website": "https://invstr.com", "category": "education",
     "note": "Британское приложение-тренажёр инвестирования с виртуальным портфелем, ИИ-ассистентом и реальной торговлей."},
    {"name": "SumUp", "website": "https://sumup.com", "category": "payments",
     "note": "Приложение и эквайринг для малого бизнеса (Лондон/Берлин): приём карт, POS и бизнес-счёт."},
    {"name": "Curve", "website": "https://curve.com", "category": "payments",
     "note": "Британское приложение-кошелёк Curve Pay: все карты в одной с переносом транзакций и кэшбэком."},
]

# ---- validation ----
schema = json.load(open("schema/categories.json", encoding="utf-8"))
valid_cats = {g["id"] for g in schema["groups"]}

errors = []
names = set()
websites = set()
for i, a in enumerate(apps):
    if set(a.keys()) != {"name", "website", "category", "note"}:
        errors.append(f"{i}: wrong keys {sorted(a.keys())}")
    if a["category"] not in valid_cats:
        errors.append(f"{a['name']}: invalid category {a['category']}")
    if a["name"].lower() in names:
        errors.append(f"duplicate name: {a['name']}")
    names.add(a["name"].lower())
    if not a["website"].startswith("http"):
        errors.append(f"{a['name']}: bad website {a['website']}")
    if not a["note"] or len(a["note"]) < 20:
        errors.append(f"{a['name']}: suspicious note")
    if a["note"].count(".") > 2:
        pass  # sentences with abbreviations allowed

# cross-file duplicates (name-level)
existing = {}
for f in glob.glob("data/discovery/*.json"):
    if f.replace("\\", "/").endswith("region-eu.json"):
        continue
    for a in json.load(open(f, encoding="utf-8")):
        existing.setdefault(a["name"].lower(), []).append(a["name"])
cross = [n for n in names if n in existing]
if cross:
    errors.append(f"cross-file name duplicates: {[(n, existing[n]) for n in cross]}")

if errors:
    print("VALIDATION FAILED")
    for e in errors:
        print(" -", e)
    sys.exit(1)

with open("data/discovery/region-eu.json", "w", encoding="utf-8", newline="\n") as fh:
    json.dump(apps, fh, ensure_ascii=False, indent=2)
    fh.write("\n")

print(f"OK: wrote {len(apps)} apps to data/discovery/region-eu.json")
from collections import Counter
print(Counter(a["category"] for a in apps).most_common())
