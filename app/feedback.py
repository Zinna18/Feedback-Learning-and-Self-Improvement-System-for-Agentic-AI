import json
import os
import requests
import uuid
from datetime import datetime

FEEDBACK_FILE = "data/feedback.json"
PROFILES_FILE = "data/profiles.json"
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

def init_storage():
    os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)
    if not os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, 'w') as f:
            json.dump([], f)
    if not os.path.exists(PROFILES_FILE):
        with open(PROFILES_FILE, 'w') as f:
            json.dump({"default_user": {"preferences": {}}}, f)

def generate_interaction_id():
    return str(uuid.uuid4())

def save_feedback(interaction_id: str, feedback_category: str, feedback_text: str = "", context: dict = None):
    init_storage()
    entry = {
        "timestamp": datetime.now().isoformat(),
        "interaction_id": interaction_id,
        "category": feedback_category,
        "text": feedback_text,
        "context": context or {}
    }
    
    try:
        with open(FEEDBACK_FILE, 'r+') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
            data.append(entry)
            f.seek(0)
            json.dump(data, f, indent=2)
            
        # If there's text, try to extract a preference
        if feedback_text and feedback_category not in ["correct response", "good"]:
            extract_and_update_preference("default_user", feedback_text)
            
    except Exception as e:
        print(f"Failed to save feedback: {e}")

def get_user_profile(user_id: str = "default_user") -> dict:
    init_storage()
    try:
        with open(PROFILES_FILE, 'r') as f:
            data = json.load(f)
            return data.get(user_id, {}).get("preferences", {})
    except Exception:
        return {}

def update_user_profile(user_id: str, new_preferences: dict):
    init_storage()
    try:
        with open(PROFILES_FILE, 'r+') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = {}
                
            if user_id not in data:
                data[user_id] = {"preferences": {}}
                
            data[user_id]["preferences"].update(new_preferences)
            f.seek(0)
            json.dump(data, f, indent=2)
            f.truncate()
    except Exception as e:
        print(f"Failed to update profile: {e}")

def extract_and_update_preference(user_id: str, text: str):
    """Uses LLM to extract a preference key-value pair from user feedback text"""
    if not GROQ_API_KEY:
        return
        
    messages = [
        {"role": "system", "content": '''
        You are an AI that extracts user preferences from feedback.
        If the user says "prefer morning", you should output JSON: {"preferred_time": "morning"}
        If the user says "Call me Alex instead of John", output JSON: {"preferred_name": "Alex"}
        If there is no clear preference to store, output {}.
        Output ONLY valid JSON.
        '''},
        {"role": "user", "content": text}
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
        extracted = json.loads(content)
        if extracted:
            update_user_profile(user_id, extracted)
    except Exception as e:
        print(f"Error extracting preference: {e}")

# Initialize storage on import
init_storage()
