import re
from typing import Dict, Any, Optional, List
from browser_use import Agent, Controller
import os
import json
from dotenv import load_dotenv
import sys
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI
from langchain_openai import AzureChatOpenAI
from textwrap import dedent
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()

controller = Controller()

azure_openai_api_key_gpt35 = os.getenv('AZURE_OPENAI_KEY_gpt35')
azure_openai_endpoint_gpt35 = os.getenv('AZURE_OPENAI_ENDPOINT_gpt35')
code_gen_agent = AgnoAgent(
    model=AzureOpenAI(
        api_key=azure_openai_api_key_gpt35,
        azure_endpoint=azure_openai_endpoint_gpt35,  # Use the gherkin_endpoint parameter directly
        id='gpt-35-turbo',  # Use the model selected from UI
        api_version='2024-12-01-preview',
    ),markdown=True,
    description=dedent("""
                You are an expert test automation engineer capable of generating clean,
                functional, and well-structured automation code in various programming
                languages and frameworks (e.g., Python with Selenium/Playwright, JavaScript with Cypress, Java with Selenium/Cucumber, Robot Framework).
                You translate Gherkin steps and browser interaction data into executable test scripts.
                """),
    instructions=dedent("""
                Based on the provided Gherkin steps and browser interaction details (selectors, actions, URLs),
                generate a single, self-contained test automation file in the requested format.
                Include all necessary imports, dependencies, and helper functions.
                Follow best practices for the specified language/framework (e.g., Page Object Model for Java, describe/it for Cypress).
                Add clear comments and documentation where necessary.
                Ensure the generated code is ready to be executed.
                    
                """),
    # tools=[
    # ReasoningTools(
    # think=True,
    # analyze=True,
    # add_instructions=True,
    # add_few_shot=True,
    # ),
    # ],
    expected_output=dedent("""
                ```[language_or_framework]
                #[Feature Description (if applicable)]

                #[Generated code based on instructions]
                ...
                ```
                Return ONLY the code block in the specified language or framework.
                """),
        )

code_java_gen_agent = AgnoAgent(
    model=AzureOpenAI(
        api_key=azure_openai_api_key_gpt35,
        azure_endpoint=azure_openai_endpoint_gpt35,  # Use the gherkin_endpoint parameter directly
        id='gpt-35-turbo',  # Use the model selected from UI
        api_version='2024-12-01-preview',
    ), markdown=True,
    instructions=dedent("""
            You are an expert Java developer and Page Object Model (POM) expert.
            Generate Java code for a Page Object Model based on the provided webpage.
            Use Selenium WebDriver to interact with page elements.
            Define page elements using By locators (e.g., By.xpath, By.cssSelector).
            Create methods for each page element to retrieve its text or perform actions.

            Here's a sample code structure:
            ```
            public class AgnoHomePage {
                private WebDriver driver;
                private By title = By.xpath("//h1[@class='title']");
                private By description = By.xpath("//p[@class='description']");

                public AgnoHomePage(WebDriver driver) {
                    this.driver = driver;
                }

                public String getTitle() {
                    return driver.findElement(title).getText();
                }

                public String getDescription() {
                    return driver.findElement(description).getText();
                }
            }
            ```
            Use this structure as a reference to generate Java code for the provided webpage.
        """).strip(),
)

code_java_gen_new_agent = AgnoAgent(
    model=AzureOpenAI(
        api_key=azure_openai_api_key_gpt35,
        azure_endpoint=azure_openai_endpoint_gpt35,
        id='gpt-35-turbo',
        api_version='2024-12-01-preview',
    ), markdown=True,
    instructions=dedent("""
            You are an expert Java developer and Page Object Model (POM) expert.
            Generate Java code for a Page Object Model based on the provided webpage.
            Use Selenium WebDriver and Page Factory to interact with page elements.
            Define page elements using @FindBy annotation.
            Create methods for each page element to retrieve its text or perform actions.

            Here's a sample code structure:
            ```java
            import org.openqa.selenium.WebDriver;
            import org.openqa.selenium.WebElement;
            import org.openqa.selenium.support.FindBy;
            import org.openqa.selenium.support.PageFactory;

            public class AgnoHomePage {
                WebDriver driver;

                @FindBy(xpath = "//h1[@class='title']")
                private WebElement title;

                @FindBy(xpath = "//p[@class='description']")
                private WebElement description;

                public AgnoHomePage(WebDriver driver) {
                    this.driver = driver;
                    PageFactory.initElements(driver, this);
                }

                public String getTitle() {
                    return title.getText();
                }

                public String getDescription() {
                    return description.getText();
                }
            }
            ```
            Make sure to use PageFactory.initElements in the constructor to initialize the page elements.
            Use this structure as a reference to generate Java code for the provided webpage.
            """).strip(),
    # --- CRITICAL CHANGE START ---
    expected_output=dedent("""\
        ```java
        import org.openqa.selenium.WebDriver;
        import org.openqa.selenium.WebElement;
        import org.openqa.selenium.support.FindBy;
        import org.openqa.selenium.support.How; // IMPORTANT: Include How for @FindBy usage
        import org.openqa.selenium.support.PageFactory;

        public class SaucedemoLoginPage { // Example Class Name
            private WebDriver driver;

            // Element Locators using @FindBy
            @FindBy(how = How.ID, using = "user-name")
            private WebElement usernameInput;

            @FindBy(how = How.ID, using = "password")
            private WebElement passwordInput;

            @FindBy(how = How.ID, using = "login-button")
            private WebElement loginButton;

            @FindBy(how = How.CLASS_NAME, using = "app_logo") // Example for "Swag Labs" logo
            private WebElement appLogo;

            @FindBy(how = How.XPATH, using = "//span[@class='title' and text()='Products']")
            private WebElement productsTitle;

            @FindBy(how = How.ID, using = "item_4_title_link")
            private WebElement sauceLabsBackpackLink;

            /**
             * Constructor for the SaucedemoLoginPage.
             * Initializes WebDriver and PageFactory elements.
             * @param driver The WebDriver instance.
             */
            public SaucedemoLoginPage(WebDriver driver) {
                this.driver = driver;
                PageFactory.initElements(driver, this); // Crucial for initializing @FindBy elements
            }

            /**
             * Navigates to the SauceDemo login page.
             * @param url The URL of the login page.
             */
            public void navigateTo(String url) {
                driver.get(url);
            }

            /**
             * Enters the username into the username field.
             * @param username The username to enter.
             */
            public void enterUsername(String username) {
                usernameInput.sendKeys(username);
            }

            /**
             * Enters the password into the password field.
             * @param password The password to enter.
             */
            public void enterPassword(String password) {
                passwordInput.sendKeys(password);
            }

            /**
             * Clicks the login button.
             */
            public void clickLoginButton() {
                loginButton.click();
            }

            /**
             * Verifies if the user is successfully logged in by checking the products title.
             * @return true if "Products" title is visible, false otherwise.
             */
            public boolean isLoggedInSuccessfully() {
                return productsTitle.isDisplayed(); // Check if element is visible
            }

            /**
             * Gets the text of the products title.
             * @return The text of the products title.
             */
            public String getProductsTitleText() {
                return productsTitle.getText();
            }

            /**
             * Checks if the Sauce Labs Backpack product link is visible.
             * @return true if the link is visible, false otherwise.
             */
            public boolean isSauceLabsBackpackVisible() {
                return sauceLabsBackpackLink.isDisplayed();
            }

            /**
             * Gets the text of the Sauce Labs Backpack link.
             * @return The text of the Sauce Labs Backpack link.
             */
            public String getSauceLabsBackpackText() {
                return sauceLabsBackpackLink.getText();
            }
        }
        ```
        Return ONLY the markdown code block containing the Java code.
        """),
    # --- CRITICAL CHANGE END ---
)

k6_gen_agent = AgnoAgent(
    model=AzureOpenAI(
        api_key=azure_openai_api_key_gpt35,
        azure_endpoint=azure_openai_endpoint_gpt35,
        id='gpt-35-turbo',
        api_version='2024-12-01-preview',
    ),
    markdown=True,
    # instructions=dedent("""
    #     You are an expert k6 developer and Page Object Model (POM) expert.
    #     Generate k6 JavaScript code for a Page Object Model based on the provided webpage.
    #
    #     Requirements:
    #     - Use the k6 browser module.
    #     - Generate a JavaScript Page Object class for k6 browser.
    #     - The class should:
    #         * Include the `options` block:
    #           export const options = {
    #             scenarios: {
    #               ui: {
    #                 executor: 'shared-iterations',
    #                 vus: 1,
    #                 iterations: 1,
    #                 maxDuration: '30s',
    #                 options: {
    #                   browser: {
    #                     type: 'chromium',
    #                   },
    #                 },
    #               },
    #             },
    #           };
    #         * Import { chromium } from "k6/browser"
    #         * Accept a `page` object in the constructor
    #         * Define **locators in 4 ways** for each element:
    #             - CSS selector
    #             - XPath
    #             - ID (if available)
    #             - XPath by text (if applicable)
    #         * Create methods for each element:
    #             - `visit()` for navigation
    #             - `fill()` for inputs
    #             - `click()` for buttons/links
    #     - Ensure the class is exported correctly.
    #     - Use `page.locator()` with all strategies in comments for clarity.
    # """).strip(),
instructions=dedent("""
    You are an expert k6 developer and Page Object Model (POM) expert.
Generate k6 JavaScript code for a Page Object Model based on the provided webpage.

Requirements:
- Use the k6 browser module (`import { chromium } from 'k6/browser'`).
- Export a valid k6 `options` block:
  export const options = {
    scenarios: {
      ui: {
        executor: 'shared-iterations',
        vus: 1,
        iterations: 1,
        maxDuration: '30s',
        options: {
          browser: { type: 'chromium' },
        },
      },
    },
  };

### Page Object Guidelines
- Create a JavaScript class for the page (e.g., `LoginPage`).
- The constructor must accept a `page` object.
- For **each element**, include **all 4 locator strategies in comments**:
  * ID
  * CSS
  * XPath
  * XPath by text/label
- Use **one preferred locator** inside `page.locator(...)`.
- Add methods:
  * `visit()` for navigation
  * `fill()` methods for inputs
  * `click()` methods for buttons
  * `login(username, password)` to perform a full login flow
- Always use `await` for browser/page actions.

### Test Script Guidelines
- Do **NOT** use `chromium.page` directly.
- Instead:
  ```js
  const browser = chromium.launch({ headless: true });
  const context = browser.newContext();
  const page = context.newPage();
  const loginPage = new LoginPage(page);
""").strip(),

    expected_output=dedent("""
        ```javascript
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

        const BASE_URL = '[https://www.saucedemo.com](https://www.saucedemo.com)';

        /**
         * Page Object for the Login page using k6 browser.
         * It encapsulates all actions and locators related to the login functionality.
         */
        export class LoginPage {
            constructor(page) {
                this.page = page;
            }

            // Define locators as properties of the class
            // Use different strategies for clarity as per requirements

            /**
             * Locators for the username input field.
             * ID: #user-name
             * CSS: input[data-test="username"]
             * XPath: //input[@id="user-name"]
             * XPath by label: //label[text()="Username"]/following-sibling::input
             */
            get usernameInput() {
                return this.page.locator('#user-name');
            }

            /**
             * Locators for the password input field.
             * ID: #password
             * CSS: input[data-test="password"]
             * XPath: //input[@id="password"]
             * XPath by label: //label[text()="Password"]/following-sibling::input
             */
            get passwordInput() {
                return this.page.locator('#password');
            }

            /**
             * Locators for the login button.
             * ID: #login-button
             * CSS: input[type="submit"]
             * XPath: //input[@id="login-button"]
             * XPath by text: //input[@value="Login"]
             */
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
        }

        export default LoginPage;
        ```eof
    """).strip(),
)

def extract_code_content(text: str) -> str:
    """Extract code from markdown code blocks if present"""
    # Look for content between triple backticks with optional language identifier
    code_block_pattern = re.compile(r"```(?:python|gherkin|javascript|java|robot|markdown)?\n(.*?)```", re.DOTALL)
    match = code_block_pattern.search(text)

    if match:
        return match.group(1).strip()
    return text.strip()

def generate_playwright_python(gherkin_steps: str, history_data: Dict[str, Any]) -> str:
    """Generate a single Python file with Playwright automation code using the code generation agent"""

    # Extract feature name from Gherkin (optional, for context)
    feature_match = re.search(r"Feature:\s*(.+?)(?:\n|$)", gherkin_steps)
    feature_name = feature_match.group(1).strip() if feature_match else "Automated Test"

    # Extract selectors and actions
    selectors = extract_selectors_from_history(history_data)
    actions = analyze_actions(history_data)

    # Get URLs visited
    urls = history_data.get('urls', [])
    base_url = urls[0] if urls else "https://saucedemo.com.com"

    # Create prompt for Playwright code
    # The code generation agent's description, instructions, and expected_output handle the code generation logic.
    # We provide the Gherkin steps and execution details as context.
    code_file_prompt = f"""
    Generate Playwright Python code based on the following:

    Gherkin Steps:
    ```gherkin
    {gherkin_steps}
    ```

    Agent Execution Details:
    - Base URL: {base_url}
    - Element Selectors: {json.dumps(selectors, indent=2)}
    - Actions Performed: {json.dumps(actions, indent=2)}
    - Extracted Content: {json.dumps(history_data.get('extracted_content', []), indent=2)}
    """

    try:
        # Generate the single file
        code_response = code_gen_agent.run(code_file_prompt)
        code_content = extract_code_content(code_response.content)

        return code_content

    except Exception as e:
        print(e)
        # raise

def generate_cypress_js(gherkin_steps: str, history_data: Dict[str, Any]) -> str:
    """Generate a single JavaScript file with Cypress automation code using the code generation agent"""

    # Extract feature name from Gherkin (optional, for context)
    feature_match = re.search(r"Feature:\s*(.+?)(?:\n|$)", gherkin_steps)
    feature_name = feature_match.group(1).strip() if feature_match else "Automated Test"

    # Extract selectors and actions
    selectors = extract_selectors_from_history(history_data)
    actions = analyze_actions(history_data)

    # Get URLs visited
    urls = history_data.get('urls', [])
    base_url = urls[0] if urls else "https://example.com"

    # Create prompt for Cypress code
    # The code generation agent's description, instructions, and expected_output handle the code generation logic.
    # We provide the Gherkin steps and execution details as context.
    code_file_prompt = f"""
    Generate Cypress JavaScript code based on the following:

    Gherkin Steps:
    ```gherkin
    {gherkin_steps}
    ```

    Agent Execution Details:
    - Base URL: {base_url}
    - Element Selectors: {json.dumps(selectors, indent=2)}
    - Actions Performed: {json.dumps(actions, indent=2)}
    - Extracted Content: {json.dumps(history_data.get('extracted_content', []), indent=2)}
    """

    try:
        # Generate the single file
        code_response = code_gen_agent.run(code_file_prompt)
        code_content = extract_code_content(code_response.content)

        return code_content

    except Exception as e:
        print(e)

def generate_java_selenium(gherkin_steps: str, history_data: Dict[str, Any]) -> str:
    """Generate a Java file with Selenium and Cucumber automation code using the code generation agent"""

    # Extract feature name from Gherkin (optional, for context)
    feature_match = re.search(r"Feature:\s*(.+?)(?:\n|$)", gherkin_steps)
    feature_name = feature_match.group(1).strip() if feature_match else "Automated Test"

    # Extract selectors and actions
    selectors = extract_selectors_from_history(history_data)
    actions = analyze_actions(history_data)

    # Get URLs visited
    urls = history_data.get('urls', [])
    base_url = urls[0] if urls else "https://example.com"

    # Create prompt for Java Selenium Cucumber code
    # The code generation agent's description, instructions, and expected_output handle the code generation logic.
    # We provide the Gherkin steps and execution details as context.
    code_file_prompt = f"""
    Generate Java Selenium Cucumber code based on the following:

    Gherkin Steps:
    ```gherkin
    {gherkin_steps}
    ```

    Agent Execution Details:
    - Base URL: {base_url}
    - Element Selectors: {json.dumps(selectors, indent=2)}
    - Actions Performed: {json.dumps(actions, indent=2)}
    - Extracted Content: {json.dumps(history_data.get('extracted_content', []), indent=2)}
    """

    try:
        # Generate the single file
        code_response = code_java_gen_new_agent.run(code_file_prompt)
        code_content = extract_code_content(code_response.content)

        return code_content

    except Exception as e:
       print(e)


def generate_k6(gherkin_steps: str, history_data: Dict[str, Any]) -> str:
    """Generate K6 test code based on Gherkin steps and history data"""
    # Extract feature name from Gherkin (optional, for context)
    feature_match = re.search(r"Feature:\s*(.+?)(?:\n|$)", gherkin_steps)
    feature_name = feature_match.group(1).strip() if feature_match else "Automated Test"

    # Extract selectors and actions
    selectors = extract_selectors_from_history(history_data)
    actions = analyze_actions(history_data)

    # Get URLs visited
    urls = history_data.get('urls', [])
    base_url = urls[0] if urls else "https://example.com"

    code_file_prompt = f"""
    Generate K6 test code based on the following:
    Gherkin Steps:
    gherkin
    {gherkin_steps}

    Agent Execution Details:
    - Base URL: {base_url}
    - Element Selectors: {json.dumps(selectors, indent=2)}
    - Actions Performed: {json.dumps(actions, indent=2)}
    - Extracted Content: {json.dumps(history_data.get('extracted_content', []), indent=2)}
    """

    try:
        # Generate the K6 test code
        code_response = k6_gen_agent.run(code_file_prompt)
        code_content = extract_code_content(code_response.content)
        return code_content
    except Exception as e:
        print(e)


def extract_selectors_from_history(history_data: Dict[str, Any]) -> Dict[str, str]:
    """Extract element selectors from agent history"""
    selectors = {}
    xpath_pattern = re.compile(r"The xpath of the element is (.*)")
    element_details_pattern = re.compile(r"Element Details: \{(.+?)\}")

    for content in history_data.get('extracted_content', []):
        if isinstance(content, str):
            # Extract XPath from direct XPath actions
            match = xpath_pattern.search(content)
            if match:
                xpath = match.group(1)
                name = "element_" + str(len(selectors) + 1)
                selectors[name] = xpath
                continue

            # Extract from detailed element information
            details_match = element_details_pattern.search(content)
            if details_match:
                try:
                    # Try to parse the JSON-like string
                    details_str = '{' + details_match.group(1) + '}'
                    # Clean up the string for proper JSON parsing
                    details_str = details_str.replace("'", "\"")
                    details = json.loads(details_str)

                    # Use the best selector available
                    selector = None
                    if details.get("id"):
                        selector = details.get("css_selector")
                    elif details.get("relative_xpath"):
                        selector = details.get("relative_xpath")
                    elif details.get("absolute_xpath"):
                        selector = details.get("absolute_xpath")

                    if selector:
                        name = f"element_{len(selectors) + 1}"
                        selectors[name] = selector
                except Exception as e:
                    print(f"Error parsing element details: {e}")

    return selectors


def analyze_actions(history_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Analyze the actions performed by the agent to create step implementations"""
    actions = []
    element_details_pattern = re.compile(r"Element Details: (\{.+?\})")

    for i, action_name in enumerate(history_data.get('action_names', [])):
        action_info = {
            "name": action_name,
            "index": i,
            "type": "unknown",
            "element_details": None
        }

        # Determine action type
        if "navigate" in action_name.lower() or "goto" in action_name.lower():
            action_info["type"] = "navigation"
        elif "click" in action_name.lower():
            action_info["type"] = "click"
        elif "type" in action_name.lower() or "fill" in action_name.lower() or "enter" in action_name.lower():
            action_info["type"] = "input"
        elif "check" in action_name.lower() or "verify" in action_name.lower() or "assert" in action_name.lower():
            action_info["type"] = "verification"
        elif "get xpath" in action_name.lower():
            action_info["type"] = "xpath"
        elif "get detailed element information" in action_name.lower():
            action_info["type"] = "element_details"
        elif "save job details" in action_name.lower():
            action_info["type"] = "custom_save"

        # Extract element details if available in the content
        if i < len(history_data.get('extracted_content', [])):
            content = history_data.get('extracted_content', [])[i]
            if isinstance(content, str):
                details_match = element_details_pattern.search(content)
                if details_match:
                    try:
                        details_str = details_match.group(1)
                        # Clean up the string for proper JSON parsing
                        details_str = details_str.replace("'", "\"")
                        details = json.loads(details_str)
                        action_info["element_details"] = details
                    except Exception as e:
                        print(f"Error parsing element details in action analysis: {e}")

        actions.append(action_info)

    return actions