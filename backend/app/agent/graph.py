from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.agent.state import ResearchState
from app.agent.nodes import (
    planner_node,
    query_node,
    search_node,
    summarize_node,
    reflect_node,
    writer_node,
    critic_node,
    should_continue,
)


def build_research_graph():
    g = StateGraph(ResearchState)

    g.add_node("plan", planner_node)
    g.add_node("query", query_node)
    g.add_node("search", search_node)
    g.add_node("summarize", summarize_node)
    g.add_node("reflect", reflect_node)
    g.add_node("write", writer_node)
    g.add_node("critic", critic_node)

    g.set_entry_point("plan")
    g.add_edge("plan", "query")
    g.add_edge("query", "search")
    g.add_edge("search", "summarize")
    g.add_edge("summarize", "reflect")
    g.add_conditional_edges(
        "reflect",
        should_continue,
        {"search": "search", "write": "write"},
    )
    g.add_edge("write", "critic")
    g.add_edge("critic", END)

    return g.compile(checkpointer=MemorySaver())