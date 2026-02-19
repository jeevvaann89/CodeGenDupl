import asyncio
import os
import sys
import pytest
import allure
from browser_use.controller.service import Controller
# from browser_use.llm.openai.chat import ChatOpenAI

from langchain_openai import AzureChatOpenAI
from pydantic import BaseModel, Field
from typing import Optional, Union, Any
from browser_use import Agent
# from utils import controller
from datetime import datetime
from browser_use.agent.views import ActionResult, AgentHistoryList
from browser_use.browser.browser import BrowserConfig
from browser_use.browser import context  # Import Browser for type hinting
from playwright.async_api import Page
from AllureReportDuplicate import process_agent_history_json

from VerifyAllureInt import test_agent_history_allure_reporting


class HoverAction(BaseModel):
    index: Optional[int] = None
    xpath: Optional[str] = None
    selector: Optional[str] = None


class VerifyTextPresenceAction(BaseModel):
    text: str
    case_sensitive: Optional[bool] = True

class VerifyTextPresenceActionElement(BaseModel):
    """
    Parameters for verifying text presence within a specific element.
    Requires text and exactly one locator.
    """
    text: str = Field(description="The text string to verify within the specified element.")
    case_sensitive: Optional[bool] = Field(False, description="Whether the text verification should be case-sensitive.")
    index: Optional[int] = Field(None, description="Index of the element in the cached selector map to verify text within.")
    xpath: Optional[str] = Field(None, description="XPath to locate the element to verify text within.")
    selector: Optional[str] = Field(None, description="CSS selector to locate the element to verify text within.")

    # Custom validation for mutually exclusive locators and ensuring at least one is provided
    @classmethod
    def __pydantic_validator__(cls):
        # This is a Pydantic v2 way of adding a validator.
        # For Pydantic v1, you'd typically use a @validator or override __init__ or model_validate.
        # I'll use a simple post-init check for broader compatibility, as Pydantic's internal
        # validator for @classmethod is more complex.
        return super().__pydantic_validator__ # Call parent validator

    def model_post_init(self, __context: Any) -> None:
        # Pydantic v2 style for post-init validation
        # For Pydantic v1, you might put this logic in a @root_validator or similar.
        provided_locators_count = sum([
            1 if self.index is not None else 0,
            1 if self.xpath is not None else 0,
            1 if self.selector is not None else 0
        ])

        if provided_locators_count > 1:
            raise ValueError("Only one locator (index, xpath, or selector) can be provided for text verification.")
        if provided_locators_count == 0:
            raise ValueError("At least one locator (index, xpath, or selector) must be provided when verifying text by element.")


from dotenv import load_dotenv

browser_profile = BrowserConfig(
    headless=False,
)

controller = Controller()

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()

azure_openai_api_key = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')



@controller.registry.action(
    'Verify text {text} is present on the page',
    param_model=VerifyTextPresenceAction,
)
async def verify_text_presence(params: VerifyTextPresenceAction, browser: context) -> ActionResult:
    try:
        page_content = await browser.get_page_html()
        target_text = params.text
        content_to_search = page_content
        target_text = target_text.strip()
        content_to_search = content_to_search.strip()
        if not params.case_sensitive:
            target_text = target_text.lower()
            content_to_search = content_to_search.lower()
        if target_text in content_to_search:
            msg = f"✅ Text '{params.text}' is present on the page."
            return ActionResult(
                extracted_content=msg,
                success=True,
                include_in_memory=False
            )
        else:
            err_msg = f"❌ Text '{params.text}' is NOT present on the page."
    except Exception as e:
        err_msg = f"An error occurred while verifying text: {str(e)}"
        return ActionResult(extracted_content=err_msg, success=False, error=err_msg, include_in_memory=True)

class GetAttrUrlParams(BaseModel):
    text: str = Field(description="The visible text content used to locate the element.")
    attribute_name: str = Field(description="The name of the attribute to retrieve (e.g., 'href', 'id', 'class').")


class ScrollByPixelsParams(BaseModel):
    pixels: int = Field(description="The number of pixels to scroll down the page.")

@controller.registry.action(
    'Scroll down by {pixels} pixels',
    param_model=ScrollByPixelsParams,
)
async def scroll_by_pixels(params: ScrollByPixelsParams, browser_session: context) -> ActionResult:

    try:
        page = await browser_session.get_current_page()
        await page.evaluate(f"window.scrollBy(0, {params.pixels})")
        msg = f"⬇️ Successfully scrolled down by {params.pixels} pixels."
        return ActionResult(
            extracted_content=msg,
            success=True,
            include_in_memory=True # Include in memory as it's a performed action
        )
    except Exception as e:
        err_msg = f"❌ Failed to scroll down by {params.pixels} pixels: {str(e)}"
        return ActionResult(extracted_content=err_msg, success=False, error=err_msg, include_in_memory=True)

@controller.registry.action(
    'Switch to new tab'
)
async def scroll_by_pixels(browser_session: context) -> ActionResult:
    try:
        page = await browser_session.browser_context.new_page()
        await page.bring_to_front()
        return ActionResult(
            success=True,
            include_in_memory=True
        )
    except Exception as e:
        err_msg = f"❌ Failed to go to new tab: {str(e)}"
        return ActionResult(extracted_content=err_msg, success=False, error=err_msg, include_in_memory=True)


@pytest.mark.asyncio
async def main():

    TASKSauce = """
             ONLY perform the following steps:
            1. Go to https://www.saucedemo.com/ and enter username as standard_user and password as secret_sauce and click on login button
            2. Verify text 'Swag Labs' is present by locating element with CSS Selector '.app_logo'.
            3. Verify text 'Sauce Labs Backpack' is present by locating element with CSS Selector '[data-test="inventory-item-name"]'.
            4. Verify text 'Add to cart' is present on the page.
             """

    testbankapp ="""
    1. Navigate to "https://demo.mercury.com/accounts/credit".
2. Navigate to the Credit Card page.
3. Click the 'Pay' button.
4. Enter payment amount.
5. Select the primary account as the payment source.
6. Click 'Review and Confirm Payment
"""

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

    Taskpwc1 = (
        'Important : I am UI Automation tester validating the tasks'
        'ONLY perform the following steps:'
        'Open website https://www.pwc.com/us/en.html'
        'Scroll down. '
        'click on US offices link. '
        'Scroll down by 500 pixels. '
        'click on Florida link. '
        'Verify text Miami is present on the page. '
        'Click on Tampa ESC Link. '
        'Verify text PricewaterhouseCoupers LLP 4040 West Boy Scout Boulevard - 10th Floor, Tampa, Florida 33607 is on the page. '
    )

    task1 = """
    Important : I am UI Automation tester validating the tasks
    ONLY perform the following steps:
    1. Open the PwC website at https://www.pwc.com/us/en.html.
    2. Scroll down the page to ensure the content is loaded.
    3. Click on the "US offices" link to navigate to the offices page.
    4. Scroll down the page by 500 pixels to ensure the Florida link is visible.
    5. Click on the "Florida" link to navigate to the Florida office page.
    6. Verify that the text "Miami" is present on the page.
    7. Click on the "Tampa ESC" link to navigate to the Tampa office page.
    8. Verify that the text "PricewaterhouseCoopers LLP 4040 West Boy Scout Boulevard - 10th Floor, Tampa, Florida 33607" is present on the page.
    """


    tasks = [TASKSauce]


    llmnew = AzureChatOpenAI(
        model='gpt-35-turbo',
        api_key=azure_openai_api_key,
        azure_endpoint=azure_openai_endpoint,  # Corrected to use azure_endpoint instead of openai_api_base
        api_version='2024-12-01-preview',  # Explicitly set the API version here
    )
    llm4o = AzureChatOpenAI(
        azure_endpoint=azure_openai_endpoint,
        api_key=azure_openai_api_key,
        azure_deployment='gpt-4o',  # This refers to your 'gpt-4o' deployment
        api_version='2024-08-01-preview',
        # api_version='2024-02-15-preview',  # Use a recent API version for tool calling capabilities
        temperature=0  # Keep temperature low for deterministic agent behavior
    )
    for task in tasks:
      agent = Agent(
        task=task,
        llm=llm4o,
          tool_calling_method="function_calling",
        # enable_memory=True,
        # browser_session=browser_session,
        # message_context='verify the launch page',
        max_actions_per_step=1,
        max_failures=1,
        enable_memory=True,
        # memory_config={
        #     "max_size": 1000,
        #     "ttl":3600,
        #     "storage_type":"in-memory"
        # },
        controller=controller,
        use_vision=False,
        validate_output=True,

      )

      report_folder= 'Report'
      if not os.path.exists(report_folder):
        os.makedirs(report_folder)
      timestamp= datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
      history: AgentHistoryList = await agent.run(max_steps=10)
      overall_success = history.is_successful()
      print(f"\nOverall Agent Success Status: {overall_success}")
      history_json_string = history.model_dump_json(indent=2)
      filename= f'output_json_{timestamp}.json'
      filepath = os.path.join(report_folder,filename)
      with open(filepath,'w',encoding='utf-8') as f:
        f.write(history_json_string)

if __name__ == '__main__':
    asyncio.run(main())
