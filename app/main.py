from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List

from app.pipeline import process_request, simulate_agent_execution, execute_plan
from app.planner import planner
from app.guardrails import validate_input, format_final_response
from app.logger import log_interaction, get_logs
from app.monitor import get_metrics
from app.feedback import save_feedback, generate_interaction_id
from app.analytics import get_feedback_metrics

app = FastAPI(title="AI Assistant API", description="Production-ready AI Assistant with Planning Engine")

class ChatRequest(BaseModel):
    text: str
    history: List[Dict[str, str]] = []

class FeedbackRequest(BaseModel):
    interaction_id: str
    category: str
    text: str = ""
    context: Dict[str, Any] = None

class CorrectionRequest(BaseModel):
    user_correction: str
    last_intent: str
    last_entities: Dict[str, str]

class ChatResponse(BaseModel):
    intent: str
    entities: Dict[str, str]
    response: str
    steps_executed: List[Dict[str, Any]] = []

from app.evaluator import inline_evaluate_correctness

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    user_input = request.text
    history = request.history
    if not user_input.strip():
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")
        
    # Step 1: Planning (Task Decomposition with History)
    planned_tasks = planner.plan(user_input, history)
    
    if not planned_tasks:
        planned_tasks = [{"intent": "unknown", "entities": {}}]

    execution_results = []
    final_responses = []
    
    # Step 2: Sequential Execution
    for task in planned_tasks:
        intent = task.get("intent", "unknown")
        entities = task.get("entities", {})
        
        # Step 3: Evaluation (Correctness check for each subtask)
        is_correct, eval_reason = inline_evaluate_correctness(user_input, intent, entities)
        
        # Step 4: Guardrails Validation
        is_valid, fallback_msg = validate_input(intent, entities)
        
        if is_valid and is_correct:
            step_response = simulate_agent_execution(intent, entities, user_input)
            error_msg = None
        else:
            step_response = fallback_msg if not is_valid else eval_reason
            error_msg = "Guardrails validation failed" if not is_valid else f"Evaluation check failed: {eval_reason}"
        
        execution_results.append({
            "intent": intent,
            "entities": entities,
            "response": step_response,
            "error": error_msg
        })
        final_responses.append(step_response)

    # Step 5: Combine Results
    combined_response = " ".join(final_responses)
    
    # Use the first task's intent/entities for backward compatibility in the top-level response if needed
    primary_intent = planned_tasks[0].get("intent", "unknown")
    primary_entities = planned_tasks[0].get("entities", {})

    # Step 6: Logging and Monitoring
    log_interaction(
        user_input=user_input,
        intent=primary_intent,
        entities=primary_entities,
        tool="planning_engine",
        response=combined_response,
        error=None,
        plan=planned_tasks,
        steps=execution_results
    )
    
    # Generate Interaction ID for feedback tracking
    interaction_id = generate_interaction_id()

    return {
        "intent": primary_intent,
        "entities": primary_entities,
        "response": combined_response,
        "steps_executed": execution_results,
        "interaction_id": interaction_id
    }

@app.post("/feedback")
async def feedback_endpoint(request: FeedbackRequest):
    save_feedback(request.interaction_id, request.category, request.text, request.context)
    return {"status": "success", "message": "Feedback saved"}

from app.pipeline import process_correction

@app.post("/correction")
async def correction_endpoint(request: CorrectionRequest):
    new_intent, new_entities = process_correction(request.user_correction, request.last_intent, request.last_entities)
    step_response = simulate_agent_execution(new_intent, new_entities, request.user_correction)
    return {
        "intent": new_intent,
        "entities": new_entities,
        "response": step_response
    }

@app.get("/analytics/feedback")
async def feedback_analytics_endpoint():
    return get_feedback_metrics()

@app.get("/logs")
async def logs_endpoint():
    return get_logs()

@app.get("/metrics")
async def metrics_endpoint():
    return get_metrics()
