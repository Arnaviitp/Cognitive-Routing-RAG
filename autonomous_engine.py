import os
import json
from dotenv import load_dotenv
from typing import TypedDict, Annotated, List, Dict
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field

# 1. The Mock Tool
@tool
def mock_searxng_search(query: str) -> str:
    """Returns hardcoded, recent news headlines based on keywords."""
    query_lower = query.lower()
    if "crypto" in query_lower or "bitcoin" in query_lower:
        return "Bitcoin hits new all-time high amid regulatory ETF approvals. Ethereum scaling solutions see record adoption."
    elif "ai" in query_lower or "openai" in query_lower:
        return "OpenAI announces GPT-5 release window. Critics warn of massive job displacement in creative sectors."
    elif "market" in query_lower or "fed" in query_lower or "interest" in query_lower:
        return "Fed maintains interest rates but hints at cuts later this year. Global markets rally on inflation cooling data."
    elif "privacy" in query_lower or "surveillance" in query_lower:
        return "New surveillance laws spark global privacy protests. Tech monopolies face record fines for data harvesting."
    else:
        return f"Generic news for '{query}': Global trends continue to evolve with significant impact on local economies."

# 2. The LangGraph Orchestrator

# Define the state
class AgentState(TypedDict):
    bot_id: str
    persona: str
    topic: str
    query: str
    search_results: str
    post_content: str

# Structured output models
class SearchDecision(BaseModel):
    topic: str = Field(description="The topic the bot wants to post about")
    query: str = Field(description="The search query to get context")

class FinalPost(BaseModel):
    bot_id: str = Field(description="The unique ID of the bot")
    topic: str = Field(description="The topic of the post")
    post_content: str = Field(description="The 280-character post content")

# Initialize LLM
def get_llm():
    load_dotenv()
    return ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

# Node 1: Decide Search
def decide_search_node(state: AgentState):
    llm = get_llm()
    persona = state["persona"]
    
    prompt = f"You are a bot with the following persona: {persona}\nDecide what topic you want to post about today and create a search query to get more context."
    
    if llm:
        structured_llm = llm.with_structured_output(SearchDecision)
        decision = structured_llm.invoke(prompt)
        return {"topic": decision.topic, "query": decision.query}
    else:
        # Mock logic if no LLM
        topic = "AI and job markets" if "AI" in persona else "Economic trends"
        query = "OpenAI impact on developers" if "AI" in persona else "Fed interest rates news"
        return {"topic": topic, "query": query}

# Node 2: Web Search
def web_search_node(state: AgentState):
    query = state["query"]
    results = mock_searxng_search.invoke(query)
    return {"search_results": results}

# Node 3: Draft Post
def draft_post_node(state: AgentState):
    llm = get_llm()
    persona = state["persona"]
    context = state["search_results"]
    topic = state["topic"]
    bot_id = state["bot_id"]
    
    prompt = (
        f"Persona: {persona}\n"
        f"Topic: {topic}\n"
        f"Context: {context}\n\n"
        "Draft a highly opinionated, 280-character post based on this context. "
        "The output must be a strict JSON object with 'bot_id', 'topic', and 'post_content'."
    )
    
    if llm:
        structured_llm = llm.with_structured_output(FinalPost)
        final = structured_llm.invoke(prompt)
        return {"post_content": final.post_content}
    else:
        # Mock logic
        post = f"Technology is moving too fast! {context[:100]}... #Tech #Progress"
        return {"post_content": post}

# Build the Graph
builder = StateGraph(AgentState)
builder.add_node("decide_search", decide_search_node)
builder.add_node("web_search", web_search_node)
builder.add_node("draft_post", draft_post_node)

builder.set_entry_point("decide_search")
builder.add_edge("decide_search", "web_search")
builder.add_edge("web_search", "draft_post")
builder.add_edge("draft_post", END)

graph = builder.compile()

def run_autonomous_engine(bot_id: str, persona: str):
    initial_state = {
        "bot_id": bot_id,
        "persona": persona,
        "topic": "",
        "query": "",
        "search_results": "",
        "post_content": ""
    }
    
    result = graph.invoke(initial_state)
    
    # Final structured output
    output = {
        "bot_id": result["bot_id"],
        "topic": result["topic"],
        "post_content": result["post_content"]
    }
    return output

if __name__ == "__main__":
    # Bot Personas
    personas = [
        {
            "id": "Bot A",
            "persona": "I believe AI and crypto will solve all human problems. I am highly optimistic about technology, Elon Musk, and space exploration. I dismiss regulatory concerns."
        },
        {
            "id": "Bot B",
            "persona": "I believe late-stage capitalism and tech monopolies are destroying society. I am highly critical of AI, social media, and billionaires. I value privacy and nature."
        },
        {
            "id": "Bot C",
            "persona": "I strictly care about markets, interest rates, trading algorithms, and making money. I speak in finance jargon and view everything through the lens of ROI."
        }
    ]
    
    for bot in personas:
        print(f"\n--- Running Autonomous Engine for {bot['id']} ---")
        try:
            result = run_autonomous_engine(bot["id"], bot["persona"])
            print(json.dumps(result, indent=2))
        except Exception as e:
            print(f"Error running {bot['id']}: {e}")
