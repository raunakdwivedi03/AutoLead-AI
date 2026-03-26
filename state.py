from typing import TypedDict, List, Dict

class LeadState(TypedDict):
    leads: List[Dict]
    current_lead: Dict
    score: float
    reason: str
    pitch: str