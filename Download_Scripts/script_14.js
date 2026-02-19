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

const BASE_URL = '[https://www.saucedemo.com]';

/**
 * Page Object for the Shopping Cart page using k6 browser.
 * It encapsulates all actions and locators related to the shopping cart functionality.
 */
export class ShoppingCartPage {
    constructor(page) {
        this.page = page;
    }

    // Define locators as properties of the class
    // Use different strategies for clarity as per requirements

    // Locators for the "Sauce Labs Backpack" item on the page and add to cart
    get sauceLabsBackpackButton() {
        return this.page.locator('button=Add to cart'); // XPath by text: //button[contains(text(), "Add to cart")]
    }

    // Locators for the cart item details
    get cartItem() {
        return this.page.locator('div=1 item in cart'); // XPath by text: //div[contains(text(), "1 item in cart")]
    }

    async visit() {
        await this.page.goto(BASE_URL);
        check(this.page, {
            'page is loaded': (p) => p.url() === BASE_URL,
        });
    }

    async addProductToCart(productName) {
        await this.sauceLabsBackpackButton.click();
        check(this.page, {
            'product added to cart': (p) => this.cartItem.isVisible(),
        });
    }
}

export default ShoppingCartPage;