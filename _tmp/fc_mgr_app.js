/**
 * Main application entry point
 * Bootstraps the SPA and handles routing
 */
import { router } from './router.js';
import { renderBreadcrumb } from './components/breadcrumb.js';

// Current page instance
let currentPageInstance = null;

// Navigation handler
router.onNavigate = async (module, params, route) => {
    // Update document title
    document.title = 'Manager.io';

    // Get containers
    const breadcrumbContainer = document.getElementById('breadcrumb');
    const contentContainer = document.getElementById('content');

    // Render breadcrumb
    if (breadcrumbContainer) {
        breadcrumbContainer.innerHTML = renderBreadcrumb(router, route, params);
    }

    // Cleanup previous page
    if (currentPageInstance && typeof currentPageInstance.destroy === 'function') {
        currentPageInstance.destroy();
    }

    // Show loading state
    contentContainer.innerHTML = `
        <div class="flex items-center justify-center min-h-[50vh]">
            <i class="fa fa-circle-notch fa-spin fa-3x text-neutral-200"></i>
        </div>
    `;

    // Get the page class from module
    const PageClass = module.default;

    // Create new page instance
    try {
        currentPageInstance = new PageClass(contentContainer, params, router);
        if (typeof currentPageInstance.render === 'function') {
            await currentPageInstance.render();
        }
    } catch (e) {
        console.error('Error rendering page:', e);
        contentContainer.innerHTML = `
            <div class="text-center py-16">
                <h1 class="text-2xl font-bold text-red-600">Error loading page</h1>
                <p class="mt-4 text-gray-600">${e.message}</p>
            </div>
        `;
    }

    // Scroll to top
    window.scrollTo(0, 0);
};

// Initialize app
async function init() {
    // Start routing
    router.start();
}

// Start the app
init().catch(console.error);
