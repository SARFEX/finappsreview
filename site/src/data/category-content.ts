// Pick a few frequent tasks for each category. The shortcuts and result counts
// use the same feature keys as the full filter and the individual app profiles.
export const categoryContent: Record<string, {
  title: string;
  description: string;
  advice: string;
  tasks: [string, string][];
}> = {
  payments: {
    title: 'Payment apps and money transfers',
    description: 'Compare payment apps for sending money to friends, collecting client payments and handling multiple currencies. Filter by country and platform.',
    advice: 'Sending money abroad? Compare how much the recipient gets for the same amount, including the exchange rate and payout fee. For client payments, check how long a refund or bank payout takes.',
    tasks: [['p2pTransfers', 'Pay friends'], ['clientPayments', 'Client payments'], ['multiCurrency', 'Multi-currency']],
  },
  'business-accounting': {
    title: 'Business accounting software',
    description: 'Find accounting software for payroll, invoicing, bank reconciliation and financial statements. Compare pricing models and supported devices.',
    advice: 'Start with a month-end task. Can you match a bank deposit to several invoices and account for the processing fee? If you run payroll, check which local filings the plan covers.',
    tasks: [['invoicing', 'Invoice customers'], ['payroll', 'Run payroll'], ['financialStatements', 'Prepare statements']],
  },
  'personal-finance': {
    title: 'Personal finance apps',
    description: 'Compare personal finance apps for everyday spending, recurring bills and savings goals. Find options with manual entry or shared access.',
    advice: 'Enter a credit card purchase and the payment that settles it. Does your spending report count the purchase once? For a household budget, check who can see and edit each account.',
    tasks: [['manualTransactions', 'Enter transactions'], ['billReminders', 'Remember bills'], ['sharedAccess', 'Share access']],
  },
  investments: {
    title: 'Investment and portfolio tracking apps',
    description: 'Explore investment apps for tracking holdings, analyzing portfolios and planning for retirement. Narrow the list by platform, market and pricing.',
    advice: 'If you use more than one broker, check how transfers between accounts affect your returns. Compare a statement with the app’s figures after a dividend, a fee and a deposit.',
    tasks: [['investmentTracking', 'Track holdings'], ['portfolioAnalytics', 'Analyze a portfolio'], ['retirementPlanning', 'Plan for retirement']],
  },
  invoicing: {
    title: 'Invoicing software and billing apps',
    description: 'Compare invoicing apps for tracking billable hours, accepting client payments and billing in different currencies. Check pricing and platforms.',
    advice: 'Follow an invoice through a partial payment and a refund. Check whether the balance, tax and next reminder update correctly. If clients pay by card, include processing fees in your estimate.',
    tasks: [['timeTracking', 'Track billable hours'], ['clientPayments', 'Accept payments'], ['multiCurrency', 'Bill in several currencies']],
  },
  crypto: {
    title: 'Crypto wallets and portfolio trackers',
    description: 'Browse crypto apps by portfolio tools, staking and offline access. Compare supported platforms and find open-source options.',
    advice: 'A portfolio tracker can show a balance without letting you move the funds. For a wallet, check who holds the keys, which networks it supports and how you would recover access after losing a phone.',
    tasks: [['portfolioAnalytics', 'Analyze holdings'], ['stakingDeFi', 'Explore staking and DeFi'], ['offlineMode', 'Work offline']],
  },
  'corporate-finance': {
    title: 'Corporate finance and cash flow planning software',
    description: 'Compare corporate finance software for cash flow forecasts, budgets and multi-currency reporting. Filter tools by pricing model and platform.',
    advice: 'Move a large customer payment back a month in a copy of the forecast. Check which cash balances change and whether colleagues can compare the revised plan with the original.',
    tasks: [['cashflowProjection', 'Forecast cash flow'], ['budgeting', 'Build budgets'], ['multiCurrency', 'Work across currencies']],
  },
  taxes: {
    title: 'Tax filing and tax estimation software',
    description: 'Find tax software for preparing returns, estimating taxes and tracking crypto transactions. Compare apps by region, platform and pricing.',
    advice: 'Check the filing year, jurisdiction and forms before importing records. A tax estimate or a capital gains report may still leave you with a separate filing fee or a return to submit elsewhere.',
    tasks: [['taxFiling', 'File a return'], ['taxEstimates', 'Estimate taxes'], ['cryptoSupport', 'Handle crypto records']],
  },
  trading: {
    title: 'Trading apps and market analysis software',
    description: 'Compare trading platforms and analysis tools by charting, portfolio features and currency support. Find options for desktop, web and mobile.',
    advice: 'Decide whether you need to place orders or just study charts. For a live trading account, verify the broker’s local authorization, the cost of real-time quotes and the fees on a typical order.',
    tasks: [['reportsAndCharts', 'View reports and charts'], ['portfolioAnalytics', 'Analyze positions'], ['cryptoSupport', 'Explore crypto tools']],
  },
  budgeting: {
    title: 'Budgeting and spending planner apps',
    description: 'Compare budgeting apps for manual entry, shared budgets and savings goals. Browse free and paid options on mobile, desktop and the web.',
    advice: 'Plan for an annual bill and an unusually low paycheck in the same month. See whether you can carry savings forward and adjust one spending limit without rebuilding the budget.',
    tasks: [['manualTransactions', 'Enter spending'], ['goals', 'Set savings goals'], ['sharedAccess', 'Plan together']],
  },
  'expense-management': {
    title: 'Expense management and receipt scanner apps',
    description: 'Compare expense management tools for scanning receipts, submitting reports and controlling company spending. Filter by platform and pricing.',
    advice: 'Try a receipt with tax and a tip. Match it to a card charge and check what the approver sees. For travel, look for the original currency and the exchange rate in the exported report.',
    tasks: [['receiptScanning', 'Scan receipts'], ['expenseReports', 'File expense reports'], ['spendManagement', 'Manage team spending']],
  },
  unknown: {
    title: 'Other finance apps for payroll, mortgages and loans',
    description: 'Browse payroll services, HR software, mortgage brokers and personal loan apps. Search by name or narrow the list by country and feature.',
    advice: 'For a mortgage or personal loan, check whether you are dealing with a broker or the lender and compare the total repayable amount. For payroll services, check where the provider handles local filings.',
    tasks: [['timeTracking', 'Track hours'], ['incomeTracking', 'Track income'], ['taxFiling', 'File taxes']],
  },
};
