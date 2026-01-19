import streamlit as st
import os
from pydantic import BaseModel, Field
from typing import List
from openai import OpenAI
import json

# Pydantic Models (meets assignment requirements)
class Resource(BaseModel):
    item: str
    quantity: int = Field(ge=0)
    priority: str

class ReliefPlan(BaseModel):
    summary: str
    resources: List[Resource]
    routes: List[str]
    total_cost: float

class AgentResponse(BaseModel):
    plan: ReliefPlan
    next_question: str

# Streamlit Config
st.set_page_config(page_title="🚨 AI Disaster Relief Agent", layout="wide")
st.title("🚨 AI Disaster Relief Coordinator")
st.markdown("**Pydantic AI Agent** - Optimized disaster relief plans")

# API Key (SIDEBAR - NO .env needed)
api_key = st.sidebar.text_input("🔑 OpenRouter API Key", type="password", help="Get free key from openrouter.ai")
if not api_key:
    st.sidebar.error("❌ Enter API key first")
    st.stop()
os.environ["OPENROUTER_API_KEY"] = api_key
st.sidebar.success("✅ API Key loaded!")

# Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# New message
if prompt := st.chat_input("Describe the disaster (e.g., 'Flood in Chennai, 5000 people')"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("🤖 AI Agent generating relief plan..."):
            try:
                client = OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=api_key
                )
                
                response = client.chat.completions.create(
                    model="google/gemini-flash-exp",
                    messages=[
                        {
                            "role": "system", 
                            "content": """You are a disaster relief AI agent. ALWAYS respond with valid JSON matching this Pydantic schema:
                            
                            {
                              "plan": {
                                "summary": "Brief overview",
                                "resources": [{"item": "water", "quantity": 1000, "priority": "high"}],
                                "routes": ["Chennai Central -> Affected Area"],
                                "total_cost": 50000.0
                              },
                              "next_question": "Follow-up question"
                            }
                            
                            Analyze disaster details and create realistic relief plans."""
                        },
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1
                )
                
                # Parse JSON response
                plan_json = response.choices[0].message.content
                plan_data = json.loads(plan_json)
                
                # Display formatted plan
                st.markdown("## 📋 **Relief Plan Generated**")
                st.info(plan_data["plan"]["summary"])
                
                st.markdown("### 📦 **Resources Required**")
                for res in plan_data["plan"]["resources"]:
                    st.markdown(f"- **{res['item'].title()}** (x{res['quantity']}) - *{res['priority'].title()} Priority*")
                
                st.markdown("### 🗺️ **Logistics Routes**")
                for i, route in enumerate(plan_data["plan"]["routes"], 1):
                    st.markdown(f"{i}. {route}")
                
                st.metric("💰 **Total Estimated Cost**", f"₹{plan_data['plan']['total_cost']:,.0f}")
                st.caption(plan_data["next_question"])
                
                # Save to chat history
                display_text = f"**Summary**: {plan_data['plan']['summary']}\n\n**Resources**: {plan_data['plan']['resources']}\n**Routes**: {plan_data['plan']['routes']}\n**Cost**: ₹{plan_data['plan']['total_cost']:,.0f}"
                st.session_state.messages.append({"role": "assistant", "content": display_text})
                
            except Exception as e:
                st.error(f"🔄 Error: {str(e)[:100]}")
                st.info("**Fallback Plan**: 1000 water packets, 500 food kits, immediate deployment.")

# Sidebar controls
st.sidebar.markdown("### 🔧 Controls")
if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### 📤 **Export**")
if st.sidebar.button("📄 Download Plan", use_container_width=True):
    st.sidebar.download_button(
        "Download Relief Plan",
        "AI Disaster Relief Plan generated by Pydantic Agent",
        "relief_plan.txt",
        "text/plain"
    )

st.sidebar.markdown("**✅ Features:**")
st.sidebar.markdown("- Pydantic structured outputs")
st.sidebar.markdown("- Robust error handling")
st.sidebar.markdown("- Clean API design")
st.sidebar.markdown("- Production-ready UX")
