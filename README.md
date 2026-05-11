<div style="font-family: 'Gill Sans', 'Gill Sans MT', Calibri, sans-serif;">

<h1 style="font-family: 'Times New Roman', Times, serif; text-transform: uppercase; text-align: center;">Advanced AI Assistant with Planning & Reasoning Engine</h1>

<p style="font-family: 'Times New Roman', Times, serif; font-size: 1.1em; text-align: center;">
A Sophisticated Agentic AI Framework featuring Task Decomposition, Sequential Execution, and Multi-Turn Reasoning.
</p>

---

## Overview

This repository features a production-ready AI Assistant enhanced with a Planning and Reasoning Engine. Unlike traditional single-turn chatbots, this system can understand complex, multi-faceted user goals, decompose them into executable sub-tasks, and manage them sequentially while maintaining conversational context.

## Architecture

### Planning Module (planner.py)
The primary intelligence layer of the assistant. It uses LLM-assisted reasoning to analyze user input and break it down into a structured list of intents and entities. It supports:
- **Task Decomposition**: Splitting multifaceted requests into distinct actions.
- **Conversational Awareness**: Merging new information into previously discussed but incomplete tasks through slot filling.

### Sequential Execution Pipeline (pipeline.py)
Responsible for carrying out the generated plan. It iterates through tasks, validates them against guardrails, and executes them one by one, ensuring that the output of each step is captured and merged into a final response.

### Guardrails & Evaluation (guardrails.py & evaluator.py)
Ensures every sub-task is safe, correct, and complete before execution. It prevents hallucinations or invalid actions from being performed in a multi-step workflow.

---

## Features

- **Multi-Step Reasoning**: Handles complex requests by decomposing them into structured sub-tasks.
- **Conversational Memory**: Maintains state across multiple turns to fill missing information.
- **Voice-Enabled Interface**: Integrated Speech-to-Text and Text-to-Speech capabilities.
- **Multilingual Support**: Real-time translation between English and French.
- **Premium Glassmorphic UI**: A professional Streamlit interface with chronological dialogue history.

---

## Assignment Analysis Q&A

### What is task decomposition in AI?
Task decomposition is the process of breaking down a complex, high-level objective into smaller, manageable, and discrete sub-tasks that can be executed individually by an agent.

### Why is task decomposition critical for LLMs?
LLMs have a finite reasoning window. By decomposing a task, the system reduces the complexity of any single step, which minimizes errors, prevents hallucinations, and allows for specialized validation at each stage.

### What is AI Planning?
AI Planning is the process of determining a sequence of actions that will lead from an initial state to a desired goal state. It involves identifying dependencies and the optimal order of operations.

### What is the difference between single-step and multi-step reasoning?
Single-step reasoning answers a direct question in one go. Multi-step reasoning requires intermediate logical steps or actions to reach a final conclusion, such as finding data, checking constraints, and then performing an action.

### Why is planning important in intelligent systems?
Planning allows an AI to be agentic rather than just reactive. It enables the system to handle long-horizon goals and provides a roadmap that can be monitored and adjusted if errors occur.

### How does the Planning Engine handle multi-intent requests?
The TaskPlanner analyzes the input and produces a structured array of tasks. For example, a request to both schedule a meeting and cancel a reminder results in two separate task objects.

### What is slot filling in this assistant?
Slot filling is a conversational technique where the assistant identifies missing required information and asks the user for those specific details, then merges the answers into the existing task context.

### How does the system handle missing entities in a plan?
If a sub-task is missing critical entities, the guardrails trigger a fallback response that acknowledges the details already provided and explicitly asks the user for the missing information.

### Why use sequential execution instead of parallel?
Sequential execution is safer for tasks with dependencies. It ensures that subsequent steps can utilize the results or state changes from previous actions.

### How is conversational memory maintained?
The system utilizes session state in the frontend and a history parameter in the backend API to pass previous conversation turns to the Planner for contextual awareness.

### What role do Guardrails play in the planning process?
Guardrails act as a safety filter for every sub-task in the plan. They ensure that even if the Planner generates a task, it isn't executed unless it meets strict safety and completeness criteria.

### How does the system handle partial failures in a multi-step request?
The system logs the failure of a specific step but continues to provide a merged response. Future iterations can implement stop-and-replan logic for critical failures.

### What is the benefit of LLM-assisted planning over hardcoded logic?
LLM-assisted planning is significantly more flexible. It can interpret natural language nuances and decompose tasks that were not explicitly pre-defined in the codebase.

### How does the system support multiple languages?
It employs a translator module that detects the input language, translates it for the internal processing engine, and then translates the final output back to the user's language.

### What are the current limitations of the Planning Engine?
The current engine is stateless across different user sessions and cannot currently handle tasks where a later step depends on a dynamic ID generated by an earlier step.

### How can this architecture be scaled?
Scaling can be achieved by transitioning to a distributed database for logging and using asynchronous message brokers for handling long-running task executions.

---

## Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure Environment**:
   Define your GROQ_API_KEY in a .env file.
3. **Launch the Application**:
   ```bash
   streamlit run streamlit_app.py
   ```

---

<p style="text-align: center; font-size: 0.8em; color: #64748b;">
Designed for Advanced Agentic Coding and Planning.
</p>

</div>
