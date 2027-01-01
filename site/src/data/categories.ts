// Dictionaries: English labels for categories and features (keys = values from schema/criteria.json)
export const CATEGORY_LABELS: Record<string, string> = {
  'personal-finance': 'Personal finance',
  'budgeting': 'Budgeting & planning',
  'business-accounting': 'Business accounting',
  'corporate-finance': 'Corporate finance',
  'investments': 'Investments',
  'trading': 'Trading',
  'crypto': 'Crypto',
  'taxes': 'Taxes',
  'payments': 'Payments & transfers',
  'invoicing': 'Invoicing',
  'expense-management': 'Expense management',
  'financial-planning': 'Financial planning',
  'unknown': 'Other finance apps',
};

export const FEATURE_LABELS: Record<string, string> = {
  budgeting: 'Budgeting',
  expenseTracking: 'Expense tracking',
  incomeTracking: 'Income tracking',
  manualTransactions: 'Manual entry',
  receiptScanning: 'Receipt scanning',
  billReminders: 'Bill reminders',
  subscriptionTracking: 'Subscription tracking',
  goals: 'Goals',
  netWorth: 'Net worth tracking',
  debtPayoffPlan: 'Debt payoff plans',
  creditScore: 'Credit score',
  investmentTracking: 'Investment tracking',
  portfolioAnalytics: 'Portfolio analytics',
  cryptoSupport: 'Crypto support',
  retirementPlanning: 'Retirement planning',
  taxEstimates: 'Tax estimates',
  taxFiling: 'Tax filing',
  invoicing: 'Invoicing',
  clientPayments: 'Client payments',
  payroll: 'Payroll',
  multiCurrency: 'Multi-currency',
  reportsAndCharts: 'Reports & charts',
  cashflowProjection: 'Cashflow projection',
  aiAssistant: 'AI assistant',
  offlineMode: 'Offline mode',
  gamification: 'Gamification',
  sharedAccess: 'Shared access',
  autoCategorization: 'Auto-categorization',
  bankReconciliation: 'Bank reconciliation',
  financialStatements: 'Financial statements',
  expenseReports: 'Expense reports',
  timeTracking: 'Time tracking',
  mileageTracking: 'Mileage tracking',
  spendManagement: 'Spend management',
  p2pTransfers: 'P2P transfers',
  stakingDeFi: 'Staking & DeFi',
};

export const PLATFORM_LABELS: Record<string, string> = {
  windows: 'Windows',
  macos: 'macOS',
  linux: 'Linux',
  web: 'Web',
  android: 'Android',
  ios: 'iOS',
  ipados: 'iPadOS',
};

export const STATUS_LABELS: Record<string, string> = {
  active: 'Active',
  beta: 'Beta',
  discontinued: 'Discontinued',
  unknown: 'Unknown',
};

// Pricing models (values of the pricingModel field in database/apps.json)
export const PRICING_MODEL_LABELS: Record<string, string> = {
  free: 'Free',
  'free-trial': 'Free trial',
  freemium: 'Freemium',
  subscription: 'Subscription',
  onetime: 'One-time purchase',
  'open-core': 'Open-core',
  unknown: 'Unknown',
};
