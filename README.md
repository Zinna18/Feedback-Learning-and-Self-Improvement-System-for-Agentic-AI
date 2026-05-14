<div style="font-family: 'Gill Sans', 'Gill Sans MT', Calibri, sans-serif;">

<h1 style="font-family: 'Gill Sans', 'Gill Sans MT', Calibri, sans-serif; text-transform: uppercase; text-align: center;">Advanced AI Assistant with Feedback Learning & Self-Improvement</h1>

<p style="font-family: 'Gill Sans', 'Gill Sans MT', Calibri, sans-serif; font-size: 1.1em; text-align: center;">
A Sophisticated Agentic AI Framework featuring Task Decomposition, Sequential Execution, and Adaptive Feedback Learning.
</p>

---

## Overview

This repository features a production-ready AI Assistant enhanced with a Planning and Reasoning Engine and a **Feedback Learning and Self-Improvement System**. Unlike traditional single-turn, static chatbots, this system can understand complex user goals, manage them sequentially, and adapt its behavior over time by continuously learning from user feedback and corrections.

## Architecture

### Planning Module
The primary intelligence layer of the assistant. It uses LLM-assisted reasoning to analyze user input and break it down into a structured list of intents and entities, supporting task decomposition and conversational awareness.

### Sequential Execution Pipeline
Responsible for carrying out the generated plan. It iterates through tasks, validates them against guardrails, and executes them one by one.

### Feedback Learning Architecture
The feedback learning architecture bridges user interaction and agent execution:
- **Feedback Collection Module**: After every action or response, the frontend allows users to submit feedback (e.g., `{"feedback": "prefer_morning"}`) or directly correct the system (e.g., "Not John, schedule with Alex").
- **Feedback Storage System**: Feedback, along with the user input, identified intent, extracted entities, response, and a timestamp, is stored persistently using a structured `JSON` or `SQLite` storage mechanism. Categories of feedback include Correct response, Wrong entity extraction, Wrong scheduling time, Bad translation, and Poor response quality.
- **Adaptive Learning Logic**: A user profile is maintained and updated dynamically. As patterns emerge from the feedback, the system updates preferences (e.g., setting `"preferred_time": "morning"`).
- **Feedback-Based Ranking**: When the system retrieves context or plans future steps, it prioritizes historically positive-rated patterns and penalizes repeated mistakes, ensuring the system evolves.

## Advanced Concepts in AI Engineering

### What is Human-in-the-Loop AI?
Human-in-the-loop (HITL) AI involves incorporating direct human feedback into the system's operational cycle. Instead of relying solely on offline training, an HITL system uses human judgments to correct mistakes, refine outputs, and adapt its behavior dynamically without requiring manual developer intervention.

### What is Feedback Learning?
Feedback learning is the mechanism by which a system records user feedback (both positive and negative) and uses it to update internal states, user profiles, or execution parameters. This continuous loop improves the quality and accuracy of subsequent system outputs based on real-world usage.

### Static vs. Adaptive Systems
- **Static Systems**: Rely on hardcoded rules or fixed prompts. They respond identically to identical inputs regardless of user history or past failures.
- **Adaptive Systems**: Use persistent memory profiles to contextually adjust responses. They learn from past interactions, meaning an adaptive system will avoid making the same mistake twice if it has been corrected by the user.

### Why Feedback Improves AI Systems
Feedback improves AI systems because it bridges the gap between generic model training and specific, individualized user expectations. It eliminates repeated mistakes, builds user trust, and continuously aligns the agent's actions with personal preferences, resulting in a highly personalized assistant.

---

## Implementation Details

### Preference Adaptation Logic
When a user provides feedback like "prefer morning", the analytics system processes the input and updates the user's persistent profile (`profiles.json`). During subsequent queries (e.g., "Schedule a meeting"), the planning module injects these learned preferences into the context window, effectively steering the model to automatically assume a morning timeframe unless specified otherwise.

### Correction Handling
The correction flow allows the system to gracefully recover from errors. 
- **Identify Correction**: When a user inputs "Not John, schedule with Alex", the planner identifies this not as a new isolated task, but as a correction to the previous context.
- **Update Entity**: The system updates the entity from "John" to "Alex" in the session state.
- **Re-execute Action**: The pipeline re-runs the previous action with the updated entity, demonstrating immediate self-improvement.

### Challenges and Limitations
- **Feedback Ambiguity**: Users may provide vague feedback ("bad"), making it difficult for the system to understand *what* exactly went wrong (intent, entity, or phrasing).
- **Conflicting Preferences**: Over time, a user might provide contradictory feedback, requiring conflict resolution logic to determine the most recent or relevant preference.
- **Context Window Limits**: Injecting a long history of preferences and feedback into the LLM prompt can consume tokens and degrade performance on the actual task.

---

## Deliverables Included

- **Feedback Collection Module**: Implemented via API endpoints to capture thumbs up/down and explicit corrections.
- **Feedback Storage System**: Local persistent storage capturing detailed metadata.
- **Adaptive Learning Logic**: Automated profile updates based on recognized patterns in the feedback.
- **Updated Pipeline**: Modified `pipeline.py` and `planner.py` to ingest and respect user preferences.
- **Demo Proof**: The Streamlit interface demonstrates the system improving over time when corrections are applied.

---

## Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure Environment**:
   Define your API keys (e.g., `GROQ_API_KEY`) in a `.env` file.
3. **Launch the Application**:
   ```bash
   streamlit run streamlit_app.py
   ```

---

<p style="text-align: center; font-size: 0.8em; color: #64748b;">
Designed for Advanced Agentic Coding and Continuous Self-Improvement.
</p>

</div>
