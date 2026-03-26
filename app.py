import streamlit as st
from graph import graph

# Page config
st.set_page_config(page_title="Bark AI Agent", layout="wide")

# Title
st.title("🤖 Bark AI Lead Generator")
st.markdown("Automated Lead Scraping + AI Qualification + Pitch Generation")

# Run button
if st.button("🚀 Run AI Agent"):

    with st.spinner("Running AI Agents... ⏳"):
        result = graph.invoke({
            "leads": [],
            "current_lead": {},
            "score": 0,
            "reason": "",
            "pitch": ""
        })

    st.success("✅ Process Completed!")

    # -----------------------------
    # 📊 RAW OUTPUT (DEBUG VIEW)
    # -----------------------------
    with st.expander("📊 View Raw JSON Output"):
        st.json(result)

    # -----------------------------
    # 💬 GENERATED PITCH
    # -----------------------------
    if result.get("pitch"):
        st.subheader("💬 Generated Pitch")
        st.write(result["pitch"])
    else:
        st.warning("⚠️ No high-quality leads found (score > 0.8)")

    # -----------------------------
    # 📌 SUMMARY CARD
    # -----------------------------
    st.subheader("📌 Summary")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Final Score", result.get("score", 0))

    with col2:
        st.metric("Leads Processed", len(result.get("leads", [])))
