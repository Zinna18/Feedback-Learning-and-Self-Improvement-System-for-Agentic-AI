import streamlit as st
import requests
import json
import time

# Custom CSS for the UI
st.markdown("""
<style>
.user-msg {
    background-color: #e0f7fa;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 10px;
    text-align: right;
}
.bot-msg {
    background-color: #f1f8e9;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 10px;
    text-align: left;
}
.meta-info {
    font-size: 0.8em;
    color: #757575;
}
</style>
""", unsafe_allow_html=True)

st.title("🤖 AI Assistant")
st.subheader("Production-Ready NLP System")

if "history" not in st.session_state:
    st.session_state.history = []

user_input = st.text_input("Type your message here...", placeholder="e.g. Schedule a meeting for tomorrow at 10 AM")

def call_api(text: str, retries=3):
    url = "http://127.0.0.1:8000/chat"
    for attempt in range(retries):
        try:
            resp = requests.post(url, json={"text": text}, timeout=5)
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.RequestException as e:
            if attempt == retries - 1:
                st.error(f"API Error: {e}")
                return None
            time.sleep(1)

if st.button("Send") and user_input:
    # Add user message
    st.session_state.history.append({"role": "user", "text": user_input})
    
    with st.spinner("Processing..."):
        result = call_api(user_input)
        
    if result:
        st.session_state.history.append({"role": "bot", "data": result})

# Display Chat History
st.markdown("---")
for msg in reversed(st.session_state.history):
    if msg["role"] == "user":
        st.markdown(f'<div class="user-msg"><b>You:</b> {msg["text"]}</div>', unsafe_allow_html=True)
    else:
        data = msg["data"]
        response_text = data.get("response", "")
        intent = data.get("intent", "unknown")
        entities = json.dumps(data.get("entities", {}))
        
        st.markdown(f'<div class="bot-msg"><b>Assistant:</b> {response_text}<br><span class="meta-info">[Intent: {intent} | Entities: {entities}]</span></div>', unsafe_allow_html=True)

# Sidebar for Metrics & Logs
with st.sidebar:
    st.header("Dashboard")
    if st.button("Refresh Metrics"):
        try:
            metrics = requests.get("http://127.0.0.1:8000/metrics").json()
            st.metric("Total Requests", metrics["total_requests"])
            st.metric("Failed Requests", metrics["failed_requests"])
            st.metric("Accuracy", f'{metrics["accuracy_percentage"]}%')
        except Exception as e:
            st.error("Backend not running.")
