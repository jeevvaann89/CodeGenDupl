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
 * Page Object Model for Mercury Dashboard and Payment flow.
 */
export class DashboardPage {
  constructor(page) {
    this.page = page;
  }

  /**
   * Locators for Dashboard page validation elements.
   * ID: #nav-home  (example)
   * CSS: nav >> text=Home
   * XPath: //nav//a[contains(text(),'Home')]
   * XPath by text: //a[text()='Home']
   */
  get dashboardIndicator() {
    // Preferred locator: check the presence of navigation menu "Home"
    return this.page.locator('nav >> text=Home');
  }

  /**
   * Locators for Payments menu/button on Dashboard.
   * ID: #payments-menu
   * CSS: nav >> text=Payments
   * XPath: //nav//a[contains(text(),'Payments')]
   * XPath by text: //a[text()='Payments']
   */
  get paymentsMenu() {
    return this.page.locator('nav >> text=Payments');
  }

  async visit() {
    await this.page.goto(BASE_URL);
    // Validate dashboard load by checking a known dashboard element visible
    await check(this.page, {
      'Dashboard indicator is visible': async (p) => this.dashboardIndicator.isVisible(),
    });
  }

  async gotoPayments() {
    await this.paymentsMenu.click();
    // Wait for Payment Page to load (we'll assume the presence of Send Money button for confirmation)
  }
}

export class PaymentPage {
  constructor(page) {
    this.page = page;
  }

  /**
   * Locators for Send Money button on Payment section.
   * ID: #send-money-btn
   * CSS: button:has-text("Send Money")
   * XPath: //button[contains(text(),'Send Money')]
   * XPath by text: //button[text()='Send Money']
   */
  get sendMoneyButton() {
    return this.page.locator('button:has-text("Send Money")');
  }

  /**
   * Locator for recipient select dropdown.
   * ID: #recipient-select
   * CSS: select#recipient
   * XPath: //select[@id='recipient']
   * XPath by label: //label[text()='Recipient']/following-sibling::select
   */
  get recipientSelect() {
    return this.page.locator('select#recipient');
  }

  /**
   * Locator for payment method select dropdown.
   * ID: #payment-method
   * CSS: select#paymentMethod
   * XPath: //select[@id='paymentMethod']
   * XPath by label: //label[text()='Payment Method']/following-sibling::select
   */
  get paymentMethodSelect() {
    return this.page.locator('select#paymentMethod');
  }

  /**
   * Locator for Next button in payment flow.
   * ID: #next-button
   * CSS: button:has-text("Next")
   * XPath: //button[contains(text(),'Next')]
   * XPath by text: //button[text()='Next']
   */
  get nextButton() {
    return this.page.locator('button:has-text("Next")');
  }

  /**
   * Locator for payment amount input.
   * ID: #payment-amount
   * CSS: input#amount
   * XPath: //input[@id='amount']
   * XPath by label: //label[text()='Amount']/following-sibling::input
   */
  get amountInput() {
    return this.page.locator('input#amount');
  }

  /**
   * Locator for GL code input/select.
   * ID: #gl-code
   * CSS: input#glcode
   * XPath: //input[@id='glcode']
   * XPath by label: //label[text()='GL code']/following-sibling::input
   */
  get glCodeInput() {
    return this.page.locator('input#glcode');
  }

  /**
   * Locator for Send Payment button on last step.
   * ID: #send-payment
   * CSS: button:has-text("Send Payment")
   * XPath: //button[contains(text(),'Send Payment')]
   * XPath by text: //button[text()='Send Payment']
   */
  get sendPaymentButton() {
    return this.page.locator('button:has-text("Send Payment")');
  }

  async goToSendMoney() {
    await this.sendMoneyButton.click();
  }

  async selectRecipient(recipientName) {
    await this.recipientSelect.selectOption({ label: recipientName });
  }

  async paymentMethodDisplayed() {
    return await this.paymentMethodSelect.isVisible();
  }

  async selectPaymentMethod(method) {
    await this.paymentMethodSelect.selectOption({ label: method });
  }

  async clickNext() {
    await this.nextButton.click();
  }

  async enterPaymentAmount(amount) {
    await this.amountInput.fill(amount);
  }

  async enterGLCode(glCode) {
    await this.glCodeInput.fill(glCode);
  }

  async sendPayment() {
    await this.sendPaymentButton.click();
  }

  async verifyPaymentSuccess() {
    // Assume success message or indicator
    // Example locator: div.success-message or text containing "Payment processed successfully"
    const successMessage = this.page.locator('text=Payment processed successfully');
    await check(this.page, {
      'Payment success message visible': async (p) => successMessage.isVisible(),
    });
  }
}

export default function () {
  (async () => {
    const browser = await chromium.launch({ headless: true });
    const context = await browser.newContext();
    const page = await context.newPage();

    const dashboard = new DashboardPage(page);
    const payment = new PaymentPage(page);

    // Given the user navigates to dashboard URL
    await dashboard.visit();

    // Then the user is on Dashboard page (validated in visit())

    // When the user clicks on the 'Payment' menu or button
    await dashboard.gotoPayments();

    // Then the Payment section should load successfully (check "Send Money" button)
    await check(page, {
      "'Send Money' button visible": async (p) => payment.sendMoneyButton.isVisible(),
    });

    // Given the user is on the Payment section
    // Then Click on Send Money
    await payment.goToSendMoney();

    // And 'Jason Green' is selected in the recipient section
    await payment.selectRecipient('Jason Green');

    // And the payment method section is displayed
    const paymentMethodVisible = await payment.paymentMethodDisplayed();
    check(page, {
      'Payment method section is visible': () => paymentMethodVisible,
    });

    // When the user selects 'ACH' as the payment method
    await payment.selectPaymentMethod('ACH');

    // And clicks on Next
    await payment.clickNext();

    // And enters "$100" as the payment amount
    await payment.enterPaymentAmount('$100');

    // And clicks Next
    await payment.clickNext();

    // And selects GL code as '782 - Expense Account'
    await payment.enterGLCode('782 - Expense Account');

    // And clicks on Next
    await payment.clickNext();

    // Then the payment with 'ACH' method should be processed successfully
    await payment.sendPayment();
    await payment.verifyPaymentSuccess();

    await browser.close();
  })();
}