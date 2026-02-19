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

const BASE_URL = 'about:blank';

/**
 * Page Object for the Payment Process functionality using k6 browser.
 * It encapsulates all actions and locators related to the payment process.
 */
export class PaymentPage {
    constructor(page) {
        this.page = page;
    }

    /**
     * Locators for the payment menu or button.
     * Based on extracted index information.
     */
    get paymentButton() {
        return this.page.locator('[data-index="7"]');
    }

    /**
     * Locators for the Send Money button.
     * Based on extracted index information.
     */
    get sendMoneyButton() {
        return this.page.locator('[data-index="27"]');
    }

    /**
     * Locators for the recipient input field.
     * Based on extracted index information.
     */
    get recipientInput() {
      return this.page.locator('[data-index="6"]');
    }

    /**
     * Locators for the payment method input field.
     * Based on extracted index information.
     */
    get paymentMethodInput() {
        return this.page.locator('[data-index="7"]');
    }

    /**
     * Locators for the Next button.
     * Based on extracted index information.
     */
    get nextButton() {
        return this.page.locator('[data-index="11"]');
    }

    /**
     * Locators for the payment amount input field.
     * Based on extracted index information.
     */
    get paymentAmountInput() {
        return this.page.locator('[data-index="7"]');
    }

    /**
     * Locators for the GL code selection input field.
     * Based on extracted index information.
     */
    get glCodeInput() {
        return this.page.locator('[data-index="10"]');
    }

    async visit() {
        await this.page.goto(BASE_URL);
    }

    async makePayment(recipient, paymentMethod, paymentAmount, glCode) {
        await this.visit();
        await this.paymentButton.click();
        await this.sendMoneyButton.click();
        await this.recipientInput.fill(recipient);
        await this.paymentMethodInput.fill(paymentMethod);
        await this.nextButton.click();
        await this.paymentAmountInput.fill(paymentAmount);
        await this.nextButton.click();
        await this.glCodeInput.fill(glCode);
        await this.nextButton.click();
    }
}

export default PaymentPage;