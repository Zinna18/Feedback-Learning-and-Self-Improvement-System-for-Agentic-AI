from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List

from app.pipeline import process_request, simulate_agent_execution, execute_plan
from app.planner import planner
from app.guardrails import validate_input, format_final_response
from app.logger import log_interaction, get_logs
from app.monitor import get_metrics

app = FastAPI(title="AI Assistant API", description="Production-ready AI Assistant with Planning Engine")

class ChatRequest(BaseModel):
    text: str
    history: List[Dict[str, str]] = []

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
    
    return {
        "intent": primary_intent,
        "entities": primary_entities,
        "response": combined_response,
        "steps_executed": execution_results
    }

@app.get("/logs")
async def logs_endpoint():
    return get_logs()

@app.get("/metrics")
async def metrics_endpoint():
    return get_metrics()
