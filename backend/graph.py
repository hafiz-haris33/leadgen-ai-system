"""
Assembles the full 8-agent LangGraph workflow.
"""
from langgraph.graph import StateGraph, END
from database.session import SessionLocal
from database.models import Business
from state import PipelineState

from agents.agent1_scraper import run_agent1
from agents.agent2_email_finder import run_agent2
from agents.agent3_db_ingestion import run_agent3
from agents.agent4_website_analyzer import run_agent4
from agents.agent5_copywriter import run_agent5
from agents.agent6_qa_critic import run_agent6, route_after_qa
from agents.agent7_email_sender import run_agent7
from agents.agent8_data_analyst import run_agent8


def load_next_business(state: dict) -> dict:
    ids = state.get("batch_business_ids", [])
    idx = state.get("batch_index", 0)

    if idx >= len(ids):
        return state

    biz_id = ids[idx]
    session = SessionLocal()
    try:
        biz = session.query(Business).filter_by(id=biz_id).first()
        if not biz:
            state["batch_index"] = idx + 1
            return state
        state["current_business_id"] = biz.id
        state["current_business"] = {
            "id": biz.id, "name": biz.name, "niche": biz.niche,
            "email": biz.email, "has_website": biz.has_website,
        }
    finally:
        session.close()
    return state


def route_batch_loop(state: dict) -> str:
    ids = state.get("batch_business_ids", [])
    idx = state.get("batch_index", 0)
    return "next_business" if idx < len(ids) else "batch_done"


def build_graph():
    graph = StateGraph(PipelineState)

    graph.add_node("agent1_scraper", run_agent1)
    graph.add_node("agent2_email_finder", run_agent2)
    graph.add_node("agent3_db_ingestion", run_agent3)
    graph.add_node("load_next_business", load_next_business)
    graph.add_node("agent4_website_analyzer", run_agent4)
    graph.add_node("agent5_copywriter", run_agent5)
    graph.add_node("agent6_qa_critic", run_agent6)
    graph.add_node("agent7_email_sender", run_agent7)
    graph.add_node("agent8_data_analyst", run_agent8)

    graph.set_entry_point("agent1_scraper")
    graph.add_edge("agent1_scraper", "agent2_email_finder")
    graph.add_edge("agent2_email_finder", "agent3_db_ingestion")
    
    # Ab loop yahan se start hoga
    graph.add_edge("agent3_db_ingestion", "load_next_business")

    graph.add_conditional_edges(
        "load_next_business",
        route_batch_loop,
        {"next_business": "agent4_website_analyzer", "batch_done": "agent8_data_analyst"},
    )

    graph.add_edge("agent4_website_analyzer", "agent5_copywriter")
    graph.add_edge("agent5_copywriter", "agent6_qa_critic")
    
    graph.add_conditional_edges(
        "agent6_qa_critic",
        route_after_qa,
        {"approved": "agent7_email_sender", "rewrite": "agent5_copywriter"},
    )

    # Email bhejne ke baad wapas next business load karo
    graph.add_edge("agent7_email_sender", "load_next_business")
    graph.add_edge("agent8_data_analyst", END)

    return graph.compile()


pipeline_app = build_graph()