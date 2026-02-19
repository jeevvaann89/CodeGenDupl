from typing import Dict
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI
from langchain_openai import AzureOpenAIEmbeddings
import os
from dotenv import load_dotenv
import sys
from textwrap import dedent
import numpy as np
import re


# --- Load environment variables ---
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()

# --- RAG Documents ---
rag_documents = {"Making an IO payment":dedent("""As an IO account holder, you're required to pay off your full statement balance each month. To make this a little easier, we require you to set up automatic payments by default when opening your IO account.

You can choose what day of the month you'd like the payment to process and a primary payment account to pay from. You can also select a secondary account to help cover the difference if your primary account doesn't have enough available funds when the payment is attempted.

You can edit these autopay settings anytime on your Credit Card page as long as you don't currently have a payment due.

Paying off your balance early
If you want to free up some credit outside of your normal autopay schedule, you can make a one-off manual payment any time.

Go to your Credit Card page.
Near the top, select the Pay button.
Select your payment amount and the account you want to pay from, then select Review and Confirm Payment.
     """),
    "password_reset_flow": dedent("""
    ### Password Reset Technical Specification

    **API Endpoint:** POST /api/v1/user/reset_password

    **Request Body:**
    {
      "email": "string"
    }

    **API Response:**
    * **Success (HTTP 200):**
      - Body: {"message": "A password reset link has been sent to your email."}
      - Note: No user ID or personal data is returned for security.
    * **Failure - Invalid Email (HTTP 404):**
      - Body: {"error": "Email not found."}
    * **Failure - Rate Limit (HTTP 429):**
      - Body: {"error": "Too many requests. Please try again later."}

    **UI Behavior:**
    - On success, the 'Reset Password' button is disabled, and a success message appears.
    - On failure, an error message is displayed below the email input field.
    """),
    "user_authentication_schema": dedent("""
    ### User Authentication Data Model

    **User:**
    - id (UUID)
    - email (string, unique, max length 255)
    - username (string, unique, max length 50)
    - password_hash (string)
    - is_active (boolean)
    """)
}

# --- Azure OpenAI Config ---
azure_openai_api_key_gpt35 = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint_gpt35 = os.getenv('AZURE_OPENAI_ENDPOINT')



embeddings = AzureOpenAIEmbeddings(
    model="text-embedding-3-large",  # or "text-embedding-ada-002"
    # azure_endpoint=azure_openai_endpoint,
    api_key=os.getenv('AZURE_OPENAI_KEY_embeddings'),
    azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
    api_version='2024-12-01-preview',
)

document_embeddings = {
    key: np.array(vec)
    for key, vec in zip(
        rag_documents.keys(),
        embeddings.embed_documents(list(rag_documents.values()))
    )
}

# --- Cosine Similarity ---
def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

# --- Embedding-based Retriever ---
def retrieve_relevant_documents(query: str, documents: Dict[str, str]) -> str:
    query_vec = np.array(embeddings.embed_query(query))
    scores = {
        key: cosine_similarity(query_vec, doc_vec)
        for key, doc_vec in document_embeddings.items()
    }
    # Pick top 2 most relevant documents
    top_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:2]
    return "\n\n".join(documents[key] for key, _ in top_docs)

# --- QA Agent Setup ---
manual_test_case_agent = AgnoAgent(
    model=AzureOpenAI(
        # api_key=azure_openai_api_key,
        # azure_endpoint=azure_openai_endpoint,
        api_key=azure_openai_api_key_gpt35,
        azure_endpoint=azure_openai_endpoint_gpt35,
        id='gpt-4o',
        api_version='2024-12-01-preview',
    ),
    markdown=True,
    description=dedent("""
    You are a highly skilled Quality Assurance (QA) expert specializing in
    converting user stories and their acceptance criteria into comprehensive,
    detailed, and industry-standard manual test cases. You are adept at identifying
    and articulating test scenarios, including positive, negative, edge, and boundary
    cases, and presenting them in a structured, clear, and actionable format suitable
    for manual execution and serving as a strong basis for automation script development.
    You understand the importance of traceability between test cases and requirements.
    """),
    instructions=dedent("""
    Analyze the provided user story and any additional context (RAG documents),
    paying close attention to its acceptance criteria.
    Your goal is to generate a set of comprehensive, detailed, and industry-standard
    manual test cases that directly verify the functionality described in the user
    story and its acceptance criteria.

    ---
    **RAG Documents (Context):**
    {rag_context}
    ---

    **User Story to Test:**
    {user_story}
    """),
    expected_output=dedent("""\
    ```markdown
    ### Manual Test Cases for [User Story Summary/Title]

    | Test Case ID | Test Case Title | Description | Preconditions | Test Steps | Expected Result | Test Data | Priority | Status | Postconditions |
    |---|---|---|---|---|---|---|---|---|---|
    | TC_US_[ID]_001 | [Clear and Actionable Title for Scenario 1] | Verifies [specific aspect] based on [User Story/Acceptance Criterion reference]. | [Necessary setup/state] | 1. [Step 1]\\n2. [Step 2]\\n3. [Step 3]... | [Exact expected outcome] | [Specific test data used] | [High/Medium/Low] | Not Executed | [Optional cleanup/state] |
    | TC_US_[ID]_002 | [Clear and Actionable Title for Scenario 2] | Verifies [another aspect] based on [User Story/Acceptance Criterion reference], covering a [negative/edge/boundary] case. | [Necessary setup/state] | 1. [Step 1]\\n2. [Step 2]... | [Expected outcome] | [Test data] | [Priority] | Not Executed | [Cleanup] |
    ... (Include test cases for all relevant positive, negative, edge, and boundary scenarios)
    ```
    Return ONLY the markdown content for the manual test cases, adhering to the specified table format and column headers.
    """),
)

def extract_test_steps1(markdown_table: str) -> str:
    if not markdown_table:
        return ""

    # Split lines and drop code fences
    raw_lines = [line for line in markdown_table.strip().split('\n')
                 if not line.strip().startswith("```")]

    # Find first table line (header starts with |)
    table_start = next((i for i, line in enumerate(raw_lines) if line.strip().startswith("|")), None)
    if table_start is None:
        return "Error: No table found in the markdown text."

    # Work only with the table part
    lines = raw_lines[table_start:]

    # Stop at first non-table line
    table_lines = []
    for line in lines:
        if line.strip().startswith("|"):
            table_lines.append(line)
        else:
            break

    if len(table_lines) < 2:
        return "Error: Markdown table is not valid or complete."

    # Parse header
    header_line = table_lines[0].strip('|')
    headers = [h.strip() for h in header_line.split('|')]

    try:
        steps_index = headers.index("Test Steps")
    except ValueError:
        clean_headers = [h.replace(' ', '').lower() for h in headers]
        try:
            steps_index = clean_headers.index("teststeps")
        except ValueError:
            return f"Error: 'Test Steps' column not found in headers -> {headers}"

    # Parse data rows (skip header + separator)
    steps_content = []
    for i, line in enumerate(table_lines[2:], start=3):
        cols = [c.strip() for c in line.strip('|').split('|')]
        if len(cols) > steps_index:
            step_text = cols[steps_index].replace('\\n', '\n').strip()
            if step_text:
                steps_content.append(step_text)
        else:
            return f"Error: Malformed row at line {i}. Expected {steps_index+1} cols but found {len(cols)}."

    return "\n\n".join(steps_content)
def extract_test_steps_array(markdown_table: str) -> list[str]:
    if not markdown_table:
        return []

    # Split lines and drop code fences
    raw_lines = [line for line in markdown_table.strip().split('\n')
                 if not line.strip().startswith("```")]

    # Find first table line (header starts with |)
    table_start = next((i for i, line in enumerate(raw_lines) if line.strip().startswith("|")), None)
    if table_start is None:
        return ["Error: No table found in the markdown text."]

    # Work only with the table part
    lines = raw_lines[table_start:]

    # Stop at first non-table line
    table_lines = []
    for line in lines:
        if line.strip().startswith("|"):
            table_lines.append(line)
        else:
            break

    if len(table_lines) < 2:
        return ["Error: Markdown table is not valid or complete."]

    # Parse header
    header_line = table_lines[0].strip('|')
    headers = [h.strip() for h in header_line.split('|')]

    try:
        steps_index = headers.index("Test Steps")
    except ValueError:
        clean_headers = [h.replace(' ', '').lower() for h in headers]
        try:
            steps_index = clean_headers.index("teststeps")
        except ValueError:
            return [f"Error: 'Test Steps' column not found in headers -> {headers}"]

    # Try to find the preconditions column, but handle if it's not present
    preconditions_index = -1
    try:
        preconditions_index = headers.index("Preconditions")
    except ValueError:
        try:
            preconditions_index = headers.index("Prerequisites")
        except ValueError:
            pass  # Preconditions column is not present

    # Parse data rows (skip header + separator)
    test_content_list = []
    for i, line in enumerate(table_lines[2:], start=3):
        cols = [c.strip() for c in line.strip('|').split('|')]
        if len(cols) > steps_index:
            step_text = cols[steps_index].replace('\\n', '\n').strip()

            combined_text = ""
            if preconditions_index != -1 and len(cols) > preconditions_index:
                precondition_text = cols[preconditions_index].replace('\\n', '\n').strip()
                if precondition_text:
                    combined_text = f"{precondition_text}\n\n"

            combined_text += step_text

            if step_text:
                test_content_list.append(combined_text)
        else:
            return [f"Error: Malformed row at line {i}. Expected {steps_index + 1} cols but found {len(cols)}."]

    return test_content_list

def extract_test_steps(markdown_table: str) -> str:
    if not markdown_table:
        return ""

    # Split lines and drop code fences
    raw_lines = [line for line in markdown_table.strip().split('\n')
                 if not line.strip().startswith("```")]

    # Find first table line (header starts with |)
    table_start = next((i for i, line in enumerate(raw_lines) if line.strip().startswith("|")), None)
    if table_start is None:
        return "Error: No table found in the markdown text."

    # Work only with the table part
    lines = raw_lines[table_start:]

    # Stop at first non-table line
    table_lines = []
    for line in lines:
        if line.strip().startswith("|"):
            table_lines.append(line)
        else:
            break

    if len(table_lines) < 2:
        return "Error: Markdown table is not valid or complete."

    # Parse header
    header_line = table_lines[0].strip('|')
    headers = [h.strip() for h in header_line.split('|')]

    try:
        steps_index = headers.index("Test Steps")
    except ValueError:
        clean_headers = [h.replace(' ', '').lower() for h in headers]
        try:
            steps_index = clean_headers.index("teststeps")
        except ValueError:
            return f"Error: 'Test Steps' column not found in headers -> {headers}"

    # Try to find the preconditions column, but handle if it's not present
    preconditions_index = -1
    try:
        preconditions_index = headers.index("Preconditions")
    except ValueError:
        try:
            preconditions_index = headers.index("Prerequisites")
        except ValueError:
            pass  # Preconditions column is not present, just extract steps

    # Parse data rows (skip header + separator)
    test_content_list = []
    for i, line in enumerate(table_lines[2:], start=3):
        cols = [c.strip() for c in line.strip('|').split('|')]
        if len(cols) > steps_index:
            step_text = cols[steps_index].replace('\\n', '\n').strip()

            # Combine preconditions with steps if the column was found and has content
            combined_text = ""
            if preconditions_index != -1 and len(cols) > preconditions_index:
                precondition_text = cols[preconditions_index].replace('\\n', '\n').strip()
                if precondition_text:
                    combined_text = f"{precondition_text}\n\n"

            combined_text += f"{step_text}"

            if step_text:
                test_content_list.append(combined_text)
        else:
            return f"Error: Malformed row at line {i}. Expected {steps_index + 1} cols but found {len(cols)}."

    return "\n\n".join(test_content_list)

# --- Main Execution ---
def main():
    try:
        user_story = dedent("""
        user navigates to https://demo.mercury.com/accounts/credit and do payment transaction from the balance
        """)

        rag_context = retrieve_relevant_documents(user_story, rag_documents)

        final_prompt = manual_test_case_agent.instructions.format(
            rag_context=rag_context,
            user_story=user_story
        )

        print("Running agent with augmented prompt...\n")
        test_cases = manual_test_case_agent.run(final_prompt)
        print(test_cases.content)
        teststeps = extract_test_steps(test_cases.content)
        print(teststeps)

    except Exception as e:
        print(f"An error occurred: {str(e)}")


if __name__ == "__main__":
    main()
