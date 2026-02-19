import os
import sys
from dotenv import load_dotenv
from pathlib import Path
import re
import asyncio
import json
import uuid
import openai
import anthropic

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient

# Append project root to sys.path to find necessary modules
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.append(str(project_root))

# Load environment variables from a .env file
load_dotenv()


# --- AIIntegration Class ---
# This class handles all AI/LLM interactions for self-healing.
class AIIntegration:
    """
    AI Integration Class - Handles all AI/LLM interactions for self-healing.
    Supports multiple AI providers and intelligent test analysis.
    """

    def __init__(self, options=None):
        if options is None:
            options = {}

        self.options = {
            "provider": 'openai',
            "model": 'gpt-4',
            "temperature": 0.1,
            "max_tokens": 2000,
            "enable_learning": True,
            "learning_data_path": './data/learning',
            **options
        }

        self.clients = {}
        self.learning_data = []
        self.patterns = {}
        self._initialize_clients()

    def _initialize_clients(self):
        """
        Initializes AI clients based on the specified provider.
        """
        provider = self.options["provider"]
        if provider in ['openai', 'anthropic']:
            try:
                if provider == 'openai':
                    api_key = os.environ.get('OPENAI_API_KEY') or self.options.get('api_key')
                    if not api_key:
                        raise ValueError('OPENAI_API_KEY environment variable or api_key option is missing.')
                    self.clients['openai'] = openai.OpenAI(api_key=api_key)
                elif provider == 'anthropic':
                    api_key = os.environ.get('ANTHROPIC_API_KEY') or self.options.get('api_key')
                    if not api_key:
                        raise ValueError('ANTHROPIC_API_KEY environment variable or api_key option is missing.')
                    self.clients['anthropic'] = anthropic.Anthropic(api_key=api_key)
            except Exception as e:
                print(f"Warning: Failed to initialize {provider} client: {e}")

    async def initialize(self):
        """
        Initializes AI integration, including loading learning data.
        """
        if self.options["enable_learning"]:
            await self._load_learning_data()

    async def analyze_test(self, test_function, test_data):
        """
        Analyzes a test for potential issues using AI.
        """
        analysis_id = str(uuid.uuid4())

        try:
            prompt = self._build_test_analysis_prompt(test_function, test_data)
            response = await self._call_ai(prompt)

            analysis = {
                "id": analysis_id,
                "test_function": str(test_function),
                "test_data": test_data,
                "potential_issues": self._parse_ai_response(response, 'potentialIssues'),
                "recommendations": self._parse_ai_response(response, 'recommendations'),
                "confidence": self._parse_ai_response(response, 'confidence'),
                "risk_level": self._assess_risk_level(response)
            }
            return analysis
        except Exception as e:
            print(f"Error: Test analysis failed: {e}")
            return {
                "id": analysis_id,
                "potential_issues": [],
                "recommendations": [],
                "confidence": 0,
                "risk_level": "unknown"
            }

    async def generate_healing_strategies(self, error, context):
        """
        Generates healing strategies using AI.
        """
        prompt = self._build_healing_prompt(error, context)

        try:
            response = await self._call_ai(prompt)
            strategies = self._parse_healing_strategies(response)

            return self._rank_strategies(strategies, context)
        except Exception as e:
            print(f"Error: Healing strategy generation failed: {e}")
            return []

    async def heal_test_data(self, test_data, error):
        """
        Heals test data using AI.
        """
        prompt = f"""
Test data failed with error: {str(error)}

Current test data: {json.dumps(test_data, indent=2)}

Generate corrected test data that should work. Return only valid JSON.
"""
        try:
            response = await self._call_ai(prompt)
            return json.loads(response)
        except Exception as e:
            print(f"Error: Test data healing failed: {e}")
            return test_data

    async def learn_from_test(self, result, test_context):
        """
        Learns from test execution results.
        """
        if not self.options["enable_learning"]:
            return

        learning_entry = {
            "id": str(uuid.uuid4()),
            "test_context": test_context,
            "result": result,
            "patterns": self._extract_patterns(result),
            "success": result.get("success", False)
        }
        self.learning_data.append(learning_entry)

        await self._update_patterns(learning_entry)

        if len(self.learning_data) % 10 == 0:
            await self._save_learning_data()

    async def generate_alternative_locators(self, element_description, page_source, current_locator):
        """
        Generates alternative locators using AI.
        """
        prompt = self._build_locator_generation_prompt(element_description, page_source, current_locator)

        try:
            response = await self._call_ai(prompt)
            return self._parse_locators(response)
        except Exception as e:
            print(f"Error: Locator generation failed: {e}")
            return []

    async def analyze_api_schema_changes(self, old_schema, new_schema, test_endpoint):
        """
        Analyzes API schema changes using AI.
        """
        prompt = self._build_schema_analysis_prompt(old_schema, new_schema, test_endpoint)

        try:
            response = await self._call_ai(prompt)
            return self._parse_schema_changes(response)
        except Exception as e:
            print(f"Error: Schema analysis failed: {e}")
            return {"changes": [], "impact": "unknown"}

    async def _call_ai(self, prompt):
        """
        Calls the appropriate AI provider with the given prompt.
        """
        provider = self.options["provider"]
        if provider == 'openai':
            client = self.clients.get('openai')
            if not client:
                raise RuntimeError('OpenAI client not initialized.')
            completion = client.chat.completions.create(
                model=self.options["model"],
                messages=[
                    {"role": "system",
                     "content": "You are an expert test automation engineer specializing in self-healing test frameworks. Provide precise, actionable responses."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.options["temperature"],
                max_tokens=self.options["max_tokens"]
            )
            content = completion.choices[0].message.content
            if not content:
                raise RuntimeError('No content received from OpenAI.')
            return content
        elif provider == 'anthropic':
            client = self.clients.get('anthropic')
            if not client:
                raise RuntimeError('Anthropic client not initialized.')
            completion = client.messages.create(
                model='claude-3-sonnet-20240229',
                max_tokens=self.options["max_tokens"],
                messages=[{"role": "user", "content": prompt}]
            )
            content = completion.content[0].text
            if not content:
                raise RuntimeError('No content received from Anthropic.')
            return content
        else:
            raise ValueError(f"AI provider {provider} not supported.")

    def _build_test_analysis_prompt(self, test_function, test_data):
        """
        Builds the prompt for test analysis.
        """
        return f"""
Analyze this test function for potential issues and provide recommendations:

Test Function:
{test_function}

Test Data:
{json.dumps(test_data, indent=2)}

Please provide:
1. Potential issues (array of strings)
2. Recommendations (array of strings)
3. Confidence level (0-100)
4. Risk assessment (low/medium/high)

Format your response as JSON with these exact keys: potentialIssues, recommendations, confidence, riskLevel.
"""

    def _build_healing_prompt(self, error, context):
        """
        Builds the prompt for healing strategy generation.
        """
        return f"""
A test failed with this error: {str(error)}

Context:
- Test Type: {context.get('test_type', 'unknown')}
- Page URL: {context.get('page_url', 'unknown')}
- Element: {context.get('element', 'unknown')}
- Error Stack: {context.get('error_stack', 'not available')}

Generate healing strategies to fix this test. Consider:
1. Locator alternatives
2. Wait strategies
3. Element state checks
4. Page navigation
5. Data adjustments

IMPORTANT: Return ONLY a valid JSON array with this exact format:
[
  {{
    "strategy": "locator_healing",
    "description": "Try alternative CSS selectors",
    "implementation": "return {{ 'success': True, 'locator': '#alternative-selector' }}",
    "confidence": 80
  }},
  {{
    "strategy": "wait_healing",
    "description": "Add explicit wait for element",
    "implementation": "time.sleep(2); return {{ 'success': True }}",
    "confidence": 70
  }}
]

Do not include any text before or after the JSON array.
"""

    def _build_locator_generation_prompt(self, element_description, page_source, current_locator):
        """
        Builds the prompt for locator generation.
        """
        return f"""
Generate alternative locators for this element:

Element Description: {element_description}
Current Locator: {current_locator}
Page Source (first 2000 chars): {page_source[:2000]}

Provide multiple locator strategies:
1. CSS selectors
2. XPath expressions
3. Text-based selectors
4. Attribute-based selectors

Format as JSON array with: type, selector, confidence, description.
"""

    def _build_schema_analysis_prompt(self, old_schema, new_schema, test_endpoint):
        """
        Builds the prompt for schema analysis.
        """
        return f"""
Analyze API schema changes and their impact on testing:

Endpoint: {test_endpoint}
Old Schema: {json.dumps(old_schema, indent=2)}
New Schema: {json.dumps(new_schema, indent=2)}

Identify:
1. Breaking changes
2. New fields
3. Removed fields
4. Modified fields
5. Impact on existing tests

Format as JSON with: changes, impact, recommendations.
"""

    def _parse_ai_response(self, response, field):
        """
        Parses AI response for a specific JSON field.
        """
        try:
            parsed = json.loads(response)
            return parsed.get(field) or []
        except (json.JSONDecodeError, TypeError):
            return []

    def _parse_healing_strategies(self, response):
        """
        Parses healing strategies from AI response, handling JSON and text fallbacks.
        """
        try:
            parsed = json.loads(response)
            if isinstance(parsed, list):
                return parsed
        except (json.JSONDecodeError, TypeError):
            pass

        strategies = []
        strategy_patterns = [
            re.compile(r'locator.*healing', re.IGNORECASE),
            re.compile(r'wait.*strategy', re.IGNORECASE),
            re.compile(r'element.*state', re.IGNORECASE),
            re.compile(r'navigation.*healing', re.IGNORECASE),
            re.compile(r'data.*adjustment', re.IGNORECASE)
        ]

        for pattern in strategy_patterns:
            if pattern.search(response):
                strategies.append({
                    "strategy": self._extract_strategy_name(response, pattern),
                    "description": self._extract_description(response, pattern),
                    "implementation": self._generate_basic_implementation(pattern),
                    "confidence": 70
                })

        if not strategies:
            return [
                {"strategy": "locator_healing", "description": "Try alternative locators",
                 "implementation": "return {'success': True, 'locator': '#alternative-selector'}", "confidence": 60},
                {"strategy": "wait_healing", "description": "Add explicit wait",
                 "implementation": "time.sleep(2); return {'success': True}", "confidence": 60}
            ]
        return strategies

    def _extract_strategy_name(self, response, pattern):
        """
        Extracts strategy name from response based on a pattern.
        """
        if pattern.search('locator'):
            return 'locator_healing'
        if pattern.search('wait'):
            return 'wait_healing'
        if pattern.search('element'):
            return 'element_state_healing'
        if pattern.search('navigation'):
            return 'navigation_healing'
        if pattern.search('data'):
            return 'data_healing'
        return 'generic_healing'

    def _extract_description(self, response, pattern):
        """
        Extracts a description line from the response.
        """
        for line in response.split('\n'):
            if pattern.search(line):
                return line.strip()
        return 'AI-generated healing strategy'

    def _generate_basic_implementation(self, pattern):
        """
        Generates a basic implementation string for a given strategy type.
        """
        if pattern.search('locator'):
            return 'return {{ "success": True, "locator": "#alternative-selector" }}'
        if pattern.search('wait'):
            return 'time.sleep(2); return {{ "success": True }}'
        if pattern.search('element'):
            return 'element.scroll_into_view(); return {{ "success": True }}'
        if pattern.search('navigation'):
            return 'page.reload(); return {{ "success": True }}'
        if pattern.search('data'):
            return 'return {{ "success": True, "healed_data": test_data }}'
        return 'return {{ "success": True }}'

    def _parse_locators(self, response):
        """
        Parses locator data from AI response.
        """
        try:
            if not response:
                print('Warning: No response received for locator generation.')
                return []

            parsed = json.loads(response)
            if isinstance(parsed, list):
                return parsed
            return []
        except (json.JSONDecodeError, TypeError) as e:
            print(f'Warning: Failed to parse AI response for locators: {e}')
            return []

    def _parse_schema_changes(self, response):
        """
        Parses schema changes from AI response.
        """
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"changes": [], "impact": "unknown"}

    def _assess_risk_level(self, response):
        """
        Assesses risk level from AI response based on keywords.
        """
        risk_keywords = {
            "high": ['critical', 'breaking', 'failure', 'error'],
            "medium": ['warning', 'caution', 'potential'],
            "low": ['minor', 'safe', 'stable']
        }

        lower_response = response.lower()

        for level, keywords in risk_keywords.items():
            if any(keyword in lower_response for keyword in keywords):
                return level

        return 'unknown'

    def _rank_strategies(self, strategies, context):
        """
        Ranks healing strategies by likelihood of success.
        """
        ranked = [
            {**s, "score": self._calculate_strategy_score(s, context)}
            for s in strategies
        ]
        return sorted(ranked, key=lambda x: x["score"], reverse=True)

    def _calculate_strategy_score(self, strategy, context):
        """
        Calculates a score for a given strategy.
        """
        score = strategy.get("confidence", 50)

        historical_success = self._get_historical_success_rate(strategy["strategy"])
        score += historical_success * 20

        context_similarity = self._calculate_context_similarity(context)
        score += context_similarity * 10

        return min(100, score)

    def _get_historical_success_rate(self, strategy_type):
        """
        Gets the historical success rate for a strategy.
        """
        relevant_entries = [e for e in self.learning_data if strategy_type in e.get("patterns", [])]

        if not relevant_entries:
            return 0.5

        successful_entries = [e for e in relevant_entries if e.get("success", False)]
        return len(successful_entries) / len(relevant_entries)

    def _calculate_context_similarity(self, current_context):
        """
        Calculates context similarity with historical data.
        """
        similar_entries = [e for e in self.learning_data if
                           e.get("test_context", {}).get("test_type") == current_context.get("test_type") and e.get(
                               "test_context", {}).get("page_url") == current_context.get("page_url")]

        return 0.8 if similar_entries else 0.3

    def _extract_patterns(self, result):
        """
        Extracts patterns from a test result.
        """
        patterns = []
        if "healing_attempts" in result:
            patterns.extend([attempt.get("strategy") for attempt in result["healing_attempts"]])

        if "error" in result:
            error_type = self._classify_error(result["error"])
            patterns.append(f"error_{error_type}")

        return patterns

    def _classify_error(self, error):
        """
        Classifies the error type based on the message.
        """
        error_message = str(error).lower()

        if 'element not found' in error_message:
            return 'element_not_found'
        if 'timeout' in error_message:
            return 'timeout'
        if 'network' in error_message:
            return 'network'
        if 'assertion' in error_message:
            return 'assertion'

        return 'unknown'

    async def _update_patterns(self, learning_entry):
        """
        Updates pattern statistics based on a new learning entry.
        """
        patterns = learning_entry.get("patterns", [])
        for pattern in patterns:
            self.patterns.setdefault(pattern, {"count": 0, "successes": 0})

            self.patterns[pattern]["count"] += 1
            if learning_entry["success"]:
                self.patterns[pattern]["successes"] += 1

    async def _load_learning_data(self):
        """
        Loads learning data from a JSON file.
        """
        data_path = os.path.join(self.options["learning_data_path"], 'learning.json')
        if os.path.exists(data_path):
            try:
                with open(data_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.learning_data = data.get("learning_data", [])
                    self.patterns = {p[0]: p[1] for p in data.get("patterns", [])}
            except (IOError, json.JSONDecodeError) as e:
                print(f"Warning: Failed to load learning data: {e}")

    async def _save_learning_data(self):
        """
        Saves learning data to a JSON file.
        """
        try:
            os.makedirs(self.options["learning_data_path"], exist_ok=True)
            data_path = os.path.join(self.options["learning_data_path"], 'learning.json')
            data = {
                "learning_data": self.learning_data,
                "patterns": list(self.patterns.items()),
                "last_updated": os.path.getmtime(data_path) if os.path.exists(data_path) else None
            }
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
        except IOError as e:
            print(f"Error: Failed to save learning data: {e}")

    async def cleanup(self):
        """
        Cleans up resources, saving learning data if enabled.
        """
        if self.options["enable_learning"] and self.learning_data:
            await self._save_learning_data()


# --- Main application logic ---
async def main():
    """
    Sets up and runs the Autogen agent application with an interactive console.
    """
    # Load Azure OpenAI credentials from environment variables
    azure_openai_api_key = os.getenv('AZURE_OPENAI_KEY_gpt4')
    azure_openai_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')

    # 1. Check for required environment variables
    if not azure_openai_api_key or not azure_openai_endpoint:
        print("Error: Missing AZURE_OPENAI_KEY_gpt4 or AZURE_OPENAI_ENDPOINT environment variables.")
        print("Please ensure your .env file is configured correctly.")
        return

    try:
        # 2. Instantiate the Azure OpenAI client for the AssistantAgent
        client = AzureOpenAIChatCompletionClient(
            api_key=azure_openai_api_key,
            azure_endpoint=azure_openai_endpoint,
            model="gpt-4",  # Replace with your actual model deployment name
            api_version="2024-02-15-preview"  # Use the appropriate API version
        )

        # 3. Instantiate the AssistantAgent
        assistant = AssistantAgent(
            name="Assistant",
            llm_client=client,
            system_message="You are a helpful AI assistant. Answer user questions concisely."
        )

        # --- Example Usage of AIIntegration Class ---
        # 4. Instantiate the AI Integration class. We'll use the same Azure key
        #    since it's compatible with OpenAI's API format.
        print("Initializing AI Integration class...")
        ai_integration = AIIntegration(options={
            "provider": "openai",
            "model": "gpt-4",
            "api_key": azure_openai_api_key,
            "enable_learning": False
        })
        await ai_integration.initialize()

        # 5. Run a mock test analysis to demonstrate the class's functionality
        print("\nRunning a sample test analysis...")
        mock_test_function = """
def test_login():
    # ... test steps ...
    assert page.url == 'https://example.com/dashboard'
"""
        mock_test_data = {"username": "testuser", "password": "testpassword"}
        analysis = await ai_integration.analyze_test(mock_test_function, mock_test_data)
        print("Test Analysis Result:")
        print(json.dumps(analysis, indent=2))

        # 6. Start the interactive chat with the Autogen assistant
        print("\n--- Now entering interactive chat mode with the AssistantAgent ---")
        console = Console()
        print("Hello! I am an AI assistant powered by Azure OpenAI. How can I help you today?")
        console.start_chat(assistant, message_history=[])

    except Exception as e:
        print(f"An error occurred: {e}")
        print("Please check your configuration and network connection.")


if __name__ == "__main__":
    asyncio.run(main())
