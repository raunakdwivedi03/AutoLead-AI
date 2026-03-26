from langgraph.graph import StateGraph, END
from state import LeadState
from scraper import scrape_leads
from nodes import lead_iterator, scoring_agent, pitch_agent, decision_agent


def scraper_node(state):
    leads = scrape_leads()
    return {"leads": leads}


builder = StateGraph(LeadState)

builder.add_node("scraper", scraper_node)
builder.add_node("iterator", lead_iterator)
builder.add_node("scoring", scoring_agent)
builder.add_node("pitch", pitch_agent)

builder.set_entry_point("scraper")

builder.add_edge("scraper", "iterator")
builder.add_edge("iterator", "scoring")

builder.add_conditional_edges(
    "scoring",
    decision_agent,
    {
        "pitch": "pitch",
        "skip": "iterator",
        "end": END
    }
)

builder.add_edge("pitch", "iterator")

graph = builder.compile()