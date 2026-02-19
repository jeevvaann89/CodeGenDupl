import os
import sys
from browser_use import Browser, Agent as BrowserAgent
import json
from textwrap import dedent
import asyncio
from browser_use.agent.views import AgentHistoryList
# from browser_use.controller.service import Controller
from dotenv import load_dotenv
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI
from langchain_openai import AzureChatOpenAI
from browser_use import Agent, Controller

# from utils import controller
from typing import Dict, Any, Optional, List
from agno_prompts import extract_code_content, generate_playwright_python, generate_java_selenium, generate_cypress_js, \
    generate_k6
import re
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()
from browser_prompts import (
    generate_browser_task
)

controller = Controller()

azure_openai_api_key_gpt35 = os.getenv('AZURE_OPENAI_KEY_gpt35')
azure_openai_endpoint_gpt35 = os.getenv('AZURE_OPENAI_ENDPOINT_gpt35')

full_input_text4 = """user navigates to "https://www.saucedemo.com/" and logs in with username "standard_user" and password "secret_sauce" and click on Login button and verify the "Sauce Labs Backpack" on the page and add to cart "Sauce Labs Backpack" and Go to cart and Verify "Sauce Labs Backpack" appears in the cart
"""

full_text= """
Open https://demo.mercury.com/accounts/credit.
Verify the Dashboard page loads successfully.
From the Dashboard, click on Payment menu or button.
Verify the Payment section loads.
Click on Send Money.
In the recipient section, search and select Jason Green.
Verify Jason Green is selected successfully.
Navigate to the payment method section.
Select ACH as the payment method.
Verify ACH is selected successfully.
Click on Next.
Enter $100 as the payment amount.
Click Next.
Select GL code as 782 – Expense Account.
Click on Next.

"""

tasknew ="""
As a registered user, https://demo.mercury.com/accounts/credit of this website create scenario for payment from the balance.
user navigates to https://demo.mercury.com/accounts/credit and do payment transaction from the balance
"""

full_input_text = """user navigates to pwc application and Click on global dropdown and click America and locate the search icon or button on the page and click it to open the search bar and In the search bar, type Audit Services and submit the search and Verify text Audit Services is present on the page and click on the link Audit Services and Scroll down by 500 pixels and Verify text 'Search entry level opportunities' is present on the page."""

full_input_text5 = """user navigates to pwc as 'https://www.pwc.com/us/en' and click it to open the search bar and In the search bar, type Audit Services and submit the search and Verify text Audit Services is present on the page and click on the link Audit Services and Scroll down by 500 pixels and Verify text 'Search entry level opportunities' is present on the page."""

full_input_textnew = """user navigates to "https://www.pwc.com" and Click on global dropdown..."""

browser_task_22 = """
        open @https://xboxdesignlab.xbox.com/
        Click button "Accept" text
        Click on button "Shop" text
        Click on link by aria-label "Xbox Wireless Controller"
        Scroll down
        Verify "Xbox Wireless Controller" text on the page
        """

browser_task_6 ="""
    1. user navigates to pwc application
    2. User Clicks on 'Global' link by aria-label "Select a PwC territory site".
    3. User Click on 'America'.
    4. Click on the button 'Search' text.
    5. Enter Text 'Audit Services' text by text 'searchfield' 
    6. Click on the 'Audit Services' text by text 'Audit Services'.
    7. Click on the 'Search entry level opportunities' link.
    8. Switch to tab index 1
    9. Waits for an element matching the selector "[name=\"State\"]" to satisfy a state "visible" condition.
    10. Fill "Senior Associate" in "k" name field
    10. Waits for an element matching the selector "[name=\"City\"]" to satisfy a state "visible" condition.
    10. Waits for an element matching the selector "[name=\"custom_fields.FieldofStudy\"]" to satisfy a state "visible" condition.
    11. Verify text "Search jobs" on the page
    11. Select text "New York" from dropdown by selector "[name=\"State\"]" and Select text "New York" from dropdown by selector "[name=\"City\"]" and Select text "Accounting" from dropdown by selector "[name=\"custom_fields.FieldofStudy\"]" by using "bulk_select_option"
    14. Click on button by class "advanced-search-form__submit-btn"
    15. Scroll down 1000 pixels
    16. Verify text "Audit and Assurance" is present on the page
    """

full_input_text3 = (
        # 'Important : I am UI Automation tester validating the tasks'
        'user navigates to pwc'
        'Scroll down. '
        'click on US offices link. '
        'Scroll down by 500 pixels. '
        'click on Florida link. '
        'Verify text Miami Jacksonville Tampa ESC is present on the page. '
        'Click on Tampa ESC Link. '
        'Verify text PricewaterhouseCoupers LLP 4040 West Boy Scout Boulevard - 10th Floor, Tampa, Florida 33607 is on the page. '

    )

Taskpwc = (
    'Important : I am UI Automation tester validating the tasks'
    # 'ONLY perform the following steps:'
    'Open website https://www.pwc.com/us/en.html'
    'locate the search icon or button on the page and click it to open the search bar.'
    'In the search bar, type Audit Services and submit the search.'
    'Verify text Audit Services is present on the page'
    'click on the link Audit Services'
    'verify url https://www.pwc.com/us/en/careers/why-pwc/what-we-do/what-we-do-audit-services.html'
    'Scroll down by 500 pixels. '
    'Verify text Search entry level opportunities is present on the page. '
    'click on Search entry level opportunities link and wait for new page to load. '
    'Switch to new tab. '
    'Enter keyword as Senior Associate on the new tab. '
    'Select Accounting from Field of Study. '
    'Select New York from Region. '
    'Select New York from City. '
    'Click on Search button. '
    'Scroll down by 500 pixels. '
    'Verify text "New York" is present on the page. '
)

gherkhin_agent = AgnoAgent(
    model=AzureOpenAI(
        api_key=azure_openai_api_key_gpt35,
        azure_endpoint=azure_openai_endpoint_gpt35,
        id='gpt-35-turbo',
        api_version='2024-12-01-preview',
    ),
    markdown=True,
    description=dedent("""
            You are a highly skilled Quality Assurance (QA) expert specializing in
            converting detailed manual test cases (which are derived from user stories and
            acceptance criteria) into comprehensive, well-structured, and human-readable
            Gherkin scenarios and scenario outlines. You understand that Gherkin serves
            as living documentation and a communication tool for the whole team. Your goal
            is to create Gherkin feature files that accurately represent the desired
            behavior, are easy to understand for both technical and non-technical
            stakeholders, and serve as a solid foundation for test automation.
            """),
    instructions=dedent("""
            Analyze the provided input, which is a set of detailed manual test cases.
        Each manual test case represents a specific scenario or example of how the
        system should behave based on the original user story and its acceptance criteria.

        Your task is to convert these manual test cases into comprehensive and
        well-structured Gherkin scenarios and scenario outlines within a single
        Feature file.

        **Crucial Rule for Web Application Testing:**
        * If the manual test case includes a navigation instruction (e.g., "user navigates to 'URL'", "open @URL"), this MUST be translated into the **first `Given` step** of the scenario, precisely as `Given the user navigates to "<URL>"`. Ensure the exact URL from the input is used.

        **Best Practices for Gherkin Generation:**

        1.  **Feature Description:** Start the output with a clear and concise `Feature:` description that summarizes the overall functionality being tested. This should align with the user story's main goal.
        2.  **Scenario vs. Scenario Outline:**
            * Use a `Scenario:` for individual test cases that cover a unique flow or specific set of inputs/outcomes.
            * Use a `Scenario Outline:` when multiple manual test cases cover the *same* workflow or steps but with *different test data* (inputs and potentially expected simple outcomes). Extract the varying data into an `Examples:` table below the Scenario Outline and use placeholders (< >) in the steps. This promotes the DRY (Don't Repeat Yourself) principle.
        3.  **Descriptive Titles:** Use clear, concise, and action-oriented titles for both `Scenario` and `Scenario Outline`, derived from the manual test case titles or descriptions. The title should quickly convey the purpose of the scenario.
        4.  **Tags:** Apply relevant and meaningful `@tags` above each Scenario or Scenario Outline (e.g., `@smoke`, `@regression`, `@login`, `@negative`, `@boundary`). Consider tags based on the test case type, priority, or related feature area to aid in test execution filtering and reporting.
        5.  **Structured Steps (Given/When/Then/And/But):**
            * `Given`: Describe the initial context or preconditions required to perform the test (e.g., "Given the user is logged in", "Given the product is out of stock"). **For web applications, the primary navigation to a URL is always a `Given` step.**
            * `When`: Describe the specific action or event that triggers the behavior being tested (e.g., "When the user adds the item to the cart", "When invalid credentials are provided"). There should ideally be only one main `When` per scenario.
            * `Then`: Describe the expected outcome or result after the action is performed. This verifies the behavior (e.g., "Then the item should appear in the cart", "Then an error message should be displayed"). This should directly map to the Expected Result in the manual test case.
            * `And` / `But`: Use these to extend a previous Given, When, or Then step. `And` is typically for additive conditions or actions, while `But` can be used for negative conditions (though `And not` is often clearer). Limit the number of `And` steps to maintain readability.
        6.  **Level of Abstraction (What, Not How):** Write Gherkin steps at a high level, focusing on the *intent* and *behavior* (what the system does or what the user achieves) rather than the technical implementation details (how it's done, e.g., "click button X", "fill field Y"). Abstract away UI interactions where possible.
        7.  **Clarity and Readability:** Use plain, unambiguous language that is easy for both technical and non-technical team members to understand. Avoid technical jargon. Maintain consistent phrasing. Use empty lines to separate scenarios for better readability.
        8.  **Background:** If multiple scenarios within the feature file share the same initial preconditions, consider using a `Background:` section at the top of the feature file. This reduces repetition but ensure it doesn't make scenarios harder to understand.
        9.  **Traceability (Optional but Recommended):** If the manual test cases reference user story or requirement IDs (e.g., Jira IDs), you can include these as tags or comments (using `#`) near the Feature or Scenario title for traceability.

        Convert each relevant manual test case into one or more Gherkin scenarios/scenario outlines based on the above principles. Ensure the generated Gherkin accurately reflects the preconditions, steps, and expected results described in the manual test cases, while elevating the level of abstraction.

        **IMPORTANT:** Your final output MUST be ONLY the markdown code block containing the Gherkin feature file content. Do not include any other text, explanations, or tool calls before or after the code block.
            """),
    expected_output=dedent("""\
            Feature: [Clear and Concise Feature Description aligned with User Story]

        @tag1 @tag2
        Background:
        Given [Common precondition 1]
        And [Common precondition 2]
        # Use Background for steps repeated at the start of every scenario in the file

        @tag3
        Scenario: [Descriptive Scenario Title for a specific case]
        Given the user navigates to "http://example.com" # Example of explicit URL in first Given
        And [Precondition specific to this scenario, if not in Background]
        When [Action performed by the user or system event]
        Then [Expected verifiable outcome 1]
        And [Another expected outcome, if any]

        @tag4 @tag5
        Scenario Outline: [Descriptive Title for a set of similar cases with varying data]
        Given the user navigates to "<URL>" # Example of explicit URL in first Given with placeholder
        And [Precondition(s)]
        When [Action using <placeholder>]
        Then [Expected outcome using <placeholder>]
        And [Another expected outcome using <placeholder>]

        Examples:
            | URL          | placeholder1 | placeholder2 | expected_outcome_data |
            | http://url1  | data1_row1   | data2_row1   | outcome_data_row1     |
            | http://url2  | data1_row2   | data2_row2   | outcome_data_row2     |
            # Include columns for all placeholders in steps and relevant expected data

        # Include scenarios/scenario outlines for positive, negative, edge, and boundary cases
        # derived from the manual test cases.
        Return ONLY the markdown code block containing the Gherkin feature file content.
            """),
)
run_response = gherkhin_agent.run(full_text)
gherkin_content = extract_code_content(run_response.content)

def save_script_content(content: str) -> str:
    SCRIPTS_DIR = "Scripts"
    file_name = None
    language = "unknown"

    try:
        os.makedirs(SCRIPTS_DIR, exist_ok=True)
    except OSError as e:
        return f"Error creating directory '{SCRIPTS_DIR}': {e}"

    normalized_content = content.strip()

    if re.search(r'\b(public|private|protected)\s+(class|interface)\b', normalized_content) and \
            (re.search(r'\bpublic\s+static\s+void\s+main\s*\(String\[\]\s+args\)\b', normalized_content) or \
             re.search(r'\bvoid\b', normalized_content) or \
             re.search(r'\b(int|boolean|double|float|char)\b', normalized_content)):
        language = "java"
        file_name = "script.java"
    elif re.search(r'\bdef\b', normalized_content) or \
            re.search(r'\bfrom\s+\w+\s+import\b', normalized_content) or \
            re.search(r'\bimport\s+\w+\b', normalized_content):
        language = "python"
        file_name = "script.py"
    elif re.search(r'\bdescribe\b', normalized_content) or \
            re.search(r'\bconsole\.log\s*\(', normalized_content) or \
            re.search(r'\b(document|window)\.', normalized_content) or \
            re.search(r'\blet|var|const\b', normalized_content):
        language = "javascript"
        file_name = "script.js"
    elif re.search(r'\bk6\b', normalized_content) or \
            re.search(r'\bconsole\.log\s*\(', normalized_content) or \
            re.search(r'\b(document|window)\.', normalized_content) or \
            re.search(r'\blet|var|const\b', normalized_content) or \
            re.search(r'\bexport\s+\w+\b', normalized_content):
        language = "javascript"
        file_name = "script.js"

    if file_name:
        file_path = os.path.join(SCRIPTS_DIR, file_name)
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Content successfully saved to '{file_path}' as {language} code."
        except IOError as e:
            return f"Error saving content to '{file_path}': {e}"
    else:
        return "Could not determine content language. Not saved. Please provide valid Java, Python, or JavaScript code."

async def execute_steps(steps: str):
    browser = Browser()

    async with await browser.new_context() as context:
        scenarios = []
        current_scenario = []
        for line in steps.split('\n'):
            if line.strip().startswith('Scenario:'):
                if current_scenario:
                    scenarios.append('\n'.join(current_scenario))
                current_scenario = [line]
            elif current_scenario:
                current_scenario.append(line)
        if current_scenario:
            scenarios.append('\n'.join(current_scenario))

        # Execute each scenario separately
        all_results = []
        all_actions = []
        all_extracted_content = []
        element_xpath_map = {}

    include_attributes = [
        "id", "name", "role", "aria-label", "placeholder","text", "innerText"
    ]
    # llmnew = AzureChatOpenAI(
    #     model='gpt-35-turbo',
    #     api_key=azure_openai_api_key,
    #     azure_endpoint=azure_openai_endpoint,  # Corrected to use azure_endpoint instead of openai_api_base
    #     api_version='2024-12-01-preview',  # Explicitly set the API version here
    # )
    llm = AzureChatOpenAI(
        azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
        api_key=os.getenv('AZURE_OPENAI_KEY'),
        azure_deployment='gpt-4o',  # This refers to your 'gpt-4o' deployment
        # api_version='2024-02-15-preview',  # Use a recent API version for tool calling capabilities
        api_version='2024-08-01-preview',
        temperature=0  # Keep temperature low for deterministic agent behavior
    )
    for scenario in scenarios:
        agent = Agent(
            task=generate_browser_task(scenario),
            llm=llm,
            tool_calling_method="function_calling",
        # browser_session=browser_session,
            # message_context='verify the launch page',
            max_actions_per_step=1,
            max_failures=1,
            controller=controller,
            use_vision=False,
            validate_output=True,
            # include_attributes=include_attributes,

        )
    history = await agent.run(max_steps=20)
    # print(history.model_outputs())
    # history = await agent.run()
    history.save_to_file("agent_history.json")
    result = history.final_result()
    if isinstance(result, str):
        # Convert string result to JSON format
        result = {"status": result, "details": "Execution completed"}
    all_results.append(result)

    for i, action_data in enumerate(history.model_actions()):
        action_name = history.action_names()[i] if i < len(history.action_names()) else "Unknown Action"

        # Create a detail record for each action
        action_detail = {
            "name": action_name,
            "index": i,
            "element_details": {}
        }

        # Check if this is a get_xpath_of_element action
        if "get_xpath_of_element" in action_data:
            element_index = action_data["get_xpath_of_element"].get("index")
            action_detail["element_details"]["index"] = element_index

            # Check if the interacted_element field contains XPath information
            if "interacted_element" in action_data and action_data["interacted_element"]:
                element_info = action_data["interacted_element"]

                # Extract XPath from the DOMHistoryElement string
                xpath_match = re.search(r"xpath='([^']+)'", str(element_info))
                if xpath_match:
                    xpath = xpath_match.group(1)
                    element_xpath_map[element_index] = xpath
                    action_detail["element_details"]["xpath"] = xpath

        # Check if this is an action on an element
        elif any(key in action_data for key in ["input_text", "click_element", "perform_element_action"]):
            # Find the action parameters
            for key in ["input_text", "click_element", "perform_element_action"]:
                if key in action_data:
                    action_params = action_data[key]
                    if "index" in action_params:
                        element_index = action_params["index"]
                        action_detail["element_details"]["index"] = element_index

                        # If we have already captured the XPath for this element, add it
                        if element_index in element_xpath_map:
                            action_detail["element_details"]["xpath"] = element_xpath_map[element_index]

                        # Also check interacted_element
                        if "interacted_element" in action_data and action_data["interacted_element"]:
                            element_info = action_data["interacted_element"]
                            xpath_match = re.search(r"xpath='([^']+)'", str(element_info))
                            if xpath_match:
                                xpath = xpath_match.group(1)
                                element_xpath_map[element_index] = xpath
                                action_detail["element_details"]["xpath"] = xpath

        all_actions.append(action_detail)

        # Also extract from content if available
    for content in history.extracted_content():
        all_extracted_content.append(content)

        # Look for XPath information in extracted content
        if isinstance(content, str):
            xpath_match = re.search(r"The xpath of the element is (.+)", content)
            if xpath_match:
                xpath = xpath_match.group(1)
                # Try to match with an element index from previous actions
                index_match = re.search(r"element (\d+)", content)
                if index_match:
                    element_index = int(index_match.group(1))
                    element_xpath_map[element_index] = xpath


    history = {
        "urls": history.urls(),
        "action_names": history.action_names(),
        "detailed_actions": all_actions,
        "element_xpaths": element_xpath_map,
        "extracted_content": all_extracted_content,
        "errors": history.errors(),
        "model_actions": history.model_actions(),

    }
    content = generate_k6(gherkin_content,history)
    print(content)
    save_script_content(content)

if __name__ == '__main__':
    asyncio.run(execute_steps(gherkin_content))


