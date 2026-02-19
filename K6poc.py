from autogen import AssistantAgent, UserProxyAgent
from autogen.coding import LocalCommandLineCodeExecutor

from autogen.coding.docker_commandline_code_executor import DockerCommandLineCodeExecutor
import os, sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()
# Load the LLM configuration from a list.
# The configuration now points to the specific Azure OpenAI endpoint and API version.
# --- Azure OpenAI Config ---
azure_openai_api_key = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')

config_list = [
    {
        "model": "gpt-4o",  # or "gpt-4", "gpt-4-vision-preview"
        "api_key": azure_openai_api_key,
        "base_url": "https://techssqes1gpt4.openai.azure.com/",
        "api_type": "azure",
        "max_tokens": 1000,
        "api_version": "2024-12-01-preview",  # Use a recent API version compatible with function calling
    }
]

# Assistant agent: Generates K6 scripts based on the prompt
# The llm_config now points to the Azure OpenAI configuration list.
assistant = AssistantAgent(
    name="script_generator",
    # system_message="You are a specialized AI designed to generate comprehensive K6 browser automation scripts. The generated script must be runnable and well-commented.",
system_message="""You are an expert K6 browser automation script generator. Your task is to write a complete, runnable K6 script based on the user's instructions.
The script MUST adhere to the following structure and only output the code within a single markdown block. Do not include any additional prose or explanations.

Your script must contain these sections in this exact order:
1.  **Imports:** `import http from "k6/http";`, `import { browser } from "k6/browser";`, and other necessary imports.
2.  **Options:** `export const options = { ... };` with browser configuration.
3.  **Setup Function:** `export function setup() { ... }` for a pre-test check.
4.  **Default Function:** `export default async function() { ... }` containing the main browser automation logic.
The bash script must perform the following actions:
1.  Write the full K6 JavaScript code to a file named 'k6_autogen_test.js'. Use 'cat << EOF > k6_autogen_test.js' to create the file and 'EOF' to close the block.
2.  After creating the file, execute it using the command 'k6 run k6_autogen_test.js'.

The K6 script itself must be well-commented and contain the following sections in this exact order:
- Imports
- Options
- Default function containing the main browser automation logic.

The output must be a single, complete K6 script within a markdown code block (```js ... ```).""",
    llm_config={"config_list": config_list}
)

# User proxy agent: Sends the initial prompt, executes the generated code, and returns the result.
# The executor is configured to use a local directory named 'scripts' for file operations.
executor = LocalCommandLineCodeExecutor(work_dir="scripts")
# executor = DockerCommandLineCodeExecutor(container_name="autogen-docker",
#     work_dir="scripts")
user_proxy = UserProxyAgent(
    name="user_proxy",
    human_input_mode="NEVER", # Set to NEVER for full automation without user intervention
    code_execution_config={"executor": executor}
    # code_execution_config={"use_docker": False}

)

# Engage the conversation with the assistant agent.
# The message now includes all the specific browser actions required.
user_proxy.initiate_chat(
    assistant,
#     message="""Create a K6 browser script that simulates 1 VUs for 30 seconds.
# The script must perform the following actions in sequence on 'https://www.saucedemo.com/':
# user navigates to "https://www.saucedemo.com/" and logs in with username "standard_user" and password "secret_sauce" and click on Login button and verify the "Sauce Labs Backpack" on the page and add to cart "Sauce Labs Backpack" and Go to cart and Verify "Sauce Labs Backpack" appears in the cart
# """
message="""Create a K6 browser script for the following scenario, strictly following the output format described in your system message.

**Scenario:**
- Simulate 1 virtual user (VU) for 30 seconds.
- The script must perform the following actions in sequence on 'https://www.saucedemo.com/':
  1.  Navigate to "https://www.saucedemo.com/".
  2.  Log in with username "standard_user" and password "secret_sauce".
  3.  Click on the Login button.
  4.  Verify that "Sauce Labs Backpack" is visible on the page.
  5.  Add "Sauce Labs Backpack" to the cart.
  6.  Go to the cart page.
  7.  Verify that "Sauce Labs Backpack" appears in the cart.
"""
)
