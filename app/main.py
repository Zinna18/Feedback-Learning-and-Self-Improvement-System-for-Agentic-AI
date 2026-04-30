from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

from app.pipeline import process_request, simulate_agent_execution
from app.guardrails import validate_input, format_final_response
from app.logger import log_interaction, get_logs
from app.monitor import get_metrics

app = FastAPI(title="AI Assistant API", description="Production-ready AI Assistant with guardrails and monitoring")

class ChatRequest(BaseModel):
    text: str

class ChatResponse(BaseModel):
    intent: str
    entities: Dict[str, str]
    response: str

from app.evaluator import inline_evaluate_correctness

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    user_input = request.text
    if not user_input.strip():
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")
        
    # Step 1: NLP Pipeline
    intent, entities, tool = process_request(user_input)
    
    # Step 2: Evaluation (Correctness check)
    is_correct, eval_reason = inline_evaluate_correctness(user_input, intent, entities)
    
    # Step 3: Guardrails Validation
    is_valid, fallback_msg = validate_input(intent, entities)
    
    # Step 4: Agent Execution or Fallback
    if is_valid and is_correct:
        agent_response = simulate_agent_execution(intent, entities, user_input)
        error_msg = None
    else:
        agent_response = fallback_msg if not is_valid else eval_reason
        error_msg = "Guardrails validation failed" if not is_valid else f"Evaluation check failed: {eval_reason}"
        
    # Step 5: Final formatting
    final_output = format_final_response(intent, entities, agent_response)
    
    # Step 6: Logging and Monitoring
    log_interaction(
        user_input=user_input,
        intent=intent,
        entities=entities,
        tool=tool,
        response=agent_response,
        error=error_msg
    )
    
    return final_output

@app.get("/logs")
async def logs_endpoint():
    return get_logs()

@app.get("/metrics")
async def metrics_endpoint():
    return get_metrics()
