import shutil

import gradio as gr
import requests
import json
import os
import re
import tempfile
import asyncio
import base64
from typing import Dict, Any, List
import sys
from dotenv import load_dotenv
from browser_use import Browser, Agent as BrowserAgent
import json

from RagPOC import retrieve_relevant_documents, manual_test_case_agent, rag_documents, extract_test_steps

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()
from textwrap import dedent
import asyncio
from browser_use.agent.views import AgentHistoryList
# from browser_use.controller.service import Controller
from dotenv import load_dotenv
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI
from langchain_openai import AzureChatOpenAI
from browser_use import Agent, Controller
from agno_prompts import generate_k6, generate_java_selenium, extract_code_content
from browser_prompts import (
    generate_browser_task
)

azure_openai_api_key = os.getenv('AZURE_OPENAI_KEY_gpt35')
azure_openai_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT_gpt35')
azure_openai_api_key_gpt4 = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint_gpt4 = os.getenv('AZURE_OPENAI_ENDPOINT')
controller = Controller()


# This function calls the Azure OpenAI API to convert text to Gherkin.
# It uses the detailed agent instructions to guide the model's output.
def call_azure_openai_api(prompt_text: str, api_key: str, endpoint: str, model: str) -> str:
    """
    Calls the Azure OpenAI API to generate a Gherkin feature file from a text prompt,
    using a comprehensive set of instructions based on the provided agent persona.
    """
    api_version = '2024-12-01-preview'
    # Construct the URL for the Azure OpenAI chat completions endpoint
    url = f"{endpoint}/openai/deployments/{model}/chat/completions?api-version={api_version}"

    # The prompt is crafted using the provided `description` and `instructions`.
    system_instruction = """
        You are a highly skilled Quality Assurance (QA) expert specializing in
        converting detailed manual test cases (which are derived from user stories and
        acceptance criteria) into comprehensive, well-structured, and human-readable
        Gherkin scenarios and scenario outlines. You understand that Gherkin serves
        as living documentation and a communication tool for the whole team. Your goal
        is to create Gherkin feature files that accurately represent the desired
        behavior, are easy to understand for both technical and non-technical
        stakeholders, and serve as a solid foundation for test automation.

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
        """

    payload = {
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt_text}
        ],
    }

    headers = {'Content-Type': 'application/json', 'api-key': api_key}

    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
        response_json = response.json()

        # Safely access the generated content from the Azure OpenAI response
        text_content = response_json.get('choices', [{}])[0].get('message', {}).get('content', '')

        # Extract the content from the markdown code block
        match = re.search(r'```(?:gherkin|feature)\n(.*?)```', text_content, re.DOTALL)
        if match:
            return match.group(1).strip()

        return text_content.strip()

    except requests.exceptions.RequestException as e:
        return f"An error occurred: {e}"


def prepare_script_content(content: str) -> str:
    """
    Prepares the script content to display in Gradio output textbox.
    Detects language for syntax highlighting (optional).
    """
    normalized_content = content.strip()

    if re.search(r'\b(public|private|protected)\s+(class|interface)\b', normalized_content):
        language = "java"
    elif re.search(r'\bdef\b', normalized_content):
        language = "python"
    elif re.search(r'\bdescribe\b', normalized_content) or re.search(r'\bconsole\.log\s*\(', normalized_content):
        language = "javascript"
    else:
        language = "plain text"

    return f"// Detected Language: {language}\n\n{content}"


gherkhin_agent = AgnoAgent(
    model=AzureOpenAI(
        api_key=azure_openai_api_key,
        azure_endpoint=azure_openai_endpoint,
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


def generate_gherkin(prompt: str, api_key: str, endpoint: str, model: str):
    """
    Main function to generate Gherkin and a report.
    """
    # if not api_key or not endpoint or not model:
    #     return "Please provide a valid API key, endpoint, and model name.", None

    report_text = f"Generating Gherkin feature file for the provided prompt using Azure OpenAI.\n\n"

    try:
        # Step 1: Generate Gherkin from the prompt using the Azure API
        run_response = gherkhin_agent.run(prompt)
        gherkin_content = extract_code_content(run_response.content)

        # Check if the API call was successful
        if gherkin_content.startswith("An error occurred:"):
            return gherkin_content, None

        report_text += "--- Generated Gherkin Feature File ---\n"
        report_text += gherkin_content
        report_text += "\n\n"

        # Step 2: Save content to a temporary file
        with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix=".feature") as gherkin_file:
            gherkin_file.write(gherkin_content)
            gherkin_file_path = gherkin_file.name

        report_text += "You can download the generated file above."

        return gherkin_content, gherkin_file_path

    except Exception as e:
        return f"An unexpected error occurred during generation: {e}", None


# Define the Gradio interface
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# Gherkin and Selenium Script Generator")
    gr.Markdown(
        "Enter your manual test cases below, and the application will convert them into a Gherkin feature file."
    )

    with gr.Row():
        with gr.Column(scale=2):
            prompt_input = gr.Textbox(
                label="Manual Test Cases (Input Prompt)",
                lines=15,
                placeholder="Enter your detailed manual test cases here...",
            )

            with gr.Row():
                api_key_input = gr.Textbox(
                    label="Azure API Key",
                    type="password",
                    placeholder="Enter your API Key...",
                    value=azure_openai_api_key
                )

                endpoint_input = gr.Textbox(
                    label="Azure Endpoint URL",
                    placeholder="e.g., https://your-resource.openai.azure.com/",
                    value=azure_openai_endpoint
                )
                model_input = gr.Textbox(
                    label="Azure Deployment Name",
                    placeholder="e.g., gpt-35-turbo",
                    value="gpt-35-turbo"
                )

            generate_button = gr.Button("Generate Gherkin", variant="primary")

        with gr.Column(scale=1):
            with gr.Group():
                output_report = gr.Textbox(label="Generated Gherkin Feature File", lines=15, interactive=True)
                gherkin_file_output = gr.File(label="Download Gherkin Feature File")

    # Link the button click to the function
    generate_button.click(
        fn=generate_gherkin,
        inputs=[prompt_input, api_key_input, endpoint_input, model_input],
        outputs=[output_report, gherkin_file_output],
    )


def generate_manual_test_cases(user_story_prompt: str):
    """
    Generates manual test cases using RAG context.
    """
    try:
        # Step 1: Retrieve relevant documents based on the user story
        rag_context = retrieve_relevant_documents(user_story_prompt, rag_documents)

        # Step 2: Format the final prompt with the retrieved context
        final_prompt = manual_test_case_agent.instructions.format(
            rag_context=rag_context,
            user_story=user_story_prompt
        )

        # Step 3: Run the agent to generate test cases
        run_response = manual_test_case_agent.run(final_prompt)
        test_case_content = extract_code_content(run_response.content)

        if not test_case_content:
            return "Failed to generate test cases. Please try again with a different prompt."

        return test_case_content

    except Exception as e:
        return f"An unexpected error occurred during test case generation: {e}"


def parse_agent_history(file_path: str) -> str:
    if not os.path.exists(file_path):
        return "No agent history found."

    with open(file_path, "r") as f:
        history_data = json.load(f)

    actions = history_data.get("actions", [])
    errors = history_data.get("errors", [])
    results = history_data.get("results", [])

    report = ["=== Execution Report ==="]

    if actions:
        report.append("\nActions Taken:")
        for i, act in enumerate(actions, 1):
            report.append(f"{i}. {act}")
    else:
        report.append("\nNo actions recorded.")

    if results:
        report.append("\nResults:")
        for res in results:
            report.append(f"- {res}")

    if errors:
        report.append("\nErrors:")
        for err in errors:
            report.append(f"- {err}")

    return "\n".join(report)


def readable_agent_history_report(json_file_path: str) -> str:
    import os
    import json

    if not os.path.exists(json_file_path):
        return f"File not found: {json_file_path}"

    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return f"Failed to load JSON: {e}"

    try:
        steps = data.get("history", [])
        if not steps:
            return "No steps in agent history."

        lines = [f"# Agent Execution History ({len(steps)} steps)\n"]
        for idx, entry in enumerate(steps):
            cs = entry.get('model_output', {}).get('current_state', {})
            url = entry.get('state', {}).get('url', '')
            title = entry.get('state', {}).get('title', '')
            lines.append(f"**Step {idx + 1}:** {cs.get('next_goal', 'No next_goal')}")
            lines.append(f"- URL: {url}")
            lines.append(f"- Title: {title}")
            lines.append(f"- Previous Goal Evaluation: {cs.get('evaluation_previous_goal', '')}")
            lines.append(f"- Memory: {cs.get('memory', '')}")

            acts = entry.get('model_output', {}).get('action', [])
            if acts:
                lines.append(f"- Actions: {acts}")

            for ridx, result in enumerate(entry.get("result", [])):
                success = result.get("success")
                extracted_content = result.get("extracted_content")
                error = result.get("error")
                status = "✅" if success else ("❌" if success is False else "⚪")
                lines.append(f"    [{status}] Result {ridx + 1}")
                if extracted_content:
                    lines.append(f"      → Extracted: {extracted_content}")
                if error:
                    lines.append(f"      → Error: {error}")

            lines.append("")

        return "\n".join(lines)
    except Exception as e:
        return f"Error creating readable report: {e}"


def generate_script(steps, history, script_type: str):
    if script_type == "generate_k6":
        return generate_k6(steps, history)
    elif script_type == "generate_java_selenium":
        return generate_java_selenium(steps, history)
    else:
        raise ValueError(f"Unsupported script type: {script_type}")


def save_script(content, i):
    # try:
    #     shutil.rmtree("Download_Scripts")
    # except Exception as e:
    #     return f"Error deleting files: {e}"
    scripts_dir = os.path.join(os.getcwd(), "Download_Scripts")
    os.makedirs(scripts_dir, exist_ok=True)
    script_file_path = os.path.join(scripts_dir, f"script_{i}.java")

    with open(script_file_path, "w", encoding="utf-8") as f:
        f.write(content)

    return script_file_path


async def execute_steps(steps: str, i: int, script_type: str = "generate_k6"):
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

    llm = AzureChatOpenAI(
        azure_endpoint=azure_openai_endpoint_gpt4,
        api_key=azure_openai_api_key_gpt4,
        azure_deployment='gpt-4o',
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

        )
    history = await agent.run(max_steps=15)
    # print(history.model_outputs())
    # history = await agent.run()

    history_filename = f"agent_history_scenario_{i + 1}.json"
    history_filepath = os.path.join('reports', history_filename)

    history.save_to_file(history_filepath)
    result = history.final_result()

    import json

    index_filepath = os.path.join('reports', 'index.json')

    # Initialize the index data structure
    index_data = {"files": []}

    # Check if index.json already exists and load it
    if os.path.exists(index_filepath):
        with open(index_filepath, 'r') as f:
            try:
                index_data = json.load(f)
            except json.JSONDecodeError:
                # Handle the case where the file is empty or corrupted
                print("Warning: index.json is invalid. Creating a new one.")
                index_data = {"files": []}

    # Add the new filename to the list if it's not already there
    if history_filename not in index_data["files"]:
        index_data["files"].append(history_filename)

    # Save the updated index data back to the file
    with open(index_filepath, 'w') as f:
        json.dump(index_data, f, indent=2)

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
    content = generate_script(steps, history, script_type)
    # content = generate_k6(steps,history)
    # print(content)
    # save_script_content(content)
    script_display = f"// Generated Script\n\n{content}"

    # Return to Gradio
    # return execution_report, script_content
    # with tempfile.NamedTemporaryFile(mode="w+", delete=False, suffix=".java") as f:
    #     f.write(content)
    #     script_file_path = f.name
    script_file_path = save_script(content, i)
    execution_report_text = readable_agent_history_report(history_filename)
    return execution_report_text, script_display, script_file_path


# async def execute_scenarios(steps: str,script_type):
#         # browser = Browser()
#
#         # --- Step 1: Parse multiple scenarios from the input string ---
#         scenarios: List[str] = []
#         current_scenario: List[str] = []
#         for line in steps.split('\n'):
#             if line.strip().startswith('Scenario:'):
#                 if current_scenario:
#                     scenarios.append('\n'.join(current_scenario))
#                 current_scenario = [line]
#             elif current_scenario:
#                 current_scenario.append(line)
#         if current_scenario:
#             scenarios.append('\n'.join(current_scenario))
#
#         for i, scenario in enumerate(scenarios):
#              print(f"--- Executing Scenario {i + 1}/{len(scenarios)} ---")
#              await execute_steps(scenario,i,script_type)


async def execute_scenarios(steps: str, script_type: str):
    scenarios: List[str] = []
    current_scenario: List[str] = []

    # --- Split input into multiple scenarios ---
    for line in steps.split('\n'):
        if line.strip().startswith('Scenario:'):
            if current_scenario:
                scenarios.append('\n'.join(current_scenario))
            current_scenario = [line]
        elif current_scenario:
            current_scenario.append(line)
    if current_scenario:
        scenarios.append('\n'.join(current_scenario))

    # ✅ Initialize so references always exist
    all_reports: List[str] = []
    all_scripts: List[str] = []
    script_file_path: str = None

    # --- Execute each scenario ---
    for i, scenario in enumerate(scenarios):
        print(f"--- Executing Scenario {i + 1}/{len(scenarios)} ---")

        # ✅ execute_steps already returns (report, script, file)
        report, script, file_path = await execute_steps(scenario, i, script_type)

        if report:
            all_reports.append(f"Scenario {i + 1} Report:\n{report}")
        if script:
            all_scripts.append(f"// Scenario {i + 1}\n{script}")
        if file_path:
            script_file_path = file_path  # keep last, or we can merge later

    # ✅ Always return 3 values
    execution_report_text = "\n\n".join(all_reports) if all_reports else "No report generated"
    script_display = "\n\n".join(all_scripts) if all_scripts else "// No script generated"

    return execution_report_text, script_display, script_file_path


def get_base64_image(image_path):
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded_string}"


# Path to your image
image_path = "TCSimage1.png"

# Get the Base64 string
base64_image_data = get_base64_image(image_path)


# def run_execute_steps(gherkin_content: str,script_type):
#     return asyncio.run(execute_scenarios(gherkin_content,script_type))

def run_execute_steps(gherkin_steps, script_type):
    # Call your async executor inside a sync wrapper
    try:
        execution_report, script_display, script_file_path = asyncio.run(
            execute_steps(gherkin_steps, 0, script_type)
        )
        return execution_report, script_display, script_file_path
    except Exception as e:
        return f"Execution failed: {e}", "", None


# Define the paths to the files
REPORTS_DIR = "./reports"
INDEX_JSON_PATH = os.path.join(REPORTS_DIR, "index.json")
INDEX_HTML_PATH = os.path.join(REPORTS_DIR, "index.html")


# 1. Function to get the list of JSON files from index.json
def get_report_files():
    try:
        with open(INDEX_JSON_PATH, "r") as f:
            index_data = json.load(f)
            return index_data.get("files", [])
    except (FileNotFoundError, json.JSONDecodeError):
        # Return an empty list if the file doesn't exist or is invalid
        return []


# def get_report_files():
#     if not os.path.exists(REPORTS_DIR):
#         return []
#     return [f for f in os.listdir(REPORTS_DIR) if f.endswith(".json")]

# 2. Function to load the content of a selected JSON file
def load_json_content(filename):
    if filename:
        file_path = os.path.join(REPORTS_DIR, filename)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"error": "Could not load file or file is not valid JSON."}
    return {}  # Return an empty dictionary if no file is selected


def load_index_html():
    try:
        with open(INDEX_HTML_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "<p>Overall report (index.html) not found.</p>"


def refresh_report_files():
    # dynamically reload JSON files each time
    return [f for f in os.listdir(REPORTS_DIR) if f.endswith(".json")]


# 3. Get the list of files to populate the dropdown
report_files = get_report_files()

# Load index.json to populate dropdown
with open(os.path.join(REPORTS_DIR, "index.json"), "r", encoding="utf-8") as f:
    index_data = json.load(f)


def load_scenario(file_name):
    """Read JSON scenario and render as HTML blocks."""
    try:
        file_path = os.path.join(REPORTS_DIR, file_name)
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        html_content = ""
        for step in data["history"]:
            screenshot_html = ""
            if step.get("state", {}).get("screenshot"):
                screenshot_html = (
                    f'<img style="max-width:300px; max-height:200px; border:1px solid #ccc; '
                    f'border-radius:4px; margin-top:10px;" '
                    f'src="data:image/png;base64,{step["state"]["screenshot"]}" />'
                )

            html_content += f"""
            <div style="background:#fff; border:1px solid #ddd; padding:15px; margin:10px 0; border-radius:6px;">
                <h3>Step {step["metadata"]["step_number"]}</h3>
                <p><strong>Start:</strong> {step["metadata"]["step_start_time"]}</p>
                <p><strong>End:</strong> {step["metadata"]["step_end_time"]}</p>
                <div><strong>Input tokens:</strong> {step["metadata"]["input_tokens"]}</div>
                <p><strong>Evaluation:</strong> {step["model_output"]["current_state"]["evaluation_previous_goal"]}</p>
                <p><strong>Next Goal:</strong> {step["model_output"]["current_state"]["next_goal"]}</p>
                <p><strong>Result:</strong> {"<br>".join([r["extracted_content"] for r in step["result"]])}</p>
                <p><strong>Page:</strong> {step["state"].get("url", "")} ({step["state"].get("title", "")})</p>
                {screenshot_html}
            </div>
            """

        return html_content
    except Exception as e:
        return f"<p style='color:red;'>Error loading {file_name}: {str(e)}</p>"


SCRIPTS_DIR = "Download_Scripts"


# --------- Scripts Viewer ----------
def list_scripts():
    """List available script files in Download_Scripts folder."""
    if not os.path.exists(SCRIPTS_DIR):
        return []
    return [f for f in os.listdir(SCRIPTS_DIR) if os.path.isfile(os.path.join(SCRIPTS_DIR, f))]


def load_script(file_name):
    """Read and return script content."""
    try:
        file_path = os.path.join(SCRIPTS_DIR, file_name)
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error loading {file_name}: {str(e)}"


# ----------------------------
# Gradio UI
# ----------------------------

with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        f"<div style='display: flex; align-items: center; position: relative;'><img src='{base64_image_data}' width='100' height='100'><span style='font-size: 24px; position: absolute; left: 50%; transform: translateX(-50%);'>Gherkin and Script Generator</span></div>")

    with gr.Tabs():
        with gr.Tab("Test case creator"):
            gr.Markdown("Enter a user story to generate a detailed set of test cases in a markdown table.")
            gr.Markdown(
                "### Generate comprehensive test cases from a user story."
            )
            gr.Markdown(
                "This tab uses RAG (Retrieval-Augmented Generation) to pull in relevant context from a knowledge base to create more accurate and detailed test cases."
            )
            with gr.Row():
                with gr.Column(scale=2):
                    user_story_input = gr.Textbox(
                        label="User Story / Requirements",
                        lines=10,
                        placeholder="Enter the user story and acceptance criteria here..."
                    )
                    generate_test_cases_button = gr.Button("Generate Test Cases", variant="primary")

                with gr.Column(scale=1):
                    gr.Markdown("---")
                    gr.Markdown("#### Available Knowledge Documents:")
                    gr.Markdown("- `Making an IO payment`")
                    gr.Markdown("- `password_reset_flow`")
                    gr.Markdown("- `user_authentication_schema`")

            test_case_output = gr.Markdown(
                label="Generated Manual Test Cases",
                elem_classes=["centered-markdown"]
            )

            extracted_steps_output = gr.Textbox(
                label="Extracted Test Steps",
                lines=10,
                interactive=False,
                # visible=False  # Keep hidden, but feeds Tab 2
            )


            # Connect the new button to the new function
            # generate_test_cases_button.click(
            #     fn=generate_manual_test_cases,
            #     inputs=user_story_input,
            #     outputs=test_case_output,
            # )

            def generate_and_extract(user_story):
                manual_cases = generate_manual_test_cases(user_story)
                steps = extract_test_steps(manual_cases)
                return manual_cases, steps


            generate_test_cases_button.click(
                fn=generate_and_extract,
                inputs=user_story_input,
                outputs=[test_case_output, extracted_steps_output],
            )

            # Auto-feed extracted steps into Tab 2's Gherkin input
            extracted_steps_output.change(
                fn=lambda steps: steps,
                inputs=extracted_steps_output,
                outputs=prompt_input
            )

        with gr.Tab("Gherkin Generator"):
            with gr.Row():
                with gr.Column(scale=2):
                    prompt_input = gr.Textbox(
                        label="Test Objective (Input Prompt)",
                        lines=15
                    )

                    with gr.Row():
                        api_key_input = gr.Textbox(label="Azure API Key", type="password")
                        endpoint_input = gr.Textbox(label="Azure Endpoint URL")
                        model_input = gr.Textbox(label="Azure Deployment Name")
                        script_type_radio = gr.Radio(
                            choices=["generate_k6", "generate_java_selenium"],
                            label="Select Script Type",
                            value="generate_k6",  # ✅ must match exactly one of the choices
                            interactive=True  # ✅ allows user selection
                        )
                    generate_button = gr.Button("Generate Gherkin", variant="primary")

                    # ⬇️ New Button for execution
                    execute_button = gr.Button("Execute Gherkin", variant="secondary")

                with gr.Column(scale=1):
                    output_report = gr.Textbox(
                        label="Generated Gherkin Feature File",
                        lines=15,
                        interactive=True
                    )
                    gherkin_file_output = gr.File(label="Download Gherkin Feature File")

        with gr.Tab("Report"):
            with gr.Row():
                scenario_dropdown = gr.Dropdown(
                    choices=index_data["files"],  # from reports/index.json
                    label="Choose a scenario"
                )
                load_btn = gr.Button("Load Scenario", variant="primary")

            html_viewer = gr.HTML()

            load_btn.click(
                fn=load_scenario,
                inputs=scenario_dropdown,
                outputs=html_viewer
            )

        with gr.Tab("Script generator"):
            with gr.Row():
                refresh_btn = gr.Button("🔄 Refresh Script List")
                script_dropdown = gr.Dropdown(
                    choices=list_scripts(),
                    label="Choose a script"
                )
                script_btn = gr.Button("Load Script", variant="primary")
                # script_viewer = gr.Code(language="java", label="Script Content")  # `gr.Code` is great for source code
                # script_viewer = gr.Textbox(lines=30, label="Script Content", interactive=True)
            with gr.Row():
                # 2. Script display (generated script text)
                script_display = gr.Textbox(
                    lines=30,
                    label="Generated Script",
                    interactive=True
                )
            with gr.Row():
                script_viewer = gr.Textbox(
                    lines=30,
                    label="Script Content",
                    interactive=True
                )
                #
                script_btn.click(
                    fn=load_script,
                    inputs=script_dropdown,
                    outputs=script_viewer
                )

                # with gr.Column(scale=1):
                #     gr.Markdown("### Individual Scenario History")

                # script_output = gr.Textbox(
                #     label="Generated Script",
                #     lines=20,
                #     interactive=True
                # )
            refresh_btn.click(fn=list_scripts, outputs=script_dropdown)

            # load selected script
            script_btn.click(fn=load_script, inputs=script_dropdown, outputs=script_viewer)
            script_file_output = gr.File()

    # Step 1: Generate Gherkin
    generate_button.click(
        fn=generate_gherkin,
        inputs=[prompt_input, api_key_input, endpoint_input, model_input],
        outputs=[output_report, gherkin_file_output],
    )

    # Step 2: Execute the generated Gherkin
    # execute_button.click(
    #     fn=lambda steps: asyncio.run(execute_steps(steps)),
    #     inputs=[output_report],
    #     outputs=[execution_report, script_file_output],
    # )

    # execute_button.click(
    #     fn=execute_steps,
    #     inputs=[output_report],
    #     outputs=[execution_report, script_file_output],
    # )
    # execute_button.click(
    #     fn=run_execute_steps,
    #     inputs=[output_report],
    #     outputs=[ script_file_output],
    # )

    # execute_button.click(
    #     fn=run_execute_steps,
    #     inputs=[output_report, script_type_radio],  # <-- include the radio button
    #     outputs=[ script_file_output],
    # )

    execute_button.click(
        fn=run_execute_steps,
        inputs=[prompt_input, script_type_radio],
        outputs=[output_report, script_display, script_file_output]  # must be 3
    )

if __name__ == "__main__":
    demo.launch()
