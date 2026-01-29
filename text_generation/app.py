import streamlit as st
import requests


API_URL = "http://127.0.0.1:8000/analyze"
st.set_page_config(page_title="Agentic AI IT Resolver", layout="wide", page_icon="🤖")


st.markdown("""
    <style>
    .main-title {
        text-align: center;
        font-size: 36px;
        font-weight: bold;
        color: #1E88E5;
        margin-bottom: 10px;
    }
    .subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 30px;
    }
    .stButton button {
        width: 100%;
        border-radius: 5px;
        height: 50px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)


def parse_response(text):
    """Extracts the 3 sections from the Agent's Markdown output"""
    parsed = {"root_cause": "Analyzing...", "plan": text, "escalation": "None"}
    try:
        if "Root Cause Hypothesis" in text:
            parsed["root_cause"] = text.split("Root Cause Hypothesis")[1].split("Resolution Plan")[0].strip("# \n")
        if "Resolution Plan" in text:
            parsed["plan"] = text.split("Resolution Plan")[1].split("Escalation Recommendation")[0].strip("# \n")
        if "Escalation Recommendation" in text:
            parsed["escalation"] = text.split("Escalation Recommendation")[1].strip("# \n-")
    except: pass
    return parsed


_, center_col, _ = st.columns([1, 2, 1])

with center_col:
    
    st.markdown('<div class="main-title">🤖 Agentic AI: IT Incident Resolver</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Autonomous Triage, Root Cause Analysis, and Remediation Planning (Groq Powered)</div>', unsafe_allow_html=True)

    
    issue_input = st.text_area("📝 Describe the Incident:", height=100)
    
    if st.button("🚀 Analyze Incident", use_container_width=True):
        if not issue_input:
            st.warning("Please enter an issue.")
        else:
            with st.spinner("🕵️ Agent is Investigating..."):
                try:
                    response = requests.post(API_URL, json={"issue": issue_input})
                    if response.status_code == 200:
                        st.session_state["result"] = response.json()
                    else:
                        st.error(f"Server Error: {response.status_code}")
                except Exception as e:
                    st.error(f"Connection Failed: {e}")

    
    if "result" in st.session_state:
        st.divider()
        data = st.session_state["result"]
        
        if "INTERNAL SERVER ERROR" in data["final_response"]:
            st.error(data["final_response"])
        else:
            report = parse_response(data["final_response"])
            
            st.markdown("### 📊 Investigation Report")
            
            st.success(f"**🚩 Root Cause:**\n\n{report['root_cause']}")
            st.info(f"**🛠 Resolution Plan:**\n\n{report['plan']}")
            st.warning(f"**📢 Escalation:** {report['escalation']}")
            
            with st.expander("🧠 View Agent Reasoning & Tool Execution"):
                for i, step in enumerate(data["steps"], 1):
                    st.markdown(f"**Step {i}:**")
                    st.code(step, language="yaml")