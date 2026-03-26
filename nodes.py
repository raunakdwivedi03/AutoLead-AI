import json
from config import llm


# 🔁 Iterator Node
def lead_iterator(state):
    if not state["leads"]:
        return {"current_lead": None}

    lead = state["leads"].pop(0)
    return {"current_lead": lead}


# 🧠 Scoring Agent
def scoring_agent(state):
    lead = state["current_lead"]

    if lead is None:
        return {}

    prompt = f"""
    Evaluate this lead:

    Title: {lead['title']}
    Description: {lead['description']}
    Budget: {lead['budget']}
    Location: {lead['location']}

    Ideal Customer:
    - Budget > $2000
    - Web/App/AI development

    Return JSON:
    {{
        "score": float (0-1),
        "reason": "short reason"
    }}
    """

    response = llm.invoke(prompt)

    try:
        result = json.loads(response.content)
    except:
        result = {"score": 0.5, "reason": "Parsing failed"}

    return {
        "score": result["score"],
        "reason": result["reason"]
    }


# ✍️ Pitch Agent
def pitch_agent(state):
    lead = state["current_lead"]

    prompt = f"""
    Write a professional 3-paragraph pitch.

    MUST:
    - Mention at least 2 details from lead
    - Be human and confident

    Lead:
    {lead}
    """

    response = llm.invoke(prompt)

    return {"pitch": response.content}


# 🔀 Decision Agent
def decision_agent(state):
    if state["current_lead"] is None:
        return "end"

    if state["score"] > 0.8:
        return "pitch"

    return "skip"