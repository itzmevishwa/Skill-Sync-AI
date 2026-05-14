"""Page 6 — Practical constraints."""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import init_session_state, inject_css, page_header, render_progress, nav_buttons, render_theme_toggle

st.set_page_config(page_title="Constraints | Skill Sync AI", page_icon="🎯", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()

page_header("🎯 Your real-world constraints", "Section 6 of 6 — Last step before your AI report")
render_progress(6)

work_mode_options = ["Remote", "Hybrid", "Onsite", "Flexible / No preference"]
st.session_state.preferred_work_mode = st.radio(
    "Preferred work mode",
    work_mode_options,
    index=work_mode_options.index(st.session_state.preferred_work_mode) if st.session_state.preferred_work_mode in work_mode_options else 3,
    horizontal=True,
)

st.session_state.location_preference = st.text_input(
    "Location preference",
    value=st.session_state.location_preference,
    placeholder="e.g. Bangalore, Open to relocate, Tier-2 cities only",
)

col1, col2 = st.columns(2)
with col1:
    st.session_state.monthly_learning_hours = st.slider(
        "Hours per week you can dedicate to upskilling",
        min_value=0, max_value=40,
        value=st.session_state.monthly_learning_hours,
        help="Be realistic — 5-10 hrs/week is typical for working/studying people",
    )
with col2:
    st.session_state.budget_for_courses_inr = st.number_input(
        "Budget for courses (INR)",
        min_value=0, max_value=200000,
        value=st.session_state.budget_for_courses_inr,
        step=500,
        help="0 = recommend only free resources. We'll mix free + paid otherwise.",
    )

st.markdown("---")

# Summary preview
with st.expander("📋 Review your full profile before submitting", expanded=True):
    st.markdown(f"**Name:** {st.session_state.name} · **Age:** {st.session_state.age}")
    st.markdown(f"**Education:** {st.session_state.education_stage} — {st.session_state.field_of_study}")
    if st.session_state.riasec_result:
        st.markdown(f"**Holland Code:** `{st.session_state.riasec_result['holland_code']}`")
    st.markdown(f"**Technical skills:** {len(st.session_state.technical_skills)} listed")
    st.markdown(f"**Interests:** {', '.join(st.session_state.interests[:8])}{'...' if len(st.session_state.interests) > 8 else ''}")
    st.markdown(f"**Work mode:** {st.session_state.preferred_work_mode} · **Location:** {st.session_state.location_preference}")

st.markdown("---")

col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    if st.button("← Previous", use_container_width=True):
        st.switch_page("pages/5_⚖️_Values.py")
with col3:
    if st.button("🚀 Generate My Career Report", type="primary", use_container_width=True):
        st.switch_page("pages/7_📊_Results.py")