/**
 * Footer component
 */

export function renderFooter(router) {
    const footerSections = [
        {
            title: 'Products',
            links: [
                { icon: 'fa-desktop', label: 'Desktop Edition', url: '/' },
                { icon: 'fa-cloud', label: 'Cloud Edition', url: 'https://www.manager.cloud' },
                { icon: 'fa-server', label: 'Server Edition', url: 'server-edition' },
                { icon: 'fa-puzzle-piece', label: 'Extensions', url: 'extensions' }
            ]
        },
        {
            title: 'Support',
            links: [
                { icon: 'fa-book', label: 'Guides', url: 'guides' },
                { icon: 'fa-users', label: 'Forum', url: 'https://forum.manager.io', external: true }
            ]
        },
        {
            title: 'Partners',
            links: [
                { icon: 'fa-globe', label: 'Accountants', url: 'accountants' },
                { icon: 'fa-globe', label: 'Advisors', url: 'advisors' }
            ]
        },
        {
            title: 'Get Involved',
            links: [
                { icon: 'fa-language', label: 'Translate', url: 'translate' },
                { icon: 'fa-code', label: 'Extend', url: 'extend' }
            ]
        }
    ];

    return `
        <div class="bg-gray-50 border-t border-gray-200 mt-16">
            <div class="py-12 px-6 lg:px-8">
                <div class="w-full max-w-7xl mx-auto">
                    <div class="grid grid-cols-2 gap-8 sm:grid-cols-2 md:grid-cols-4">
                        ${footerSections.map(section => `
                            <div>
                                <div class="font-semibold pb-3 text-base sm:text-lg text-neutral-600">
                                    ${section.title}
                                </div>
                                ${section.links.map(link => {
                                    const href = link.url.startsWith('http') ? link.url : (link.url === '/' ? '/' : `/${link.url}`);
                                    const target = link.external ? 'target="_blank"' : '';
                                    return `
                                        <a href="${href}" ${target} class="block py-1.5 text-sm sm:text-base text-neutral-500 hover:text-neutral-800 flex gap-1.5 items-center">
                                            ${link.label}
                                            ${link.external ? '<i class="fas fa-external-link-square opacity-50 text-xs"></i>' : ''}
                                        </a>
                                    `;
                                }).join('')}
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
        </div>
    `;
}

export default { renderFooter };
