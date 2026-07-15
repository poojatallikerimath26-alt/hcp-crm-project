from fastapi import FastAPI, HTTPException,Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import Optional, List
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from typing_extensions import TypedDict, Annotated

load_dotenv()

# ---------------- DATABASE SETUP ----------------
DATABASE_URL = "sqlite:///./hcp_crm.db"  # Easy to swap for MySQL/Postgres later
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255))
    interaction_type = Column(String(50))  # Visit, Call, Email
    interaction_date = Column(String(50))
    notes = Column(Text)
    products_discussed = Column(String(255))
    sentiment = Column(String(50))
    follow_up_date = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- FASTAPI APP ----------------
app = FastAPI(title="HCP CRM API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- LLM SETUP ----------------
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.1-8b-instant"
)

# ---------------- PYDANTIC SCHEMAS ----------------
class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str
    interaction_date: str
    notes: str
    products_discussed: Optional[str] = ""
    sentiment: Optional[str] = "Neutral"
    follow_up_date: Optional[str] = None

class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    notes: Optional[str] = None
    products_discussed: Optional[str] = None
    sentiment: Optional[str] = None
    follow_up_date: Optional[str] = None

class ChatRequest(BaseModel):
    message: str

# ---------------- LANGGRAPH TOOLS ----------------

@tool
def log_interaction(hcp_name: str, interaction_type: str, notes: str, products_discussed: str = "") -> str:
    """Logs a new HCP interaction. Uses the LLM to summarize notes and detect sentiment before saving."""
    db = SessionLocal()
    try:
        summary_prompt = f"Summarize this HCP interaction note in one sentence and classify sentiment as Positive, Neutral, or Negative. Note: {notes}\nRespond as: SUMMARY: <text> | SENTIMENT: <text>"
        result = llm.invoke(summary_prompt).content
        sentiment = "Neutral"
        if "Positive" in result:
            sentiment = "Positive"
        elif "Negative" in result:
            sentiment = "Negative"

        new_interaction = Interaction(
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            interaction_date=datetime.now().strftime("%Y-%m-%d"),
            notes=notes,
            products_discussed=products_discussed,
            sentiment=sentiment
        )
        db.add(new_interaction)
        db.commit()
        db.refresh(new_interaction)
        return f"Interaction logged successfully with ID {new_interaction.id}. AI Summary: {result}"
    finally:
        db.close()

@tool
def edit_interaction(interaction_id: str, field: str, new_value: str) -> str:
    """Edits an existing logged interaction. Provide the interaction ID, the field to change (notes, hcp_name, sentiment, products_discussed), and the new value."""
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"No interaction found with ID {interaction_id}"
        if hasattr(interaction, field):
            setattr(interaction, field, new_value)
            db.commit()
            return f"Interaction {interaction_id} updated: {field} = {new_value}"
        return f"Field {field} does not exist."
    finally:
        db.close()

@tool
def get_hcp_history(hcp_name: str) -> str:
    """Retrieves the full interaction history for a given HCP by name."""
    db = SessionLocal()
    try:
        records = db.query(Interaction).filter(Interaction.hcp_name.ilike(f"%{hcp_name}%")).all()
        if not records:
            return f"No interaction history found for {hcp_name}"
        history = "\n".join([f"ID {r.id}: {r.interaction_date} - {r.interaction_type} - {r.notes[:50]}" for r in records])
        return f"History for {hcp_name}:\n{history}"
    finally:
        db.close()

@tool
def schedule_followup(interaction_id: str, follow_up_date: str) -> str:
    """Schedules a follow-up date for a given interaction ID."""
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"No interaction found with ID {interaction_id}"
        interaction.follow_up_date = follow_up_date
        db.commit()
        return f"Follow-up scheduled for interaction {interaction_id} on {follow_up_date}"
    finally:
        db.close()

@tool
def check_compliance(notes: str) -> str:
    """Checks interaction notes for compliance risk words (off-label mentions, guarantees, pricing promises) using the LLM."""
    prompt = f"You are a pharma compliance checker. Review this HCP interaction note and flag any compliance risks (off-label claims, promises, guarantees). Note: {notes}\nRespond briefly with COMPLIANT or RISK FOUND: <reason>"
    result = llm.invoke(prompt).content
    return result

tools = [log_interaction, edit_interaction, get_hcp_history, schedule_followup, check_compliance]
llm_with_tools = llm.bind_tools(tools)

# ---------------- LANGGRAPH AGENT ----------------
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

def call_model(state: AgentState):
    system_msg = SystemMessage(content="You are a helpful CRM assistant for pharmaceutical sales reps. When calling tools, always provide clean, well-formatted arguments. For interaction_id, always use it as a plain number in quotes like '1'. Be precise and call one tool at a time. IMPORTANT: After a tool returns a result, always show the full, actual result data to the user in your final response. Never reply with vague confirmations like 'done' or 'finished' - always include the real details (dates, notes, IDs, sentiment, etc.) from the tool output.")
    messages = [system_msg] + state["messages"]
    last_error = None
    for attempt in range(3):
        try:
            response = llm_with_tools.invoke(messages)
            return {"messages": [response]}
        except Exception as e:
            last_error = e
            continue
    return {"messages": [AIMessage(content=f"I had trouble processing that request. Please try rephrasing. Error: {str(last_error)}")]}

def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END

from langgraph.prebuilt import ToolNode
tool_node = ToolNode(tools)

graph = StateGraph(AgentState)
graph.add_node("agent", call_model)
graph.add_node("tools", tool_node)
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")
agent_app = graph.compile()

# ---------------- API ROUTES ----------------

@app.get("/")
def root():
    return {"message": "HCP CRM API is running"}

@app.post("/interactions")
def create_interaction(data: InteractionCreate, db: Session = Depends(get_db)):
    result = log_interaction.invoke({
        "hcp_name": data.hcp_name,
        "interaction_type": data.interaction_type,
        "notes": data.notes,
        "products_discussed": data.products_discussed or ""
    })
    return {"result": result}

@app.get("/interactions")
def list_interactions(db: Session = Depends(get_db)):
    records = db.query(Interaction).order_by(Interaction.id.desc()).all()
    return records

@app.put("/interactions/{interaction_id}")
def update_interaction(interaction_id: str, data: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(interaction, key, value)
    db.commit()
    return {"message": "Updated successfully"}

@app.post("/chat")
def chat_with_agent(request: ChatRequest):
    result = agent_app.invoke({"messages": [HumanMessage(content=request.message)]})
    final_message = result["messages"][-1].content
    return {"response": final_message}