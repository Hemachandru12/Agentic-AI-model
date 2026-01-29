import os
import traceback
from typing import List
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_groq import ChatGroq

from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage, HumanMessage


from tools import check_system_metrics, query_log_database, retrieve_runbook

load_dotenv()

tools = [check_system_metrics, query_log_database, retrieve_runbook]

api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    print("❌ ERROR: GROQ_API_KEY not found in environment variables!")

llm = ChatGroq(
    temperature=0, 
    model_name="llama-3.3-70b-versatile",
    api_key=api_key
)


SYSTEM_PROMPT = """You are an expert Site Reliability Engineer (SRE) Agent.

YOUR OPERATING PROCESS (ReAct Loop):
1. THINK: Analyze the user's request.
2. ACT: Use the available tools to find information.
3. OBSERVE: Analyze the output provided by the tool.

CRITICAL RULE:
DO NOT write out the tool call in text (e.g., do not use <function> tags). 
Simply invoke the tool using the provided function calling capability.

FINAL RESPONSE FORMAT:
Once you have the solution, output your final answer in this exact Markdown structure:

🚩 Root Cause Hypothesis
[Explain the technical root cause clearly]

📋 Resolution Plan
1. [Step 1]
2. [Step 2]

📢 Escalation Recommendation
[Who to call if this fails, or 'None' if resolved]
"""

agent_app = create_react_agent(llm, tools)

app = FastAPI()

class IncidentRequest(BaseModel):
    issue: str

class IncidentResponse(BaseModel):
    final_response: str
    steps: List[str]

@app.post("/analyze", response_model=IncidentResponse)
def analyze_incident(request: IncidentRequest):
    print(f"📥 Received Incident: {request.issue}")
    
    try:
        if not os.environ.get("GROQ_API_KEY"):
            raise ValueError("GROQ_API_KEY is missing. Check .env file.")

        inputs = {
            "messages": [
                SystemMessage(content=SYSTEM_PROMPT), 
                HumanMessage(content=request.issue)
            ]
        }
        
        result = agent_app.invoke(inputs)
        
        final_response = result["messages"][-1].content
        
        steps_log = []
        messages = result["messages"]
        
        for msg in messages:
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                for tool_call in msg.tool_calls:
                    steps_log.append(f"🔧 ACT: Calling tool '{tool_call['name']}' with input: {tool_call['args']}")
            
            if msg.type == "tool":
                steps_log.append(f"👁️ OBSERVE: Tool Output -> {msg.content[:200]}...") 

        return {
            "final_response": final_response,
            "steps": steps_log
        }

    except Exception as e:
        print("❌ CRITICAL ERROR IN BACKEND:")
        traceback.print_exc()
        return {
            "final_response": f"🚨 **INTERNAL SERVER ERROR**\n\nError Message: `{str(e)}`\n\nCheck your backend terminal for full details.",
            "steps": ["Agent crashed."]
        }

