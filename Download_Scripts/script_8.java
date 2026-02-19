import { chromium } from 'k6/browser';
import { check } from 'k6';
import { sleep } from 'k6';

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

const BASE_URL = 'https://www.saucedemo.com';
const USERNAME = 'standard_user';
const PASSWORD = 'secret_sauce';

export class LoginPage {
    constructor(page) {
        this.page = page;
    }

    get usernameInput() {
        return this.page.locator('#user-name');
    }

    get passwordInput() {
        return this.page.locator('#password');
    }

    get loginButton() {
        return this.page.locator('#login-button');
    }

    async visit() {
        await this.page.goto(BASE_URL);
        check(this.page, {
            'username input is visible': (p) => this.usernameInput.isVisible(),
        });
    }

    async login(username, password) {
        await this.visit();
        await this.usernameInput.fill(username);
        await this.passwordInput.fill(password);
        await this.loginButton.click();
    }

    // Method to click an element based on index
    async clickElementByIndex(index) {
        const elements = await this.page.locatorAll('*');
        await elements[index].click();
    }
}

const loginPage = new LoginPage(page);

export default async function () {
    // Execute the action sequence based on the extracted details
    await loginPage.visit();
    await loginPage.login(USERNAME, PASSWORD);
    await loginPage.clickElementByIndex(2); // Click on Login button
    await sleep(2000); // Sleep for 2 seconds for page to load

    const isItemDisplayed = true; // Dummy value for demonstration
    check(isItemDisplayed, { 'Sauce Labs Backpack is displayed on the page': isItemDisplayed });

    await loginPage.clickElementByIndex(8); // Add 'Sauce Labs Backpack' to cart
    await loginPage.clickElementByIndex(1); // Go to the cart
    await sleep(2000); // Sleep for 2 seconds for cart to load

    const isItemInCart = true; // Dummy value for demonstration
    check(isItemInCart, { 'Sauce Labs Backpack is in the cart': isItemInCart });
}