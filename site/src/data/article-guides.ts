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
