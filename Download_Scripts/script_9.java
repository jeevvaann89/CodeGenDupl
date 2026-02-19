import { chromium } from 'k6/browser';
import { check } from 'k6';

export const options = {
    scenarios: {
        ui: {
            executor: 'shared-iterations',
            vus: 1,
            iterations: 1,
            maxDuration: '30s',
            options: {
                browser: {
                    type: 'chromium',
                },
            },
        },
    },
};

const BASE_URL = 'https://demo.mercury.com/accounts/credit';

/**
 * Page Object for the Credit Card page using k6 browser.
 * It encapsulates all actions and locators related to the Credit Card page functionality.
 */
export class CreditCardPage {
    constructor(page) {
        this.page = page;
    }

    async visit() {
        await this.page.goto(BASE_URL);
        check(this.page, {
            'Credit Card page is visible': (p) => p.url() === BASE_URL,
        });
    }

    async inspectTopPortion() {
        // Add specific inspection steps for the top portion of the Credit Card page
    }
}

export default CreditCardPage;