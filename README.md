<div style="font-family: 'Gill Sans', 'Gill Sans MT', Calibri, sans-serif;">

<h1 style="font-family: 'Times New Roman', Times, serif; text-transform: uppercase;">PRODUCTION-READY AI ASSISTANT</h1>

<p style="font-family: 'Times New Roman', Times, serif; text-transform: lowercase; font-weight: normal; font-size: 1em;">
This is a production-ready AI assistant system built with FastAPI, Python, and Groq LLMs. It demonstrates a complete lifecycle pipeline from NLP inference to guardrails, automated evaluation, and comprehensive monitoring.
</p>

## Core Concepts

### What is Model Evaluation in NLP Systems?
Model evaluation is the process of measuring the performance, accuracy, and reliability of an NLP model against a ground truth dataset or predefined criteria. In production systems, evaluation ensures that the model correctly understands user intents, accurately extracts entities, and provides high-quality responses before the system is deployed or updated.

### What are Guardrails in AI?
Guardrails are safety mechanisms and validation checks placed around an AI system to prevent incorrect, unsafe, or undesirable behavior. They ensure that the AI operates within strict boundaries. For example, if an AI fails to extract a required piece of information (like a time for a meeting), guardrails intercept the request and prompt the user instead of executing a broken action.

### Why Monitoring is Important in Production Systems
Monitoring provides real-time visibility into the health and performance of the AI system once it is live. It allows engineers to track error rates, API failures, model latency, and unexpected behaviors. Continuous monitoring is crucial for detecting drifts in data, capturing failure cases, and ensuring that the system remains reliable for end users.

## Features

- **LLM-Based NLP Pipeline**: Uses Groq (llama-3.1-8b-instant) for robust intent classification, entity extraction, and dynamic response generation.
- **Strict Guardrails**: Input validation to ensure required fields are present (e.g., meeting time/date), handles empty inputs, and manages unknown intents gracefully with safe fallback responses.
- **Robust Logging**: Comprehensive JSON-based logging for inputs, predicted intents, extracted entities, generated responses, and specific error types.
- **Monitoring & Error Tracking**: Advanced metrics tracking total requests, failed predictions (unknown intent), guardrail triggers (missing entities), and overall success rates.
- **Automated Evaluation System**: A sophisticated batch evaluation script that calculates:
  - **Intent Accuracy**
  - **Entity Extraction Accuracy**
  - **Average Response Quality** (using an LLM-as-a-judge scoring from 1 to 5)

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set your Groq API Key:
   ```bash
   export GROQ_API_KEY="your_api_key_here"
   ```

## Usage

### 1. Run the FastAPI Backend
```bash
uvicorn app.main:app --reload
```
The API will be available at `http://127.0.0.1:8000`.

- `POST /chat`: Submit text. Example payload: `{"text": "Schedule a meeting for tomorrow at 10 AM"}`
- `GET /logs`: Retrieve system logs.
- `GET /metrics`: Retrieve usage metrics.

### 2. Run the Evaluation
```bash
python run_evaluation.py
```
This script evaluates the system against `data/test_dataset.json` using the LLM for predictions and scoring. Output is saved to `evaluation/results.json`.

### 3. Run the Streamlit UI (Bonus)
```bash
streamlit run streamlit_app.py
```

## Architecture & Analysis

### Evaluation Approach & Metrics Used
- **Approach**: We pass 20 diverse test cases through the complete LLM pipeline. 
- **Metrics**: 
  - *Intent Accuracy*: Exact match against the expected intent.
  - *Entity Accuracy*: Ensures all expected entities are extracted.
  - *Response Quality*: An independent LLM call judges the quality of the generated response against the user input on a 1-5 scale.

### Guardrails Implemented
- **Intent Validation**: Rejects unrecognized intents.
- **Entity Validation**: Blocks execution if critical entities are missing (e.g., `time` or `date` for scheduling, `task_description` for tasks).
- **Graceful Degradation**: Returns polite, helpful fallback messages instead of failing silently.

### Observed Issues and Improvements
- **API Rate Limiting**: Making concurrent or rapid requests to the LLM (like during batch evaluation) can cause `429 Too Many Requests` errors. Adding rate-limit handling and backoff sleeps is essential.
- **Entity Extraction Formatting**: The LLM occasionally formats entities differently than the exact dataset expectation (e.g., "10:00 AM" vs "10 AM"). Future improvements could involve semantic similarity checks instead of strict string matching for entities.
- **Data Persistence**: The current JSON-based logging is a bottleneck for high-concurrency systems. A transition to PostgreSQL or Elasticsearch is recommended for robust production monitoring.

</div>
