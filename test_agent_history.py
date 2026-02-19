import allure
import pytest
import json
import glob
import os

def load_history(file_path):
    with open(file_path, "r") as f:
        return json.load(f)["history"]

# Dynamically collect all scenario_*.json files
scenario_files = glob.glob(os.path.join("reports", "agent_history_scenario_*.json"))

@pytest.mark.parametrize("file", scenario_files)
def test_agent_history(file):
    history = load_history(file)

    with allure.step(f"Processing {os.path.basename(file)}"):
        for idx, step in enumerate(history, start=1):
            state = step["model_output"]["current_state"]
            action = step["model_output"]["action"]
            result = step["result"]

            with allure.step(f"Step {idx}: {state['next_goal']}"):
                allure.attach(
                    json.dumps({
                        "evaluation": state["evaluation_previous_goal"],
                        "memory": state["memory"],
                        "action": action,
                        "result": result
                    }, indent=2),
                    name=f"{os.path.basename(file)}_step_{idx}_details.json",
                    attachment_type=allure.attachment_type.JSON
                )
