import streamlit as st
from graph import graph

st.set_page_config(
    page_title="AutoLead AI",
    page_icon="🤖",
    layout="wide"
)

# ── Header ──────────────────────────────────────────────────────
st.title("🤖 AutoLead AI")
st.markdown("**Agentic Lead Generation — Paste any website URL, AI does the rest**")
st.divider()

# ── Input ────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    url = st.text_input(
        "🔗 Website URL",
        placeholder="https://example.com  or  https://any-business-website.com",
        help="Paste any URL — the agent will extract leads, score them, and generate a personalized pitch"
    )
with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    run = st.button("🚀 Run Agent", use_container_width=True, type="primary")

# ── Run ──────────────────────────────────────────────────────────
if run:
    if not url or not url.startswith("http"):
        st.error("Please enter a valid URL starting with http:// or https://")
    else:
        with st.spinner("🤖 Agent running... Scraping → Scoring → Generating pitch"):
            try:
                result = graph.invoke({
                    "url":          url,
                    "raw_html":     "",
                    "leads":        [],
                    "current_lead": {},
                    "score":        0.0,
                    "reason":       "",
                    "pitch":        "",
                    "all_results":  []
                })
                st.success("✅ Agent completed!")

                # ── Metrics ───────────────────────────────────────
                st.subheader("📊 Results")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Leads Found",    len(result.get("leads", [])))
                m2.metric("Lead Score",     f"{result.get('score', 0):.2f}")
                m3.metric("Status",         "✅ Qualified" if result.get("score", 0) >= 0.5 else "❌ Low Quality")
                m4.metric("Source",         url[:30] + "...")

                st.divider()

                # ── Lead Details ──────────────────────────────────
                lead = result.get("current_lead", {})
                if lead:
                    st.subheader("👤 Top Lead Extracted")
                    lc1, lc2 = st.columns(2)
                    with lc1:
                        st.markdown(f"**Name / Company:** {lead.get('name', 'N/A')}")
                        st.markdown(f"**Email:** {lead.get('email', 'Not found')}")
                        st.markdown(f"**Phone:** {lead.get('phone', 'Not found')}")
                    with lc2:
                        st.markdown(f"**Source:** {lead.get('source_url', '')}")
                        score = result.get("score", 0)
                        color = "green" if score >= 0.7 else "orange" if score >= 0.5 else "red"
                        st.markdown(f"**Score:** :{color}[{score:.2f}]")
                        st.markdown(f"**Reason:** {result.get('reason', '')}")

                    st.markdown(f"**Description:** {lead.get('description', 'N/A')[:300]}")

                st.divider()

                # ── All Leads ─────────────────────────────────────
                all_leads = result.get("leads", [])
                if len(all_leads) > 1:
                    with st.expander(f"📋 All {len(all_leads)} leads extracted"):
                        for i, l in enumerate(all_leads):
                            st.markdown(f"**Lead {i+1}:** {l.get('name','')} | {l.get('email','')} | {l.get('phone','')}")

                # ── Generated Pitch ───────────────────────────────
                pitch = result.get("pitch", "")
                if pitch:
                    st.subheader("💬 AI-Generated Outreach Pitch")
                    st.info(pitch)
                    st.download_button(
                        "📥 Download Pitch",
                        data=pitch,
                        file_name="autolead_pitch.txt",
                        mime="text/plain"
                    )
                else:
                    st.warning("⚠️ Lead score too low — no pitch generated (score < 0.5)")
                    st.markdown(f"**Reason:** {result.get('reason', '')}")

                # ── Raw JSON ──────────────────────────────────────
                with st.expander("🔍 View raw agent output (JSON)"):
                    st.json(result)

            except Exception as e:
                st.error(f"❌ Agent error: {str(e)}")
                st.info("Check your GROQ_API_KEY in the .env file")

# ── How it works ─────────────────────────────────────────────────
with st.expander("ℹ️ How AutoLead AI works"):
    st.markdown("""
    **AutoLead AI is a 4-node LangGraph agentic pipeline:**

    1. **Scrape Node** — Fetches any URL using httpx, extracts emails, phone numbers, names, and descriptions using BeautifulSoup
    2. **Score Node** — Groq LLaMA 3 evaluates the lead quality (0.0 to 1.0) based on contact completeness and business relevance
    3. **Decision Node** — Routes to pitch generation (score ≥ 0.5) or low quality handler (score < 0.5)
    4. **Pitch Node** — Groq LLaMA 3 generates a personalized 3-paragraph outreach email

    **Tech stack:** LangGraph · LangChain · Groq LLaMA 3 · httpx · BeautifulSoup · Streamlit
    """)

st.markdown("---")
st.markdown("Built by **Raunak Dwivedi** | AutoLead AI v2.0 — General Purpose Lead Generation")
