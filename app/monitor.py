from app.logger import get_logs

def get_metrics() -> dict:
    logs = get_logs()
    total_requests = len(logs)
    failed_predictions = 0
    missing_entities = 0
    other_errors = 0
    
    for log in logs:
        error = log.get("error")
        intent = log.get("predicted_intent")
        
        if intent == "unknown":
            failed_predictions += 1
        elif error == "Guardrails validation failed":
            missing_entities += 1
        elif error:
            other_errors += 1
            
    total_failed = failed_predictions + missing_entities + other_errors
    success_requests = total_requests - total_failed
    accuracy = (success_requests / total_requests * 100) if total_requests > 0 else 0.0
    
    return {
        "total_requests": total_requests,
        "failed_predictions": failed_predictions,
        "missing_entities_blocks": missing_entities,
        "other_errors": other_errors,
        "total_failed": total_failed,
        "success_rate_percentage": round(accuracy, 2)
    }
