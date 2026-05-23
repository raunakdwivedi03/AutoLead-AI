from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage
from state import AgentState
from config import GROQ_API_KEY, GROQ_MODEL
from scraper import extract_leads_from_url
import json

llm = ChatGroq(api_key=GROQ_API_KEY, model_name=GROQ_MODEL, temperature=0.3, max_tokens=800)

# ── Node 1: Scrape URL ──────────────────────────────────────────
def scrape_node(state: AgentState) -> AgentState:
    result = extract_leads_from_url(state["url"])
    return {
        **state,
        "raw_html": result["raw_html"],
        "leads":    result["leads"],
    }

# ── Node 2: Score Lead ──────────────────────────────────────────
def calculate_base_score(lead: dict) -> float:
    """
    Rule-based scoring so leads always get a fair base score
    even without email/phone.
    """
    score = 0.0

    # Has email → +0.3
    if lead.get("email", "Not found") != "Not found":
        score += 0.3

    # Has phone → +0.2
    if lead.get("phone", "Not found") != "Not found":
        score += 0.2

    # Has a real name (not "Contact 1") → +0.2
    name = lead.get("name", "")
    if name and "Contact " not in name and len(name) > 5:
        score += 0.2

    # Has description → +0.2
    desc = lead.get("description", "")
    if desc and desc != "No description found" and len(desc) > 30:
        score += 0.2

    # Has social links → +0.1
    if lead.get("social_links"):
        score += 0.1

    return round(min(score, 1.0), 2)


SCORE_PROMPT = PromptTemplate(
    input_variables=["name", "email", "phone", "description", "url", "base_score"],
    template="""You are a B2B sales qualifier. Evaluate this lead and return ONLY valid JSON.

Lead details:
- Name: {name}
- Email: {email}
- Phone: {phone}
- Description: {description}
- Source URL: {url}
- Base Score: {base_score}

Rules:
- If base_score >= 0.2, final score must be at least 0.5
- Score higher if the business looks legitimate and active
- Score higher if the URL is a real company website
- Only score below 0.5 if the page is clearly spam or empty

Return ONLY this JSON, nothing else:
{{"score": 0.75, "reason": "short reason here"}}"""
)

def score_node(state: AgentState) -> AgentState:
    leads = state.get("leads", [])
    if not leads:
        return {**state, "current_lead": {}, "score": 0.0, "reason": "No leads found"}

    lead = leads[0]

    # Calculate rule-based base score first
    base_score = calculate_base_score(lead)

    prompt = SCORE_PROMPT.format(
        name=lead.get("name", ""),
        email=lead.get("email", ""),
        phone=lead.get("phone", ""),
        description=lead.get("description", ""),
        url=lead.get("source_url", ""),
        base_score=base_score
    )
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        raw = response.content.strip()
        start = raw.find("{")
        end   = raw.rfind("}") + 1
        data  = json.loads(raw[start:end])
        score  = float(data.get("score", base_score))
        reason = data.get("reason", "")

        # Never let AI score below base_score if base_score >= 0.2
        if base_score >= 0.2:
            score = max(score, 0.5)

    except Exception as e:
        score  = max(base_score, 0.5)
        reason = f"Used base score: {base_score}"

    return {**state, "current_lead": lead, "score": score, "reason": reason}

# ── Node 3: Decision ────────────────────────────────────────────
def decision_node(state: AgentState) -> str:
    return "generate_pitch" if state.get("score", 0) >= 0.5 else "low_quality"

# ── Node 4: Generate Pitch ──────────────────────────────────────
PITCH_PROMPT = PromptTemplate(
    input_variables=["name", "description", "url", "reason"],
    template="""You are an expert sales copywriter. Write a SHORT, personalized outreach pitch.

Lead info:
- Name/Company: {name}
- About: {description}
- Website: {url}
- Why qualified: {reason}

Write a 3-paragraph cold outreach email:
1. Personalized opener about their business
2. Your value proposition (AI-powered solutions)
3. Clear call to action

Keep it under 150 words. Professional but warm tone."""
)

def pitch_node(state: AgentState) -> AgentState:
    lead = state.get("current_lead", {})
    prompt = PITCH_PROMPT.format(
        name=lead.get("name", ""),
        description=lead.get("description", ""),
        url=lead.get("source_url", ""),
        reason=state.get("reason", "")
    )
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        pitch = response.content.strip()
    except Exception as e:
        pitch = f"Error generating pitch: {str(e)}"

    result = {
        "lead":   state.get("current_lead", {}),
        "score":  state.get("score", 0),
        "reason": state.get("reason", ""),
        "pitch":  pitch,
        "status": "qualified"
    }
    all_results = state.get("all_results", [])
    all_results.append(result)
    return {**state, "pitch": pitch, "all_results": all_results}

# ── Node 5: Low Quality Handler ─────────────────────────────────
def low_quality_node(state: AgentState) -> AgentState:
    result = {
        "lead":   state.get("current_lead", {}),
        "score":  state.get("score", 0),
        "reason": state.get("reason", ""),
        "pitch":  "",
        "status": "low_quality"
    }
    all_results = state.get("all_results", [])
    all_results.append(result)
    return {**state, "pitch": "", "all_results": all_results}