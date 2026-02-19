import os
import sys
import json
from typing import Dict, Any, Optional, List, Tuple
# RAG specific imports
from langchain_openai import AzureOpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage

# from agno.run import RunStatus
from agno.agent import Agent as AgnoAgent
from agno.models.azure import AzureOpenAI
from langchain_openai import AzureChatOpenAI
from textwrap import dedent
from pydantic import BaseModel, Field, create_model
from typing import get_type_hints
from inspect import signature

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
azure_openai_api_key = os.getenv('AZURE_OPENAI_KEY')
azure_openai_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
# azure_openai_embedding_model = os.getenv('AZURE_OPENAI_EMBEDDING_MODEL_NAME')


# --- 1. RAG Setup: Ingestion and Retrieval Components ---

def get_vector_store():
    """
    Creates and returns a FAISS vector store from a predefined set of documents.
    """
    raw_documents = [
        "User Story: As a registered user, I want to be able to reset my password using my email address, so that I can regain access to my account if I forget my current password. Acceptance Criteria: AC1: The user must provide a registered email address. AC2: A password reset link should be sent to the registered email. AC3: The link should expire after 24 hours. AC4: Clicking the link should take the user to a 'new password' form.",
        "User Story: As a site administrator, I want to be able to disable user accounts, so that I can manage access and security. Acceptance Criteria: AC1: The administrator must be logged in. AC2: An 'unblock' button should appear for disabled accounts. AC3: An email notification should be sent to the user when their account is disabled.",
        "User Story: As a guest user, I want to be able to browse products by category, so that I can easily find what I'm looking for. Acceptance Criteria: AC1: The navigation bar should include a 'Categories' dropdown. AC2: Clicking a category should filter the product list to show only products in that category. AC3: An invalid category URL should show a '404 Page Not Found' error."
    ]
    documents = [Document(page_content=doc) for doc in raw_documents]
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    docs = text_splitter.split_documents(documents)

    embeddings = AzureOpenAIEmbeddings(
        model="text-embedding-3-large",
        # azure_deployment=azure_openai_embedding_model,
        api_version="2024-12-01-preview",
        azure_endpoint="https://techssqes1gpt4.openai.azure.com/",
        api_key="6TO3eP2X4UHJN68Pvog4Mz3oKVXOy5bZy1yPtNyXatLK22LlJrPTJQQJ99BGACYeBjFXJ3w3AAABACOG7F7a"
    )

    vectorstore = FAISS.from_documents(docs, embeddings)
    print("Vector store created successfully.")
    return vectorstore


# Create the vector store once
vectorstore = get_vector_store()
retriever = vectorstore.as_retriever()


# --- 2. Define the tool function and the tool schema ---

def retrieve_rag_context(user_query: str) -> str:
    """
    Retrieves relevant context from a knowledge base to help generate test cases.
    """
    docs = retriever.invoke(user_query)
    context = "\n\n".join([doc.page_content for doc in docs])
    return f"Retrieved Context:\n{context}"


# This Pydantic model describes the input arguments the LLM should provide
class RetrieveRagContextInput(BaseModel):
    user_query: str = Field(description="The user story or query for which to find relevant context.")


# Create the tool as a dictionary
rag_tool_dict = {
    "name": "retrieve_rag_context",
    "description": "Retrieves relevant context from a knowledge base to help generate test cases.",
    "func": retrieve_rag_context,
    "args_schema": RetrieveRagContextInput.model_json_schema()
}

rag_instructions = dedent("""
    Analyze the provided user story.

    **Step 1:** You MUST use the `retrieve_rag_context` tool with the user story as the input to find any relevant information from the knowledge base. This will provide you with additional context, such as related user stories or acceptance criteria.

    **Step 2:** Using the original user story and the retrieved context, generate a set of comprehensive, detailed, and industry-standard manual test cases. Ensure they cover all relevant scenarios as outlined in the provided format.

    **CRITICAL:** Your final output MUST be ONLY the markdown table content. DO NOT provide any commentary, introduction, or description of your plan. Proceed directly to the final action of generating the markdown table as specified in the expected output.
    """)

manual_test_case_agent = AgnoAgent(
    model=AzureOpenAI(
        api_key=azure_openai_api_key,
        azure_endpoint=azure_openai_endpoint,
        id='gpt-35-turbo',
        api_version='2024-12-01-preview',
    ),
    markdown=True,
    description=dedent("""
    You are a highly skilled Quality Assurance (QA) expert specializing in
    converting user stories and their acceptance criteria into comprehensive,
    detailed, and industry-standard manual test cases... (rest of your description)
    """),
    instructions=rag_instructions,
    expected_output=dedent("""
    ```markdown
    ### Manual Test Cases for [User Story Summary/Title]
    | Test Case ID | ... |
    ```
    """),
    # Add the newly created dictionary as the tool
    tools=[rag_tool_dict],
)

# --- 4. Execution with the RAG-enabled agent ---

try:
    final_output = ""
    user_story = "As a registered user, I want to be able to reset my password using my email address, so that I can regain access to my account if I forget my current password."
    for step_response in manual_test_case_agent.run(user_story, timeout=60, stream=True):
        if hasattr(step_response, 'content') and step_response.content:
            final_output += step_response.content

    print("\n--- Final Output ---")
    print(final_output)

except Exception as e:
    print(f"\nAn error occurred: {str(e)}")