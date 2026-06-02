from typing import Annotated, TypedDict, List, Union
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
import os

# 1. Define State Schema
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    lead_info: dict
    next_agent: str
    compliance_passed: bool

# 2. Initialize LLM (using Claude)
llm = ChatAnthropic(model="claude-opus-4-8")

# 3. Define Tools
from qdrant_client import QdrantClient

# Initialize Qdrant — deferred so a missing Qdrant doesn't crash startup
try:
    qdrant = QdrantClient(
        host=os.getenv("QDRANT_HOST", "localhost"),
        port=int(os.getenv("QDRANT_PORT", 6333))
    )
except Exception as _e:
    import logging
    logging.getLogger(__name__).warning("Qdrant unavailable at startup: %s", _e)
    qdrant = None

# Lazy-load embeddings to avoid initialization errors
def get_embeddings():
    try:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        return GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    except Exception:
        # Fallback: use OpenAI embeddings
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(model="text-embedding-3-small")

@tool
def property_search(query: str, max_price: int = None, min_beds: int = None):
    """
    Search for properties in the MLS based on natural language preferences and filters.
    """
    # 1. Generate embedding for the search query
    embeddings = get_embeddings()
    query_vector = embeddings.embed_query(query)
    
    # 2. Build filters (Price and Bedrooms)
    # Note: In a real system, we'd use Qdrant's filter objects here
    
    if qdrant is None:
        return "Property search is temporarily unavailable. Please try again shortly."

    # 3. Perform Vector Search
    search_result = qdrant.search(
        collection_name="properties",
        query_vector=query_vector,
        limit=3
    )
    
    if not search_result:
        return "I couldn't find any properties matching those specific criteria right now. Let's try adjusting the location or budget."
    
    formatted_results = []
    for hit in search_result:
        p = hit.payload
        # Enforce MLS Attribution Rule (Mandatory for RESO compliance)
        attr = f"\n(Listing courtesy of {p.get('ListBrokerageName', 'Unknown Brokerage')})"
        desc = f"ID: {p.get('ListingId')} | {p.get('UnparsedAddress')} | ${p.get('ListPrice', 0):,} | {p.get('BedroomsTotal')} BR\nDescription: {p.get('PublicRemarks')}{attr}"
        formatted_results.append(desc)
    
    return "\n---\n".join(formatted_results)

# 4. Specialist Nodes
def buyer_agent(state: AgentState):
    system_prompt = """
    You are the Buyer Specialist. Your goal is to qualify the buyer (budget, timeline) 
    and recommend properties using the search tool.
    ALWAYS include the broker attribution provided by the search tool.
    """
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.bind_tools([property_search]).invoke(messages)
    return {"messages": [response]}

def seller_agent(state: AgentState):
    system_prompt = """
    You are the Seller Specialist. Collect property details and offer a market valuation.
    Your goal is to get them to book a CMA appointment.
    """
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}

def scheduling_agent(state: AgentState):
    system_prompt = """
    You are the Scheduling Assistant. Help the user book a viewing or appointment via Calendly.
    """
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}

# 5. FHA Compliance Guardrail
def fha_compliance_guardrail(state: AgentState):
    """
    Scans the last AI message for Fair Housing Act violations.
    """
    last_message = state["messages"][-1].content
    compliance_prompt = f"""
    Act as a Fair Housing Act (FHA) Auditor. 
    Review this AI response for any steering, redlining, or mention of protected classes 
    (race, religion, demographics, 'safety' ratings).
    
    Response: "{last_message}"
    
    If it violates FHA, output 'VIOLATION'. Otherwise output 'CLEAN'.
    """
    audit = llm.invoke([SystemMessage(content=compliance_prompt)]).content.strip().upper()
    
    if "VIOLATION" in audit:
        # Intercept and replace with compliance message
        safe_msg = AIMessage(content="I cannot provide information regarding neighborhood demographics or 'safety' ratings to ensure compliance with Fair Housing laws. How else can I help you with your property search?")
        return {"messages": [safe_msg], "compliance_passed": False}
    
    return {"compliance_passed": True}

# 6. Triage Supervisor Node
def triage_supervisor(state: AgentState):
    system_prompt = """
    Classify intent: BUYER, SELLER, SUPPORT. Output ONLY the category.
    """
    response = llm.invoke([SystemMessage(content=system_prompt)] + state["messages"])
    content = response.content.strip().upper()
    next_agent = "buyer" if "BUYER" in content else \
                 "seller" if "SELLER" in content else \
                 "scheduler"
    return {"next_agent": next_agent}

# 7. Build Graph
workflow = StateGraph(AgentState)

workflow.add_node("triage", triage_supervisor)
workflow.add_node("buyer", buyer_agent)
workflow.add_node("seller", seller_agent)
workflow.add_node("scheduler", scheduling_agent)
workflow.add_node("fha_guardrail", fha_compliance_guardrail)

workflow.add_edge(START, "triage")
workflow.add_conditional_edges("triage", lambda x: x["next_agent"], {
    "buyer": "buyer",
    "seller": "seller",
    "scheduler": "scheduler"
})
workflow.add_edge("buyer", "fha_guardrail")
workflow.add_edge("seller", "fha_guardrail")
workflow.add_edge("scheduler", "fha_guardrail")
workflow.add_edge("fha_guardrail", END)

app = workflow.compile()
