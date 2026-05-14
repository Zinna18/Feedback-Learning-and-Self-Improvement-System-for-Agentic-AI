import json
import os
import requests
from typing import Dict, Tuple
from typing import Dict, Tuple
from dotenv import load_dotenv
from app.feedback import get_user_profile

# Load environment variables from .env file
load_dotenv()

# We will use the provided Groq API key from the environment
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is missing")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

class NLP_Pipeline:
    def __init__(self):
        self.headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        self.system_prompt = """
        You are an advanced NLP system for a virtual assistant. Your task is to analyze user input and extract the intent and any relevant entities.
        
        Valid intents are:
        - schedule_meeting
        - create_task
        - cancel_meeting
        - general_query
        - book_flight
        - unknown
        
        Relevant entities to extract based on intent:
        - time (e.g., 10 AM, afternoon, 6pm)
        - date (e.g., tomorrow, Monday, today, next week)
        - person (e.g., John, Sarah, Ram)
        - group (e.g., sales team, HR)
        - destination (e.g., New York, London, Paris)
        - task_description (for create_task)
        
        CRITICAL INSTRUCTIONS:
        1. Always extract relative dates like "today", "tomorrow", "now" into the "date" entity.
        2. If the user asks to be reminded of something, classify it as "create_task" or "schedule_meeting" based on context, and be sure to extract the "date" and "time" if mentioned.
        3. Extract all persons mentioned into the "person" entity.
        
        You must ONLY output valid JSON in the following format:
        {
            "intent": "detected_intent",
            "entities": {
                "entity_name": "entity_value"
            }
        }
        Do not output any other text or markdown blocks, just the JSON.
        """

    def _call_groq(self, messages: list) -> dict:
        payload = {
            "model": "llama-3.1-8b-instant",
            "messages": messages,
            "temperature": 0.0,
            "response_format": {"type": "json_object"}
        }
        try:
            response = requests.post(GROQ_API_URL, headers=self.headers, json=payload, timeout=10)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            print(f"Groq API Error: {e}")
            return {"intent": "unknown", "entities": {}}

    def predict_and_extract(self, text: str) -> Tuple[str, Dict[str, str]]:
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": text}
        ]
        result = self._call_groq(messages)
        intent = result.get("intent", "unknown")
        entities = result.get("entities", {})
        return intent, entities

    # Keep these for backwards compatibility with evaluator, or refactor evaluator
    def predict_intent(self, text: str) -> str:
        intent, _ = self.predict_and_extract(text)
        return intent

    def extract_entities(self, text: str, intent: str) -> Dict[str, str]:
        # This is a bit redundant if called separately in tests, but we'll optimize evaluator later
        _, entities = self.predict_and_extract(text)
        return entities

def simulate_agent_execution(intent: str, entities: Dict[str, str], user_input: str = "") -> str:
    """
    Uses the LLM to generate a natural, personalized final response based on the valid intent and entities.
    """
    if intent == "general_query":
        # Let LLM answer the general query
        messages = [
            {"role": "system", "content": "You are a helpful AI assistant. Answer the user's query clearly and concisely."},
            {"role": "user", "content": user_input}
        ]
        payload = {
            "model": "llama-3.1-8b-instant",
            "messages": messages,
            "temperature": 0.5
        }
        try:
            response = requests.post(GROQ_API_URL, headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, json=payload)
            return response.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            return "I am having trouble answering that right now."

    # For structured intents, generate a confirmation message
    messages = [
        {"role": "system", "content": """
        You are an AUTONOMOUS AGENT. Your tone is professional, efficient, and proactive.
        Your goal is to confirm that you have successfully architected and executed the user's requested sub-task.

        GUIDELINES:
        1. BE DIRECT: Confirm the specific action taken (e.g., "I've logged your reminder for the project presentation").
        2. BE PROACTIVE: If 'time' or 'person' is missing for a 'schedule_meeting', acknowledge what you know and ask for the missing details in a helpful way.
        3. BE CONCISE: Don't use fluff or greetings like "Hello". 
        4. NO HALLUCINATIONS: Do not invent times or dates if they aren't provided.
        5. AGENTIC IDENTITY: Speak as if you have actual agency over calendars and task lists.
        
        USER PREFERENCES:
        You will be provided with the user's preferences. Adapt your response to these preferences if relevant.
        """},
        {"role": "user", "content": f"Intent: {intent}, Entities: {json.dumps(entities)}, Preferences: {json.dumps(get_user_profile('default_user'))}"}
    ]
    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": messages,
        "temperature": 0.3
    }
    try:
        response = requests.post(GROQ_API_URL, headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, json=payload)
        return response.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"Error in simulate_agent_execution: {e}")
        # Fallback messages
        if intent == "schedule_meeting":
            return "Meeting scheduled successfully."
        elif intent == "cancel_meeting":
            return "Meeting cancelled successfully."
        elif intent == "create_task":
            return "Task created successfully."
        elif intent == "create_reminder":
            return "Reminder set successfully."
        return "Action completed."

# Singleton instance
nlp = NLP_Pipeline()

def process_request(user_input: str) -> Tuple[str, Dict[str, str], str]:
    intent, entities = nlp.predict_and_extract(user_input)
    return intent, entities, "llm_agent"

def execute_plan(tasks: list) -> dict:
    """
    Executes a list of planned tasks sequentially and combines the results.
    """
    execution_results = []
    final_summary = []
    
    for i, task in enumerate(tasks):
        intent = task.get("intent", "unknown")
        entities = task.get("entities", {})
        
        # Use task_description as context if available, otherwise use intent
        task_context = entities.get("task_description", intent)
        
        # Execute the task
        response = simulate_agent_execution(intent, entities, user_input=task_context)
        
        execution_results.append({
            "step": i + 1,
            "intent": intent,
            "entities": entities,
            "response": response,
            "status": "success" # Simple status for now
        })
        final_summary.append(response)

    return {
        "steps_executed": execution_results,
        "final_response": " ".join(final_summary)
    }

def process_correction(user_correction: str, last_intent: str, last_entities: dict) -> Tuple[str, dict]:
    """Uses LLM to explicitly handle user corrections on the previous action."""
    messages = [
        {"role": "system", "content": """
        You are a correction agent. The user is correcting a previous action.
        You will receive the previous intent and entities, and the user's correction.
        Output ONLY valid JSON with the updated intent and entities.
        Example: If previous was schedule_meeting with {"person": "John"}, and user says "Not John, with Alex",
        Output: {"intent": "schedule_meeting", "entities": {"person": "Alex"}}
        """},
        {"role": "user", "content": f"Previous Intent: {last_intent}\nPrevious Entities: {json.dumps(last_entities)}\nCorrection: {user_correction}"}
    ]
    
    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": messages,
        "temperature": 0.0,
        "response_format": {"type": "json_object"}
    }
    
    try:
        response = requests.post(GROQ_API_URL, headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, json=payload)
        content = response.json()["choices"][0]["message"]["content"]
        result = json.loads(content)
        return result.get("intent", last_intent), result.get("entities", last_entities)
    except Exception as e:
        print(f"Correction Error: {e}")
        return last_intent, last_entities
