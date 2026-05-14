import json
import os
import requests
from typing import List, Dict, Any
from dotenv import load_dotenv
from app.feedback import get_user_profile

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

class TaskPlanner:
    def __init__(self):
        self.headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        self.system_prompt = """
        You are the MASTER AGENTIC PLANNER. Your purpose is to architect a perfect execution plan for any user request, no matter how complex or ambiguous.
        
        GOALS:
        1. DECOMPOSE: Break complex goals into discrete, atomic, and executable sub-tasks.
        2. CONTEXTUALIZE: Use conversation history to resolve ambiguities and fill missing slots (Slot-Filling).
        3. STRUCTURE: Extract every possible entity with clinical precision.

        VALID INTENTS:
        - schedule_meeting: Formal calendar events involving other people.
        - create_reminder: Time-sensitive alerts for the user (e.g., "Set a reminder", "Remind me to...").
        - create_task: General to-dos, notes, or non-time-sensitive items.
        - cancel_meeting: Removing a planned event.
        - general_query: Information retrieval.
        - book_flight: Travel booking.
        - unknown: Undefined requests.

        ENTITIES: [time, date, person, group, destination, task_description]

        AGENTIC LOGIC:
        - "Set a reminder" or "Remind me" is ALWAYS 'create_reminder'.
        - "Schedule a meeting" or "Book a meeting" is ALWAYS 'schedule_meeting'.
        - If multiple actions are requested, decompose them with clinical precision.
        - Output ONLY a JSON object: {"tasks": [{"intent": "...", "entities": {...}}]}

        HISTORY ANALYSIS:
        Prioritize information from history to complete pending tasks.
        
        USER PREFERENCES:
        You will receive a set of user preferences. Apply these preferences to fill in missing details or override defaults if applicable (e.g. preferred meeting time, preferred name).
        """

    def plan(self, user_input: str, history: List[Dict[str, str]] = None) -> List[Dict[str, Any]]:
        # Format history for the prompt
        history_context = ""
        if history:
            history_context = "Conversation History:\n" + "\n".join([f"{m['role'].upper()}: {m.get('text', '')}" for m in history[-5:]])

        preferences = get_user_profile("default_user")
        prefs_context = f"\nUser Preferences: {json.dumps(preferences)}" if preferences else ""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"{history_context}{prefs_context}\n\nNEW USER INPUT: {user_input}"}
        ]
        
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": messages,
            "temperature": 0.0,
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(GROQ_API_URL, headers=self.headers, json=payload, timeout=10)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            result = json.loads(content)
            return result.get("tasks", [])
        except Exception as e:
            print(f"Planner Error: {e}")
            return [{"intent": "unknown", "entities": {}}]

# Singleton instance
planner = TaskPlanner()
