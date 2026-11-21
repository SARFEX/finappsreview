/**
 * Client-side router using History API
 * Convention-based routing: URL path maps to file path under ./pages/
 */
class Router {
    constructor() {
        this.currentPage = null;
        this.currentParams = {};
        this.onNavigate = null;

        // Dynamic routes with parameters (pattern -> file path)
        // Note: More specific routes should come before generic ones
        this.dynamicRoutes = [
            { pattern: 'guides/:slug', file: 'guides' },
            { pattern: 'cloud-edition/free-trial/:advisor', file: 'cloud-edition/free-trial' },
            { pattern: 'translate/:language', file: 'translations/detail' },
            { pattern: 'admin/customers-by-country/:country', file: 'admin/customers-by-country-detail' },
            { pattern: 'internal/customer/:customerId', file: 'internal/customer' },
            { pattern: 'extend/openapi/:name', file: 'extend/openapi-detail' }
        ];

    }

    /**
     * Match URL against dynamic routes
     * @param {string} path - URL path without leading slash
     * @returns {Object} - { file, params } or { file: null, params: {} }
     */
    matchDynamicRoute(path) {
        const pathParts = path.split('/');

        for (const route of this.dynamicRoutes) {
            const routeParts = route.pattern.split('/');

            if (routeParts.length !== pathParts.length) continue;

            let match = true;
            const params = {};

            for (let i = 0; i < routeParts.length; i++) {
                if (routeParts[i].startsWith(':')) {
                    params[routeParts[i].substring(1)] = pathParts[i];
                } else if (routeParts[i] !== pathParts[i]) {
                    match = false;
                    break;
                }
            }

            if (match) {
                return { file: route.file, params };
            }
        }

        return { file: null, params: {} };
    }

    /**
     * Load a page module based on URL path
     * @param {string} pathname - URL pathname
     * @returns {Object} - { module, params, route }
     */
    async loadPage(pathname) {
        // Normalize path: remove leading/trailing slashes
        const path = pathname.replace(/^\/|\/$/g, '');

        let importPath = path;

        // Home page special case: empty path loads home.js
        if (importPath === '') {
            importPath = 'home';
        }

        // Check dynamic routes
        const { file: dynamicFile, params } = this.matchDynamicRoute(importPath);
        if (dynamicFile) {
            importPath = dynamicFile;
        }

        try {
            const module = await import(`./pages/${importPath}.js`);
            // Return original path for breadcrumb compatibility ('' for home)
            return { module, params, route: path };
        } catch (e) {
            // File not found - load 404 page
            const module = await import('./pages/fallback.js');
            return { module, params: {}, route: path };
        }
    }

    /**
     * Navigate to a new URL
     * @param {string} path - The path to navigate to
     * @param {boolean} replace - Whether to replace the current history entry
     */
    navigate(path, replace = false) {
        if (replace) {
            window.location.replace(path);
        } else {
            window.location.href = path;
        }
    }

    /**
     * Handle the current route
     */
    async handleRoute() {
        const { module, params, route } = await this.loadPage(window.location.pathname);

        this.currentParams = params;

        if (this.onNavigate) {
            await this.onNavigate(module, params, route);
        }
    }

    /**
     * Start the router
     */
    start() {
        this.handleRoute();
    }
}

export const router = new Router();
export default router;
