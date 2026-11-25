// Центральная конфигурация сайта. Имя каталога берётся отсюда, а не хардкодится.
export const SITE = {
  name: "FinAppsReview",
};

// Категории, для которых на карточках приложений показывается блок
// «Похожие приложения» (перелинковка внутри категории). Включены все реальные
// категории каталога: ранее блок работал только для business-accounting, и
// ~73% карточек не имели ни одной внутренней ссылки, кроме хлебных крошек.
// 'unknown' (64 приложения без категории) осознанно исключён — «похожие» без
// категории нерелевантны.
export const SIMILAR_APPS_CATEGORIES: readonly string[] = [
  'payments',
  'business-accounting',
  'personal-finance',
  'investments',
  'invoicing',
  'crypto',
  'taxes',
  'corporate-finance',
  'trading',
  'budgeting',
  'expense-management',
];

// Сколько похожих приложений показывать в блоке.
export const SIMILAR_APPS_COUNT = 4;
