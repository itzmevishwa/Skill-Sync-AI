"""Page 2 — RIASEC 18-question assessment."""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import init_session_state, inject_css, page_header, render_progress, api_get, api_post, nav_buttons, render_theme_toggle

st.set_page_config(page_title="RIASEC Quiz | Skill Sync AI", page_icon="🧠", layout="wide")
init_session_state()
render_theme_toggle()
inject_css()

page_header(
    "🧠 Career Interest Assessment",
    "Section 2 of 6 — 18 quick questions based on the Holland Code framework",
)
render_progress(2)

st.info(
    "📌 For each statement, indicate how much you agree on a 1-5 scale.  \n"
    "**1 = Strongly Disagree** · **5 = Strongly Agree**.  \n"
    "There are no right or wrong answers — be honest, not strategic.",
)

# Fetch questions from backend
questions = api_get("/quiz/riasec-questions")

# Likert scale labels
scale_labels = {
    1: "1 - Strongly Disagree",
    2: "2 - Disagree",
    3: "3 - Neutral",
    4: "4 - Agree",
    5: "5 - Strongly Agree",
}

st.markdown("---")

# Render all 18 questions
for i, q in enumerate(questions, 1):
    q_id = q["id"]
    current_value = st.session_state.riasec_answers.get(q_id, 3)

    st.markdown(f"**Q{i}.** {q['text']}")
    answer = st.select_slider(
        f"Your answer for Q{i}",
        options=[1, 2, 3, 4, 5],
        value=current_value,
        format_func=lambda x: scale_labels[x],
        label_visibility="collapsed",
        key=f"slider_{q_id}",
    )
    st.session_state.riasec_answers[q_id] = answer
    st.markdown("")

st.markdown("---")

# All 18 must be answered (default is 3, which counts as answered)
all_answered = len(st.session_state.riasec_answers) == 18

col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    if st.button("← Previous", use_container_width=True):
        st.switch_page("pages/1_👤_Profile.py")

with col3:
    if st.button("Score My Profile →", type="primary", use_container_width=True, disabled=not all_answered):
        with st.spinner("🧮 Scoring your RIASEC profile..."):
            result = api_post("/quiz/score-riasec", {"answers": st.session_state.riasec_answers})
            st.session_state.riasec_result = result
        st.switch_page("pages/3_🛠_Skills.py")