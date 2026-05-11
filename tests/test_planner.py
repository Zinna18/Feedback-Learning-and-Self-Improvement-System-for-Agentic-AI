import sys
import os
import json

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.planner import planner
from app.pipeline import execute_plan

def test_decomposition():
    test_cases = [
        "Schedule meeting with John tomorrow and remind me 1 hour before.",
        "Add task to buy groceries and notify me tonight.",
        "Book a meeting and cancel my evening reminder.",
        "What is the capital of France?" # Single step
    ]

    for i, text in enumerate(test_cases):
        print(f"\n--- Test Case {i+1}: {text} ---")
        plan = planner.plan(text)
        print("Planned Tasks:")
        print(json.dumps(plan, indent=2))
        
        execution = execute_plan(plan)
        print("Execution Result:")
        print(json.dumps(execution, indent=2))

if __name__ == "__main__":
    test_decomposition()
