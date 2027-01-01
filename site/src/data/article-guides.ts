// Обратная перелинковка «страницы каталога → статьи-гайды».
// Ключи — id категории (CATEGORY_LABELS) и slug приложения из apps.json;
// значения — id статей из src/content/articles (это же — их URL-slug).
// Указаны только статьи, прямо затрагивающие страницу; заголовок = title статьи.

export interface ArticleGuide {
  slug: string;
  title: string;
}

export const CATEGORY_GUIDES: Record<string, ArticleGuide[]> = {
  'budgeting': [
    { slug: 'best-apps-without-bank-sync', title: 'Apps for Tracking Your Finances Without Bank Sync' },
    { slug: 'envelope-budgeting-in-an-app', title: 'Envelope Budgeting: How to Run It in an App' },
  ],
  'invoicing': [
    { slug: 'freelancer-finance-tracking', title: 'Freelance Finances: Where to Start with Bookkeeping' },
    { slug: 'invoicing-for-freelancers', title: 'Invoices for Freelancers: How to Pick an Invoicing Service' },
  ],
  'crypto': [
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
    { slug: 'crypto-taxes-how-to-calculate', title: 'Crypto Taxes: How Gains Are Calculated and How Tax Services Help' },
  ],
  'taxes': [
    { slug: 'crypto-taxes-how-to-calculate', title: 'Crypto Taxes: How Gains Are Calculated and How Tax Services Help' },
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
  ],
  'expense-management': [
    { slug: 'expense-splitting-with-friends', title: 'How to Choose an App for Splitting Expenses with Friends and on a Trip' },
  ],
  'business-accounting': [
    { slug: 'accountant-for-small-business', title: 'How to Choose Accounting Software for a Small Business' },
  ],
  'personal-finance': [
    { slug: 'best-apps-without-bank-sync', title: 'Apps for Tracking Your Finances Without Bank Sync' },
    { slug: 'expense-tracker-how-to-choose', title: 'How to Choose an Expense Tracker: a 10-Point Checklist' },
    { slug: 'local-vs-cloud-finance-storage', title: 'Local or Cloud Storage: Where Should You Keep Your Financial Data?' },
  ],
};

export const APP_GUIDES: Record<string, ArticleGuide[]> = {
  // Офлайн-учёт и приватность
  'onbalance': [
    { slug: 'best-apps-without-bank-sync', title: 'Apps for Tracking Your Finances Without Bank Sync' },
    { slug: 'expense-tracker-how-to-choose', title: 'How to Choose an Expense Tracker: a 10-Point Checklist' },
  ],
  'monefy': [
    { slug: 'expense-tracker-how-to-choose', title: 'How to Choose an Expense Tracker: a 10-Point Checklist' },
    { slug: 'best-apps-without-bank-sync', title: 'Apps for Tracking Your Finances Without Bank Sync' },
  ],
  'gnucash': [
    { slug: 'accountant-for-small-business', title: 'How to Choose Accounting Software for a Small Business' },
    { slug: 'local-vs-cloud-finance-storage', title: 'Local or Cloud Storage: Where Should You Keep Your Financial Data?' },
  ],
  'hledger': [
    { slug: 'local-vs-cloud-finance-storage', title: 'Local or Cloud Storage: Where Should You Keep Your Financial Data?' },
    { slug: 'best-apps-without-bank-sync', title: 'Apps for Tracking Your Finances Without Bank Sync' },
  ],
  'countabout': [
    { slug: 'local-vs-cloud-finance-storage', title: 'Local or Cloud Storage: Where Should You Keep Your Financial Data?' },
  ],
  'vento': [
    { slug: 'e2e-encryption-in-finance-apps', title: 'End-to-End Encryption in Finance Apps and Account Recovery' },
  ],
  'subtle': [
    { slug: 'e2e-encryption-in-finance-apps', title: 'End-to-End Encryption in Finance Apps and Account Recovery' },
  ],
  'rebills': [
    { slug: 'e2e-encryption-in-finance-apps', title: 'End-to-End Encryption in Finance Apps and Account Recovery' },
  ],
  'budget-zen': [
    { slug: 'e2e-encryption-in-finance-apps', title: 'End-to-End Encryption in Finance Apps and Account Recovery' },
  ],

  // Бюджетирование
  'ynab': [
    { slug: 'envelope-budgeting-in-an-app', title: 'Envelope Budgeting: How to Run It in an App' },
  ],
  'goodbudget': [
    { slug: 'envelope-budgeting-in-an-app', title: 'Envelope Budgeting: How to Run It in an App' },
  ],
  'buckets-2': [
    { slug: 'envelope-budgeting-in-an-app', title: 'Envelope Budgeting: How to Run It in an App' },
    { slug: 'local-vs-cloud-finance-storage', title: 'Local or Cloud Storage: Where Should You Keep Your Financial Data?' },
  ],
  'actual-budget': [
    { slug: 'e2e-encryption-in-finance-apps', title: 'End-to-End Encryption in Finance Apps and Account Recovery' },
    { slug: 'envelope-budgeting-in-an-app', title: 'Envelope Budgeting: How to Run It in an App' },
    { slug: 'local-vs-cloud-finance-storage', title: 'Local or Cloud Storage: Where Should You Keep Your Financial Data?' },
  ],
  'budget-board': [
    { slug: 'envelope-budgeting-in-an-app', title: 'Envelope Budgeting: How to Run It in an App' },
  ],
  'firefly-iii': [
    { slug: 'local-vs-cloud-finance-storage', title: 'Local or Cloud Storage: Where Should You Keep Your Financial Data?' },
    { slug: 'envelope-budgeting-in-an-app', title: 'Envelope Budgeting: How to Run It in an App' },
  ],

  // Инвойсинг
  'square-invoices': [
    { slug: 'invoicing-for-freelancers', title: 'Invoices for Freelancers: How to Pick an Invoicing Service' },
  ],
  'wave': [
    { slug: 'invoicing-for-freelancers', title: 'Invoices for Freelancers: How to Pick an Invoicing Service' },
  ],
  'invoice-ninja': [
    { slug: 'invoicing-for-freelancers', title: 'Invoices for Freelancers: How to Pick an Invoicing Service' },
  ],
  'paymo': [
    { slug: 'invoicing-for-freelancers', title: 'Invoices for Freelancers: How to Pick an Invoicing Service' },
  ],
  'fakturownia': [
    { slug: 'invoicing-for-freelancers', title: 'Invoices for Freelancers: How to Pick an Invoicing Service' },
  ],
  'freshbooks': [
    { slug: 'invoicing-for-freelancers', title: 'Invoices for Freelancers: How to Pick an Invoicing Service' },
  ],

  // Взаиморасчёты
  'splitwise': [
    { slug: 'expense-splitting-with-friends', title: 'How to Choose an App for Splitting Expenses with Friends and on a Trip' },
  ],
  'tricount': [
    { slug: 'expense-splitting-with-friends', title: 'How to Choose an App for Splitting Expenses with Friends and on a Trip' },
  ],
  'bunq': [
    { slug: 'expense-splitting-with-friends', title: 'How to Choose an App for Splitting Expenses with Friends and on a Trip' },
  ],

  // Криптопортфель и налоги
  'coinstats': [
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
  ],
  'delta': [
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
  ],
  'zerion': [
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
  ],
  'ledger-live-2': [
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
  ],
  'rotki': [
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
    { slug: 'e2e-encryption-in-finance-apps', title: 'End-to-End Encryption in Finance Apps and Account Recovery' },
  ],
  'recap': [
    { slug: 'crypto-taxes-how-to-calculate', title: 'Crypto Taxes: How Gains Are Calculated and How Tax Services Help' },
    { slug: 'e2e-encryption-in-finance-apps', title: 'End-to-End Encryption in Finance Apps and Account Recovery' },
  ],
  'koinly': [
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
  ],
  'coinpanda': [
    { slug: 'crypto-taxes-how-to-calculate', title: 'Crypto Taxes: How Gains Are Calculated and How Tax Services Help' },
  ],
  'blockpit': [
    { slug: 'crypto-taxes-how-to-calculate', title: 'Crypto Taxes: How Gains Are Calculated and How Tax Services Help' },
    { slug: 'crypto-portfolio-tracking', title: 'How to Track a Crypto Portfolio Across Wallets and Exchanges' },
  ],
  'waltio': [
    { slug: 'crypto-taxes-how-to-calculate', title: 'Crypto Taxes: How Gains Are Calculated and How Tax Services Help' },
  ],

  // Мультивалютность
  'wise': [
    { slug: 'multi-currency-for-relocants', title: 'How to Track Spending Across Currencies After Moving Abroad' },
  ],
  'coinkeeper-2': [
    { slug: 'multi-currency-for-relocants', title: 'How to Track Spending Across Currencies After Moving Abroad' },
  ],
  'money-manager-ex': [
    { slug: 'multi-currency-for-relocants', title: 'How to Track Spending Across Currencies After Moving Abroad' },
  ],
};

// Follow-up questions for each worked example. Avoid repeating its inline links.
export const RELATED_READING: Record<string, { rankings: string[]; guides: string[] }> = {
  'accountant-for-small-business': {
    rankings: ['top-offline-business-accounting', 'top-open-core-business-accounting'],
    guides: ['freelancer-finance-tracking', 'invoicing-for-freelancers'],
  },
  'best-apps-without-bank-sync': {
    rankings: ['top-free-offline-finance-trackers', 'top-offline-budget-trackers-freemium'],
    guides: ['expense-tracker-how-to-choose', 'e2e-encryption-in-finance-apps'],
  },
  'crypto-portfolio-tracking': {
    rankings: ['top-crypto-tax-services'],
    guides: ['multi-currency-for-relocants', 'local-vs-cloud-finance-storage'],
  },
  'crypto-taxes-how-to-calculate': {
    rankings: ['top-best-tax-filing-apps'],
    guides: ['crypto-portfolio-tracking'],
  },
  'e2e-encryption-in-finance-apps': {
    rankings: [],
    guides: ['best-apps-without-bank-sync', 'expense-tracker-how-to-choose'],
  },
  'envelope-budgeting-in-an-app': {
    rankings: ['top-best-budgeting-apps', 'top-free-budgeting-with-goals'],
    guides: ['expense-tracker-how-to-choose', 'expense-splitting-with-friends'],
  },
  'expense-splitting-with-friends': {
    rankings: ['top-best-multiuser-finance-apps', 'top-best-payment-apps'],
    guides: ['multi-currency-for-relocants', 'expense-tracker-how-to-choose'],
  },
  'expense-tracker-how-to-choose': {
    rankings: ['top-best-mobile-finance-apps', 'top-free-offline-finance-trackers'],
    guides: ['multi-currency-for-relocants', 'expense-splitting-with-friends'],
  },
  'freelancer-finance-tracking': {
    rankings: ['top-best-finance-apps-for-freelancers', 'top-freelance-invoicing-time-tracking'],
    guides: ['accountant-for-small-business', 'expense-tracker-how-to-choose'],
  },
  'invoicing-for-freelancers': {
    rankings: ['top-best-finance-apps-for-freelancers'],
    guides: ['freelancer-finance-tracking', 'accountant-for-small-business'],
  },
  'local-vs-cloud-finance-storage': {
    rankings: ['top-free-offline-finance-trackers'],
    guides: ['expense-tracker-how-to-choose', 'accountant-for-small-business'],
  },
  'multi-currency-for-relocants': {
    rankings: ['top-offline-budget-trackers-freemium', 'top-best-payment-apps'],
    guides: ['expense-tracker-how-to-choose', 'freelancer-finance-tracking'],
  },
};
