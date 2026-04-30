from typing import Dict, Any, Tuple

def validate_input(intent: str, entities: Dict[str, str]) -> Tuple[bool, str]:
    """
    Validates the predicted intent and extracted entities.
    Returns (is_valid: bool, fallback_message: str)
    """
    if not intent or intent == "unknown":
        return False, "I'm sorry, I couldn't understand your request. Could you rephrase?"
        
    if intent == "schedule_meeting":
        if "time" not in entities and "date" not in entities:
            return False, "Please provide a time or date for scheduling the meeting."
            
    if intent == "cancel_meeting":
        if not entities:
            return False, "Please specify which meeting you want to cancel (e.g., provide the time, date, or person)."
            
    if intent == "create_task":
        if "task_description" not in entities:
            return False, "Please provide the description of the task you want to create."
            
    if intent == "book_flight":
        if "destination" not in entities:
            return False, "Please provide a destination for the flight."
            
    return True, ""

def format_final_response(intent: str, entities: Dict[str, str], tool_response: str) -> Dict[str, Any]:
    return {
        "intent": intent,
        "entities": entities,
        "response": tool_response
    }
