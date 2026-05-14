"""Page 1 — Personal Profile & Background."""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import init_session_state, inject_css, page_header, render_progress, nav_buttons, render_theme_toggle

st.set_page_config(page_title="Profile | Skill Sync AI", page_icon="👤", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()

page_header("👤 Tell us about yourself", "Section 1 of 6 — Basic profile")
render_progress(1)

col1, col2 = st.columns(2)
with col1:
    st.session_state.name = st.text_input("Full name *", value=st.session_state.name, placeholder="e.g. Rahul Sharma")
    st.session_state.age = st.number_input("Age *", min_value=15, max_value=60, value=st.session_state.age)
    st.session_state.email = st.text_input("Email (optional)", value=st.session_state.email, placeholder="for PDF report")

with col2:
    education_options = [
        "12th Grade", "Diploma", "Undergraduate (Ongoing)", "Undergraduate (Completed)",
        "Postgraduate (Ongoing)", "Postgraduate (Completed)", "Working Professional",
    ]
    st.session_state.education_stage = st.selectbox(
        "Current education stage *",
        education_options,
        index=education_options.index(st.session_state.education_stage) if st.session_state.education_stage in education_options else 0,
    )
    st.session_state.field_of_study = st.text_input(
        "Field of study *",
        value=st.session_state.field_of_study,
        placeholder="e.g. B.Tech CSE, B.Com, M.Sc Physics",
    )
    st.session_state.cgpa_or_percentage = st.text_input(
        "CGPA / Percentage (optional)",
        value=st.session_state.cgpa_or_percentage,
        placeholder="e.g. 8.5 CGPA or 85%",
    )

st.session_state.graduation_year = st.slider(
    "Graduation year *",
    min_value=2015, max_value=2035,
    value=st.session_state.graduation_year,
)

st.session_state.languages_known = st.multiselect(
    "Languages you can communicate in",
    ["English", "Hindi", "Tamil", "Telugu", "Kannada", "Malayalam", "Marathi",
     "Bengali", "Gujarati", "Punjabi", "Urdu", "Other"],
    default=st.session_state.languages_known,
)

st.markdown("---")

# Validation before allowing next
ready = bool(st.session_state.name and st.session_state.field_of_study and st.session_state.education_stage)
if not ready:
    st.warning("Please fill in the required fields marked with *")

if ready:
    nav_buttons(next_page="pages/2_🧠_RIASEC_Quiz.py")