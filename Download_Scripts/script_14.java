import io.cucumber.java.en.*;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.How;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

public class MercuryDashboardPage {
    private WebDriver driver;
    private WebDriverWait wait;

    @FindBy(how = How.XPATH, using = "//h1[contains(text(),'Dashboard') or contains(text(),'Accounts')]")
    private WebElement dashboardTitle;

    @FindBy(how = How.XPATH, using = "//button[contains(.,'Payment') or contains(.,'Payments')]")
    private WebElement paymentMenuButton;

    public MercuryDashboardPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        PageFactory.initElements(driver, this);
    }

    public boolean isOnDashboardPage() {
        try {
            wait.until(ExpectedConditions.visibilityOf(dashboardTitle));
            return dashboardTitle.isDisplayed();
        } catch (Exception e) {
            return false;
        }
    }

    public void clickPaymentMenu() {
        wait.until(ExpectedConditions.elementToBeClickable(paymentMenuButton)).click();
    }
}

public class MercuryPaymentPage {
    private WebDriver driver;
    private WebDriverWait wait;

    @FindBy(how = How.XPATH, using = "//button[contains(.,'Send Money')]")
    private WebElement sendMoneyButton;

    @FindBy(how = How.XPATH, using = "//div[contains(.,'Jason Green')]")
    private WebElement recipientJasonGreen;

    @FindBy(how = How.XPATH, using = "//section[contains(.,'Payment Method')]")
    private WebElement paymentMethodSection;

    @FindBy(how = How.XPATH, using = "//input[@type='radio' and @value='ACH']")
    private WebElement achPaymentMethodRadio;

    @FindBy(how = How.XPATH, using = "//button[contains(.,'Next')]")
    private WebElement nextButton;

    @FindBy(how = How.XPATH, using = "//input[contains(@placeholder,'amount') or contains(@name,'amount')]")
    private WebElement paymentAmountInput;

    @FindBy(how = How.XPATH, using = "//input[contains(@placeholder,'GL code') or contains(@name,'glcode')]")
    private WebElement glCodeInput;

    @FindBy(how = How.XPATH, using = "//button[contains(.,'Send Payment')]")
    private WebElement sendPaymentButton;

    @FindBy(how = How.XPATH, using = "//*[contains(text(),'payment with') and contains(text(),'ACH')]")
    private WebElement paymentSuccessMessage;

    public MercuryPaymentPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        PageFactory.initElements(driver, this);
    }

    public void clickSendMoney() {
        wait.until(ExpectedConditions.elementToBeClickable(sendMoneyButton)).click();
    }

    public boolean isJasonGreenSelected() {
        try {
            return recipientJasonGreen.isDisplayed();
        } catch (Exception e) {
            return false;
        }
    }

    public boolean isPaymentMethodSectionDisplayed() {
        try {
            return paymentMethodSection.isDisplayed();
        } catch (Exception e) {
            return false;
        }
    }

    public void selectAchPaymentMethod() {
        wait.until(ExpectedConditions.elementToBeClickable(achPaymentMethodRadio)).click();
    }

    public void clickNext() {
        wait.until(ExpectedConditions.elementToBeClickable(nextButton)).click();
    }

    public void enterPaymentAmount(String amount) {
        wait.until(ExpectedConditions.visibilityOf(paymentAmountInput));
        paymentAmountInput.clear();
        paymentAmountInput.sendKeys(amount.replace("$", "").trim());
    }

    public void enterGLCode(String glCode) {
        wait.until(ExpectedConditions.visibilityOf(glCodeInput));
        glCodeInput.clear();
        glCodeInput.sendKeys(glCode);
    }

    public void clickSendPayment() {
        wait.until(ExpectedConditions.elementToBeClickable(sendPaymentButton)).click();
    }

    public boolean isPaymentProcessedSuccessfully() {
        try {
            wait.until(ExpectedConditions.visibilityOf(paymentSuccessMessage));
            return paymentSuccessMessage.isDisplayed();
        } catch (Exception e) {
            return false;
        }
    }
}

public class MercuryStepDefinitions {
    private WebDriver driver;
    private MercuryDashboardPage dashboardPage;
    private MercuryPaymentPage paymentPage;

    public MercuryStepDefinitions() {
        // Assume driver is initialized externally and passed to constructor or via dependency injection
        // For example:
        // this.driver = DriverFactory.getDriver();
        // For this example, driver setup is not included.
    }

    @Given("the user navigates to {string}")
    public void the_user_navigates_to(String url) {
        driver.get(url);
        dashboardPage = new MercuryDashboardPage(driver);
    }

    @Then("the user is on the Dashboard page")
    public void the_user_is_on_the_dashboard_page() {
        boolean onDashboard = dashboardPage.isOnDashboardPage();
        if (!onDashboard) {
            throw new AssertionError("User is not on the Dashboard page");
        }
    }

    @When("the user clicks on the 'Payment' menu or button")
    public void the_user_clicks_on_the_payment_menu_or_button() {
        dashboardPage.clickPaymentMenu();
        paymentPage = new MercuryPaymentPage(driver);
    }

    @Then("the Payment section should load successfully")
    public void the_payment_section_should_load_successfully() {
        // Check some element on payment page to confirm load, e.g. Send Money button visible
        try {
            paymentPage.clickSendMoney(); // Try to click to verify it's ready
            // After clicking Send Money, will load next part
        } catch (Exception e) {
            throw new AssertionError("Payment section did not load successfully.");
        }
    }

    @Given("the user is on the Payment section")
    public void the_user_is_on_the_payment_section() {
        // Ensure paymentPage initialized
        if (paymentPage == null) {
            paymentPage = new MercuryPaymentPage(driver);
        }
        // Confirm presence of Send Money button as indication of payment section
        if (!paymentPage.sendMoneyButton.isDisplayed()) {
            throw new AssertionError("User is not on the Payment section");
        }
    }

    @Then("Click on Send Money")
    public void click_on_send_money() {
        paymentPage.clickSendMoney();
    }

    @And("'Jason Green' is selected in the recipient section")
    public void jason_green_is_selected_in_the_recipient_section() {
        boolean selected = paymentPage.isJasonGreenSelected();
        if (!selected) {
            throw new AssertionError("'Jason Green' is not selected in the recipient section");
        }
    }

    @And("the payment method section is displayed")
    public void the_payment_method_section_is_displayed() {
        boolean displayed = paymentPage.isPaymentMethodSectionDisplayed();
        if (!displayed) {
            throw new AssertionError("Payment method section is not displayed");
        }
    }

    @When("the user selects 'ACH' as the payment method")
    public void the_user_selects_ach_as_the_payment_method() {
        paymentPage.selectAchPaymentMethod();
    }

    @And("clicks on Next")
    public void clicks_on_next() {
        paymentPage.clickNext();
    }

    @And("enters {string} as the payment amount")
    public void enters_as_the_payment_amount(String amount) {
        paymentPage.enterPaymentAmount(amount);
    }

    @And("selects GL code as {string}")
    public void selects_gl_code_as(String glCode) {
        paymentPage.enterGLCode(glCode);
    }

    @Then("the payment with 'ACH' method should be processed successfully")
    public void the_payment_with_ach_method_should_be_processed_successfully() {
        paymentPage.clickSendPayment();
        boolean success = paymentPage.isPaymentProcessedSuccessfully();
        if (!success) {
            throw new AssertionError("Payment was not processed successfully with ACH method");
        }
    }
}