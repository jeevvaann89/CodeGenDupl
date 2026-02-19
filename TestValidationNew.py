import asyncio
import os
import sys
from textwrap import dedent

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
from VerifyAllureInt import process_agent_history_json
from RagPOC import retrieve_relevant_documents, rag_documents, manual_test_case_agent, extract_test_steps, \
    extract_test_steps_array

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

def process_and_report_history(file_path: str):
    with open(file_path, 'r', encoding='utf-8') as f:
        json_content = f.read()

    summary_text, captured_images = process_agent_history_json(json_content)
    print(summary_text)

    if "\"success\": false" in json_content:
        raise RuntimeError("One or more agent history steps reported failures.")

@pytest.mark.asyncio
async def run_task(task):
    llm4o = AzureChatOpenAI(
        azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
        api_key=os.getenv('AZURE_OPENAI_KEY'),
        azure_deployment='gpt-4o',
        api_version='2024-08-01-preview',
        temperature=0
    )

    agent = Agent(
        task=task,
        llm=llm4o,
        tool_calling_method="function_calling",
        max_actions_per_step=1,
        max_failures=1,
        enable_memory=True,
        controller=controller,
        use_vision=False,
        validate_output=True,
    )

    # Ensure report folder exists
    report_folder = 'Report'
    os.makedirs(report_folder, exist_ok=True)

    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    history: AgentHistoryList = await agent.run(max_steps=10)
    overall_success = history.is_successful()

    print(f"\nTask: {task[:50]}...")  # Show preview of task
    print(f"Overall Agent Success Status: {overall_success}")

    history_json_string = history.model_dump_json(indent=2)
    filename = f'output_json_{timestamp}.json'
    filepath = os.path.join(report_folder, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(history_json_string)

    process_and_report_history(filepath)

@pytest.mark.asyncio
async def main():
    user_story = dedent("""
           user navigates to "https://www.saucedemo.com/" and logs in with username "standard_user" and password "secret_sauce" and click on Login button and verify the "Sauce Labs Backpack" on the page 
           """)

    rag_context = retrieve_relevant_documents(user_story, rag_documents)

    final_prompt = manual_test_case_agent.instructions.format(
        rag_context=rag_context,
        user_story=user_story
    )

    print("Running agent with augmented prompt...\n")
    test_cases = manual_test_case_agent.run(final_prompt)
    # print(test_cases.content)
    teststeps = extract_test_steps_array(test_cases.content)
    print(teststeps)

    tasks = extract_test_steps_array(test_cases.content)
    for task in tasks:
        await run_task(task)

    # test_file_path = os.path.abspath('VerifyAllureInt.py')
    # allure_results_dir = 'allure-results'
    #
    # # Ensure the results directory exists
    # if not os.path.exists(allure_results_dir):
    #     os.makedirs(allure_results_dir)
    #
    # exit_code = pytest.main([
    #     test_file_path,
    #     '--alluredir', allure_results_dir,
    #     '--clean-alluredir'  # Optional: Cleans the results directory before the run
    # ])
    #
    # if exit_code == 0:
    #     print("\nPytest run completed successfully. All tests passed.")
    # else:
    #     print(f"\nPytest run finished with exit code {exit_code}. Some tests failed.")
    #
    # print(f"Allure results saved to: {allure_results_dir}")




if __name__ == '__main__':
    asyncio.run(main())
