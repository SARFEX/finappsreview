/**
 * Translations list page - Shows all available languages for translation
 */
import { renderFooter } from '../components/footer.js';

export default class TranslationsPage {
    constructor(container, params, router) {
        this.container = container;
        this.router = router;
        this.languages = [];
        this.filteredLanguages = [];
    }

    async render() {
        this.container.innerHTML = `
            <div class="px-6 pt-16 lg:px-8">
                <div class="mx-auto max-w-2xl text-center lg:max-w-5xl">
                    <h1 class="text-base font-semibold leading-7 text-indigo-600">
                        Translations
                    </h1>
                    <p class="mt-2 text-4xl font-bold tracking-tight text-gray-900 sm:text-5xl">
                        Help translate Manager.io
                    </p>
                </div>
                <p class="mx-auto mt-6 max-w-2xl text-center text-lg leading-8 text-gray-600">
                    Contribute translations to make Manager.io accessible in your language.
                </p>
            </div>

            <div class="mx-auto w-full max-w-[88rem] px-6 lg:px-8 pt-16" id="languages-container">
                <div class="text-center p-10">
                    <i class="fa fa-circle-notch fa-spin fa-3x text-neutral-200"></i>
                </div>
            </div>

            ${renderFooter(this.router)}
        `;

        await this.loadLanguages();
    }

    async loadLanguages() {
        const container = document.getElementById('languages-container');

        try {
            const response = await fetch('/api/languages');
            if (!response.ok) throw new Error(`API error: ${response.status}`);
            const data = await response.json();

            if (!data.languages || data.languages.length === 0) {
                container.innerHTML = '<p class="text-center text-neutral-500">No languages found.</p>';
                return;
            }

            // Filter out English since it's the source language
            this.languages = data.languages.filter(lang => lang.code !== 'en');
            this.filteredLanguages = [...this.languages];

            this.renderLanguagesContainer(container);
            this.setupSearch();
        } catch (error) {
            console.error('Error loading languages:', error);
            container.innerHTML = '<p class="text-center text-neutral-500">Failed to load languages. Please try again later.</p>';
        }
    }

    renderLanguagesContainer(container) {
        container.innerHTML = `
            <!-- Search -->
            <div class="mb-6 max-w-md mx-auto">
                <div class="relative">
                    <input type="text" id="search-input" placeholder="Search languages..."
                        class="block w-full rounded-lg border border-gray-300 py-3 pl-10 pr-4 text-gray-900 placeholder:text-gray-400 focus:ring-2 focus:ring-indigo-600 focus:border-indigo-600">
                    <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                        <i class="fas fa-search text-gray-400"></i>
                    </div>
                </div>
            </div>

            <div id="languages-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                ${this.filteredLanguages.map(lang => this.renderLanguageCard(lang)).join('')}
            </div>

            <div id="no-results" class="hidden text-center py-8 text-gray-500">
                No languages match your search.
            </div>
        `;
    }

    setupSearch() {
        const searchInput = document.getElementById('search-input');
        searchInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase().trim();
            if (!query) {
                this.filteredLanguages = [...this.languages];
            } else {
                this.filteredLanguages = this.languages.filter(lang =>
                    lang.code.toLowerCase().includes(query) ||
                    lang.englishName.toLowerCase().includes(query) ||
                    lang.nativeName.toLowerCase().includes(query)
                );
            }
            this.renderLanguagesGrid();
        });
    }

    renderLanguagesGrid() {
        const grid = document.getElementById('languages-grid');
        const noResults = document.getElementById('no-results');

        if (this.filteredLanguages.length === 0) {
            grid.innerHTML = '';
            noResults.classList.remove('hidden');
        } else {
            noResults.classList.add('hidden');
            grid.innerHTML = this.filteredLanguages.map(lang => this.renderLanguageCard(lang)).join('');
        }
    }

    renderLanguageCard(language) {
        const directionBadge = language.direction === 'rtl'
            ? '<span class="inline-flex items-center rounded-md bg-amber-50 px-2 py-1 text-xs font-medium text-amber-700 ring-1 ring-inset ring-amber-600/20">RTL</span>'
            : '';

        return `
            <a href="/translate/${this.escapeHtml(language.code)}" class="block p-6 bg-white border border-gray-200 rounded-lg shadow-sm hover:shadow-md hover:border-indigo-300 transition-all">
                <div class="flex items-start justify-between">
                    <div>
                        <h3 class="text-lg font-semibold text-gray-900">${this.escapeHtml(language.nativeName)}</h3>
                        <p class="text-sm text-gray-500 mt-1">${this.escapeHtml(language.englishName)}</p>
                    </div>
                    <div class="flex flex-col items-end gap-2">
                        <span class="inline-flex items-center rounded-md bg-gray-50 px-2 py-1 text-xs font-medium text-gray-600 ring-1 ring-inset ring-gray-500/10">${this.escapeHtml(language.code)}</span>
                        ${directionBadge}
                    </div>
                </div>
                <div class="mt-4 flex items-center text-indigo-600 text-sm">
                    <span>View translations</span>
                    <i class="fas fa-arrow-right ml-2"></i>
                </div>
            </a>
        `;
    }

    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}
