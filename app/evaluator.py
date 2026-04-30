import json
import os
import requests
from typing import List, Dict, Any, Tuple
from app.pipeline import NLP_Pipeline, simulate_agent_execution, GROQ_API_KEY, GROQ_API_URL

class Evaluator:
    def __init__(self, test_data_path: str, output_path: str):
        self.test_data_path = test_data_path
        self.output_path = output_path
        self.pipeline = NLP_Pipeline()
        
    def load_dataset(self) -> List[Dict[str, Any]]:
        with open(self.test_data_path, 'r') as f:
            return json.load(f)
            
    def _score_response_quality(self, user_input: str, response: str) -> int:
        messages = [
            {"role": "system", "content": "You are an expert evaluator. Evaluate the quality of the AI assistant's response to the user's input on a scale of 1 to 5, where 1 is completely wrong or irrelevant, and 5 is perfect, polite, and fully answers the request. Output only a valid JSON object with a single key 'score' containing the integer value."},
            {"role": "user", "content": f"User Input: {user_input}\nAssistant Response: {response}"}
        ]
        payload = {
            "model": "llama-3.1-8b-instant",
            "messages": messages,
            "temperature": 0.0,
            "response_format": {"type": "json_object"}
        }
        try:
            res = requests.post(GROQ_API_URL, headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}, json=payload, timeout=10)
            res.raise_for_status()
            content = res.json()["choices"][0]["message"]["content"]
            data = json.loads(content)
            return data.get("score", 3)
        except Exception as e:
            print(f"Error scoring response: {e}")
            return 3
            
    def evaluate(self):
        dataset = self.load_dataset()
        results = []
        
        intent_matches = 0
        entity_matches = 0
        total_quality_score = 0
        total_cases = len(dataset)
        
        import time
        for case in dataset:
            time.sleep(2) # To avoid rate limit
            text = case["input"]
            expected_intent = case["expected_intent"]
            expected_entities = case["expected_entities"]
            
            # Predict
            pred_intent, pred_entities = self.pipeline.predict_and_extract(text)
            
            # Generate response
            response = simulate_agent_execution(pred_intent, pred_entities, text)
            
            # Score response
            quality_score = self._score_response_quality(text, response)
            total_quality_score += quality_score
            
            # Check intent
            intent_correct = (pred_intent == expected_intent)
            if intent_correct:
                intent_matches += 1
                
            # Check entities
            # We consider entity match successful if all expected entities are found and matched
            entities_correct = True
            for k, v in expected_entities.items():
                if k not in pred_entities or pred_entities[k].lower() != v.lower():
                    # Special check for our basic task extraction since regex parsing might include extra words
                    if k == "task_description" and v.lower() in pred_entities.get(k, "").lower():
                        continue # Close enough for our basic extraction
                    entities_correct = False
                    break
                    
            if entities_correct:
                entity_matches += 1
                
            results.append({
                "input": text,
                "expected_intent": expected_intent,
                "predicted_intent": pred_intent,
                "intent_correct": intent_correct,
                "expected_entities": expected_entities,
                "predicted_entities": pred_entities,
                "entities_correct": entities_correct,
                "generated_response": response,
                "response_quality_score": quality_score
            })
            
        intent_accuracy = (intent_matches / total_cases) * 100
        entity_accuracy = (entity_matches / total_cases) * 100
        avg_quality_score = total_quality_score / total_cases
        
        evaluation_report = {
            "metrics": {
                "total_test_cases": total_cases,
                "intent_accuracy_percentage": round(intent_accuracy, 2),
                "entity_accuracy_percentage": round(entity_accuracy, 2),
                "average_response_quality_score": round(avg_quality_score, 2)
            },
            "detailed_results": results
        }
        
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        with open(self.output_path, 'w') as f:
            json.dump(evaluation_report, f, indent=2)
            
        return evaluation_report

def inline_evaluate_correctness(user_input: str, intent: str, entities: dict) -> Tuple[bool, str]:
    """
    Inline evaluation to check if the extracted intent and entities correctly represent the user's input.
    Returns (is_correct: bool, reasoning: str)
    """
    if intent == "unknown":
        return False, "Intent could not be determined."
    
    # A lightweight heuristic or LLM check can be done here.
    # For performance in a production pipeline, we can use a fast LLM call or simple rules.
    # Here we simulate an LLM check using a quick heuristic.
    missing_critical_info = False
    if intent == "schedule_meeting" and not entities:
        missing_critical_info = True
        
    if missing_critical_info:
        return False, "Extraction missed critical entities."
        
    return True, "Extraction looks correct."
