import streamlit as st
import json
import time
import os

from app.planner import planner
from app.pipeline import process_request, simulate_agent_execution, execute_plan
from app.guardrails import validate_input, format_final_response
from app.evaluator import inline_evaluate_correctness
from app.logger import log_interaction
from app.monitor import get_metrics
from app.translator import detect_language, translate_text
from app.voice import speech_to_text, text_to_speech
from streamlit_mic_recorder import mic_recorder

# Custom CSS for Premium UI
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');

html, body, [class*="st-"] {
    font-family: 'Outfit', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #020617 0%, #0f172a 100%);
}

.user-msg {
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
    color: #ffffff;
    padding: 16px;
    border-radius: 20px 20px 4px 20px;
    margin-bottom: 16px;
    margin-left: 15%;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    font-weight: 400;
}

.bot-msg {
    background: rgba(30, 41, 59, 0.7);
    backdrop-filter: blur(12px);
    color: #f8fafc;
    padding: 16px;
    border-radius: 20px 20px 20px 4px;
    margin-bottom: 16px;
    margin-right: 15%;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    font-weight: 400;
}

.meta-info {
    font-size: 0.8em;
    color: #94a3b8;
    background: rgba(0, 0, 0, 0.2);
    padding: 4px 8px;
    border-radius: 6px;
    margin-top: 10px;
    display: inline-block;
    border: 1px solid rgba(255, 255, 255, 0.05);
}

.stHeader h1 {
    background: linear-gradient(to right, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
}

label {
    color: #cbd5e1 !important;
}

.stTextInput input {
    background-color: rgba(30, 41, 59, 0.5) !important;
    color: #f8fafc !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 10px !important;
}

.stButton button {
    background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
    transition: all 0.2s ease !important;
}

.stButton button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 15px -3px rgba(99, 102, 241, 0.4) !important;
}

[data-testid="stSidebar"] {
    background-color: #020617 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
}

.stMetric {
    background: rgba(30, 41, 59, 0.5) !important;
    padding: 15px !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
}
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI Assistant")
st.subheader("Planning & Reasoning Engine")

# Initialize Session State
if "history" not in st.session_state:
    st.session_state.history = []

def process_chat_locally(text: str, history: list = None):
    if not text.strip():
        return None
        
    try:
        detected_lang = detect_language(text)
        pipeline_input = translate_text(text, source=detected_lang, target='en') if detected_lang == 'fr' else text
        
        planned_tasks = planner.plan(pipeline_input, history)
        if not planned_tasks:
            planned_tasks = [{"intent": "unknown", "entities": {}}]

        execution_results = []
        final_responses_raw = []
        
        for task in planned_tasks:
            intent = task.get("intent", "unknown")
            entities = task.get("entities", {})
            is_correct, eval_reason = inline_evaluate_correctness(pipeline_input, intent, entities)
            is_valid, fallback_msg = validate_input(intent, entities)
            
            if is_valid and is_correct:
                step_response = simulate_agent_execution(intent, entities, pipeline_input)
                error_msg = None
            else:
                step_response = fallback_msg if not is_valid else eval_reason
                error_msg = "Guardrails/Eval failed"
            
            execution_results.append({"intent": intent, "entities": entities, "response": step_response, "error": error_msg})
            final_responses_raw.append(step_response)

        combined_response = " ".join(final_responses_raw)
        final_text = translate_text(combined_response, source='en', target='fr') if detected_lang == 'fr' else combined_response
        audio_path = text_to_speech(final_text, lang=detected_lang)
            
        primary_intent = planned_tasks[0].get("intent", "unknown")
        primary_entities = planned_tasks[0].get("entities", {})
        
        result = {
            "intent": primary_intent,
            "entities": primary_entities,
            "response": final_text,
            "audio_path": audio_path,
            "detected_lang": detected_lang,
            "original_input": text,
            "steps_executed": execution_results
        }
        
        log_interaction(text, primary_intent, primary_entities, "planning_engine", final_text, None, planned_tasks, execution_results)
        return result
    except Exception as e:
        st.error(f"Error: {e}")
        return None

# Chat UI Container
chat_container = st.container()

# Display Chat History chronologically
with chat_container:
    for msg in st.session_state.history:
        if msg["role"] == "user":
            st.markdown(f'<div class="user-msg"><b>You:</b> {msg["text"]}</div>', unsafe_allow_html=True)
        else:
            data = msg["data"]
            st.markdown(f'<div class="bot-msg"><b>Assistant:</b> {data["response"]}</div>', unsafe_allow_html=True)
            with st.expander("🔍 Analysis Metadata", expanded=False):
                st.json({"intent": data["intent"], "entities": data["entities"], "steps": data.get("steps_executed")})
            if data.get("audio_path") and os.path.exists(data["audio_path"]):
                st.audio(data["audio_path"])

# Input Section at the Bottom
st.markdown("---")

# Voice Input Section
st.write("🎙️ Voice Input:")
audio_record = mic_recorder(
    start_prompt="Start Recording",
    stop_prompt="Stop Recording",
    key='recorder'
)

with st.form(key="chat_form", clear_on_submit=True):
    user_input = st.text_input("Type your message here...", placeholder="Ask me anything...")
    submit_button = st.form_submit_button("Send")

# Handle Voice Recording Logic
if audio_record:
    audio_data = audio_record['bytes']
    with st.spinner("Transcribing..."):
        transcribed_text = speech_to_text(audio_data)
        if transcribed_text:
            user_input = transcribed_text
            submit_button = True # Trigger processing
        else:
            st.warning("Could not hear you. Please try again.")

# Handle Submission
if (submit_button or audio_record) and user_input:
    st.session_state.history.append({"role": "user", "text": user_input})
    
    # Prepare history for context
    history_formatted = []
    for h in st.session_state.history[:-1]:
        if h["role"] == "user":
            history_formatted.append({"role": "user", "text": h["text"]})
        else:
            history_formatted.append({"role": "assistant", "text": h["data"]["response"]})
            
    with st.spinner("Thinking..."):
        result = process_chat_locally(user_input, history_formatted)
        if result:
            st.session_state.history.append({"role": "bot", "data": result})
            st.rerun()

# Sidebar
with st.sidebar:
    st.header("Settings")
    if st.button("Clear Chat"):
        st.session_state.history = []
        st.rerun()
    
    st.header("Metrics")
    if st.button("Refresh Metrics"):
        try:
            m = get_metrics()
            st.metric("Total Requests", m["total_requests"])
            st.metric("Success Rate", f"{m['success_rate_percentage']}%")
        except: st.error("Error loading metrics")
