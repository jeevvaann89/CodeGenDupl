import asyncio
import json
import logging
import os
import re
from urllib.parse import urlparse

# Assume AIIntegration exists from the previous code generation
from Aiintegration import  AIIntegration

import time


def get_current_timestamp_ms():
    """
    Returns the current timestamp in milliseconds, which is the
    Python equivalent of JavaScript's `Date.now()`.

    The original `asyncio.current_time_ms()` is not a valid method.
    """
    # time.time() returns the time in seconds since the epoch.
    # We multiply by 1000 to convert it to milliseconds.
    # int() is used to truncate the floating-point number.
    return int(time.time() * 1000)


# Example of how to use this function in a dictionary or object:
example_data = {
    "event": "user_login",
    "timestamp": get_current_timestamp_ms(),
    "user_id": "abc-123"
}

# --- Placeholder Classes for Dependencies ---
class Logger:
    """A basic logging class to mirror the JavaScript version."""

    def __init__(self):
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    def info(self, message, extra=None):
        logging.info(message, extra=extra)

    def warn(self, message):
        logging.warning(message)

    def error(self, message):
        logging.error(message)


class UIHealingStrategies:
    """
    A placeholder class for UI healing strategies.
    In a real application, this would contain the actual
    web automation logic (e.g., using Selenium or Playwright).
    """

    def __init__(self, options=None):
        if options is None:
            options = {}

    async def heal_locator_issue(self, strategy, test_data, context):
        """Mocks healing a locator issue."""
        print(f"Executing locator healing with strategy: {strategy.get('strategy')}")
        if strategy.get('strategy') == 'locator_healing' and context.get('current_locator'):
            # Simulate a successful healing attempt
            return {"success": True, "new_locator": "#healed-locator"}
        return {"success": False, "error": "Mock locator healing failed."}

    async def heal_wait_issue(self, strategy, test_data, context):
        """Mocks healing a wait issue."""
        print("Executing wait healing.")
        # Simulate a successful healing attempt after a delay
        await asyncio.sleep(1)
        return {"success": True}

    async def heal_element_state_issue(self, strategy, test_data, context):
        """Mocks healing an element state issue."""
        print("Executing element state healing.")
        # Simulate successful state healing
        return {"success": True}

    async def heal_navigation_issue(self, strategy, test_data, context):
        """Mocks healing a navigation issue."""
        print("Executing navigation healing.")
        # Simulate successful navigation healing
        return {"success": True}


# --- Healing Engine Class ---
class HealingEngine:
    """
    Healing Engine - Core self-healing logic for test automation.
    Orchestrates healing strategies for UI test failures.
    """

    def __init__(self, options=None):
        if options is None:
            options = {}

        self.options = {
            "max_attempts": 3,
            "timeout": 30000,
            "enable_learning": True,
            "healing_mode": 'aggressive',  # 'conservative', 'aggressive', 'learning'
            **options
        }

        # Initialize dependencies
        self.ai_integration = AIIntegration(options)
        self.ui_healing = UIHealingStrategies(options)
        self.logger = Logger()

        # State management
        self.healing_history = []
        self.patterns = {}
        self.success_rates = {}

    async def initialize(self):
        """Initialize healing engine."""
        await self.ai_integration.initialize()
        await self.load_healing_patterns()
        self.logger.info('Healing engine initialized.')

    async def analyze_error(self, error, context):
        """Analyze error and determine healing strategy."""
        error_type = self.classify_error(error)
        context_data = self.extract_context_data(context)

        self.logger.info(f"Analyzing error: {error_type}", extra={'context': context_data})

        # Get AI-powered analysis
        ai_strategies = await self.ai_integration.generate_healing_strategies(error, context)

        # Get pattern-based strategies
        pattern_strategies = self.get_pattern_based_strategies(error_type, context_data)

        # Combine and rank strategies
        all_strategies = ai_strategies + pattern_strategies
        ranked_strategies = self.rank_strategies(all_strategies, context)

        return {
            "error_type": error_type,
            "context": context_data,
            "strategies": ranked_strategies,
            "timestamp": example_data
        }

    async def apply_healing(self, analysis, test_function, test_data, context={}):
        """Apply healing strategy to fix the test."""
        strategies = analysis.get("strategies", [])

        for strategy in strategies:
            try:
                self.logger.info(f"Applying healing strategy: {strategy.get('strategy')}")

                result = await self.execute_healing_strategy(strategy, test_function, test_data, context)

                if result.get("success"):
                    await self.record_successful_healing(strategy, result)
                    return result

                self.logger.warn(f"Strategy {strategy.get('strategy')} failed: {result.get('error')}")

            except Exception as e:
                self.logger.error(f"Strategy execution error: {e}")

        return {
            "success": False,
            "error": 'All healing strategies failed',
            "strategies": [s.get('strategy') for s in strategies]
        }

    async def execute_healing_strategy(self, strategy, test_function, test_data, context={}):
        """Execute specific healing strategy."""
        strategy_type = strategy.get('strategy', '').lower()

        try:
            if strategy_type == 'locator_healing':
                return await self.ui_healing.heal_locator_issue(strategy, test_data, context)

            elif strategy_type == 'wait_healing':
                return await self.ui_healing.heal_wait_issue(strategy, test_data, context)

            elif strategy_type == 'element_state_healing':
                return await self.ui_healing.heal_element_state_issue(strategy, test_data, context)

            elif strategy_type == 'navigation_healing':
                return await self.ui_healing.heal_navigation_issue(strategy, test_data, context)

            elif strategy_type == 'data_healing':
                return await self.heal_data_issue(strategy, test_data, context)

            else:
                # Custom strategies can be executed here.
                # WARNING: Executing arbitrary code can be a security risk.
                # A safer approach is to have a predefined set of functions.
                print(f"Executing unknown or custom strategy: {strategy_type}")
                return await self.execute_custom_strategy(strategy, test_function, test_data)

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "strategy": strategy_type
            }

    def classify_error(self, error):
        """Classify error type for appropriate healing."""
        error_message = str(error).lower()

        if 'element not found' in error_message or 'selector' in error_message:
            return 'locator_failure'

        if 'timeout' in error_message or 'wait' in error_message:
            return 'wait_failure'

        if 'not visible' in error_message or 'not clickable' in error_message:
            return 'element_state_failure'

        if 'navigation' in error_message or 'page not found' in error_message:
            return 'navigation_failure'

        if 'assertion' in error_message or 'expect' in error_message:
            return 'assertion_failure'

        if 'network' in error_message or 'connection' in error_message:
            return 'network_failure'

        return 'unknown_failure'


    def extract_context_data(self, context):
        """Extract relevant context data."""
        return {
            "test_type": context.get('test_type', 'ui'),
            "page_url": context.get('page_url', ''),
            "element": context.get('element', ''),
            "action": context.get('action', ''),
            "timestamp": example_data,
            "user_agent": context.get('user_agent', ''),
            "viewport": context.get('viewport', {})
        }

    def get_pattern_based_strategies(self, error_type, context):
        """Get pattern-based healing strategies."""
        strategies = []
        matching_patterns = self.find_matching_patterns(error_type, context)

        for pattern_key in matching_patterns:
            strategy = self.patterns.get(pattern_key)
            if strategy:
                strategies.append({
                    "strategy": strategy.get("name"),
                    "description": strategy.get("description"),
                    "implementation": strategy.get("implementation"),
                    "confidence": strategy.get("success_rate", 0.5) * 100,
                    "source": "pattern"
                })

        return strategies

    def find_matching_patterns(self, error_type, context):
        """Find matching patterns for error type and context."""
        patterns = []

        # Direct error type match
        patterns.append(error_type)

        # Context-based patterns
        if context.get('test_type') == 'ui':
            patterns.append(f"ui_{error_type}")

        # Page-specific patterns
        if context.get('page_url'):
            domain = self.extract_domain(context.get('page_url'))
            patterns.append(f"{domain}_{error_type}")

        return patterns

    def extract_domain(self, url):
        """Extract domain from URL."""
        try:
            return urlparse(url).hostname
        except (ValueError, AttributeError):
            return 'unknown'

    def rank_strategies(self, strategies, context):
        """Rank strategies by likelihood of success."""
        scored_strategies = [
            {**s, "score": self.calculate_strategy_score(s, context)}
            for s in strategies
        ]
        return sorted(scored_strategies, key=lambda x: x["score"], reverse=True)

    def calculate_strategy_score(self, strategy, context):
        """Calculate strategy success score."""
        score = strategy.get("confidence", 50)

        # Historical success rate
        historical_rate = self.success_rates.get(strategy.get('strategy'), 0.5)
        score += historical_rate * 30

        # Context similarity bonus
        context_similarity = self.calculate_context_similarity(context)
        score += context_similarity * 20

        return min(100, score)

    def calculate_context_similarity(self, context):
        """Calculate context similarity."""
        similar_contexts = [
            entry for entry in self.healing_history
            if entry.get("context", {}).get('test_type') == context.get('test_type')
               and entry.get("context", {}).get('page_url') == context.get('page_url')
        ]

        return 0.8 if len(similar_contexts) > 0 else 0.3

    async def execute_custom_strategy(self, strategy, test_function, test_data):
        """Execute custom healing strategy."""
        implementation = strategy.get("implementation")

        if not isinstance(implementation, str):
            return {
                "success": False,
                "error": "Custom strategy implementation must be a string.",
                "strategy": strategy.get("strategy")
            }

        try:
            # WARNING: Using exec() is highly discouraged in production code due to security risks.
            # This is provided for demonstration purposes only.
            exec_globals = {"test_data": test_data, "result": {"success": False}, "asyncio": asyncio}
            exec(implementation, exec_globals)
            return exec_globals["result"]
        except Exception as e:
            return {
                "success": False,
                "error": f"Error executing custom strategy: {e}",
                "strategy": strategy.get("strategy")
            }

    async def heal_data_issue(self, strategy, test_data, context={}):
        """Heal data-related issues."""
        try:
            # AI-powered data healing
            healed_data = await self.ai_integration.heal_test_data(test_data, strategy)

            return {
                "success": True,
                "healed_data": healed_data,
                "strategy": strategy.get('strategy'),
                "changes": strategy.get('changes', [])
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "strategy": strategy.get('strategy')
            }

    async def record_successful_healing(self, strategy, result):
        """Record successful healing for learning."""
        healing_record = {
            "timestamp": asyncio.current_time_ms(),
            "strategy": strategy.get("strategy"),
            "success": True,
            "result": result,
            "context": result.get("context", {})
        }

        self.healing_history.append(healing_record)

        # Update success rates (simple moving average)
        current_rate = self.success_rates.get(strategy.get('strategy'), 0.5)
        new_rate = (current_rate + 1) / 2
        self.success_rates[strategy.get('strategy')] = new_rate

        # Update patterns
        await self.update_patterns(strategy, True)

    async def update_patterns(self, strategy, success):
        """Update healing patterns based on results."""
        pattern_key = strategy.get('strategy')

        if pattern_key not in self.patterns:
            self.patterns[pattern_key] = {
                "name": pattern_key,
                "description": strategy.get("description"),
                "implementation": strategy.get("implementation"),
                "success_count": 0,
                "total_count": 0,
                "success_rate": 0.5
            }

        pattern = self.patterns[pattern_key]
        pattern["total_count"] += 1

        if success:
            pattern["success_count"] += 1

        pattern["success_rate"] = pattern["success_count"] / pattern["total_count"]

    async def load_healing_patterns(self):
        """Load healing patterns from storage."""
        data_path = os.path.join(os.getcwd(), 'data', 'patterns.json')

        try:
            if os.path.exists(data_path):
                with open(data_path, 'r') as f:
                    data = json.load(f)
                    self.patterns = data.get("patterns", {})
                    self.success_rates = data.get("success_rates", {})
                    self.healing_history = data.get("healing_history", [])
        except (IOError, json.JSONDecodeError) as e:
            self.logger.warn(f"Failed to load healing patterns: {e}")

    async def save_healing_patterns(self):
        """Save healing patterns to storage."""
        data_path = os.path.join(os.getcwd(), 'data', 'patterns.json')

        try:
            os.makedirs(os.path.dirname(data_path), exist_ok=True)
            data = {
                "patterns": self.patterns,
                "success_rates": self.success_rates,
                "healing_history": self.healing_history[-1000:],
                "last_updated": example_data
            }
            with open(data_path, 'w') as f:
                json.dump(data, f, indent=2)
        except IOError as e:
            self.logger.error(f"Failed to save healing patterns: {e}")

    def get_statistics(self):
        """Get healing statistics."""
        total_attempts = len(self.healing_history)
        successful_healings = len([h for h in self.healing_history if h.get("success")])
        success_rate = (successful_healings / total_attempts) * 100 if total_attempts > 0 else 0

        strategy_stats = {
            strategy: {
                "success_rate": self.success_rates.get(strategy, 0.5) * 100,
                "attempts": len([h for h in self.healing_history if h.get("strategy") == strategy])
            }
            for strategy in self.success_rates
        }

        return {
            "total_attempts": total_attempts,
            "successful_healings": successful_healings,
            "success_rate": success_rate,
            "strategy_stats": strategy_stats,
            "patterns_count": len(self.patterns)
        }

    async def cleanup(self):
        """Cleanup resources."""
        await self.save_healing_patterns()
        await self.ai_integration.cleanup()


# --- Main execution example ---
async def main():
    """Example of how to use the HealingEngine class."""
    healing_engine = HealingEngine()
    await healing_engine.initialize()

    # --- Example 1: Locator failure ---
    print("\n--- Simulating a locator failure ---")
    error = Exception("Element not found: CSS selector 'div#missing-element'")
    context = {
        "test_type": "ui",
        "page_url": "https://example.com/login",
        "element": "Login Button",
        "current_locator": "div#missing-element"
    }

    analysis = await healing_engine.analyze_error(error, context)
    print("Generated Analysis:", json.dumps(analysis, indent=2))
    result = await healing_engine.apply_healing(analysis, None, None, context)
    print("Healing Result:", result)

    # --- Example 2: Wait failure ---
    print("\n--- Simulating a wait failure ---")
    error = Exception("Timeout waiting for element 'div.loading-spinner'")
    context = {
        "test_type": "ui",
        "page_url": "https://example.com/dashboard",
        "element": "Dashboard Content",
        "current_locator": "div.loading-spinner"
    }

    analysis = await healing_engine.analyze_error(error, context)
    print("Generated Analysis:", json.dumps(analysis, indent=2))
    result = await healing_engine.apply_healing(analysis, None, None, context)
    print("Healing Result:", result)

    await healing_engine.cleanup()
    print("\nHealing Engine cleanup complete.")


if __name__ == "__main__":
    asyncio.run(main())
