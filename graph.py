from langgraph.graph import StateGraph, END
from state import AgentState
from nodes import (
    scrape_node, score_node, decision_node,
    pitch_node, low_quality_node
)

def build_graph():
    g = StateGraph(AgentState)

    # Add nodes
    g.add_node("scrape",         scrape_node)
    g.add_node("score",          score_node)
    g.add_node("generate_pitch", pitch_node)
    g.add_node("low_quality",    low_quality_node)

    # Set entry
    g.set_entry_point("scrape")

    # Edges
    g.add_edge("scrape", "score")

    # Conditional — score >= 0.5 → pitch, else → low_quality
    g.add_conditional_edges(
        "score",
        decision_node,
        {
            "generate_pitch": "generate_pitch",
            "low_quality":    "low_quality",
        }
    )

    g.add_edge("generate_pitch", END)
    g.add_edge("low_quality",    END)

    return g.compile()

graph = build_graph()
