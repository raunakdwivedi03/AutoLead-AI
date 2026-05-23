from typing import TypedDict, List

class Lead(TypedDict):
    name: str
    email: str
    phone: str
    description: str
    source_url: str

class AgentState(TypedDict):
    url: str
    raw_html: str
    leads: List[Lead]
    current_lead: Lead
    score: float
    reason: str
    pitch: str
    all_results: list
