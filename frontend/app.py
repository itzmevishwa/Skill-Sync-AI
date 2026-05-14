"""
Skill Sync AI — Welcome page.
This is the entry point. Run with: streamlit run frontend/app.py
"""
import streamlit as st
from shared import init_session_state, inject_css, render_theme_toggle

st.set_page_config(
    page_title="Skill Sync AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
render_theme_toggle()
inject_css()



# ============ HERO SECTION ============
st.markdown("# 🎯 Skill Sync AI")
st.markdown("### Your AI-powered career assessment system")
st.markdown(
    "Discover your best-fit career paths through a **scientifically-backed psychometric assessment** "
    "combined with **AI-powered personalized recommendations**."
)
st.markdown("---")

# ============ HOW IT WORKS ============
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("### 🧠 RIASEC Assessment")
    st.write("Take the 18-question Holland Code quiz — the same framework used by the US Department of Labor.")
with col2:
    st.markdown("### 📊 Smart Matching")
    st.write("Our ML engine pre-filters career families based on your unique psychological profile.")
with col3:
    st.markdown("### 🤖 AI Career Coach")
    st.write("Gemini AI generates a personalized roadmap with courses, certifications, and a 12-month plan.")

st.markdown("---")

# ============ WHAT YOU'LL GET ============
st.markdown("### 📋 What you'll get at the end:")
st.markdown(
    "- ✅ **Primary & Secondary career recommendations** with match scores  \n"
    "- ✅ **Detailed skill gap analysis** comparing where you are vs where you need to be  \n"
    "- ✅ **Curated course list** mixing free and paid resources from Coursera, NPTEL, Udemy, edX & YouTube  \n"
    "- ✅ **Industry certifications** worth pursuing  \n"
    "- ✅ **3-month, 6-month, and 12-month roadmaps**  \n"
    "- ✅ **Indian salary ranges** for each career stage  \n"
    "- ✅ **Top hiring companies** in India  \n"
)

st.markdown("---")

# ============ HISTORY LINK ============
# Quick link to past assessments (only if any exist)
try:
    import requests as _req
    _hist = _req.get("http://127.0.0.1:8001/assessment/history", timeout=5).json()
    if _hist:
        col_h1, col_h2, col_h3 = st.columns([1, 2, 1])
        with col_h2:
            if st.button(f"📜 View My {len(_hist)} Past Assessment{'s' if len(_hist) != 1 else ''}",
                         use_container_width=True):
                st.switch_page("pages/8_📜_History.py")
        st.markdown("")
except Exception:
    pass  

# ============ START BUTTON ============
col_a, col_b, col_c = st.columns([1, 2, 1])
with col_b:
    if st.button("🚀 Start My Assessment", type="primary", use_container_width=True):
        st.switch_page("pages/1_👤_Profile.py")

st.caption("Takes about 10-12 minutes to complete. Your data is stored locally on your machine only.")