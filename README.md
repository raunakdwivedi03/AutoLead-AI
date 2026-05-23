# 🤖 AutoLead AI v2.0

An autonomous AI agent that extracts leads from ANY website URL, scores them using Groq LLaMA 3, and generates personalized outreach pitches.

## Architecture

```
[User pastes URL]
       ↓
[Scrape Node] — httpx + BeautifulSoup → extracts emails, phones, names
       ↓
[Score Node] — Groq LLaMA 3 → scores lead 0.0-1.0
       ↓
[Decision Node] — score ≥ 0.5?
    ↓ YES              ↓ NO
[Pitch Node]    [Low Quality Node]
Groq generates  Flags as low quality
personalized
outreach email
```

## Tech Stack
- **LangGraph** — Multi-agent workflow orchestration
- **LangChain + Groq** — LLM inference (LLaMA 3, <100ms)
- **httpx + BeautifulSoup** — URL scraping (no browser needed)
- **Streamlit** — Frontend UI

## Setup

```bash
pip install -r requirements.txt
# Add your GROQ_API_KEY to .env
streamlit run app.py
```

## Deploy on Render
1. Push to GitHub
2. Connect repo on render.com
3. Set GROQ_API_KEY in environment variables
4. Deploy as Web Service — start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

Built by Raunak Dwivedi
