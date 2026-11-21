/**
 * Guides page
 */
import { renderFooter } from '../components/footer.js';
import { loadBanner } from '../components/banner.js';

export default class GuidesPage {
    constructor(container, params, router) {
        this.container = container;
        this.router = router;
        this.params = params;
    }

    async render() {
        const slug = this.params.slug || 'default';

        this.container.innerHTML = `
            <!-- Mobile menu toggle -->
            <div class="lg:hidden px-4 py-4">
                <button type="button" class="rounded-md bg-indigo-600 px-3 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500" onclick="document.getElementById('mobile-sidebar').classList.toggle('hidden')">
                    <i class="fas fa-bars mr-2"></i>
                    Guides Menu
                </button>
            </div>

            <div class="mx-auto flex w-full max-w-[88rem] justify-center px-4 sm:px-6 lg:px-8 py-8">
                ${this.renderSidebar()}
                ${this.renderArticle()}
                ${this.renderToc()}
            </div>

            ${renderFooter(this.router)}
        `;

        // Load guide content
        await this.loadGuide(slug);

        // Load banner
        const bannerContainer = document.getElementById('guide-banner');
        if (bannerContainer) {
            await loadBanner(bannerContainer, '/guides');
        }
    }

    renderSidebar() {
        const sidebar = [
            {
                open: false,
                title: 'Getting Started',
                items: [
                    { label: 'Businesses', slug: 'businesses' },
                    { label: 'Users', slug: 'users' }
                ]
            },
            {
                open: true,
                title: 'Business',
                items: [
                    { label: 'Summary', slug: 'summary-view' },
                    { label: 'Bank and Cash Accounts', slug: 'bank-and-cash-accounts' },
                    { label: 'Receipts', slug: 'receipts' },
                    { label: 'Payments', slug: 'payments' },
                    { label: 'Inter Account Transfers', slug: 'inter-account-transfers' },
                    { label: 'Bank Reconciliations', slug: 'bank-reconciliations' },
                    { label: 'Expense Claims', slug: 'expense-claims' },
                    { label: 'Customers', slug: 'customers' },
                    { label: 'Sales Quotes', slug: 'sales-quotes' },
                    { label: 'Sales Orders', slug: 'sales-orders' },
                    { label: 'Sales Invoices', slug: 'sales-invoices' },
                    { label: 'Credit Notes', slug: 'credit-notes' },
                    { label: 'Late Payment Fees', slug: 'late-payment-fees' },
                    { label: 'Billable Time', slug: 'billable-time' },
                    { label: 'Withholding Tax Receipts', slug: 'withholding-tax-receipts' },
                    { label: 'Delivery Notes', slug: 'delivery-notes' },
                    { label: 'Suppliers', slug: 'suppliers' },
                    { label: 'Purchase Quotes', slug: 'purchase-quotes' },
                    { label: 'Purchase Orders', slug: 'purchase-orders' },
                    { label: 'Purchase Invoices', slug: 'purchase-invoices' },
                    { label: 'Debit Notes', slug: 'debit-notes' },
                    { label: 'Goods Receipts', slug: 'goods-receipts' },
                    { label: 'Projects', slug: 'projects' },
                    { label: 'Inventory Items', slug: 'inventory-items' },
                    { label: 'Inventory Transfers', slug: 'inventory-transfers' },
                    { label: 'Inventory Write-offs', slug: 'inventory-write-offs' },
                    { label: 'Production Orders', slug: 'production-orders' },
                    { label: 'Employees', slug: 'employees' },
                    { label: 'Payslips', slug: 'payslips' },
                    { label: 'Investments', slug: 'investments' },
                    { label: 'Fixed Assets', slug: 'fixed-assets' },
                    { label: 'Depreciation Entries', slug: 'depreciation-entries' },
                    { label: 'Intangible Assets', slug: 'intangible-assets' },
                    { label: 'Amortization Entries', slug: 'amortization-entries' },
                    { label: 'Capital Accounts', slug: 'capital-accounts' },
                    { label: 'Special Accounts', slug: 'special-accounts' },
                    { label: 'Folders', slug: 'folders' },
                    { label: 'Journal Entries', slug: 'journal-entries' },
                    { label: 'Reports', slug: 'reports' },
                    { label: 'Settings', slug: 'settings' }
                ]
            },
            {
                open: false,
                title: 'Settings',
                items: [
                    { label: 'Access Tokens', slug: 'access-tokens' },
                    { label: 'Bank Rules', slug: 'bank-rules' },
                    { label: 'Billable Expenses', slug: 'billable-expenses-form' },
                    { label: 'Business Details', slug: 'business-details-form' },
                    { label: 'Capital Subaccounts', slug: 'capital-subaccounts' },
                    { label: 'Cash Flow Statement Groups', slug: 'cash-flow-statement-groups' },
                    { label: 'Chart of Accounts', slug: 'chart-of-accounts' },
                    { label: 'Control Accounts', slug: 'control-accounts' },
                    { label: 'Currencies', slug: 'currencies' },
                    { label: 'Custom Fields', slug: 'custom-fields' },
                    { label: 'Date and Number Format', slug: 'date-and-number-format-form' },
                    { label: 'Divisions', slug: 'divisions' },
                    { label: 'Email Settings', slug: 'email-settings' },
                    { label: 'Expense Claim Payers', slug: 'expense-claim-payers' },
                    { label: 'Extensions', slug: 'extensions' },
                    { label: 'Footers', slug: 'footers' },
                    { label: 'Forecasts', slug: 'forecasts' },
                    { label: 'Inventory Kits', slug: 'inventory-kits' },
                    { label: 'Inventory Locations', slug: 'inventory-locations' },
                    { label: 'Inventory Unit Costs', slug: 'inventory-unit-costs' },
                    { label: 'Investment Market Prices', slug: 'investment-market-prices' },
                    { label: 'Lock Date', slug: 'lock-date-form' },
                    { label: 'Non-inventory Items', slug: 'non-inventory-items' },
                    { label: 'Obsolete Features', slug: 'obsolete-features' },
                    { label: 'Payslip Items', slug: 'payslip-items' },
                    { label: 'Recurring Transactions', slug: 'recurring-transactions' },
                    { label: 'Tax Codes', slug: 'tax-codes' },
                    { label: 'Themes', slug: 'themes' },
                    { label: 'Starting Balances', slug: 'starting-balances' },
                    { label: 'User Permissions', slug: 'user-permissions' },
                    { label: 'Withholding Tax', slug: 'withholding-tax-form' }
                ]
            },
            {
                open: false,
                title: 'Tips & Tricks',
                items: [
                    { label: 'Advanced Queries', slug: 'advanced-queries' },
                    { label: 'Batch Operations', slug: 'batch-operations' },
                    { label: 'Edit Columns', slug: 'edit-columns' },
                    { label: 'Form Defaults', slug: 'form-defaults' },
                    { label: 'Copy to clipboard', slug: 'copy-to-clipboard' }
                ]
            }
        ];

        const sidebarHtml = sidebar.map(section => `
            <details class="group" ${section.open ? 'open' : ''}>
                <summary class="flex items-center justify-between cursor-pointer py-2 font-display font-medium text-slate-900 dark:text-white hover:text-slate-700">
                    <span>${section.title}</span>
                    <i class="fas fa-chevron-right text-xs transition-transform group-open:rotate-90"></i>
                </summary>
                <ul class="mt-2 space-y-2 border-l-2 border-slate-100 dark:border-slate-800 lg:mt-4 lg:space-y-4 lg:border-slate-200">
                    ${section.items.map(item => `
                        <li class="relative">
                            <a href="/guides/${item.slug}" class="block w-full pl-3.5 before:pointer-events-none before:absolute before:-left-1 before:top-1/2 before:h-1.5 before:w-1.5 before:-translate-y-1/2 before:rounded-full text-slate-500 before:hidden before:bg-slate-300 hover:text-slate-600 hover:before:block dark:text-slate-400 dark:before:bg-slate-700 dark:hover:text-slate-300">
                                ${item.label}
                            </a>
                        </li>
                    `).join('')}
                </ul>
            </details>
        `).join('');

        return `
            <!-- Desktop sidebar -->
            <div class="hidden lg:block flex-none">
                <div id="sidebar" class="w-64 py-8 pl-0.5 pr-8 xl:w-72 xl:pr-16">
                    <div id="sidebar-content" class="">
                        <div class="text-base lg:text-sm">
                            <ul class="space-y-9">
                                ${sidebarHtml}
                            </ul>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Mobile sidebar -->
            <div id="mobile-sidebar" class="hidden lg:hidden fixed inset-0 z-40">
                <button type="button" class="fixed inset-0 bg-black bg-opacity-50" onclick="document.getElementById('mobile-sidebar').classList.add('hidden')">
                    <span class="sr-only">Close menu</span>
                </button>
                <div class="relative flex w-full max-w-xs flex-col bg-white dark:bg-slate-900 h-full overflow-y-auto">
                    <div class="flex items-center justify-between px-4 py-4 border-b">
                        <h2 class="text-lg font-semibold">Guides</h2>
                        <button type="button" class="text-gray-500 hover:text-gray-700" onclick="document.getElementById('mobile-sidebar').classList.add('hidden')">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                    <div class="px-4 py-4">
                        <div class="text-base lg:text-sm">
                            <ul class="space-y-9">
                                ${sidebarHtml}
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    renderArticle() {
        return `
            <div class="min-w-0 max-w-2xl flex-auto px-4 lg:max-w-none lg:pl-8 lg:pr-0 xl:px-16">
                <div class="flex flex-col gap-6">
                    <div id="guide-banner"></div>
                    <div id="guide-content" class="prose prose-slate max-w-none prose-h1:font-display prose-h1:text-3xl prose-h1:tracking-tight prose-h1:text-slate-900 prose-headings:scroll-mt-28 prose-headings:font-display prose-headings:font-normal lg:prose-headings:scroll-mt-[8.5rem] prose-a:no-underline prose-a:text-sky-600 hover:prose-a:text-sky-700 hover:prose-a:underline hover:prose-a:underline-offset-4 prose-pre:bg-white prose-pre:border-2 prose-pre:border-stone-200 prose-pre:border-dashed prose-code:text-black prose-code:before:content-none prose-code:after:content-none prose-code:whitespace-nowrap dark:prose-invert dark:text-slate-400 dark:prose-lead:text-slate-400 dark:prose-pre:bg-slate-800/60 dark:prose-pre:shadow-none dark:prose-pre:ring-1 dark:prose-pre:ring-slate-300/10 dark:prose-hr:border-slate-800 dark:[--tw-prose-background:theme(colors.slate.900)]">
                        <div class="text-center p-10">
                            <i class="fa fa-circle-notch fa-spin fa-3x text-neutral-200"></i>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    renderToc() {
        return `
            <div class="hidden xl:block xl:flex-none xl:py-8 xl:pr-6">
                <div id="toc-container" class="w-56 mb-8"></div>

                <div class="w-56 mb-8 border p-4 rounded bg-neutral-50 text-sm text-slate-700">
                    <div class="grow">
                        <div>These guides are work in progress. You can visit our previous guides.</div>
                        <div class="mt-4">
                            <a href="https://www2.manager.io/guides" class="text-sm text-blue-600 border-b border-blue-600">www2.manager.io/guides</a>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    async loadGuide(slug) {
        const contentContainer = document.getElementById('guide-content');
        const tocContainer = document.getElementById('toc-container');

        try {
            const response = await fetch(`/api/guides/${slug}`);
            if (!response.ok) throw new Error(`API error: ${response.status}`);
            const guide = await response.json();

            if (!guide || !guide.content) {
                contentContainer.innerHTML = '<p class="text-neutral-500">Guide not found</p>';
                return;
            }

            // Parse and process HTML
            const parser = new DOMParser();
            const doc = parser.parseFromString(guide.content, 'text/html');

            // Add IDs to h2 elements and build TOC
            const tocItems = [];
            let index = 0;
            doc.querySelectorAll('h2').forEach(h2 => {
                index++;
                h2.id = index.toString();
                tocItems.push({
                    id: index,
                    text: h2.textContent
                });
            });

            // Add classes to details and summary elements
            doc.querySelectorAll('details').forEach(details => {
                details.classList.add('my-2', 'border', 'shadow-sm');
                const div = details.querySelector('div');
                if (div) {
                    div.classList.add('border-t', 'px-4');
                }
            });

            doc.querySelectorAll('summary').forEach(summary => {
                summary.classList.add('py-1', 'px-2', 'cursor-pointer', 'hover:bg-neutral-50', 'font-semibold');
            });

            contentContainer.innerHTML = doc.body.innerHTML;

            // Render TOC
            if (tocItems.length > 0) {
                tocContainer.innerHTML = `
                    <h2 class="font-display text-sm font-medium text-slate-900 dark:text-white">
                        On this page
                    </h2>
                    <div class="mt-4 text-sm prose prose-slate prose-a:block prose-a:py-1 prose-a:no-underline prose-a:text-sky-600 hover:prose-a:text-sky-700 hover:prose-a:underline hover:prose-a:underline-offset-4">
                        ${tocItems.map(item => `
                            <a href="#${item.id}" class="text-sky-600 hover:text-sky-800">${item.text}</a>
                        `).join('')}
                    </div>
                `;
            }
        } catch (error) {
            console.error('Error loading guide:', error);
            contentContainer.innerHTML = '<p class="text-neutral-500">Failed to load guide. Please try again later.</p>';
        }
    }
}
