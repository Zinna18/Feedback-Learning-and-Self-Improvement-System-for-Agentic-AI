import json
import os
from collections import Counter

FEEDBACK_FILE = "data/feedback.json"

def get_feedback_metrics() -> dict:
    if not os.path.exists(FEEDBACK_FILE):
        return {
            "total_feedback": 0,
            "positive_feedback": 0,
            "negative_feedback": 0,
            "most_common_category": "None",
            "improvement_trend": "No data yet"
        }
        
    try:
        with open(FEEDBACK_FILE, 'r') as f:
            data = json.load(f)
    except Exception:
        return {}
        
    total = len(data)
    if total == 0:
        return {
            "total_feedback": 0,
            "positive_feedback": 0,
            "negative_feedback": 0,
            "most_common_category": "None",
            "improvement_trend": "No data yet"
        }
        
    positive = sum(1 for d in data if d.get("category") in ["correct response", "good"])
    negative = total - positive
    
    categories = [d.get("category") for d in data if d.get("category")]
    most_common_cat = Counter(categories).most_common(1)[0][0] if categories else "None"
    
    # Simple improvement trend: if positive feedback is > 70%
    trend = "Improving" if (positive / total) > 0.7 else "Needs tuning"
    
    return {
        "total_feedback": total,
        "positive_feedback": positive,
        "negative_feedback": negative,
        "most_common_category": most_common_cat,
        "improvement_trend": trend
    }
