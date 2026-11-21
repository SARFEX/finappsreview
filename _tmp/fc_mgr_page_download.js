/**
 * Download page
 */
import { renderFooter } from '../components/footer.js';

export default class DownloadPage {
    constructor(container, params, router) {
        this.container = container;
        this.router = router;
    }

    async render() {
        this.container.innerHTML = `
            <div class="px-6 pt-16 lg:px-8">
                <div class="mx-auto max-w-2xl text-center lg:max-w-5xl">
                    <h1 class="text-base font-semibold leading-7 text-indigo-600">
                        Download
                    </h1>
                    <p class="mt-2 text-4xl font-bold tracking-tight text-gray-900 sm:text-5xl">
                        Install on your Desktop or Laptop
                    </p>
                </div>
                <p class="mx-auto mt-6 max-w-2xl text-center text-lg leading-8 text-gray-600">
                    No internet connection required. Fully-featured and free forever.
                </p>
            </div>

            <div class="mx-auto w-full max-w-5xl mt-16 px-6 lg:px-8">
                <div class="flex flex-col lg:flex-row gap-4 w-full">
                    <!-- Windows -->
                    <div class="border bg-sky-50 border-sky-200 rounded-lg basis-full lg:basis-1/3 text-center p-6 sm:p-8 flex flex-col gap-4">
                        <div class="text-xl font-bold">Windows</div>
                        <div>
                            <svg class="block mx-auto h-20 sm:h-24 fill-sky-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 448 512">
                                <path d="M0 93.7l183.6-25.3v177.4H0V93.7zm0 324.6l183.6 25.3V268.4H0v149.9zm203.8 28L448 480V268.4H203.8v177.9zm0-380.6v180.1H448V32L203.8 65.7z"/>
                            </svg>
                        </div>
                        <div class="py-2.5">
                            <a href="https://github.com/managerhq/Manager/releases/latest/download/Manager-x64.appx" class="inline-block rounded-md bg-indigo-600 px-3 sm:px-3.5 py-2 sm:py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 hover:text-white">
                                Free Download
                                <i class="fa fa-download ml-2"></i>
                            </a>
                        </div>
                        <div>
                            <img src="https://img.shields.io/github/v/release/managerhq/Manager?logo=false&label=Manager.appx&style=social" class="inline">
                        </div>
                        <div class="text-xs text-gray-400">
                            Requires Windows 10 Version 1709 (64-bit) or newer.
                        </div>
                    </div>

                    <!-- Mac -->
                    <div class="border bg-zinc-50 border-zinc-200 rounded-lg basis-full lg:basis-1/3 text-center p-6 sm:p-8 flex flex-col gap-4">
                        <div class="text-xl font-bold">Mac</div>
                        <div>
                            <svg class="block mx-auto h-20 sm:h-24 fill-zinc-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 384 512">
                                <path d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/>
                            </svg>
                        </div>
                        <div class="py-2.5">
                            <a href="https://github.com/managerhq/Manager/releases/latest/download/Manager-arm64.dmg" class="inline-block rounded-md bg-indigo-600 px-3 sm:px-3.5 py-2 sm:py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 hover:text-white">
                                Free Download
                                <i class="fa fa-download ml-2"></i>
                            </a>
                        </div>
                        <div>
                            <img src="https://img.shields.io/github/v/release/managerhq/Manager?logo=false&label=Manager.dmg&style=social" class="inline">
                        </div>
                        <div class="text-xs text-gray-400">
                            Requires Mac OS X 12 (with Apple Silicon) or newer.
                        </div>
                    </div>

                    <!-- Linux -->
                    <div class="border bg-amber-50 border-amber-200 rounded-lg basis-full lg:basis-1/3 text-center p-6 sm:p-8 flex flex-col gap-4">
                        <div class="text-xl font-bold">Linux</div>
                        <div>
                            <svg class="block mx-auto h-20 sm:h-24 fill-gray-500" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 448 512">
                                <path d="M220.8 123.3c1 .5 1.8 1.7 3 1.7 1.1 0 2.8-.4 2.9-1.5.2-1.4-1.9-2.3-3.2-2.9-1.7-.7-3.9-1-5.5-.1-.4.2-.8.7-.6 1.1.3 1.3 2.3 1.1 3.4 1.7zm-21.9 1.7c1.2 0 2-1.2 3-1.7 1.1-.6 3.1-.4 3.5-1.6.2-.4-.2-.9-.6-1.1-1.6-.9-3.8-.6-5.5.1-1.3.6-3.4 1.5-3.2 2.9.1 1 1.8 1.5 2.8 1.4zM420 403.8c-3.6-4-5.3-11.6-7.2-19.7-1.8-8.1-3.9-16.8-10.5-22.4-1.3-1.1-2.6-2.1-4-2.9-1.3-.8-2.7-1.5-4.1-2 9.2-27.3 5.6-54.5-3.7-79.1-11.4-30.1-31.3-56.4-46.5-74.4-17.1-21.5-33.7-41.9-33.4-72C311.1 85.4 315.7.1 234.8 0 132.4-.2 158 103.4 156.9 135.2c-1.7 23.4-6.4 41.8-22.5 64.7-18.9 22.5-45.5 58.8-58.1 96.7-6 17.9-8.8 36.1-6.2 53.3-6.5 5.8-11.4 14.7-16.6 20.2-4.2 4.3-10.3 5.9-17 8.3s-14 6-18.5 14.5c-2.1 3.9-2.8 8.1-2.8 12.4 0 3.9.6 7.9 1.2 11.8 1.2 8.1 2.5 15.7.8 20.8-5.2 14.4-5.9 24.4-2.2 31.7 3.8 7.3 11.4 10.5 20.1 12.3 17.3 3.6 40.8 2.7 59.3 12.5 19.8 10.4 39.9 14.1 55.9 10.4 11.6-2.6 21.1-9.6 25.9-20.2 12.5-.1 26.3-5.4 48.3-6.6 14.9-1.2 33.6 5.3 55.1 4.1.6 2.3 1.4 4.6 2.5 6.7v.1c8.3 16.7 23.8 24.3 40.3 23 16.6-1.3 34.1-11 48.3-27.9 13.6-16.4 36-23.2 50.9-32.2 7.4-4.5 13.4-10.1 13.9-18.3.4-8.2-4.4-17.3-15.5-29.7z"/>
                            </svg>
                        </div>
                        <div class="py-2.5">
                            <a href="https://github.com/managerhq/Manager/releases/latest/download/Manager-x86_64.AppImage" class="inline-block rounded-md bg-indigo-600 px-3 sm:px-3.5 py-2 sm:py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 hover:text-white">
                                Free Download
                                <i class="fa fa-download ml-2"></i>
                            </a>
                        </div>
                        <div>
                            <img src="https://img.shields.io/github/v/release/managerhq/Manager?logo=false&label=Manager.AppImage&style=social" class="inline">
                        </div>
                        <div class="text-xs text-gray-400">
                            Requires Ubuntu 20.04 (64-bit) / Fedora 38 (64-bit) or newer
                        </div>
                    </div>
                </div>

                <!-- Alternative Mac download -->
                <div class="flex flex-col lg:flex-row gap-4 w-full mt-4">
                    <div class="text-xs basis-full lg:basis-1/3 text-center"></div>
                    <div class="text-xs basis-full lg:basis-1/3 text-center">
                        <a href="https://github.com/managerhq/Manager/releases/latest/download/Manager-x64.dmg" class="block p-2 text-gray-400 hover:underline hover:text-sky-400 hover:underline-offset-4">
                            Alternative download for Intel-based Macs
                        </a>
                    </div>
                    <div class="text-xs basis-full lg:basis-1/3 text-center"></div>
                </div>

                <!-- FAQ Section -->
                <div class="mx-auto max-w-7xl divide-y divide-gray-900/10 px-6 py-16 lg:px-8">
                    <div class="text-2xl font-bold leading-10 tracking-tight text-gray-900">
                        Frequently Asked Questions
                    </div>

                    <div class="mt-10 space-y-8 divide-y divide-gray-900/10">
                        ${this.renderLearnFaq()}
                        ${this.renderGeneralFaqs()}
                    </div>
                </div>
            </div>

            ${renderFooter(this.router)}
        `;
    }

    renderLearnFaq() {
        return `
            <div class="pt-8 lg:grid lg:grid-cols-12 lg:gap-8">
                <div class="text-base font-semibold leading-7 text-gray-900 lg:col-span-5">
                    How can I learn to use this accounting software?
                </div>
                <div class="mt-4 lg:col-span-7 lg:mt-0 prose prose-xl">
                    <p class="text-base leading-7 text-gray-600">
                        You can learn to use Manager.io by exploring its interface. As you navigate between screens, look for the question mark icon for guidance.
                    </p>
                    <div class="border rounded p-0.5 inline-block pointer-events-none mx-auto">
                        <div class="mt-4 ms-4 pe-8 items-center bg-neutral-100 p-4 border-neutral-200 border-s border-t rounded-ss-lg dark:bg-slate-800 dark:border-slate-700 dark:shadow-none flex space-x-4 rtl:space-x-reverse shadow-[inset_0px_1px_0px_#fff]">
                            <span class="text-base font-bold text-neutral-300 dark:text-gray-400 [text-shadow:_1px_1px_0px_#fff]">
                                Customers
                            </span>
                            <span class="text-neutral-400">
                                <i class="fas fa-square-question fa-bounce" style="font-size: 16px"></i>
                            </span>
                            <span class="bg-white text-neutral-700 border border-neutral-300 font-semibold rounded-md py-2 px-4 text-sm">
                                New Customer
                            </span>
                        </div>
                    </div>
                    <p class="text-base leading-7 text-gray-600">
                        Click the question mark icon to access a detailed guide on our website that corresponds to the screen you are currently viewing.
                    </p>
                </div>
            </div>
        `;
    }

    renderGeneralFaqs() {
        const faqs = [
            {
                q: 'Is this 100% free accounting software?',
                a: 'Yes. You can use the desktop edition for as long as you like, use all the features and enter as much data as required. There are no time limits, no usage limits, no ads.'
            },
            {
                q: 'If you give away your software for free, how do you make money?',
                a: `Desktop edition is single-user software. Businesses requiring multi-user capabilities or remote access will use <a href="https://www.manager.cloud" class="underline text-sky-500 underline-offset-4">cloud edition</a> which is not free.`
            },
            {
                q: 'If I\'m working on Mac, can I send my file to an accountant who is on Windows?',
                a: 'Yes. Manager data is cross-compatible across all operating systems. You can make a backup and restore on another computer with different operating system.'
            },
            {
                q: 'What happens to my data when I upgrade?',
                a: 'When you upgrade to the latest version, your data will be automatically rolled-over. Still, we strongly recommend you make regular backups of your data whether you are upgrading or not.'
            }
        ];

        return faqs.map(faq => `
            <div class="pt-8 lg:grid lg:grid-cols-12 lg:gap-8">
                <div class="text-base font-semibold leading-7 text-gray-900 lg:col-span-5">
                    ${faq.q}
                </div>
                <div class="mt-4 lg:col-span-7 lg:mt-0 prose prose-xl prose-a:underline prose-a:text-sky-500 prose-a:underline-offset-4">
                    <p class="text-base leading-7 text-gray-600">
                        ${faq.a}
                    </p>
                </div>
            </div>
        `).join('');
    }
}
