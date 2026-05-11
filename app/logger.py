import json
import os
from datetime import datetime
from typing import Dict, Any

LOG_FILE = "logs/system_logs.json"

def init_logger():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w') as f:
            json.dump([], f)

def log_interaction(user_input: str, intent: str, entities: Dict[str, str], tool: str, response: str, error: str = None, plan: list = None, steps: list = None):
    init_logger()
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "input": user_input,
        "predicted_intent": intent,
        "extracted_entities": entities,
        "tool_used": tool,
        "final_response": response,
        "error": error,
        "plan": plan,
        "execution_steps": steps
    }
    
    try:
        with open(LOG_FILE, 'r+') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
            data.append(log_entry)
            f.seek(0)
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Failed to log interaction: {e}")

def get_logs() -> list:
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []
